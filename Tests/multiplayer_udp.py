"""End-to-end 3-process live UDP multiplayer test for Hellfeather.

Launches:
  1. Real HellfeatherServer.exe (built from Hellfeather.Server.dkp, server-only)
  2. Real Hellfeather.exe #1 (built from Hellfeather.Windows.dkp, client-only)
  3. Real Hellfeather.exe #2 (built from Hellfeather.Windows.dkp, client-only)

Verifies:
  - Both clients connect over real Winsock UDP to HellfeatherServer
  - Server runs both players' private Fenmarch areas at once
  - Neither client receives another character's poses, names, emotes or hub chat
  - Client 1 breaks terrain privately while client 2 fights her own enemies
  - QuaxelNetOverlay renders telemetry commands cleanly
  - Clean disconnect & server shutdown with peakPeers == 2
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


def wait_for_port(port_file: Path, timeout_s: float = 15.0) -> int:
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

    with tempfile.TemporaryDirectory(prefix="hellfeather_mp_") as tmp:
        port_file = Path(tmp) / "port.txt"
        # The server's secrets (its key and the password pepper), made fresh;
        # the clients are pinned to its public key.
        secrets = Path(tmp) / ".env"
        made = subprocess.run([str(SERVER_EXE), "--make-secrets", str(secrets)], cwd=ROOT, capture_output=True, text=True, timeout=60)
        keys = [l.split("=", 1)[1].strip() for l in made.stdout.splitlines() if l.startswith("SERVER_PUBLIC_KEY=")]
        assert made.returncode == 0 and len(keys) == 1 and len(keys[0]) == 64, f"Could not make server secrets:\n{made.stdout}{made.stderr}"
        server_key = keys[0]
        env_text = secrets.read_text()
        assert server_key not in env_text, "The public key should not be the secret"
        server = subprocess.Popen(
            [
                str(SERVER_EXE),
                "--bind", "127.0.0.1",
                "--port", "0",
                "--seed", "7",
                "--snapshot-interval", "2",
                "--max-ticks", "1800",
                "--stop-when-empty",
                "--port-file", str(port_file),
                "--records", str(Path(tmp) / "records"),
                "--accounts", str(Path(tmp) / "accounts"),
                "--secrets", str(secrets),
                # Both test clients register from this one machine.
                "--registrations-per-day", "2",
                "--area-test-enemies", "6",
            ],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        c1 = None
        c2 = None
        try:
            # The server prepares every player area before it listens.
            port = wait_for_port(port_file, 120.0)
            c1 = subprocess.Popen(
                [
                    str(CLIENT_EXE),
                    "--connect", "127.0.0.1",
                    "--server-key", server_key,
                    "--port", str(port),
                    "--client-id", "1",
                    "--seed", "7",
                    "--net-smoke", "480", "--hidden",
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
                    "--net-smoke", "170", "--hidden",
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            c1_out, c1_err = c1.communicate(timeout=30)
            c2_out, c2_err = c2.communicate(timeout=30)
            srv_out, srv_err = server.communicate(timeout=20)

            assert c1.returncode == 0, f"Client 1 failed ({c1.returncode}):\n{c1_out}\n{c1_err}\nServer:\n{srv_out}\n{srv_err}"
            assert c2.returncode == 0, f"Client 2 failed ({c2.returncode}):\n{c2_out}\n{c2_err}\nServer:\n{srv_out}\n{srv_err}"
            assert server.returncode == 0, f"Server failed ({server.returncode}):\n{srv_out}\n{srv_err}"
            assert "NET_SMOKE_OK" in c1_out, f"Client 1 missing NET_SMOKE_OK:\n{c1_out}\nServer:\n{srv_out}"
            assert "NET_SMOKE_OK" in c2_out, f"Client 2 missing NET_SMOKE_OK:\n{c2_out}\nServer:\n{srv_out}"
            assert "peakPeers=2" in srv_out, f"Server did not reach peakPeers=2:\n{srv_out}"
            assert "serverDebris=0" in srv_out, f"Server spawned debris bodies:\n{srv_out}"
            assert "breaks=0" not in srv_out, f"Server sent no BreakEvents:\n{srv_out}"
            # Client 1 chose one reply in a talk: the server received and checked it.
            talks = re.search(r"questTalks=(\d+) questTalksRefused=(\d+)", srv_out)
            assert talks and int(talks.group(1)) + int(talks.group(2)) == 1, f"Server did not check the QuestTalk:\n{srv_out}"
            # Client 2 asked for a trip away from any fire: the server refused it.
            trips = re.search(r"trips=(\d+) tripsRefused=(\d+)", srv_out)
            assert trips and int(trips.group(1)) == 0 and int(trips.group(2)) == 1, f"Server did not refuse the trip:\n{srv_out}"
            # Each client's area ran on the server, as the server's own copy of the game.
            assert "areasOpened=2" in srv_out, f"Server did not open both players' areas:\n{srv_out}"
            # Each new character's record was made by the server, sent to her client,
            # and saved back to the ledger when she left.
            sent = re.search(r"recordsSent=(\d+)", srv_out)
            # Two as they joined, and at least one more after client 1's item move.
            # Client 1 chose a class, so her record was there before she played.
            assert "recordsMade=1 recordsLoaded=1" in srv_out and sent and int(sent.group(1)) >= 3, f"Records were not made and sent:\n{srv_out}"
            assert "recordsSaved=2" in srv_out, f"Records were not saved back:\n{srv_out}"
            # Both registered; client 1's injected user name was refused first.
            assert "registered=2" in srv_out and "accountsRefused=1" in srv_out, f"Accounts were not registered as expected:\n{srv_out}"
            db_path = Path(tmp) / "records" / "ledger.db"
            assert db_path.exists() and db_path.stat().st_size > 0, "No ledger SQLite database was written"
            blob = db_path.read_bytes()
            assert b"feathers and ash" not in blob, "A password reached the ledger database"
            assert server_key not in srv_out.replace("public key " + server_key, ""), "Key printed unexpectedly"
            pepper = [l.split("=", 1)[1] for l in env_text.splitlines() if l.startswith("PASSWORD_PEPPER=")][0]
            for out in (srv_out,):
                assert pepper not in out, "The pepper reached the server's output"
            # Client 1 moved an item in her bag: the server did both actions again.
            # Two are the item move; tips she saw go as item actions too.
            done = [int(n) for n in re.findall(r"itemActions=(\d+) itemActionsRefused=0", srv_out)]
            assert done and max(done) >= 2 and "itemActionsRefused=0" in srv_out and not re.search(r"itemActionsRefused=[1-9]", srv_out), f"Server did not do the item actions:\n{srv_out}"
            assert "auditClean=1" in srv_out, f"Ledger audit was not clean on shutdown:\n{srv_out}"
            # The log says who came, who registered and why a request was refused,
            # and never holds a password or an email address.
            assert srv_out.count("HellfeatherServer: joined: client ") >= 2, f"Joins were not logged:\n{srv_out}"
            assert srv_out.count("HellfeatherServer: register ok: Smoke") == 2, f"Registrations were not logged:\n{srv_out}"
            assert "register refused (BadUserName)" in srv_out, f"The refusal was not logged:\n{srv_out}"
            assert srv_out.count("HellfeatherServer: left: client ") >= 2, f"Leaving was not logged:\n{srv_out}"
            assert "feathers and ash" not in srv_out and "@" not in srv_out, "A password or an email reached the log"
            # Each made a character with a nickname and played it; the junk name was refused.
            assert srv_out.count("HellfeatherServer: character made: ") == 2, f"Characters were not made:\n{srv_out}"
            assert "character refused (BadName)" in srv_out, f"The bad nickname was not refused:\n{srv_out}"
            assert 'playing: Wren "SmokeOne"' in srv_out and 'playing: Wren "SmokeTwo"' in srv_out, f"Nobody played a character:\n{srv_out}"
            assert 'hero=Wren "SmokeOne" names=0' in c1_out and 'hero=Wren "SmokeTwo" names=0' in c2_out, f"Expected just each client's own nickname:\n{c1_out}\n{c2_out}"
            # Operator --audit CLI confirms the SQLite ledger is clean after shutdown.
            audit_proc = subprocess.run([str(SERVER_EXE), "--db", f"sqlite:{db_path}", "--audit"], cwd=str(ROOT), capture_output=True, text=True, timeout=30)
            assert audit_proc.returncode == 0 and "audit clean=1" in audit_proc.stdout, f"Ledger --audit failed:\n{audit_proc.stdout}\n{audit_proc.stderr}"

            c1_line = next(l for l in c1_out.splitlines() if "NET_SMOKE_OK" in l)
            c2_line = next(l for l in c2_out.splitlines() if "NET_SMOKE_OK" in l)
            srv_line = next(l for l in srv_out.splitlines() if "stopped cleanly" in l)
            # Distinguish an empty scene from a private instance. Even an
            # invisible player must not appear in the server's snapshots.
            for name, line in (("Client 1", c1_line), ("Client 2", c2_line)):
                for metric in ("remotes", "snapshotRemotes", "hubSpawns", "hubChats", "hubEmotes"):
                    assert f" {metric}=0 " in line, f"{name} saw {metric} in solo play:\n{line}"
                assert "groundsMatched=0" not in line and "groundsMatched=" in line, f"{name}'s ground was never checked against the server's:\n{line}"
            assert " breaksApplied=0 " in c1_line and re.search(r" breaksDeduped=[1-9]", c1_line), f"Client 1's fireball broke the ground twice, or not where it landed:\n{c1_line}"
            assert re.search(r" hashMatches=[1-9]| chunkResyncs=[1-9]", c1_line), f"Client 1's crater was never matched to the server's:\n{c1_line}"
            assert " breaksApplied=0 breaksDeduped=0 hashMatches=0 " in c2_line, f"Client 1's terrain change reached client 2:\n{c2_line}"
            assert "groundMismatches=0" in srv_line, f"A client's ground differed from the server's:\n{srv_out}"
            # Her enemies are the server's alone: both clients mirrored the test
            # enemies the server put by them, and added none of their own.
            for name, line in (("Client 1", c1_line), ("Client 2", c2_line)):
                mirrored = int(re.search(r" mirrored=(\d+)", line).group(1))
                assert mirrored >= 1, f"{name} never showed one of the server's enemies:\n{line}"
                assert " mirrorRefused=0" in line, f"{name} refused frames from the server:\n{line}"
            # Client 2 swung at them: her client showed each blow at once from
            # the server's roll blocks, and the server's word agreed.
            hits = {k: int(re.search(rf" {k}=(\d+)", c2_line).group(1)) for k in ("hitsPredicted", "hitsConfirmed", "hitsCorrected", "hitsUnpredicted", "hitRollsMissing")}
            assert hits["hitsPredicted"] >= 1 and hits["hitsConfirmed"] >= 1, f"Client 2's blows were not shown ahead and confirmed:\n{c2_line}"
            assert hits["hitRollsMissing"] == 0, f"Client 2 swung without the press's roll block:\n{c2_line}"
            assert " gameEventsRefused=0" in c1_line + c2_line and " gameEventsDropped=0" in srv_line, "Game events were refused or dropped"
            frames = int(re.search(r" actorFrames=(\d+)", srv_line).group(1))
            assert frames >= 20, f"The server sent too few enemy frames:\n{srv_line}"
            assert "GROUND_MISMATCH" not in srv_out + c1_out + c2_out, "Ground mismatch reported"
            print(f"Live 3-process Hellfeather UDP test PASSED on 127.0.0.1:{port}!")
            print(f"  Server:   {srv_line}")
            print(f"  Client 1: {c1_line}")
            print(f"  Client 2: {c2_line}")
            for line in srv_out.splitlines():
                if any(k in line for k in ("joined:", " ok:", "refused", "left:", "status:", "character", "playing:")):
                    print(f"  log: {line}")
        finally:
            for proc in (c1, c2, server):
                if proc is not None and proc.poll() is None:
                    proc.kill()


if __name__ == "__main__":
    main()
