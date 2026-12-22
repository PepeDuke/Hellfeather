"""How the client finds its server, live over local UDP.

    python Tests/dial_udp.py [--release]

  name      a host name is looked up and called
  noname    a name that doesn't exist: the fallback address is called at once
  silent    an address where nobody answers: the fallback after 4 seconds
  wrongkey  a server with another key is never logged in to, name or not
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
import threading
import time

from multiplayer_udp import ROOT, SERVER_EXE, wait_for_port

SCRIPT = "login register\ncheck loggedin\nnet report in\nend\n"
CASES = {
    "name": (["--connect", "localhost"], True),
    "noname": (["--connect", "no-such-server.invalid", "--connect-fallback", "127.0.0.1"], True),
    # TEST-NET-1, which no machine has.
    "silent": (["--connect", "192.0.2.1", "--connect-fallback", "127.0.0.1"], True),
    "wrongkey": (["--connect", "no-such-server.invalid", "--connect-fallback", "127.0.0.1"], False),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--release", action="store_true")
    args = parser.parse_args()
    client = ROOT / ".duck/build/windows" / ("release" if args.release else "debug") / "Hellfeather.exe"
    failed = []
    with tempfile.TemporaryDirectory(prefix="hf_dial_", ignore_cleanup_errors=True) as folder:
        tmp = Path(folder)
        made = subprocess.run([SERVER_EXE, "--make-secrets", tmp / "secrets"], cwd=ROOT, text=True, capture_output=True, timeout=30, check=True)
        key = re.search(r"SERVER_PUBLIC_KEY=(\S+)", made.stdout).group(1)
        with (tmp / "server").open("w") as out:
            server = subprocess.Popen([SERVER_EXE, "--bind", "127.0.0.1", "--port", "0", "--seed", "7", "--port-file", tmp / "port",
                                       "--records", tmp / "records", "--accounts", tmp / "accounts", "--registrations-per-day", "9",
                                       "--secrets", tmp / "secrets"], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
            try:
                port = str(wait_for_port(tmp / "port", 60))

                def run(name):
                    given, gets_in = CASES[name]
                    user = tmp / f"{name}.env"
                    user.write_text(f"TEST_EMAIL={name}@example.com\nTEST_USER=Dial_{name}\nTEST_PASSWORD=feathers and ash\n")
                    (tmp / f"{name}.qshot").write_text(SCRIPT)
                    began = time.monotonic()
                    game = subprocess.Popen([client, *given, "--port", port, "--server-key", key if gets_in else "11" * 32, "--test-user", user,
                                             "--live", "--shot-file", tmp / f"{name}.qshot", "--hidden"], cwd=ROOT, text=True,
                                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    try:
                        text = game.communicate(timeout=60 if gets_in else 20)[0]
                    except subprocess.TimeoutExpired:
                        game.kill()
                        text = game.communicate()[0]
                    ok = ("NET_REPORT in connected=1" in text) == gets_in
                    print(f"{name}: {'ok' if ok else 'FAILED'} ({time.monotonic() - began:.0f} s)", flush=True)
                    if not ok:
                        failed.append(name)
                        print(text[-2000:])

                jobs = [threading.Thread(target=run, args=(name,)) for name in CASES]
                for job in jobs:
                    job.start()
                for job in jobs:
                    job.join()
            finally:
                server.kill()
                server.wait(timeout=15)
        log = (tmp / "server").read_text(encoding="utf-8", errors="replace")
        if "Dial_wrongkey" in log:
            failed.append("wrongkey (its login reached the server)")
        if failed:
            print(log[-3000:])
            raise SystemExit("DIAL_FAILED " + ", ".join(failed))
    print("DIAL_OK")


if __name__ == "__main__":
    main()
