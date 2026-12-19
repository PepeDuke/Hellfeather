"""Two hidden clients drop together and return to the same Crossing over local UDP.

    python Tests/royale_pair_udp.py [--client FILE] [--server FILE]
"""
import argparse
import math
from pathlib import Path

from hub_visibility_udp import net_reports, run_pair, to_crossing
from multiplayer_udp import CLIENT_EXE, SERVER_EXE


def roundtrip(name, direction):
    return f"""resolution 960x540
login register
enter {name}
wait until playing max 90s
wait 2s
net report town
{to_crossing()}net report hub
walk to circle 7 within 1.0 max 35s
wait until net brqueued above 1 max 12s
net report queue
wait until realm BattleRoyale max 90s
wait until not travelling max 90s
wait until net bractive above 0 max 20s
wait until net brflight above 0 max 20s
check net bralive above 49
check net bralive below 51
check net brdash above 0
check net brfireball below 1
net report raven
wait until net brravenms above 6000 max 25s
press space
wait until net brflight above 1 max 5s
net report dive
hold {direction} for 0.3s
wait until net brflight below 1 max 22s
wait until net brnearby above 0 max 8s
wait until net models above 0 max 8s
check net squad below 1
wait 0.6s
net report landed
wait 1s
press f7
wait until net bractive below 1 max 30s
wait until not travelling max 90s
wait until realm OrrasCrossing max 30s
net report back
wait 3s
net report plaza
wait until net avatars above 0 max 20s
net report returned
wait 6s
check net connected above 0
check net coop below 1
check net party below 1
end
"""


def verify(logs):
    pair = []
    for nick, log in logs.items():
        reports = net_reports(log)
        pair.append(reports)
        assert all(row["connected"] == "1" for row in reports.values()), f"{nick} disconnected"
        assert reports["queue"]["brqueued"] == "2"
        assert reports["raven"]["brflight"] == "1"
        assert reports["landed"]["brflight"] == "0"
        assert reports["landed"]["realm"] == "BattleRoyale"
        assert int(reports["landed"]["models"]) > 0
        assert reports["landed"]["avatars"] == "1"
        returned = reports["returned"]
        assert returned["realm"] == "OrrasCrossing" and returned["bractive"] == "0"
        assert returned["avatars"] == "1"
        for key in ("bag", "gold", "brdash", "brfireball"):
            assert returned[key] == reports["town"][key], f"{nick} retained match changes to {key}"
    a, b = pair
    for key in ("brxcm", "brzcm", "brradiuscm", "brnextcm"):
        assert a["dive"][key] == b["dive"][key], f"Different storm {key} after jumping"
    distance = math.hypot(*(int(a["landed"][k]) - int(b["landed"][k]) for k in ("xcm", "zcm")))
    assert 100 < distance < 2500, f"Landings separated by {distance / 100:.1f}m"
    for local, other in ((a, b), (b, a)):
        for label in ("landed", "returned"):
            error = math.hypot(*(int(local[label]["remote" + k]) - int(other[label][k])
                                 for k in ("xcm", "zcm")))
            assert error < 30, f"Other avatar off by {error:.0f}cm at {label}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", type=Path, default=SERVER_EXE)
    parser.add_argument("--client", type=Path, default=CLIENT_EXE)
    args = parser.parse_args()
    scripts = {"Ember": roundtrip("Ember", "a"), "Ashen": roundtrip("Ashen", "d")}
    run_pair(args.server.resolve(), args.client.resolve(), scripts, verify, hidden=True, timeout=300)
    print("ROYALE_PAIR_OK")


if __name__ == "__main__":
    main()
