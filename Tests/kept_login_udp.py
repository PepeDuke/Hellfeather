"""Stay logged in, live over local UDP: one hidden client registers, the
next logs in with the box ticked, then a fresh client with no test user logs in by itself.

    python Tests/kept_login_udp.py [--client FILE] [--server FILE]

The client keeps its token in Saves/login.bin under the game folder. The test
refuses to run if one is already there, and deletes the one it made.
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

from hub_visibility_udp import wait_for_port
from multiplayer_udp import CLIENT_EXE, SERVER_EXE, ROOT

SAVED = ROOT / "Saves" / "login.bin"
REGISTER = """resolution 960x540
login register
net report register
end
"""
FIRST = """resolution 960x540
login remember
wait until loggedin max 30s
enter Ember
wait until playing max 90s
net report first
end
"""
# No test user and no login command: only the kept login can get her in.
SECOND = """resolution 960x540
wait until loggedin max 30s
enter Ember
wait until playing max 90s
net report second
end
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", type=Path, default=SERVER_EXE)
    parser.add_argument("--client", type=Path, default=CLIENT_EXE)
    args = parser.parse_args()
    if SAVED.exists():
        raise SystemExit(f"{SAVED} holds a real kept login; log out in the game first")
    with tempfile.TemporaryDirectory(prefix="hf_kept_") as folder:
        tmp = Path(folder)
        secrets = tmp / "secrets"
        made = subprocess.run([args.server, "--make-secrets", secrets], cwd=ROOT, text=True,
                              capture_output=True, timeout=30, check=True)
        key = re.search(r"SERVER_PUBLIC_KEY=(\S+)", made.stdout).group(1)
        with (tmp / "server").open("w") as log:
            server = subprocess.Popen([args.server, "--bind", "127.0.0.1", "--port", "0", "--seed", "7",
                                       "--port-file", tmp / "port", "--records", tmp / "records",
                                       "--accounts", tmp / "accounts", "--registrations-per-day", "2",
                                       "--secrets", secrets, "--max-ticks", "30000"],
                                      cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        try:
            port = str(wait_for_port(tmp / "port", 90))
            user = tmp / "Ember.env"
            user.write_text("TEST_EMAIL=Ember@example.com\nTEST_USER=Ember\nTEST_PASSWORD=feathers and ash\n")
            for label, text in (("register", REGISTER), ("first", FIRST), ("second", SECOND)):
                shot = tmp / f"{label}.qshot"
                shot.write_text(text)
                command = [args.client, "--connect", "127.0.0.1", "--port", port, "--server-key", key,
                           "--live", "--shot-file", shot, "--hidden"]
                if label != "second":
                    command += ["--test-user", user]
                run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, errors="replace", timeout=240)
                if run.returncode or f"NET_REPORT {label} connected=1" not in run.stdout:
                    print(run.stdout[-3000:])
                    raise RuntimeError(f"the {label} client did not get in (exit {run.returncode})")
                assert SAVED.exists() == (label != "register"), f"wrong kept login after the {label} client"
        finally:
            server.kill()
            server.wait(timeout=15)
            if SAVED.exists():
                SAVED.unlink()
        server_log = (tmp / "server").read_text(errors="replace")
        assert re.search(r"kept login ok: Ember", server_log), server_log[-3000:]
    print("KEPT_LOGIN_OK")


if __name__ == "__main__":
    main()
