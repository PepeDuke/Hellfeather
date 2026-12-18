"""Turns one instrument of a sample library into a Quaxel sample bank.

Reads the library's SFZ file (the mapping every free library ships: which
recording plays which notes and dynamics), keeps a recording every few
semitones in up to a few dynamic layers, trims each one, finds a loop in its
sustain and crossfades it so it repeats without a seam, resamples to one
rate, and writes them all into a single mono 16-bit WAV with a "qzon" chunk
saying where each note is. That is the bank Quaxel's music engine plays
(Source/Core/Music/MusicSamples.dk in Quaxel-Engine); name it after the
instrument (Violin.wav, Viola.wav, Cello.wav) in the game's sample folder.

    python Tools/Music/import-samples.py LIBRARY/Cello-sustain.sfz Assets/Sounds/Instruments/Cello.wav --range 36 76
    python Tools/Music/import-samples.py "VSCO-2-CE/Strings/Solo Violin/Arco Vib" Assets/Sounds/Instruments/Violin.wav --range 55 100

Instead of an SFZ it takes a folder of WAVs named with their note and,
where there are several, their dynamic: LLVln_ArcoVib_A3_f.wav (p, mp, mf,
f, ff) or ViolaEns_susvib_A3_v1_1.wav (layer v1, v2, ...; a trailing _2 or
more is another take of the same note, which is skipped). Notes are named
as SFZ names them, middle C being C4.

The bank holds only what the game plays: notes in --range, a recording
every --every semitones (each plays the notes around it, shifted), up to
--layers dynamics, each at most --seconds long. Recordings the SFZ loops
keep their loop; others get one found in their sustain. Short ones (a pluck,
a staccato) play once to their end.

Needs numpy, scipy and soundfile (pip install numpy scipy soundfile).
"""

import argparse
import math
import os
import re
import struct
import sys
from fractions import Fraction

import numpy as np
import soundfile
from scipy.signal import resample_poly

NOTE_NAMES = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def note_number(text):
    """An SFZ key: a MIDI number, or a name where c4 is 60."""
    text = text.strip().lower()
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    match = re.fullmatch(r"([a-g])([#b]?)(-?\d+)", text)
    if not match:
        raise ValueError(f"not a note: {text}")
    name, accidental, octave = match.groups()
    value = NOTE_NAMES[name] + {"#": 1, "b": -1, "": 0}[accidental]
    return value + 12 * (int(octave) + 1)


def read_sfz(path, defines=None, depth=0):
    """The SFZ's text with its includes pulled in and its defines replaced."""
    if depth > 8:
        raise ValueError("#include nests too deep")
    defines = {} if defines is None else defines
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        define = re.match(r"#define\s+(\$\w+)\s+(\S+)", stripped)
        if define:
            defines[define.group(1)] = define.group(2)
            continue
        include = re.match(r'#include\s+"([^"]+)"', stripped)
        if include:
            inner = os.path.join(os.path.dirname(path), include.group(1))
            out.append(read_sfz(inner, defines, depth + 1))
            continue
        for name in sorted(defines, key=len, reverse=True):
            line = line.replace(name, defines[name])
        out.append(line)
    return "\n".join(out)


def parse_sfz(path):
    """Every region of the SFZ as a dict of its opcodes, the headers above it
    (control, global, master, group) filled in, sample paths made absolute."""
    text = read_sfz(path)
    base = os.path.dirname(os.path.abspath(path))
    scopes = {"control": {}, "global": {}, "master": {}, "group": {}}
    regions = []
    current = None
    for header, body in re.findall(r"<(\w+)>([^<]*)", text):
        opcodes = {}
        # A value runs to the next opcode, so a sample path may have spaces.
        marks = list(re.finditer(r"([A-Za-z_][\w]*)=", body))
        for i, mark in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
            opcodes[mark.group(1)] = body[mark.end():end].strip()
        if header == "region":
            current = {}
            for scope in ("global", "master", "group"):
                current.update(scopes[scope])
            current.update(opcodes)
            regions.append(current)
            continue
        if header in scopes:
            scopes[header] = dict(opcodes)
            # A new global or master starts its groups afresh.
            if header in ("global", "master"):
                scopes["group"] = {}
                if header == "global":
                    scopes["master"] = {}
    default_path = scopes["control"].get("default_path", "")
    for region in regions:
        sample = region.get("sample", "").replace("\\", "/")
        region["sample"] = os.path.normpath(os.path.join(base, default_path.replace("\\", "/"), sample))
        if "key" in region:
            for name in ("lokey", "hikey", "pitch_keycenter"):
                region.setdefault(name, region["key"])
    return regions


def folder_regions(folder):
    """Regions for a folder of WAVs named with their note and dynamic."""
    dynamics = {"pp": 1, "p": 2, "mp": 3, "mf": 4, "f": 5, "ff": 6, "fff": 7}
    found = []
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith((".wav", ".flac", ".aif", ".aiff")):
            continue
        stem = os.path.splitext(name)[0]
        note = re.search(r"(?:^|_)([A-Ga-g][#b]?-?\d)(?=_|$)", stem)
        if not note:
            print(f"  no note in the name, skipped: {name}", file=sys.stderr)
            continue
        rest = stem[note.end():].strip("_").split("_")
        level = 4
        take = 1
        for token in rest:
            lowered = token.lower()
            if lowered in dynamics:
                level = dynamics[lowered]
            elif re.fullmatch(r"v\d+", lowered):
                level = int(lowered[1:])
            elif re.fullmatch(r"\d+", lowered) or re.fullmatch(r"rr\d+", lowered):
                take = int(re.sub(r"\D", "", lowered))
        found.append({"sample": os.path.join(folder, name), "pitch_keycenter": note.group(1), "level": level, "seq_position": str(take)})
    # The dynamics found become velocity layers, soft to loud.
    levels = sorted({r["level"] for r in found})
    for region in found:
        region["hivel"] = str(round(127 * (levels.index(region["level"]) + 1) / len(levels)))
    return found


def region_root(region):
    return note_number(region.get("pitch_keycenter", region.get("lokey", "60")))


def pick_regions(regions, low, high, every, layers):
    """The recordings to keep: one region per kept root and dynamic layer.
    Returns (root, layer index, layer count, region) tuples."""
    usable = []
    for region in regions:
        if region.get("trigger", "attack") not in ("attack", "first", "legato"):
            continue
        if int(region.get("seq_position", "1")) > 1:
            continue
        # Recordings just outside the range still serve its end notes.
        root = region_root(region)
        if not low - 2 <= root <= high + 2:
            continue
        if not os.path.exists(region["sample"]):
            print(f"  missing: {region['sample']}", file=sys.stderr)
            continue
        usable.append(region)
    if not usable:
        raise SystemExit("No usable region in range: check --range and the SFZ's sample paths.")
    # The dynamic layers, by their top velocity, then as many as wanted,
    # spread from soft to loud with the loudest always kept.
    tops = sorted({int(r.get("hivel", "127")) for r in usable})
    if len(tops) > layers:
        chosen = [tops[round(i * (len(tops) - 1) / (layers - 1))] for i in range(layers)] if layers > 1 else [tops[-1]]
    else:
        chosen = tops
    picked = []
    for index, top in enumerate(chosen):
        layer = [r for r in usable if int(r.get("hivel", "127")) == top]
        roots = sorted({region_root(r) for r in layer})
        kept = []
        for root in roots:
            if not kept or root - kept[-1] >= every:
                kept.append(root)
        for root in kept:
            region = next(r for r in layer if region_root(r) == root)
            picked.append((root, index, len(chosen), region))
    return picked


def load_audio(region, rate):
    """The region's recording as mono float at the bank's rate, with its loop
    (in frames at that rate) when the SFZ gives one."""
    data, source_rate = soundfile.read(region["sample"], dtype="float64", always_2d=True)
    start = int(region.get("offset", "0"))
    end = int(region.get("end", str(len(data) - 1))) + 1
    data = data[start:end]
    mono = data.mean(axis=1)
    mono *= 10.0 ** (float(region.get("volume", "0")) / 20.0)
    # Fine tuning in the SFZ shifts the recording onto its root.
    cents = float(region.get("tune", "0")) + 100.0 * float(region.get("transpose", "0"))
    ratio = Fraction(rate, source_rate) * Fraction(2.0 ** (cents / 1200.0)).limit_denominator(10000)
    ratio = ratio.limit_denominator(2000)
    audio = resample_poly(mono, ratio.numerator, ratio.denominator)
    loop = None
    mode = region.get("loop_mode", "")
    if "loop_start" in region and "loop_end" in region and mode in ("loop_continuous", "loop_sustain", ""):
        scale = float(ratio)
        loop = (int((int(region["loop_start"]) - start) * scale), int((int(region["loop_end"]) - start) * scale))
        if loop[0] < 0 or loop[1] <= loop[0] or loop[1] > len(audio):
            loop = None
    return audio, loop


def trim_start(audio, loop, rate):
    """Cuts the silence before the note, keeping 5 ms before it speaks."""
    peak = np.max(np.abs(audio)) or 1.0
    above = np.nonzero(np.abs(audio) > peak * 10 ** (-45 / 20))[0]
    if len(above) == 0:
        return audio, loop
    cut = max(0, above[0] - int(0.005 * rate))
    if loop:
        cut = min(cut, loop[0])
        loop = (loop[0] - cut, loop[1] - cut)
    return audio[cut:], loop


def find_loop(audio, rate, seconds):
    """A loop in the sustain: between rising zero crossings whose waveforms
    match best, from a third of the way in, about half a second to a second
    long, ending within the kept length. None when the note is too short."""
    length = min(len(audio), int(seconds * rate))
    if length < int(1.2 * rate):
        return None
    # The steady part: where the level holds near the note's own, past the
    # attack and before the bow lifts.
    hop = int(0.02 * rate)
    levels = np.array([np.sqrt(np.mean(audio[i:i + hop] ** 2)) for i in range(0, length - hop, hop)])
    held = np.median(levels[len(levels) // 4: 3 * len(levels) // 4])
    steady = np.nonzero(levels >= 0.9 * held)[0]
    if len(steady) == 0:
        return None
    begin = max(int(0.35 * rate), steady[0] * hop)
    finish = min(length - int(0.05 * rate), steady[-1] * hop - int(0.1 * rate))
    if finish - begin < int(0.6 * rate):
        return None
    crossings = np.nonzero((audio[:-1] <= 0) & (audio[1:] > 0))[0]
    starts = crossings[(crossings >= begin) & (crossings < begin + int(0.25 * rate))]
    # Long enough to hide the repeat, short enough to stay in the steady part.
    ends = crossings[(crossings >= begin + int(0.5 * rate)) & (crossings < finish)]
    if len(starts) == 0 or len(ends) == 0:
        return None
    window = int(0.004 * rate)
    best = None
    for s in starts[:: max(1, len(starts) // 40)]:
        a = audio[s - window:s + window]
        for e in ends[:: max(1, len(ends) // 80)]:
            b = audio[e - window:e + window]
            if len(a) != len(b):
                continue
            score = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)
            # Prefer longer loops a little: their repeat is heard less.
            score += 0.02 * (e - s) / rate
            if best is None or score > best[0]:
                best = (score, int(s), int(e))
    return (best[1], best[2]) if best else None


def crossfade_loop(audio, loop, rate):
    """Blends the end of the loop into what comes before its start, so the
    jump back is seamless. The note ends at the loop's end. The fade is
    linear: the loop points were chosen to match, and a power-keeping fade
    of two alike signals would swell by up to half again."""
    start, end = loop
    fade = min(int(0.12 * rate), (end - start) // 2, start)
    out = audio[:end].copy()
    if fade > 16:
        rise = np.linspace(0.0, 1.0, fade)
        fall = 1.0 - rise
        out[end - fade:end] = audio[end - fade:end] * fall + audio[start - fade:start] * rise
    return out


def build(args):
    regions = folder_regions(args.sfz) if os.path.isdir(args.sfz) else parse_sfz(args.sfz)
    if args.root_offset:
        for region in regions:
            region["pitch_keycenter"] = str(region_root(region) + args.root_offset)
    picked = pick_regions(regions, args.range[0], args.range[1], args.every, args.layers)
    zones = []
    for root, layer, count, region in picked:
        audio, loop = load_audio(region, args.rate)
        audio, loop = trim_start(audio, loop, args.rate)
        if loop and loop[1] > int(args.seconds * args.rate):
            loop = None
        if loop is None and not args.no_loop:
            loop = find_loop(audio, args.rate, args.seconds)
        if loop:
            audio = crossfade_loop(audio, loop, args.rate)
        else:
            audio = audio[: int(args.seconds * args.rate)].copy()
            fade = min(len(audio), int(0.02 * args.rate))
            audio[len(audio) - fade:] *= np.linspace(1.0, 0.0, fade)
        velocity = round(127 * (layer + 1) / count)
        zones.append({"root": root, "layer": layer, "velocity": velocity, "audio": audio, "loop": loop, "name": os.path.basename(region["sample"])})
    # Each layer's notes split the range between them at the midpoints.
    for layer in sorted({z["layer"] for z in zones}):
        mine = sorted((z for z in zones if z["layer"] == layer), key=lambda z: z["root"])
        for i, zone in enumerate(mine):
            zone["low"] = min(args.range[0], zone["root"]) if i == 0 else (mine[i - 1]["root"] + zone["root"]) // 2 + 1
            zone["high"] = max(args.range[1], zone["root"]) if i == len(mine) - 1 else (zone["root"] + mine[i + 1]["root"]) // 2
    # In some string libraries p and f are over 25 dB apart. Keep the
    # change of colour at the layer boundary but let the player's velocity
    # curve shape most of the crescendo. Measure the held part after attack.
    if args.bowed:
        for zone in zones:
            audio = zone["audio"]
            sustain = audio[min(len(audio) // 3, args.rate // 3):]
            rms = np.sqrt(np.mean(sustain ** 2))
            target = 0.14 * (0.65 + 0.35 * zone["velocity"] / 127)
            audio *= min(target / max(rms, 1e-6), 0.95 / max(np.max(np.abs(audio)), 1e-6))
    # One final level for the bank.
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
    write_bank(args.out, args.rate, np.concatenate(data), zones)
    seconds = at / args.rate
    size = os.path.getsize(args.out) / (1024 * 1024)
    print(f"Wrote {args.out}: {len(zones)} notes, {seconds:.1f} s of audio, {size:.1f} MB")
    for zone in sorted(zones, key=lambda z: (z["layer"], z["root"])):
        loop = f"loop {zone['loop'][0] / args.rate:.2f}-{zone['loop'][1] / args.rate:.2f} s" if zone["loop"] else "no loop"
        print(f"  {zone['root']:3d} ({zone['low']}-{zone['high']}) velocity {zone['velocity']:3d}  {zone['length'] / args.rate:.2f} s  {loop}  {zone['name']}")


def write_bank(path, rate, pcm, zones):
    """The bank: a mono 16-bit WAV with a qzon chunk (see MusicSamples.dk)."""
    data = pcm.tobytes()
    table = struct.pack("<i", len(zones))
    for zone in zones:
        loop_start, loop_end = zone["loop"] if zone["loop"] else (0, 0)
        table += struct.pack("<8i", zone["root"], zone["low"], zone["high"], zone["velocity"], zone["start"], zone["length"], loop_start, loop_end)
    fmt = struct.pack("<HHIIHH", 1, 1, rate, rate * 2, 2, 16)
    body = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt
    body += b"data" + struct.pack("<I", len(data)) + data + (b"\0" if len(data) % 2 else b"")
    body += b"qzon" + struct.pack("<I", len(table)) + table
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", len(body)) + body)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("sfz", help="the library's SFZ file for the articulation to use, usually its sustain, or a folder of WAVs named by note")
    parser.add_argument("out", help="the bank to write, named after the instrument: Violin.wav, Viola.wav, Cello.wav")
    parser.add_argument("--range", nargs=2, type=int, default=[36, 100], metavar=("LOW", "HIGH"), help="MIDI notes the game plays (violin 55 100, viola 48 88, cello 36 76)")
    parser.add_argument("--every", type=int, default=3, help="semitones between kept recordings (default 3)")
    parser.add_argument("--layers", type=int, default=3, help="dynamic layers to keep (default 3)")
    parser.add_argument("--seconds", type=float, default=4.0, help="longest recording kept (default 4)")
    parser.add_argument("--rate", type=int, default=32000, help="the bank's sample rate (default 32000)")
    parser.add_argument("--no-loop", action="store_true", help="play every note once to its end, as for pizzicato")
    parser.add_argument("--root-offset", type=int, default=0, help="correct the source note labels in semitones before range selection")
    parser.add_argument("--bowed", action="store_true", help="balance sustained strings across pitches and dynamics")
    args = parser.parse_args()
    if args.layers < 1 or args.every < 1 or args.range[0] > args.range[1]:
        parser.error("--layers and --every must be at least 1, and --range low to high")
    build(args)


if __name__ == "__main__":
    main()
