"""End-to-end encrypted UDP test verifying solo online players can leave Ravenford.

Verifies live playtest issue #2 (Multiplayer.md §25):
  - Real HellfeatherServer.exe + real Hellfeather.exe over encrypted UDP.
  - Client registers, creates character, plays, and walks south through
    Ravenford's gate (Z = 24), across the bridge (Z = 31.5), past the initial
    hub chunk border (Z = 32), and onto Ford Road (Z >= 50) without hitting an
    unloaded-chunk wall or suffering reconciliation snap-backs.
  - Verifies groundMismatches=0 and auditClean=1 on server shutdown.
"""
from pathlib import Path
import re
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


def main() -> None:
    if not SERVER_EXE.is_file():
        sys.exit(f"Missing {SERVER_EXE}; run duck build Hellfeather.Server.dkp first")
    if not CLIENT_EXE.is_file():
        sys.exit(f"Missing {CLIENT_EXE}; run duck build Hellfeather.Windows.dkp first")

    with tempfile.TemporaryDirectory(prefix="hellfeather_leave_mp_") as tmp_str:
        tmp = Path(tmp_str)
        port_file = tmp / "port.txt"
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

        server = subprocess.Popen(
            [
                str(SERVER_EXE),
                "--bind", "127.0.0.1",
                "--port", "0",
                "--seed", "7",
                "--snapshot-interval", "2",
                "--max-ticks", "4200",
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
                    "--client-id", "1",
                    "--seed", "7",
                    "--quest-smoke", "leave",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            c_out, c_err = client.communicate(timeout=80)
            s_out, s_err = server.communicate(timeout=30)
            assert client.returncode == 0, f"Client failed ({client.returncode}):\n{c_out}\n{c_err}\nServer:\n{s_out}\n{s_err}"
            assert server.returncode == 0, f"Server failed ({server.returncode}):\n{s_out}\n{s_err}"
            assert "LEAVE_TOWN_SMOKE_OK" in c_out, f"Missing LEAVE_TOWN_SMOKE_OK:\n{c_out}\nServer:\n{s_out}"
            # The opening played to its end on the way, longer than the 15 s after
            # which the server drops a silent player, and she walked on; what it
            # left standing came from the server.
            line = next(l for l in c_out.splitlines() if l.startswith("LEAVE_TOWN_SMOKE_"))
            scene = {k: int(v) for k, v in re.findall(r" (sceneSteps|sceneSeen|joinedInScene|enemiesAfter|corrections)=(\d+)", line)}
            assert scene["sceneSteps"] > 16 * 60 and scene["sceneSeen"] == 1, f"The opening did not play through:\n{line}\n{s_out}"
            assert scene["joinedInScene"] == 0, f"Enemies came at her during the opening:\n{line}\n{s_out}"
            assert scene["enemiesAfter"] >= 3, f"The spared ducks never came from the server:\n{line}\n{s_out}"
            assert "itemActionsRefused=0" in s_out, f"The server refused the scene:\n{s_out}"
            assert "groundMismatches=0" in s_out, f"Ground mismatch while leaving Ravenford:\n{s_out}"
            assert "auditClean=1" in s_out, f"Audit not clean:\n{s_out}"
            print("PASS: leave_ravenford_udp.py")
            for line in c_out.splitlines():
                if line.startswith("LEAVE_TOWN_SMOKE_"):
                    print(" ", line)
        finally:
            if client and client.poll() is None:
                client.kill()
            if server.poll() is None:
                server.kill()


if __name__ == "__main__":
    main()
