"""Live multi-process encrypted UDP co-op test (Multiplayer.md §19 Phase 8).

Starts real HellfeatherServer.exe (--coop-spawn-near, SQLite ledger) and 2 real
Hellfeather.exe clients (--coop-smoke 300) over encrypted UDP v2:
  - Both register/login and create characters
  - Client 1 creates a party (/party create 1), Client 2 joins (/party join 1),
    Client 1 launches (/party launch) -> both enter shared co-op instance (InstanceHandoff)
  - Both mirror the instance's enemies from 20 Hz actor frames (GameState)
  - Client 1 attacks replicated enemy -> server lag-comp validates & broadcasts HitConfirm
  - Client 1 drops an item from its bag on the ground -> PUBLIC drop appears on BOTH clients
    -> Client 2 picks it up -> GroundLoot(Despawn) arrives on BOTH clients
  - Server exits cleanly with auditClean=1, and `HellfeatherServer --audit` exits 0.
"""
from pathlib import Path
import argparse
import json
import math
import re
import statistics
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


def pair_timing(log):
    ticks = [int(line.split()[1]) / 1000 for line in log.splitlines() if line.startswith("PAIR_TICK_US ")]
    summary = next((line for line in log.splitlines() if line.startswith("HellfeatherServer stopped cleanly:")), "")
    if len(ticks) < 120 or extract_metric(summary, "peakPeers") != 2:
        raise RuntimeError(f"Expected two peers for at least 120 ticks, got {len(ticks)} samples")
    return dict(peers=2, ticks=len(ticks), mean_ms=statistics.mean(ticks),
                p95_ms=sorted(ticks)[math.ceil(len(ticks) * .95) - 1], max_ms=max(ticks),
                over_budget=sum(t > 1000 / 60 for t in ticks))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", action="store_true", help="measure two-peer server ticks (release by default)")
    parser.add_argument("--profile", choices=("debug", "release"))
    args = parser.parse_args()
    profile = args.profile or ("release" if args.benchmark else "debug")
    server_exe, client_exe = (exe.parents[1] / profile / exe.name for exe in (SERVER_EXE, CLIENT_EXE))
    if not server_exe.is_file():
        sys.exit(f"Missing {server_exe}; run duck build Hellfeather.Server.dkp first")
    if not client_exe.is_file():
        sys.exit(f"Missing {client_exe}; run duck build Hellfeather.Windows.dkp first")

    with tempfile.TemporaryDirectory(prefix="hellfeather_coop_") as tmp:
        port_file = Path(tmp) / "port.txt"
        secrets = Path(tmp) / ".env"
        records_dir = Path(tmp) / "records"
        accounts_dir = Path(tmp) / "accounts"
        made = subprocess.run([str(server_exe), "--make-secrets", str(secrets)], cwd=ROOT, capture_output=True, text=True, timeout=60)
        keys = [l.split("=", 1)[1].strip() for l in made.stdout.splitlines() if l.startswith("SERVER_PUBLIC_KEY=")]
        assert made.returncode == 0 and len(keys) == 1, f"Could not make secrets:\n{made.stdout}{made.stderr}"
        server_key = keys[0]

        server_log = Path(tmp) / "server.log"
        server_log_fh = server_log.open("w", encoding="utf-8")
        server = subprocess.Popen(
            [
                str(server_exe),
                "--bind", "127.0.0.1",
                "--port", "0",
                "--seed", "7",
                "--snapshot-interval", "2",
                "--max-ticks", "2400",
                "--coop-spawn-near",
                *(["--benchmark-pair"] if args.benchmark else []),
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
                    str(client_exe),
                    "--connect", "127.0.0.1",
                    "--server-key", server_key,
                    "--port", str(port),
                    "--client-id", "1",
                    "--seed", "7",
                    "--coop-smoke", "300",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            c2 = subprocess.Popen(
                [
                    str(client_exe),
                    "--connect", "127.0.0.1",
                    "--server-key", server_key,
                    "--port", str(port),
                    "--client-id", "2",
                    "--seed", "7",
                    "--coop-smoke", "300",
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

            c1_lines = [l for l in c1_out.splitlines() if l.startswith("COOP_SMOKE_OK")]
            c2_lines = [l for l in c2_out.splitlines() if l.startswith("COOP_SMOKE_OK")]
            srv_lines = [l for l in srv_out.splitlines() if l.startswith("HellfeatherServer stopped cleanly:")]
            assert c1_lines and c2_lines and srv_lines, f"Missing summary:\nC1:{c1_out}\nC2:{c2_out}\nSRV:{srv_out}"

            srv_line = srv_lines[-1]
            if args.benchmark:
                result = pair_timing(srv_out)
                result.update(scene="coop", profile=profile, actor_frames=extract_metric(srv_line, "coopActorFrames"),
                              clients=[{k: extract_metric(line, k) for k in ("stalls", "corrections", "shotsShown")}
                                       for line in (c1_lines[-1], c2_lines[-1])])
                print(json.dumps(result), flush=True)
            assert extract_metric(srv_line, "coopOpened") == 1, f"Expected coopOpened=1: {srv_line}"
            assert extract_metric(srv_line, "coopHits") >= 1, f"Expected coopHits>=1: {srv_line}"
            assert extract_metric(srv_line, "coopActorFrames") >= 20, f"Expected coopActorFrames>=20: {srv_line}"
            for line in (c1_lines[-1], c2_lines[-1]):
                assert extract_metric(line, "sharedTicks") >= 0.75 * extract_metric(line, "coopTicks"), line
                assert extract_metric(line, "frames") >= 10, f"Expected frames>=10: {line}"
                assert extract_metric(line, "refusedFrames") == 0, f"Expected refusedFrames=0: {line}"
                assert extract_metric(line, "peakEnemies") >= 1, f"Expected peakEnemies>=1: {line}"
                assert extract_metric(line, "stalls") == 0, f"Expected stalls=0: {line}"
                assert extract_metric(line, "corrections") == 0, f"Expected corrections=0: {line}"
            # Client 2's fireball is drawn on client 1's screen.
            assert extract_metric(c1_lines[-1], "shotsShown") == 1, f"Expected shotsShown=1: {c1_lines[-1]}"
            assert extract_metric(srv_line, "coopPublicDrops") >= 1, f"Expected coopPublicDrops>=1: {srv_line}"
            assert extract_metric(srv_line, "coopDropsClaimed") >= 1, f"Expected coopDropsClaimed>=1: {srv_line}"
            assert extract_metric(srv_line, "auditClean") == 1, f"Expected auditClean=1: {srv_line}"

            # Offline CLI audit against the persisted SQLite ledger database.
            audit = subprocess.run(
                [str(server_exe), "--records", str(records_dir), "--audit"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=30,
            )
            assert audit.returncode == 0 and "audit clean=1" in audit.stdout, f"Ledger audit failed:\n{audit.stdout}\n{audit.stderr}"

            print(f"Live 2-client encrypted UDP Co-op test PASSED on 127.0.0.1:{port}!")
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
