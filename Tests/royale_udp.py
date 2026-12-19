"""Replay the royale check on staging (7778) with a hidden Windows debug client.

    python Tests/royale_udp.py [--client path/to/playtest/Hellfeather.exe]

Uses Quaxel's normal --agent replay and film protocol. Each run gets its own
film, so concurrent tests don't replace the MCP bridge's current session.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time

from online_e2e import ROOT, scrub, secrets_to_scrub


def replay(client, script, connection, folder, timeout):
    pipe = f"quaxel-royale-{os.getpid()}"
    command = [client, "--hidden", "--live", "--shot-file", script, "--agent", pipe, *connection]
    with (folder / "game.log").open("wb") as log, subprocess.Popen(
        command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW
    ) as game:
        timer = threading.Timer(timeout, game.kill)
        timer.start()
        try:
            until = time.monotonic() + 60
            while True:
                if game.poll() is not None:
                    raise RuntimeError(f"client exited with {game.returncode} during startup")
                try:
                    link = open(rf"\\.\pipe\{pipe}", "r+b", buffering=0)
                    break
                except FileNotFoundError:
                    if time.monotonic() >= until:
                        raise TimeoutError("no --agent pipe, use a Windows debug or playtest build")
                    time.sleep(0.05)
            with link:
                def ask(seq, op, **args):
                    request = json.dumps(dict(id=seq, op=op, **args))
                    link.write((request + "\n").encode())
                    data = link.readline()
                    if not data:
                        raise RuntimeError(f"client ended during {op}")
                    reply = json.loads(data)
                    if reply.get("id") != seq or not reply.get("ok"):
                        raise RuntimeError(reply.get("error", f"no reply to {op}"))
                    return reply

                ask(1, "film", folder=folder.relative_to(ROOT).as_posix(), every=0.4)
                result = ask(2, "replay")
                ask(3, "quit")
                game.wait(timeout=20)
                if game.returncode:
                    raise RuntimeError(f"client exited with {game.returncode}")
                return result
        finally:
            timer.cancel()
            if game.poll() is None:
                game.kill()


def highlights(folder):
    timeline = folder / "film.jsonl"
    if not timeline.is_file():
        return {}
    frames = {}
    for row in timeline.read_text(encoding="utf-8").splitlines():
        frame = json.loads(row)
        path = folder / frame["picture"]
        br = frame["state"].get("royale")
        if not br or not path.is_file():
            continue
        if br["queued"]:
            label = "queue"
        elif br["place"]:
            label = "result"
        elif br["map"]:
            label = "map"
        elif br.get("runes"):
            label = "runes"
        elif not br["phase"]:
            label = "countdown"
        elif br.get("flight", 0):
            label = ["", "raven", "dive", "glide"][br["flight"]]
        elif br["unlock"]:
            label = "unlock"
        elif br["loot"]:
            label = "loot"
        else:
            label = "battle"
        frames.setdefault(label, []).append(path)
    return {k: v[len(v) // 2] for k, v in frames.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, default=Path(".duck/build/windows/debug/Hellfeather.exe"))
    parser.add_argument("--script", type=Path, default=Path("Tests/Online/royale.qshot"))
    parser.add_argument("--test-user", type=Path, default=Path("testuser.env"))
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    secrets = secrets_to_scrub()
    if not secrets or not all((ROOT / path).is_file() for path in (args.client, args.script, args.test_user)):
        parser.error("build the Windows client with online config and check the script and test user files")
    base = ROOT / ".duck/agent"
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="royale-", dir=base))
    print("Staging film", folder, flush=True)
    failed = False
    try:
        connection = ["--online", "--port", "7778", "--test-user", args.test_user]
        result = replay(ROOT / args.client, args.script, connection, folder, args.timeout)
        lines = (ROOT / args.script).read_text(encoding="utf-8").splitlines()
        for item in result["results"]:
            if item["error"]:
                line = item["line"]
                optional = lines[line - 1].lstrip().startswith("try ")
                failed |= not optional
                print("Optional" if optional else "FAILED", line, scrub(item["error"], secrets))
        failed |= not result["results"]
        print("Slowest frame", result["slowest_frame_ms"], "ms")
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        failed = True
        print(scrub(str(exc), secrets))
    for line in (folder / "game.log").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("NET_REPORT "):
            print(scrub(line, secrets))
    for label, image in highlights(folder).items():
        print(f"{label:10} {image.name}")
    print("ROYALE_FAILED" if failed else "ROYALE_OK")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
