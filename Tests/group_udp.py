"""Join as a group through Friends. Only the leader stands on the chalk."""
import argparse
from pathlib import Path

from hub_visibility_udp import net_reports, run_pair, to_crossing
from multiplayer_udp import CLIENT_EXE, SERVER_EXE


def form_group(leader):
    actions = """click on ui social add
mouse free
wait until net friends above 0 max 25s
wait 0.6s
click on ui social invite
mouse free
""" if leader else """wait until net requests above 0 max 20s
click on ui social accept
mouse free
wait until net friends above 0 max 8s
wait until net invites above 0 max 20s
click on ui social join
mouse free
"""
    return f"""wait until net players above 0 max 20s
press g
wait until open friends max 3s
wait 0.5s
{actions}wait until net group above 1 max 20s
check net friends above 0
check net leader {'above 0' if leader else 'below 1'}
net report grouped
press g
wait until not open friends max 2s
wait until net squad above 0 max 4s
check net matehp above 0
net report lobby
wait 1s
"""


def script(nick, leader, mode):
    start = f"""resolution 1280x720
login register
enter {nick}
wait until playing max 90s
wait 2s
{to_crossing()}{form_group(leader)}"""
    if mode == "coop":
        if leader:
            start += "walk to circle 1 within 0.8 max 30s\n"
        start += """wait until net party above 1 max 35s
net report circle
wait 1s
"""
        if leader:
            start += "click on ui party launch\nmouse free\n"
        start += """wait until net coop above 1 max 20s
wait until not travelling max 90s
wait until realm Fenmarch max 30s
wait until net avatars above 0 max 15s
wait until net squad above 0 max 5s
net report playing
press tab
wait until open map max 2s
check net matehp above 0
wait 1s
net report chart
press tab
wait until not open map max 2s
"""
    else:
        if leader:
            start += "walk to circle 7 within 1.0 max 35s\n"
        start += """wait until net brqueued above 1 max 40s
net report circle
wait until realm BattleRoyale max 90s
wait until not travelling max 90s
wait until net grouped above 0 max 20s
wait until net squad above 0 max 5s
check net bralive above 49
check net bralive below 51
net report aboard
wait until net brravenms above 6000 max 30s
press space
wait until net brflight above 1 max 5s
wait until net allies above 0 max 5s
net report playing
press space
wait until net brflight above 2 max 3s
"""
        # Glide far beyond the 25 m actor window in opposite directions.
        start += f"""hold {'a' if leader else 'd'} for 3s
wait 0.6s
press tab
wait until open map max 2s
wait 1s
check net allies below 1
check net squad above 0
check net matehp above 0
net report chart
press tab
wait until not open map max 2s
"""
    # Keep both players in the instance until the slower client samples the map.
    # Leaving a shared level leaves the group; leaving a match does not.
    group = "check net group below 2\n" if mode == "coop" else "check net group above 1\n"
    return start + f"""wait 2s
click on ui party leave
wait until net coop below 1 max 30s
wait until not travelling max 90s
wait until playing max 30s
wait 2s
{group}check net friends above 0
check net connected above 0
net report returned
wait 4s
end
"""


def verify(logs):
    pair = []
    for log in logs.values():
        reports = net_reports(log)
        pair.append(reports)
        for label in ("lobby", "playing", "chart"):
            assert reports[label]["squad"] == "1"
            assert int(reports[label]["matehp"]) > 0
        for label in ("grouped", "playing", "returned"):
            left = label == "returned" and reports["playing"]["realm"] != "BattleRoyale"
            assert (int(reports[label]["group"]) < 2) if left else reports[label]["group"] == "2"
            assert reports[label]["friends"] == "1"
        playing = reports["playing"]
        if playing["realm"] == "BattleRoyale":
            assert reports["aboard"]["squad"] == "1"
            assert reports["chart"]["allies"] == "0"
            assert playing["grouped"] == "1"
            assert playing["allies"] == "1"
            assert reports["circle"]["brqueued"] == "2"
        else:
            assert playing["realm"] == "Fenmarch"
            assert playing["coop"] == "2"
            assert reports["circle"]["party"] == "2"
    for viewer, other in (pair, pair[::-1]):
        for axis in ("xcm", "zcm"):
            delta = abs(int(viewer["chart"]["mate" + axis]) - int(other["chart"][axis]))
            assert delta < 55, f"Map teammate position off by {delta} cm along {axis}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", type=Path, default=SERVER_EXE)
    parser.add_argument("--client", type=Path, default=CLIENT_EXE)
    parser.add_argument("--mode", choices=["coop", "royale", "both"], default="both")
    args = parser.parse_args()
    for mode in (["coop", "royale"] if args.mode == "both" else [args.mode]):
        scripts = {nick: script(nick, nick == "Ember", mode) for nick in ("Ember", "Ashen")}
        run_pair(args.server.resolve(), args.client.resolve(), scripts, verify, hidden=True, timeout=300)
        print(f"GROUP_{mode.upper()}_OK", flush=True)
