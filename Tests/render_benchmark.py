"""Run the same release workloads sequentially, with one JSON record per run."""
import argparse
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import threading
import time
from urllib.parse import urlencode

from multiplayer_udp import ROOT

SCENES = ("walk", "dense", "lights", "combat", "landscape", "physics", "heavy", "low")
SIZE = (1920, 1080)


def summary(lines, scene, platform):
    def value(label):
        return lines[lines.index(label) + 1]

    def distribution(header):
        start = lines.index(header) + 1
        samples = sorted(map(float, lines[start:start + count]))
        if len(samples) != count or not all(math.isfinite(v) and v >= 0 for v in samples):
            raise ValueError(f"Invalid {header}")
        return {"mean": statistics.mean(samples), "p95": samples[math.ceil(.95 * count) - 1]}

    title = "Physics debris-rain" if scene == "physics" else "Ravenford"
    if (scene != "physics" and f"Benchmark scene: {scene}" not in lines) or f"{title} benchmark | 1920x1080" not in lines:
        raise RuntimeError("Unexpected workload or resolution\n" + "\n".join(lines[:20]))
    count = int(value("Frames"))
    gpu = "GPU pass sum" if platform == "web" else "GPU command-buffer time"
    return dict(platform=platform, scene=scene, frames=count, fps=float(value("Average FPS")),
                displacement=None if scene == "physics" else float(value("Horizontal displacement (world units)")),
                physics_ms=float(value("Mean physics step (ms)")) if scene == "physics" else None,
                frame_ms=distribution("Frame times (ms), one per frame in order"),
                gpu_ms=None if "GPU timing unavailable" in lines else distribution(gpu + " (ms), same frame order"),
                sections_ms={s.split(": ", 1)[1]: float(value(s)) for s in lines if s.startswith("GPU section (ms): ")})


def web(flags, retry=True):
    sys.path.insert(0, str(ROOT.parent / "Quaxel-Engine/Tools/Web"))
    import serve
    from chrome import Browser
    from web_udp import SITE
    site = serve.server(SITE, 0, "", quiet=True)
    threading.Thread(target=site.serve_forever, daemon=True).start()
    try:
        page = Browser(size=SIZE)
        try:
            page.call("Emulation.setDeviceMetricsOverride", width=SIZE[0], height=SIZE[1], deviceScaleFactor=1, mobile=False)
            query = urlencode([("arg", flag) for flag in flags])
            page.go(f"http://127.0.0.1:{site.server_port}/?uncapped&{query}")
            started = time.monotonic()
            deadline = started + 120
            while time.monotonic() < deadline:
                if retry and time.monotonic() - started > 30 and "Hellfeather / Quaxel" not in page.log:
                    break
                if any(s.startswith("EXCEPTION") or "benchmark incomplete" in s for s in page.log):
                    break
                if "Frames" in page.log:
                    n = int(page.log[page.log.index("Frames") + 1]) if page.log[-1] != "Frames" else 0
                    marker = ("Frame times (ms), one per frame in order" if "GPU timing unavailable" in page.log
                              else "GPU pass sum (ms), same frame order")
                    if n and marker in page.log and len(page.log) > page.log.index(marker) + n:
                        return list(page.log)
                time.sleep(.1)
            if not retry or "Hellfeather / Quaxel" in page.log or time.monotonic() - started < 30:
                raise RuntimeError("Web benchmark failed\n" + "\n".join(page.log[-25:]))
        finally:
            page.close()
    finally:
        site.shutdown()
        site.server_close()
    print("Browser did not start the game. Retrying once with a fresh profile.", file=sys.stderr)
    return web(flags, retry=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", choices=("windows", "web", "both"), default="both")
    parser.add_argument("--scenes", nargs="+", choices=SCENES, default=SCENES)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--logs", type=Path)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    if args.logs:
        args.logs.mkdir(parents=True, exist_ok=True)
    for run in range(1, args.repeat + 1):
        for scene in args.scenes:
            flags = ["--benchmark-physics"] if scene == "physics" else ["--benchmark-scene", scene]
            # A fixed map alone still lets damage and dodge rolls use the clock.
            if scene == "combat":
                flags.extend(["--seed", "7"])
            flags.extend(["--frame-times", "--no-ddgi"])
            for platform in (("windows", "web") if args.platform == "both" else (args.platform,)):
                if platform == "web":
                    lines = web(flags)
                else:
                    exe = ROOT / ".duck/build/windows/release/Hellfeather.exe"
                    result = subprocess.run([exe, "--hidden", *flags], cwd=ROOT, timeout=120,
                                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                    if result.returncode:
                        raise RuntimeError(result.stdout[-1500:])
                    lines = result.stdout.splitlines()
                if args.logs:
                    (args.logs / f"{platform}-{scene}-{run}.txt").write_text("\n".join(lines), encoding="utf8")
                print(json.dumps(dict(run=run, **summary(lines, scene, platform))), flush=True)


if __name__ == "__main__":
    main()
