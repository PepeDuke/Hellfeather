"""End-to-end encrypted UDP quest persistence test across a full server restart.

Verifies live playtest issue #1 (Multiplayer.md §25):
  1. Server #1 starts on a fresh SQLite ledger.db.
  2. Client #1 connects over encrypted UDP, registers, plays, walks to Matthew,
     picks TakeCommission via the real dialogue Answer() path, receives QuestUpdate
     and server-witnessed 100 gold, and disconnects cleanly.
  3. Server #1 stops cleanly (auditClean=1, questTalks=1, questSteps=1).
  4. Server #2 starts on the EXACT SAME SQLite ledger.db.
  5. Client #2 logs back into the same account/character and verifies:
     - Login QuestUpdate snapshot + character record restore Quests.Moult == 1,
       QuestState == Active, LedgerSteps[1] == 1, and Gold >= 100.
  6. Operator `--audit` on ledger.db exits clean (0).
"""
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SERVER_EXE = ROOT / ".duck/build/server/debug/HellfeatherServer.exe"
CLIENT_EXE = ROOT / ".duck/build/windows/debug/Hellfeather.exe"


def wait_for_port(port_file: Path, timeout_s: float = 30.0) -> int:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if port_file.is_file():
            text = port_file.read_text(encoding="utf-8").strip()
            if text.isdigit():
                port = int(text)
                if 0 < port <= 65535:
                    return port
        time.sleep(0.05)
    raise RuntimeError(f"Timed out waiting for server port file {port_file}")


def run_server_session(tmp: Path, secrets: Path, server_key: str, mode: str, tag: str) -> tuple[str, str]:
    port_file = tmp / f"port_{mode}.txt"
    if port_file.exists():
        port_file.unlink()
    server = subprocess.Popen(
        [
            str(SERVER_EXE),
            "--bind", "127.0.0.1",
            "--port", "0",
            "--seed", "7",
            "--snapshot-interval", "2",
            "--max-ticks", "2400",
            "--stop-when-empty",
            "--port-file", str(port_file),
            "--records", str(tmp / "records"),
            "--accounts", str(tmp / "accounts"),
            "--secrets", str(secrets),
            "--registrations-per-day", "5",
        ],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    client = None
    try:
        port = wait_for_port(port_file, 60.0)
        client = subprocess.Popen(
            [
                str(CLIENT_EXE),
                "--connect", "127.0.0.1",
                "--server-key", server_key,
                "--port", str(port),
                "--client-id", "1" if mode == "talk" else "2",
                "--seed", "7",
                "--quest-smoke", mode,
            ],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        c_out, c_err = client.communicate(timeout=45)
        s_out, s_err = server.communicate(timeout=30)
        assert client.returncode == 0, f"Client ({mode}) failed ({client.returncode}):\n{c_out}\n{c_err}\nServer:\n{s_out}\n{s_err}"
        assert server.returncode == 0, f"Server ({mode}) failed ({server.returncode}):\n{s_out}\n{s_err}"
        assert tag in c_out, f"Client ({mode}) missing {tag}:\n{c_out}\nServer:\n{s_out}"
        assert "auditClean=1" in s_out, f"Server ({mode}) audit not clean:\n{s_out}"
        return c_out, s_out
    finally:
        if client and client.poll() is None:
            client.kill()
        if server.poll() is None:
            server.kill()


def main() -> None:
    if not SERVER_EXE.is_file():
        sys.exit(f"Missing {SERVER_EXE}; run duck build Hellfeather.Server.dkp first")
    if not CLIENT_EXE.is_file():
        sys.exit(f"Missing {CLIENT_EXE}; run duck build Hellfeather.Windows.dkp first")

    with tempfile.TemporaryDirectory(prefix="hellfeather_quest_mp_") as tmp_str:
        tmp = Path(tmp_str)
        secrets = tmp / ".env"
        made = subprocess.run(
            [str(SERVER_EXE), "--make-secrets", str(secrets)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        keys = [l.split("=", 1)[1].strip() for l in made.stdout.splitlines() if l.startswith("SERVER_PUBLIC_KEY=")]
        assert made.returncode == 0 and len(keys) == 1, f"Could not make secrets:\n{made.stdout}{made.stderr}"
        server_key = keys[0]

        # Session 1: talk to Matthew (TakeCommission), earn 100g, disconnect.
        c1_out, s1_out = run_server_session(tmp, secrets, server_key, "talk", "QUEST_SMOKE_TALK_OK")
        assert "questTalks=1 questTalksRefused=0 questSteps=1" in s1_out, f"Server 1 did not record quest step:\n{s1_out}"

        # Session 2: brand new server process on the exact same SQLite DB, relog & verify.
        c2_out, s2_out = run_server_session(tmp, secrets, server_key, "relog", "QUEST_SMOKE_RELOG_OK")
        assert "recordsLoaded=1" in s2_out, f"Server 2 did not load existing character record:\n{s2_out}"

        # Offline operator --audit on ledger.db must be clean.
        audit = subprocess.run(
            [str(SERVER_EXE), "--audit", "--records", str(tmp / "records")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert audit.returncode == 0 and "audit clean=1" in audit.stdout, f"Operator audit failed:\n{audit.stdout}{audit.stderr}"

        print("PASS: quest_persistence_udp.py")
        for line in c1_out.splitlines():
            if line.startswith("QUEST_SMOKE_"):
                print(" ", line)
        for line in c2_out.splitlines():
            if line.startswith("QUEST_SMOKE_"):
                print(" ", line)
        print(" ", audit.stdout.strip())


if __name__ == "__main__":
    main()
