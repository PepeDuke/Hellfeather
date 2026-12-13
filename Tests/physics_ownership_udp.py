"""Live multi-process encrypted UDP gameplay physics ownership test (Multiplayer.md §10.4 & §19 Phase 10).

Starts real HellfeatherServer.exe (--coop-spawn-crate, SQLite ledger) and 2 real
Hellfeather.exe clients (--physics-smoke 300) over encrypted UDP v2:
  - Both register/login, form a party, and launch into a shared co-op instance with a gameplay crate
  - Client 1 pushes the crate (taking ownership immediately, emitting 20 Hz BodyState updates)
  - Client 2 observes smooth motion (snaps=0) and sends 1 Hz 10 cm BodyWitness hashes
  - Client 1 retreats while Client 2 pushes the crate and takes ownership after 10-tick hysteresis
  - Server exits cleanly with bodyChanges>=2, bodyRejected=0, auditClean=1, and `--audit` exits 0.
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


def extract_metric(line: str, name: str) -> int:
    m = re.search(rf"\b{re.escape(name)}=(\d+)\b", line)
    assert m is not None, f"Missing {name}= in line:\n{line}"
    return int(m.group(1))


def main() -> None:
    if not SERVER_EXE.is_file():
        sys.exit(f"Missing {SERVER_EXE}; run duck build Hellfeather.Server.dkp first")
    if not CLIENT_EXE.is_file():
        sys.exit(f"Missing {CLIENT_EXE}; run duck build Hellfeather.Windows.dkp first")

    with tempfile.TemporaryDirectory(prefix="hellfeather_phys_") as tmp:
        port_file = Path(tmp) / "port.txt"
        secrets = Path(tmp) / ".env"
        records_dir = Path(tmp) / "records"
        accounts_dir = Path(tmp) / "accounts"
        made = subprocess.run([str(SERVER_EXE), "--make-secrets", str(secrets)], cwd=ROOT, capture_output=True, text=True, timeout=60)
        keys = [l.split("=", 1)[1].strip() for l in made.stdout.splitlines() if l.startswith("SERVER_PUBLIC_KEY=")]
        assert made.returncode == 0 and len(keys) == 1, f"Could not make secrets:\n{made.stdout}{made.stderr}"
        server_key = keys[0]

        server_log = Path(tmp) / "server.log"
        server_log_fh = server_log.open("w", encoding="utf-8")
        server = subprocess.Popen(
            [
                str(SERVER_EXE),
                "--bind", "127.0.0.1",
                "--port", "0",
                "--seed", "7",
                "--snapshot-interval", "2",
                "--max-ticks", "2400",
                "--coop-spawn-crate",
                "--stop-when-empty",
                "--port-file", str(port_file),
                "--records", str(records_dir),
                "--accounts", str(accounts_dir),
                "--secrets", str(secrets),
                "--registrations-per-day", "4",
            ],
            cwd=ROOT,
            stdout=server_log_fh,
            stderr=subprocess.STDOUT,
            text=True,
        )
        c1 = None
        c2 = None
        try:
            port = wait_for_port(port_file, 60.0)
            c1 = subprocess.Popen(
                [
                    str(CLIENT_EXE),
                    "--connect", "127.0.0.1",
                    "--server-key", server_key,
                    "--port", str(port),
                    "--client-id", "1",
                    "--seed", "7",
                    "--physics-smoke", "300",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            c2 = subprocess.Popen(
                [
                    str(CLIENT_EXE),
                    "--connect", "127.0.0.1",
                    "--server-key", server_key,
                    "--port", str(port),
                    "--client-id", "2",
                    "--seed", "7",
                    "--physics-smoke", "300",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            c1_out, c1_err = c1.communicate(timeout=45)
            c2_out, c2_err = c2.communicate(timeout=45)
            server.wait(timeout=20)
            server_log_fh.close()
            srv_out = server_log.read_text(encoding="utf-8")

            assert c1.returncode == 0, f"Client 1 failed ({c1.returncode}):\n{c1_out}\n{c1_err}\nServer:\n{srv_out}"
            assert c2.returncode == 0, f"Client 2 failed ({c2.returncode}):\n{c2_out}\n{c2_err}\nServer:\n{srv_out}"
            assert server.returncode == 0, f"Server failed ({server.returncode}):\n{srv_out}"

            c1_lines = [l for l in c1_out.splitlines() if l.startswith("PHYSICS_SMOKE_OK")]
            c2_lines = [l for l in c2_out.splitlines() if l.startswith("PHYSICS_SMOKE_OK")]
            srv_lines = [l for l in srv_out.splitlines() if l.startswith("HellfeatherServer stopped cleanly:")]
            assert c1_lines and c2_lines and srv_lines, f"Missing summary:\nC1:{c1_out}\nC2:{c2_out}\nSRV:{srv_out}"

            srv_line = srv_lines[-1]
            assert extract_metric(srv_line, "coopOpened") == 1, f"Expected coopOpened=1: {srv_line}"
            assert extract_metric(srv_line, "bodyChanges") >= 2, f"Expected bodyChanges>=2: {srv_line}"
            assert extract_metric(srv_line, "bodyRejected") == 0, f"Expected bodyRejected=0 for honest clients: {srv_line}"
            assert extract_metric(srv_line, "auditClean") == 1, f"Expected auditClean=1: {srv_line}"

            audit = subprocess.run(
                [str(SERVER_EXE), "--records", str(records_dir), "--audit"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=30,
            )
            assert audit.returncode == 0 and "audit clean=1" in audit.stdout, f"Ledger audit failed:\n{audit.stdout}\n{audit.stderr}"

            print(f"Live 2-client encrypted UDP Physics Ownership test PASSED on 127.0.0.1:{port}!")
            print(f"  Server:   {srv_line}")
            print(f"  Client 1: {c1_lines[-1]}")
            print(f"  Client 2: {c2_lines[-1]}")
            print(f"  Audit:    {audit.stdout.strip()}")
        finally:
            for proc in (c1, c2, server):
                if proc is not None and proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)
            if not server_log_fh.closed:
                server_log_fh.close()


if __name__ == "__main__":
    main()
