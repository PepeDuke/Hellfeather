"""Two players at once, and Main Menu without logging out, over real UDP.

A local server, started with --areas 1 as the service units once did, and two
clients, each on its own account. One stays in the world; the other plays, goes
to the main menu, must find her characters there still logged in, and plays
again on the same connection.

  python Tests/menu_rejoin_udp.py [server exe] [client exe]
"""
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".duck/build/server/debug/HellfeatherServer.exe"
CLIENT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / ".duck/build/windows/debug/Hellfeather.exe"


def read(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def wait_for(test, seconds):
    until = time.time() + seconds
    while time.time() < until:
        if test():
            return True
        time.sleep(0.2)
    return False


def main():
    failures = []
    with tempfile.TemporaryDirectory(prefix="hf_rejoin_", ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        made = subprocess.run([str(SERVER), "--make-secrets", str(tmp / "secrets")], cwd=ROOT, capture_output=True, text=True)
        key = re.search(r"SERVER_PUBLIC_KEY=(\S+)", made.stdout).group(1)
        logs = {n: tmp / (n + ".log") for n in ("server", "stayer", "leaver")}
        handles = {n: p.open("w", encoding="utf-8") for n, p in logs.items()}
        running = []

        def start(name, args):
            running.append(subprocess.Popen(args, cwd=ROOT, stdout=handles[name], stderr=subprocess.STDOUT))
            return running[-1]

        def client(name, script):
            user = tmp / (name + ".env")
            user.write_text(f"TEST_EMAIL={name}@example.com\nTEST_USER={name}\nTEST_PASSWORD=feathers and ash\n")
            return start(name, [str(CLIENT), "--connect", "127.0.0.1", "--port", port, "--server-key", key, "--live", "--hidden",
                                "--test-user", str(user), "--shot-file", str(ROOT / "Tests/Online" / script)])

        try:
            server = start("server", [str(SERVER), "--bind", "127.0.0.1", "--port", "0", "--seed", "7", "--areas", "1",
                                      "--port-file", str(tmp / "port"), "--records", str(tmp / "records"),
                                      "--accounts", str(tmp / "accounts"), "--secrets", str(tmp / "secrets"),
                                      "--registrations-per-day", "5", "--max-ticks", "14400"])
            if not wait_for(lambda: read(tmp / "port").strip(), 90):
                raise SystemExit("the server did not start:\n" + read(logs["server"])[-3000:])
            port = read(tmp / "port").strip()
            stayer = client("stayer", "stay.qshot")
            if not wait_for(lambda: "playing: " in read(logs["server"]), 60):
                failures.append("the first player never got in")
            client("leaver", "leave.qshot")
            if not wait_for(lambda: "to her characters: " in read(logs["server"]), 90):
                failures.append("the second player never reached her character list")
            # The menu's run, the one she re-enters, prints this once she plays.
            if not wait_for(lambda: "ONLINE_ENTER_TIMING" in read(logs["leaver"]), 60):
                failures.append("the second player never got back into the world")
            time.sleep(5)
            stayer.wait(90)
            if stayer.returncode != 0:
                failures.append(f"the first player's script failed ({stayer.returncode})")
            server_log, leaver_log = read(logs["server"]), read(logs["leaver"])
            if len(re.findall(r"playing: ", server_log)) != 3:
                failures.append("expected three entries into the world")
            if re.search(r"play refused|character refused", server_log):
                failures.append("the server refused something")
            if len(re.findall(r"login ok|register ok", server_log)) != 2:
                failures.append("someone had to log in again")
            if len(re.findall(r"joined: ", server_log)) != 2:
                failures.append("someone connected again")
            if "SHOT_LEFT_PLAY" not in leaver_log:
                failures.append("the character list did not come back")
            if re.search(r"check failed|STREAM_STALL|Connection lost", leaver_log, re.I):
                failures.append("the second player's run had a problem")
        finally:
            for p in running:
                if p.poll() is None:
                    p.kill()
            for p in running:
                p.wait(20)
            for h in handles.values():
                h.close()
        for name, path in logs.items():
            print(f"---- {name}")
            print("\n".join(line[:260] for line in read(path).splitlines()[-30:]))
    print("MENU_REJOIN_FAILED: " + "; ".join(failures) if failures else "MENU_REJOIN_OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
