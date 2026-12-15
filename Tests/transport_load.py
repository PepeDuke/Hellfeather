"""Real-transport hardening & flood test for HellfeatherServer (Phase 5).

Launches a real encrypted HellfeatherServer.exe and 2 real Hellfeather.exe
clients over Winsock UDP while a flooder thread simultaneously blasts:
  - 1,000 malformed / random / truncated UDP datagrams
  - 300 fake ConnectRequest datagrams (exercising per-IP rate limiting & cap)

Verifies:
  - Both legitimate clients complete NET_SMOKE_OK with encrypted=1,
    breaksApplied=1, chunkResyncs=0, groundsMatched=1
  - Server rejects the malformed & rate-limited floods cleanly without
    crashing, dropping legitimate sessions, or failing batch sends.
"""
import os
from pathlib import Path
import random
import re
import socket
import struct
import subprocess
import sys
import tempfile
import threading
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


def flood_server(port: int, stop_event: threading.Event) -> None:
    # Let both Hellfeather.exe clients finish preparing their worlds and
    # complete their initial handshake before blasting the flood.
    time.sleep(5.5)
    rng = random.Random(0x5EEDBEEF)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 1. Blast 1,000 malformed/random/truncated datagrams in bursts.
        for i in range(1000):
            if stop_event.is_set():
                break
            size = rng.randint(1, 200)
            payload = bytes(rng.getrandbits(8) for _ in range(size))
            # Avoid accidentally matching ProtocolVersion == 2 on byte 0..1.
            if len(payload) >= 2 and payload[0] == 2 and payload[1] == 0:
                payload = b"\xff\xff" + payload[2:]
            sock.sendto(payload, ("127.0.0.1", port))
            if i % 100 == 99:
                time.sleep(0.01)

        # 2. Blast 300 ConnectRequest packets (valid header + random key/salt).
        for i in range(300):
            if stop_event.is_set():
                break
            header = struct.pack("<HBBIIIH", 2, 1, 1, i + 1, 0, 0, 0)
            body = struct.pack("<I", 5000 + i) + os.urandom(40) + b"\x00"
            sock.sendto(header + body, ("127.0.0.1", port))
            if i % 50 == 49:
                time.sleep(0.01)
    finally:
        sock.close()


def extract_metric(line: str, name: str) -> int:
    m = re.search(rf"\b{re.escape(name)}=(\d+)\b", line)
    assert m is not None, f"Missing {name}= in line:\n{line}"
    return int(m.group(1))


def main() -> None:
    if not SERVER_EXE.is_file():
        sys.exit(f"Missing {SERVER_EXE}; run duck build Hellfeather.Server.dkp first")
    if not CLIENT_EXE.is_file():
        sys.exit(f"Missing {CLIENT_EXE}; run duck build Hellfeather.Windows.dkp first")

    with tempfile.TemporaryDirectory(prefix="hellfeather_load_") as tmp:
        port_file = Path(tmp) / "port.txt"
        secrets = Path(tmp) / ".env"
        made = subprocess.run([str(SERVER_EXE), "--make-secrets", str(secrets)], cwd=ROOT, capture_output=True, text=True, timeout=60)
        keys = [l.split("=", 1)[1].strip() for l in made.stdout.splitlines() if l.startswith("SERVER_PUBLIC_KEY=")]
        assert made.returncode == 0 and len(keys) == 1, f"Could not make server secrets:\n{made.stdout}{made.stderr}"
        server_key = keys[0]

        server = subprocess.Popen(
            [
                str(SERVER_EXE),
                "--bind", "127.0.0.1",
                "--port", "0",
                "--seed", "7",
                "--snapshot-interval", "2",
                "--max-ticks", "1800",
                "--max-peers-per-ip", "8",
                "--stop-when-empty",
                "--port-file", str(port_file),
                "--records", str(Path(tmp) / "records"),
                "--accounts", str(Path(tmp) / "accounts"),
                "--secrets", str(secrets),
                "--registrations-per-day", "4",
            ],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        stop_flood = threading.Event()
        flood_thread = None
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
                    "--net-smoke", "240",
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
                    "--net-smoke", "240",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            flood_thread = threading.Thread(target=flood_server, args=(port, stop_flood), daemon=True)
            flood_thread.start()

            c1_out, c1_err = c1.communicate(timeout=45)
            c2_out, c2_err = c2.communicate(timeout=45)
            stop_flood.set()
            flood_thread.join(timeout=5.0)
            srv_out, srv_err = server.communicate(timeout=20)

            assert c1.returncode == 0, f"Client 1 failed ({c1.returncode}):\n{c1_out}\n{c1_err}\nServer:\n{srv_out}\n{srv_err}"
            assert c2.returncode == 0, f"Client 2 failed ({c2.returncode}):\n{c2_out}\n{c2_err}\nServer:\n{srv_out}\n{srv_err}"
            assert server.returncode == 0, f"Server failed ({server.returncode}):\n{srv_out}\n{srv_err}"

            c1_lines = [l for l in c1_out.splitlines() if l.startswith("NET_SMOKE_OK")]
            c2_lines = [l for l in c2_out.splitlines() if l.startswith("NET_SMOKE_OK")]
            srv_lines = [l for l in srv_out.splitlines() if l.startswith("HellfeatherServer stopped cleanly:")]
            assert c1_lines and c2_lines and srv_lines, f"Missing summary lines:\nC1:{c1_out}\nC2:{c2_out}\nSRV:{srv_out}"

            for name, line in [("Client 1", c1_lines[-1]), ("Client 2", c2_lines[-1])]:
                assert "encrypted=1" in line, f"{name} not encrypted: {line}"
                assert "breaksApplied=1" in line, f"{name} missed break: {line}"
                assert "chunkResyncs=0" in line, f"{name} needed chunk resync under flood: {line}"
                assert "groundsMatched=1" in line, f"{name} ground not checked: {line}"

            srv_line = srv_lines[-1]
            malformed = extract_metric(srv_line, "malformed")
            rate_limited = extract_metric(srv_line, "rateLimited")
            failed_sends = extract_metric(srv_line, "failedSends")
            mismatches = extract_metric(srv_line, "groundMismatches")

            assert malformed >= 500, f"Expected malformed flood to be counted (>=500), got {malformed}:\n{srv_line}"
            assert rate_limited > 0, f"Expected ConnectRequest flood to be rate limited (>0), got {rate_limited}:\n{srv_line}"
            assert failed_sends == 0, f"Unexpected failedSends={failed_sends}:\n{srv_line}"
            assert mismatches == 0, f"Unexpected groundMismatches={mismatches}:\n{srv_line}"

            print(f"Transport flood & hardening test PASSED on 127.0.0.1:{port}!")
            print(f"  Server:   {srv_line}")
            print(f"  Client 1: {c1_lines[-1]}")
            print(f"  Client 2: {c2_lines[-1]}")
        finally:
            stop_flood.set()
            for proc in (c1, c2, server):
                if proc is not None and proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)


if __name__ == "__main__":
    main()
