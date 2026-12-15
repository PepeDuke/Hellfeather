"""End-to-end test of online play against the real server.

Runs the Windows client (built from Hellfeather.Windows.dkp, with the release
server baked in from client.env) on a movie script that plays as the test
user from testuser.env: walking, a waypoint trip there and back, destruction
on the shared ground, killing an enemy, an item move and shopping.

    python Tests/online_e2e.py [--script Tests/Online/e2e.qshot] [--release]

Prints each NET_REPORT line as a table row and each check's result, and
exits 0 only when every check passed. The server's address and key never
appear in its output: lines are scrubbed of the values in the generated
OnlineConfig.dk, and the test user's password is read only by the game.
"""
from pathlib import Path
import argparse
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "Source/Generated/OnlineConfig.dk"


def secrets_to_scrub() -> list:
    if not CONFIG.is_file():
        return []
    text = CONFIG.read_text(encoding="utf-8")
    values = re.findall(r'#string \w+ = "([^"]+)"', text)
    return [v for v in values if v]


def scrub(line: str, secrets: list) -> str:
    for value in secrets:
        line = line.replace(value, "<redacted>")
    return line


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", default="Tests/Online/e2e.qshot")
    parser.add_argument("--test-user", default="testuser.env")
    parser.add_argument("--release", action="store_true", help="run the release build instead of debug")
    parser.add_argument("--timeout", type=float, default=900.0, help="seconds before the run is stopped")
    args = parser.parse_args()

    client = ROOT / ".duck/build/windows" / ("release" if args.release else "debug") / "Hellfeather.exe"
    if not client.is_file():
        print(f"Missing {client}; build Hellfeather.Windows.dkp first (build.ps1 -Platform windows)")
        return 2
    if not (ROOT / args.test_user).is_file():
        print(f"Missing {args.test_user} (TEST_USER, TEST_PASSWORD)")
        return 2
    if not secrets_to_scrub():
        print("No online server is baked into this build: Source/Generated/OnlineConfig.dk is missing or empty")
        return 2

    secrets = secrets_to_scrub()
    command = [str(client), "--online", "--live", "--test-user", args.test_user, "--shot-file", args.script]
    print("Running", args.script, "against the real server as the test user")
    try:
        run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=args.timeout)
        out = run.stdout + run.stderr
        code = run.returncode
    except subprocess.TimeoutExpired as stopped:
        out = (stopped.stdout or b"").decode("utf-8", "replace") if isinstance(stopped.stdout, bytes) else (stopped.stdout or "")
        code = -1
        out += f"\nStopped after {args.timeout:.0f} s"
    lines = [scrub(l, secrets) for l in out.splitlines()]

    reports = []
    for line in lines:
        if line.startswith("NET_REPORT "):
            parts = line.split()
            fields = dict(p.split("=", 1) for p in parts[2:] if "=" in p)
            reports.append((parts[1], fields))
    if reports:
        columns = ["rtt", "loss", "corrections", "maxcorrectioncm", "terraincorrections", "predictedbreaks", "hashmatches", "itemsent", "itemcorrections", "lead", "buffer", "realm", "gold", "bag"]
        widths = [max(len(c), 6) for c in columns]
        print()
        print(f"{'section':<15}" + " ".join(f"{c:>{w}}" for c, w in zip(columns, widths)))
        for label, fields in reports:
            print(f"{label:<15}" + " ".join(f"{fields.get(c, '-'):>{w}}" for c, w in zip(columns, widths)))
        print()

    for line in lines:
        if line.startswith("ok: ") or line.startswith("Shot ") or ".qshot:" in line or "refused" in line:
            print(line)
    if code != 0:
        print()
        print("Last lines of the client's output:")
        for line in lines[-25:]:
            print("  " + line)
    print()
    print("ONLINE_E2E_OK" if code == 0 else f"ONLINE_E2E_FAILED (exit {code})")
    return 0 if code == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
