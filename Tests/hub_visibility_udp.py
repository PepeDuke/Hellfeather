"""Prove private online play, a shared Crossing, and an explicit chalk party.

Run with python Tests/hub_visibility_udp.py [--release]. Uses temporary accounts,
the normal menu and waypoint UI, a local encrypted server and real-time input.
"""
import argparse
import math
from pathlib import Path
import re
import subprocess
import tempfile
import time

from multiplayer_udp import ROOT, SERVER_EXE, wait_for_port


def to_crossing():
    return """walk to fire ravenford within 2.5 max 40s
click on fire ravenford until open waypoints max 15s
mouse free
click on ui waypoint orra's crossing until travelling max 10s
wait until not travelling max 90s
wait until playing max 30s
expect realm OrrasCrossing
wait until net avatars above 0 max 30s
wait 1s
"""


def back_to_ravenford():
    return """click on fire orra's crossing until open waypoints max 15s
mouse free
click on ui waypoint ravenford until travelling max 10s
wait until not travelling max 90s
wait until playing max 30s
expect realm Fenmarch
"""


def waypoint_roundtrip():
    # Meet again without making a party. Returning via a normal waypoint
    # must restore the private worlds just as leaving co-op did.
    return f"""{to_crossing()}net report reunion
wait 2s
{back_to_ravenford()}wait 3s
net report waypoint
wait 2s
"""


def script(nick, direction):
    # Leave one player inside the instance until the other's departure has
    # propagated. When both are back, each should have a private Ravenford.
    departure = "" if direction == "a" else """wait until net coop below 2 max 20s
wait until net avatars below 1 max 5s
net report remaining
"""
    return f"""login register
enter {nick}
wait until playing max 90s
wait 3s
net report town
{to_crossing()}net report arrived
hold {direction} for 0.8s
wait 2s
net report plaza
wait 2s
walk to circle 1 within 0.8 max 20s
wait until net party above 1 max 15s
wait 1s
net report circle
wait 2s
press f6
wait until net coop above 1 max 15s
wait until not travelling max 90s
wait until realm Fenmarch max 30s
wait until net avatars above 0 max 15s
wait 2s
net report instance
walk to point 0 {10 if direction == "a" else 15} within 1.5 max 20s
wait 3s
net report road
wait 3s
{departure}press f7
wait until net coop below 1 max 15s
wait until playing max 30s
wait 3s
net report returned
wait 2s
{waypoint_roundtrip()}check net connected above 0
end
"""


def net_reports(log):
    sections = {}
    for line in log.splitlines():
        if line.startswith("NET_REPORT "):
            _, label, *fields = line.split()
            sections[label] = dict(field.split("=", 1) for field in fields)
    return sections


def verify(logs):
    reports = []
    for nick, log in logs.items():
        sections = net_reports(log)
        for label, state in sections.items():
            assert state["connected"] == "1", f"{nick} disconnected at {label}"
        for label in ("town", "returned", "waypoint"):
            state = sections[label]
            assert state["realm"] == "Fenmarch" and state["intown"] == "1", f"{nick} outside town at {label}"
            assert state["party"] == state["coop"] == "0", f"{nick} still in a party at {label}"
            assert state["peers"] == state["models"] == state["avatars"] == "0", (
                f"{nick} received or rendered other players in solo play at {label}"
            )
        for label in ("arrived", "plaza", "circle", "instance", "road", "reunion"):
            assert sections[label]["avatars"] == "1", f"{nick} lost the other model at {label}"
        for label in ("arrived", "plaza", "reunion"):
            assert sections[label]["realm"] == "OrrasCrossing"
            assert sections[label]["party"] == sections[label]["coop"] == "0"
        assert sections["circle"]["party"] == "2"
        assert sections["instance"]["coop"] == "2"
        assert sections["instance"]["realm"] == "Fenmarch"
        assert sections["road"]["coop"] == "2"
        if nick == "Ashen":
            assert sections["remaining"]["coop"] == "1"
            assert sections["remaining"]["models"] == sections["remaining"]["avatars"] == "0"
        reports.append(sections)
    for a, b in (reports, reports[::-1]):
        # Check each actual rendered root against the other player's local
        # position after stopping, not just the presence of a network track.
        for label in ("plaza", "circle", "road", "reunion"):
            error = math.hypot(*(int(a[label]["remote" + k]) - int(b[label][k]) for k in ("xcm", "zcm")))
            assert error < 20, f"Remote position off by {error:.0f} cm at {label}"
        distance = math.hypot(*(int(a["circle"][k]) - int(a["plaza"][k]) for k in ("remotexcm", "remotezcm")))
        assert distance > 300, f"Other avatar only moved {distance:.0f} cm in the hub"


def run_pair(server, client, scripts, verify_run, *, hidden=False, timeout=210, server_args=()):
    """Run two real clients against an isolated loopback server and ledger."""
    with tempfile.TemporaryDirectory(prefix="hf_crossing_") as folder:
        tmp = Path(folder)
        secrets = tmp / "secrets"
        made = subprocess.run([server, "--make-secrets", secrets], cwd=ROOT, text=True,
                              capture_output=True, timeout=30, check=True)
        key = re.search(r"SERVER_PUBLIC_KEY=(\S+)", made.stdout).group(1)
        running = {}

        def start(label, cmd):
            with (tmp / label).open("w") as log:
                running[label] = subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)

        def read(label):
            return (tmp / label).read_text(encoding="utf-8", errors="replace")

        try:
            start("server", [server, "--bind", "127.0.0.1", "--port", "0", "--seed", "7",
                             "--port-file", tmp / "port", "--records", tmp / "records",
                             "--accounts", tmp / "accounts", "--registrations-per-day", "2",
                             "--secrets", secrets, "--stop-when-empty", "--max-ticks", "15000", *server_args])
            port = str(wait_for_port(tmp / "port", 90))
            for nick, commands in scripts.items():
                user = tmp / f"{nick}.env"
                user.write_text(f"TEST_EMAIL={nick}@example.com\nTEST_USER={nick}\nTEST_PASSWORD=feathers and ash\n")
                shot = tmp / f"{nick}.qshot"
                shot.write_text(commands)
                start(nick, [client, "--connect", "127.0.0.1", "--port", port, "--server-key", key,
                             "--test-user", user, "--live", "--shot-file", shot, *(["--hidden"] if hidden else [])])
            deadline = time.monotonic() + timeout
            while any(p.poll() is None for p in running.values()):
                for label, p in running.items():
                    if p.returncode:
                        raise RuntimeError(f"{label} exited with {p.returncode}")
                if time.monotonic() > deadline:
                    raise TimeoutError("Crossing playthrough timed out")
                time.sleep(0.1)
            for label, p in running.items():
                if p.returncode:
                    raise RuntimeError(f"{label} exited with {p.returncode}")
            verify_run({name: read(name) for name in scripts})
            assert "auditClean=1" in read("server")
        except Exception:
            for label in running:
                print(label, read(label)[-3500:])
            raise
        finally:
            for p in running.values():
                if p.poll() is None:
                    p.kill()
                p.wait(timeout=15)
        for nick in scripts:
            print(nick, *[line for line in read(nick).splitlines() if line.startswith("NET_REPORT ")], sep="\n")
        return read("server")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true")
    parser.add_argument("--server", type=Path, default=SERVER_EXE)
    args = parser.parse_args()
    profile = "release" if args.release else "debug"
    client = ROOT / ".duck/build/windows" / profile / "Hellfeather.exe"
    scripts = {nick: script(nick, direction) for nick, direction in (("Ember", "a"), ("Ashen", "d"))}
    run_pair(args.server, client, scripts, verify)
    print("HUB_VISIBILITY_OK")


if __name__ == "__main__":
    main()
