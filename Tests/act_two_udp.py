"""Online solo: the waypoint trip to Act II's camp, then out to the menu.

Run with python Tests/act_two_udp.py [--release]. A local encrypted server
opens her area with Act II open and the camp's fire lit (--area-test-act-two);
her client walks to Ravenford's fire, chooses the Pilgrims' Encampment on the
Act II tab, must stand on built ground in Thornmere, and then leaves to her
character list without the renderer failing.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
import time

from multiplayer_udp import ROOT, SERVER_EXE, wait_for_port

SCRIPT = """login register
enter Ember
wait until playing max 90s
wait 2s
walk to fire ravenford within 2.5 max 40s
click on fire ravenford until open waypoints max 15s
mouse free
click on ui waypoint tab 2 max 5s
wait 1s
click on ui waypoint the pilgrims' encampment until travelling max 10s
wait until not travelling max 90s
wait until playing max 30s
expect realm Thornmere
wait 3s
net report at-camp
leave
check loggedin
wait 3s
net report menu
end
"""


def run(server, client, hidden):
    with tempfile.TemporaryDirectory(prefix="hf_acttwo_") as folder:
        tmp = Path(folder)
        secrets = tmp / "secrets"
        made = subprocess.run([server, "--make-secrets", secrets], cwd=ROOT, text=True,
                              capture_output=True, timeout=30, check=True)
        key = re.search(r"SERVER_PUBLIC_KEY=(\S+)", made.stdout).group(1)
        logs = {}
        procs = {}

        def start(label, cmd):
            logs[label] = (tmp / label).open("w")
            procs[label] = subprocess.Popen(cmd, cwd=ROOT, stdout=logs[label], stderr=subprocess.STDOUT)

        def read(label):
            return (tmp / label).read_text(encoding="utf-8", errors="replace")

        try:
            start("server", [server, "--bind", "127.0.0.1", "--port", "0", "--seed", "7",
                             "--port-file", tmp / "port", "--records", tmp / "records",
                             "--accounts", tmp / "accounts", "--registrations-per-day", "2",
                             "--secrets", secrets, "--stop-when-empty", "--max-ticks", "30000",
                             "--area-test-act-two"])
            port = str(wait_for_port(tmp / "port", 90))
            user = tmp / "ember.env"
            user.write_text("TEST_EMAIL=ember@example.com\nTEST_USER=Ember\nTEST_PASSWORD=feathers and ash\n")
            shot = tmp / "ember.qshot"
            shot.write_text(SCRIPT)
            start("client", [client, "--connect", "127.0.0.1", "--port", port, "--server-key", key,
                             "--test-user", user, "--live", "--shot-file", shot, *(["--hidden"] if hidden else [])])
            deadline = time.monotonic() + 400
            while procs["client"].poll() is None:
                if time.monotonic() > deadline:
                    raise TimeoutError("Act II trip timed out")
                time.sleep(0.2)
            out = read("client")
            if procs["client"].returncode != 0 or "Rendering failed" in out:
                raise RuntimeError(f"client exited with {procs['client'].returncode}")
            for need in ("NET_REPORT at-camp", "NET_REPORT menu", "TRIP_TIMING to=Thornmere"):
                if need not in out:
                    raise RuntimeError(f"client log lacks {need}")
            deadline = time.monotonic() + 60
            while procs["server"].poll() is None and time.monotonic() < deadline:
                time.sleep(0.2)
            assert "auditClean=1" in read("server"), "server did not stop cleanly"
        except Exception:
            for label in procs:
                print("=====", label)
                print(read(label)[-6000:])
            raise
        finally:
            for p in procs.values():
                if p.poll() is None:
                    p.kill()
                p.wait(timeout=15)
            for f in logs.values():
                f.close()
        print(*[line for line in read("client").splitlines() if line.startswith(("NET_REPORT ", "TRIP_TIMING"))], sep="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true")
    parser.add_argument("--shown", action="store_true")
    parser.add_argument("--server", type=Path, default=SERVER_EXE)
    args = parser.parse_args()
    profile = "release" if args.release else "debug"
    client = ROOT / ".duck/build/windows" / profile / "Hellfeather.exe"
    run(args.server, client, not args.shown)
    print("ACT_TWO_OK")


if __name__ == "__main__":
    main()
