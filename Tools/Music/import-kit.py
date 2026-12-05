"""Turns drum and percussion recordings into a Quaxel sample bank.

Each --hit names recordings (a glob, relative to the library folder) and the
notes and loudest velocity they play. Hits are unpitched: they play at the
speed they were recorded, whatever the note (root -1 in the bank). Several
files for the same notes and velocity are takes the engine plays in turn
(round robin), so repeated hits do not sound machine-made.

    python Tools/Music/import-kit.py "C:/Epic/SampleLibraries/VCSL/Membranophones/Struck Membranophones/Bass Drum 1" Assets/Sounds/Instruments/LowDrum.wav ^
        --hit "*_v2_*" 0 127 40 --hit "*_v3_*" 0 127 75 --hit "*_v5_*" 0 127 105 --hit "*_v7_*" 0 127 127

The bank is one mono 16-bit WAV with a "qzon" chunk, as import-samples.py
writes (see MusicSamples.dk in Quaxel-Engine). Needs numpy, scipy and
soundfile.
"""

import argparse
import glob
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("import_samples", os.path.join(HERE, "import-samples.py"))
samples = importlib.util.module_from_spec(spec)
spec.loader.exec_module(samples)


def build(args):
    zones = []
    for pattern, low, high, velocity in args.hit:
        files = sorted(glob.glob(os.path.join(args.folder, pattern)))
        if not files:
            raise SystemExit(f"No recording matches {pattern} in {args.folder}")
        for path in files:
            audio, _ = samples.load_audio({"sample": path}, args.rate)
            audio, _ = samples.trim_start(audio, None, args.rate)
            audio = audio[: int(args.seconds * args.rate)].copy()
            fade = min(len(audio), int(0.03 * args.rate))
            audio[len(audio) - fade:] *= np.linspace(1.0, 0.0, fade)
            zones.append({"root": -1, "low": int(low), "high": int(high), "velocity": int(velocity), "audio": audio, "loop": None, "name": os.path.basename(path)})
    peak = max(np.max(np.abs(z["audio"])) for z in zones) or 1.0
    gain = 10 ** (-1.0 / 20.0) / peak
    data = []
    at = 0
    for zone in zones:
        pcm = np.clip(np.round(zone["audio"] * gain * 32767.0), -32768, 32767).astype("<i2")
        zone["start"] = at
        zone["length"] = len(pcm)
        at += len(pcm)
        data.append(pcm)
    samples.write_bank(args.out, args.rate, np.concatenate(data), zones)
    size = os.path.getsize(args.out) / (1024 * 1024)
    print(f"Wrote {args.out}: {len(zones)} hits, {at / args.rate:.1f} s of audio, {size:.1f} MB")
    for zone in zones:
        print(f"  notes {zone['low']}-{zone['high']} velocity {zone['velocity']:3d}  {zone['length'] / args.rate:.2f} s  {zone['name']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("folder", help="the folder holding the recordings")
    parser.add_argument("out", help="the bank to write, named after the instrument: LowDrum.wav, FrameDrum.wav, Shaker.wav, Metal.wav")
    parser.add_argument("--hit", nargs=4, action="append", required=True, metavar=("GLOB", "LOW", "HIGH", "VELOCITY"), help="recordings and the notes (0 to 127) and loudest velocity (1 to 127) they play")
    parser.add_argument("--seconds", type=float, default=2.5, help="longest recording kept (default 2.5)")
    parser.add_argument("--rate", type=int, default=32000, help="the bank's sample rate (default 32000)")
    build(parser.parse_args())


if __name__ == "__main__":
    main()
