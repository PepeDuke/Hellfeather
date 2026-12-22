"""Two real clients meet in the Crossing and sample the connection once per second."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import statistics
import subprocess
import tempfile

from coop_udp import pair_timing
from hub_visibility_udp import back_to_ravenford, net_reports, run_pair, to_crossing
from multiplayer_udp import ROOT

CLIENT = ROOT / ".duck/build/windows/release/Hellfeather.exe"
SERVER = ROOT / ".duck/build/server/release/HellfeatherServer.exe"


def script(name, direction, staging):
    login = "login\nenter" if staging else f"login register\nenter {name}"
    samples = "".join(f"wait 1s\nnet report sample{i}\n" for i in range(10))
    return f"""resolution 960x540
{login}
wait until playing max 90s
wait 2s
{to_crossing()}hold {direction} for 0.8s
wait 2s
{samples}wait 3s
check net connected above 0
walk to fire orra's crossing within 2.5 max 40s
{back_to_ravenford()}end
"""


def report(logs):
    clients = []
    for log in logs.values():
        sections = net_reports(log)
        samples = [sections[f"sample{i}"] for i in range(10)]
        if any(s["connected"] != "1" or s["avatars"] != "1" or s["realm"] != "OrrasCrossing" for s in samples):
            raise RuntimeError("Expected exactly one visible peer throughout the sampling window")
        clients.append(samples)
    for a, b in (clients, clients[::-1]):
        if any(math.hypot(*(int(s["remote" + k]) - int(t[k]) for k in ("xcm", "zcm"))) >= 20
               for s, t in zip(a, b)):
            raise RuntimeError("Remote positions do not match the other test client")
    for i, samples in enumerate(clients):
        rtt = [int(s["rtt"]) for s in samples]
        print(json.dumps(dict(client=i + 1, median_rtt_ms=statistics.median(rtt), max_rtt_ms=max(rtt),
                              max_loss_percent=max(int(s["loss"]) for s in samples),
                              corrections=int(samples[-1]["corrections"]) - int(samples[0]["corrections"]))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staging", type=Path, nargs=2, metavar=("USER1", "USER2"),
                        help="two separate test-user files with characters in Ravenford")
    args = parser.parse_args()
    scripts = {name: script(name, direction, bool(args.staging)) for name, direction in (("Ember", "a"), ("Ashen", "d"))}
    if not args.staging:
        log = run_pair(SERVER, CLIENT, scripts, report, hidden=True, server_args=("--benchmark-pair",))
        print(json.dumps(dict(scene="crossing", profile="release", **pair_timing(log))))
        return
    users = [p.resolve() for p in args.staging]
    if users[0] == users[1] or not all(p.is_file() for p in users):
        parser.error("Provide two different staging test-user files")
    with tempfile.TemporaryDirectory() as folder:
        def play(name, user):
            shot = Path(folder) / f"{name}.qshot"
            shot.write_text(scripts[name])
            result = subprocess.run([CLIENT, "--online", "--port", "7778", "--test-user", user,
                                     "--live", "--hidden", "--shot-file", shot],
                                    cwd=ROOT, timeout=240, capture_output=True, text=True)
            if result.returncode or "Shot OK:" not in result.stdout:
                raise RuntimeError(f"{name} staging session failed")
            return result.stdout

        with ThreadPoolExecutor(max_workers=2) as pool:
            report(dict(zip(scripts, pool.map(play, scripts, users))))


if __name__ == "__main__":
    main()
