"""Groupmates share one world by themselves, in any act.

Two hidden clients form a group in Orra's Crossing. Ember takes the fire to
Ravenford and Ashen joins with the Friends panel's button: no circle and no
launch. In the shared world Ember lays an item down and Ashen picks it up.
Then Ember takes a waypoint to Act II, Ashen joins again, Ashen travels back
alone through the fire there, Ember follows, and they meet on arrival. Last,
Ashen leaves with the Leave button.
"""
from hub_visibility_udp import net_reports, run_pair, to_crossing
from group_udp import form_group
from multiplayer_udp import CLIENT_EXE, SERVER_EXE

GOING = "wait until not travelling max 90s\nwait until playing max 30s\n"


def fire(source, name, realm):
    tab = "click on ui waypoint tab 2 max 5s\nwait 1s\n" if realm == "Thornmere" else "click on ui waypoint tab 1 max 5s\nwait 1s\n"
    return f"""walk to fire {source} within 2.5 max 40s
click on fire {source} until open waypoints max 15s
mouse free
{tab}click on ui waypoint {name} until travelling max 10s
{GOING}wait until realm {realm} max 30s
"""


TOGETHER = "wait until net coop above 1 max 60s\nwait until not travelling max 90s\nwait until net avatars above 0 max 20s\nwait 3s\n"
CAMP = "the pilgrims' encampment"


def join(realm):
    return f"""press g
wait until open friends max 3s
wait until net group above 1 max 5s
wait 0.5s
net report friends
wait 1.5s
click on ui social visit
mouse free
press g
wait until realm {realm} max 90s
"""


def script(nick, mouse=True):
    """Without mouse, something else clicks the potion while the script waits."""
    leader = nick == "Ember"
    text = f"resolution 1280x720\nlogin register\nenter {nick}\nwait until playing max 90s\nwait 2s\n{to_crossing()}{form_group(leader)}"
    if leader:
        text += fire("orra's crossing", "ravenford", "Fenmarch") + TOGETHER + "net report ravenford\n"
        text += "press i\nwait until open inventory max 3s\nwait 0.5s\nclick on ui bag health potion\nwait until holding max 3s\nclick on point 0.0 1.5\nmouse free\nwait until not holding max 3s\npress i\nwait until dropped health potion max 5s\nwait until not dropped health potion max 25s\nnet report shared\nwait 1s\n"
        text += fire("ravenford", CAMP, "Thornmere") + TOGETHER + "net report camp\n"
        text += "wait until net coop below 2 max 60s\nwait 2s\n" + fire(CAMP, "ravenford", "Fenmarch") + TOGETHER + "net report again\n"
        text += "wait until net coop below 2 max 40s\nwait 2s\nnet report alone\n"
    else:
        text += "wait until net avatars below 1 max 60s\nwait 1s\n" + join("Fenmarch") + TOGETHER + "net report ravenford\nwait until dropped health potion max 40s\ncheck dropped health potion\nwait 1s\n"
        text += "click on drop health potion until not dropped health potion every 1500ms max 20s\nmouse free\n" if mouse else "mouse player\nwait until not dropped health potion max 25s\n"
        text += "net report shared\n"
        text += "wait until net coop below 2 max 60s\nwait 1s\n" + join("Thornmere") + TOGETHER + "net report camp\nwait 4s\n"
        text += fire(CAMP, "ravenford", "Fenmarch") + TOGETHER + "net report again\nwait 3s\n"
        text += "click on ui party leave\nmouse free\nwait until net coop below 1 max 30s\n" + GOING + "wait 3s\nnet report alone\ncheck net group below 2\n"
    return text + "check net connected above 0\nwait 3s\nend\n"


def verify(logs):
    for nick, log in logs.items():
        reports = net_reports(log)
        for label, realm in (("ravenford", "Fenmarch"), ("camp", "Thornmere"), ("again", "Fenmarch")):
            state = reports[label]
            assert state["realm"] == realm, f"{nick} is in {state['realm']} at {label}"
            assert state["coop"] == "2" and state["avatars"] == "1", f"{nick} is not together with the other at {label}: {state}"
        assert reports["alone"]["avatars"] == "0", f"{nick} still sees someone after they left"


if __name__ == "__main__":
    run_pair(SERVER_EXE, CLIENT_EXE, {n: script(n) for n in ("Ember", "Ashen")}, verify,
             hidden=True, timeout=330, server_args=("--area-test-act-two",))
    print("PARTY_WORLD_OK")
