"""Pictures of the same moments from Windows and the browser, side by side.

    python Tests/web_compare.py FOLDER [--only NAME ...] [--release]

Each scene is a shot script (Shots/README.md) that ends on the moment. Windows
renders it to a video, whose last frame is taken; a browser plays it live, so
moving things can be a few frames apart. Offline, with a fresh browser profile.
"""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlencode

from multiplayer_udp import ROOT
from web_udp import SITE

sys.path.insert(0, str(ROOT.parent / "Quaxel-Engine/Tools/Web"))
from chrome import Browser  # noqa: E402
import serve  # noqa: E402

SCENES = {
    "town": "start town\nseed 7\nwait 3s\n",
    "inventory": "start town\nseed 7\nwait 1s\ngive Bone Wand\npress I\nwait 2s\n",
    "drakes": "start town\nseed 7\ngod on\nspawn RoadDrake at player 3 1\nspawn RoadDrake at player 1 4\nspawn EvilDuck at player -3 2\nwait 1.2s\n",
    "menu": "start town\nseed 7\nwait 1s\npress escape\nwait 1s\n",
    "telegraph": "start mardra\nseed 7\ngod on\nheal\nwalk to nearest Mardra within 2.6\nwait 7.1s\n",
}
SIZE = (1280, 720)


def windows(name, folder, exe):
    script, video = folder / f"{name}.qshot", folder / f"{name}.mp4"
    script.write_text(f"resolution {SIZE[0]}x{SIZE[1]}\nfps 60\n{SCENES[name]}end\n")
    ran = subprocess.run([exe, "--shot-file", script, "--capture", video], cwd=ROOT, capture_output=True, text=True, timeout=110)
    if ran.returncode:
        raise RuntimeError(ran.stdout[-1500:])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.2", "-i", video, "-update", "1", folder / f"{name}-windows.png"], check=True)
    video.unlink()
    script.unlink()


def browser(name, folder, url):
    page = Browser()
    try:
        page.call("Emulation.setDeviceMetricsOverride", width=SIZE[0], height=SIZE[1], deviceScaleFactor=1, mobile=False)
        page.go(url + "launch.json")
        script = SCENES[name] + 'log "MOMENT"\nwait 20s\nend\n'
        page.run(f"localStorage.setItem('quaxel/Hellfeather//test/run.qshot', '{base64.b64encode(script.encode()).decode()}')")
        page.log.clear()
        page.go(url + "?" + urlencode([("arg", a) for a in ("--live", "--res", f"{SIZE[0]}x{SIZE[1]}", "--shot-file", "/test/run.qshot")]))
        deadline = time.monotonic() + 90
        while not any("MOMENT" in line for line in page.log):
            if time.monotonic() > deadline or any("FAILED" in line or "EXCEPTION" in line for line in page.log):
                raise RuntimeError("\n".join(page.log[-20:]))
            time.sleep(0.01)
        page.picture(folder / f"{name}-web.png")
        bad = [line for line in page.log if "EXCEPTION" in line or "error" in line.lower() and "favicon" not in line]
        if bad:
            print(name, *bad, sep="\n  ")
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--only", nargs="*", default=list(SCENES))
    parser.add_argument("--release", action="store_true")
    args = parser.parse_args()
    folder = args.folder.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    exe = ROOT / ".duck/build/windows" / ("release" if args.release else "debug") / "Hellfeather.exe"
    site = serve.server(SITE, 0, "", quiet=True)
    threading.Thread(target=site.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{site.server_port}/"

    def both(name):
        failed = None
        for make in (lambda: windows(name, folder, exe), lambda: browser(name, folder, url)):
            try:
                make()
            except Exception as error:
                failed = error
                print(f"{name}: {error}")
        if not failed:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", folder / f"{name}-windows.png", "-i", folder / f"{name}-web.png",
                            "-filter_complex", "hstack", folder / f"{name}.png"], check=True)
        return failed is None

    with ThreadPoolExecutor(2) as pool:
        ok = list(pool.map(both, args.only))
    site.shutdown()
    print("Left Windows, right browser:", *[folder / f"{n}.png" for n, good in zip(args.only, ok) if good], sep="\n  ")
    sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    main()
