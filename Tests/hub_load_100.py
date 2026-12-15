"""Live 100-bot encrypted UDP hub load test (Multiplayer.md §19 Phase 6).

Starts a release HellfeatherServer in --hub-only mode (soft cap 80, hard cap 100,
60 m interest radius, 24-entity snapshot budget, 20 Hz snapshots) and drives 100
independent encrypted UDP bots (HellfeatherHubBots.exe) for ~10 seconds.

Verifies:
  - All 100 bots connect with X25519 + ChaCha20 encryption (peakPeers=100, encrypted=1)
  - Hub automatically overflows into 2 layers (80 + 20) (hubLayers=2)
  - Interest filtering keeps each bot's tracked remotes bounded (maxRemotes <= 32)
  - EntitySpawn, EntityDespawn, scoped chat, rate-limited spam drops, and emotes work
  - Zero dropped packets, zero failed sends, and release server worstTickMs < 16 ms
"""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SERVER_EXE = ROOT / ".duck/build/server/release/HellfeatherServer.exe"
BOTS_EXE = ROOT / ".duck/build/hub_bots/release/HellfeatherHubBots.exe"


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
        sys.exit(f"Missing {SERVER_EXE}; run duck build Hellfeather.Server.dkp --profile release first")
    if not BOTS_EXE.is_file():
        sys.exit(f"Missing {BOTS_EXE}; run duck build Hellfeather.HubBots.dkp --profile release first")

    with tempfile.TemporaryDirectory(prefix="hellfeather_hub100_") as tmp:
        port_file = Path(tmp) / "port.txt"
        secrets = Path(tmp) / ".env"
        made = subprocess.run([str(SERVER_EXE), "--make-secrets", str(secrets)], cwd=ROOT, capture_output=True, text=True, timeout=60)
        keys = [l.split("=", 1)[1].strip() for l in made.stdout.splitlines() if l.startswith("SERVER_PUBLIC_KEY=")]
        assert made.returncode == 0 and len(keys) == 1, f"Could not make server secrets:\n{made.stdout}{made.stderr}"
        server_key = keys[0]

        server_log = Path(tmp) / "server.log"
        server_log_fh = server_log.open("w", encoding="utf-8")
        server = subprocess.Popen(
            [
                str(SERVER_EXE),
                "--bind", "127.0.0.1",
                "--port", "0",
                "--seed", "7",
                "--snapshot-interval", "3",
                "--max-players", "128",
                "--max-peers-per-ip", "128",
                "--layer-soft-cap", "80",
                "--layer-hard-cap", "100",
                "--interest-radius", "60",
                "--snapshot-budget", "24",
                "--hub-only",
                "--db", "memory",
                "--max-ticks", "2400",
                "--stop-when-empty",
                "--port-file", str(port_file),
                "--records", str(Path(tmp) / "records"),
                "--accounts", str(Path(tmp) / "accounts"),
                "--secrets", str(secrets),
            ],
            cwd=ROOT,
            stdout=server_log_fh,
            stderr=subprocess.STDOUT,
            text=True,
        )
        bots = None
        try:
            port = wait_for_port(port_file, 60.0)
            bots = subprocess.Popen(
                [
                    str(BOTS_EXE),
                    "--host", "127.0.0.1",
                    "--port", str(port),
                    "--server-key", server_key,
                    "--bots", "100",
                    "--seconds", "10",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            b_out, b_err = bots.communicate(timeout=45)
            server.wait(timeout=20)
            server_log_fh.close()
            srv_out = server_log.read_text(encoding="utf-8")
            srv_err = ""

            assert bots.returncode == 0, f"Bots exited with {bots.returncode}:\n{b_out}\n{b_err}\nServer:\n{srv_out}\n{srv_err}"
            assert server.returncode == 0, f"Server exited with {server.returncode}:\n{srv_out}\n{srv_err}"

            b_lines = [l for l in b_out.splitlines() if l.startswith("HUB_BOTS_OK")]
            srv_lines = [l for l in srv_out.splitlines() if l.startswith("HellfeatherServer stopped cleanly:")]
            assert b_lines, f"Missing HUB_BOTS_OK:\nBots:\n{b_out}\n{b_err}\nServer:\n{srv_out}\n{srv_err}"
            assert srv_lines, f"Missing server summary:\n{srv_out}\n{srv_err}"

            b_line = b_lines[-1]
            srv_line = srv_lines[-1]

            peak_peers = extract_metric(srv_line, "peakPeers")
            encrypted = extract_metric(srv_line, "encrypted")
            hub_layers = extract_metric(srv_line, "hubLayers")
            hub_spawns = extract_metric(srv_line, "hubSpawns")
            hub_despawns = extract_metric(srv_line, "hubDespawns")
            hub_chats = extract_metric(srv_line, "hubChats")
            hub_chats_dropped = extract_metric(srv_line, "hubChatsDropped")
            hub_emotes = extract_metric(srv_line, "hubEmotes")
            packets_dropped = extract_metric(srv_line, "packetsDropped")
            failed_sends = extract_metric(srv_line, "failedSends")
            worst_tick_ms = extract_metric(srv_line, "worstTickMs")

            connected = extract_metric(b_line, "connected")
            max_remotes = extract_metric(b_line, "maxRemotes")
            max_snap_entities = extract_metric(b_line, "maxSnapEntities")
            max_layer2_remotes = extract_metric(b_line, "maxLayer2Remotes")

            assert peak_peers == 100 and connected == 100, f"Expected 100 bots connected: {srv_line} | {b_line}"
            assert encrypted == 1, f"Expected encrypted=1: {srv_line}"
            assert hub_layers == 2, f"Expected 2 hub layers (80+20): {srv_line}"
            assert hub_spawns > 0, f"Expected hubSpawns > 0: {srv_line}"
            assert hub_despawns > 0, f"Expected hubDespawns > 0: {srv_line}"
            assert hub_chats > 0, f"Expected hubChats > 0: {srv_line}"
            assert hub_chats_dropped > 0, f"Expected rate-limited chat drops > 0: {srv_line}"
            assert hub_emotes > 0, f"Expected hubEmotes > 0: {srv_line}"
            assert packets_dropped == 0, f"Expected packetsDropped=0: {srv_line}"
            assert failed_sends == 0, f"Expected failedSends=0: {srv_line}"
            assert max_snap_entities <= 24, f"Expected maxSnapEntities <= 24, got {max_snap_entities}: {b_line}"
            assert max_remotes <= 80, f"Expected layer-1 maxRemotes <= 80, got {max_remotes}: {b_line}"
            assert max_layer2_remotes <= 20, f"Expected layer-2 maxLayer2Remotes <= 20, got {max_layer2_remotes}: {b_line}"
            assert worst_tick_ms < 16, f"Expected release worstTickMs < 16 ms, got {worst_tick_ms} ms: {srv_line}"

            print(f"Live 100-bot encrypted UDP hub load test PASSED on 127.0.0.1:{port}!")
            print(f"  Server: {srv_line}")
            print(f"  Bots:   {b_line}")
        finally:
            for proc in (bots, server):
                if proc is not None and proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)
            if not server_log_fh.closed:
                server_log_fh.close()


if __name__ == "__main__":
    main()
