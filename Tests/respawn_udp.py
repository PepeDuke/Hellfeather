"""End-to-end encrypted UDP test: dying online, she gets up in Ravenford and stays there.

  - Real HellfeatherServer.exe + real Hellfeather.exe over encrypted UDP.
  - She walks out of town, sees the opening, and lets the spared ducks kill her.
  - She lies there, gets up in the middle of Ravenford, on the server as on her
    client, and walks on without being pulled back to where she fell.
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

    with tempfile.TemporaryDirectory(prefix="hellfeather_respawn_mp_") as tmp_str:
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
                "--max-ticks", "9000",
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
                    "--quest-smoke", "respawn",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            c_out, c_err = client.communicate(timeout=150)
            s_out, s_err = server.communicate(timeout=30)
            assert client.returncode == 0, f"Client failed ({client.returncode}):\n{c_out}\n{c_err}\nServer:\n{s_out}\n{s_err}"
            assert server.returncode == 0, f"Server failed ({server.returncode}):\n{s_out}\n{s_err}"
            assert "RESPAWN_SMOKE_OK" in c_out, f"Missing RESPAWN_SMOKE_OK:\n{c_out}\nServer:\n{s_out}"
            line = next(l for l in c_out.splitlines() if l.startswith("RESPAWN_SMOKE_"))
            up = {k: int(v) for k, v in re.findall(r" (\w+)=(-?\d+)", line)}
            assert up["health"] > 0 and up["serverHealth"] > 0, f"Only one of them has her alive:\n{line}\n{s_out}"
            assert s_out.count("got up:") == 1, f"The server never moved her to town:\n{line}\n{s_out}"
            assert "groundMismatches=0" in s_out, f"Ground mismatch:\n{s_out}"
            assert "auditClean=1" in s_out, f"Audit not clean:\n{s_out}"
            print("PASS: respawn_udp.py")
            print(" ", line)
        finally:
            if client and client.poll() is None:
                client.kill()
            if server.poll() is None:
                server.kill()


if __name__ == "__main__":
    main()
