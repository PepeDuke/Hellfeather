"""Orra's Crossing — The Feather Hearth Plaza voxel models.

Builds modular 0.0625-unit fine-voxel recipes for the central hub plaza:
  - CrossingHearth:         stepped circular stone plinth, 4 buttresses, rune reliefs,
                            iron/bronze fire ring with blue-white spirit embers (blue waypoint)
  - CrossingBrazierPillar:  carved stone balustrade pillar with warm-coal iron fire bowl
  - CrossingNewelPillar:    carved stone stair/rim post with recessed brass-trimmed panel
  - CrossingBanner:         tall timber standard with white-raven navy pennant & hanging lantern
  - CrossingRavenPerch:     right-rim ravenkeeper perch frame, perched raven, lantern & crates
  - CrossingBench:          heavy oak plaza bench with iron tie-bar
  - CrossingCratePile:      supply crates, folded linen bundles, and gathered feather bales

Usage:
    python Tools/Models/crossing.py                     build all plaza models
    python Tools/Models/crossing.py --preview           build + render PNG previews
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buildings  # noqa: E402
from kit import (BRASS, BURLAP, CANDLE, CANVAS, CHERRY, CHERRY_BARK, PITCH, CANVAS_OILED, CLOTH_PALE, DYE_BLUE, DYE_RED, EMBER, FRAME, GLOW, IRON, IVY, LEATHER,  # noqa: E402
                 MORTAR, MOSS, NAVY, PAPER, QUILL_ASH, QUILL_BLACK, RAVEN_LIT, ROPE, SHINGLE, SILVER,
                 SOOT, SPIRIT, STONE, TIN, WOOD, WOOD_DARK, WOOD_LIT, Model, color, hash2, perch, pick,
                 planks, raven, shingles, stone_courses)
from house import Gable, barrel, chimney, door, lantern, stone_block, timber_block, window  # noqa: E402

ARCANE_VIOLET = color('arcane violet', (218, 192, 255), (156, 114, 244), (94, 66, 174))


def _paint_feather_emblem(m, cx, cy, z0, z1, scale=1.0, color_idx=CLOTH_PALE[0]):
    """Paints a sleek slanted pale Dry Feather quill onto tavern banners and signs."""
    dx = (m.x - cx) / scale
    dy = (m.y - cy) / scale
    zband = (m.z >= z0) & (m.z <= z1)
    # Diagonal axis along the quill shaft (tilted ~22 deg like the concept art's feather banner).
    s = dx * 0.36 + dy * 0.93
    t = -dx * 0.93 + dy * 0.36
    shaft = (np.abs(t) <= 0.65) & (s >= -8.8) & (s <= 7.8)
    vane_w = np.where((s >= -4.8) & (s <= 7.6), 3.4 * np.sin(np.clip((s + 4.8) / 12.4, 0.0, 1.0) * math.pi), 0.0)
    # Crisp barb notch cutouts along the vane edge so it unmistakably reads as a feather!
    notch = (np.abs(t) > vane_w * 0.52) & ((np.abs(s - 1.2) < 0.75) | (np.abs(s + 2.2) < 0.75))
    vane = (np.abs(t) <= vane_w) & ~notch
    emblem = zband & (shaft | vane)
    m.fill(emblem & (m.grid >= 0), color_idx)


def _paint_moth_emblem(m, cx, cy, z0, z1, scale=1.0, color_idx=CLOTH_PALE[0]):
    """Paints a crisp spread-winged Ferry Moth silhouette onto a banner, lantern, or cloth."""
    dx = (m.x - cx) / scale
    dy = (m.y - cy) / scale
    adx = np.abs(dx)
    zband = (m.z >= z0) & (m.z <= z1)
    # Slender upright thorax & tapered abdomen.
    body = (adx <= 1.15) & (dy >= -5.2) & (dy <= 3.0)
    # Twin feathery curved antennae rising from the head.
    ant_curve = 0.9 + np.maximum(0.0, dy - 2.6) * 0.95
    antennae = (dy >= 2.8) & (dy <= 5.4) & (np.abs(adx - ant_curve) <= 0.7)
    # Wide sweeping upper forewings angling UP & OUT to pointed tips with a clear waist notch below.
    fore_top = 1.2 + adx * 0.42 - np.maximum(0.0, adx - 7.5) * 0.85
    fore_bot = -0.3 + adx * 0.14
    forewings = (adx >= 1.3) & (adx <= 9.6) & (dy <= fore_top) & (dy >= fore_bot)
    # Distinct smaller scalloped lower hindwings separated from forewings by a crisp waist notch.
    hind_top = -0.9 - adx * 0.10
    hind_bot = -4.6 + np.maximum(0.0, adx - 2.2) * 0.65
    hindwings = (adx >= 1.3) & (adx <= 6.0) & (dy <= hind_top) & (dy >= hind_bot)
    emblem = zband & (body | antennae | forewings | hindwings)
    m.fill(emblem & (m.grid >= 0), color_idx)


def _paint_raven_emblem(m, cx, cy, z0, z1, scale=1.0, color=CLOTH_PALE[0]):
    """Paints a crisp heraldic soaring raven with upswept V-wings onto a banner face."""
    dx = (m.x - cx) / scale
    dy = (m.y - cy) / scale
    adx = np.abs(dx)
    zband = (m.z >= z0) & (m.z <= z1)
    # Slender upright body & head.
    body = (adx <= 1.1) & (dy >= -4.8) & (dy <= 3.6)
    head = (adx <= 1.4) & (dy >= 3.2) & (dy <= 5.6)
    # Flared tail fan at the bottom.
    tail = (dy >= -8.8) & (dy < -4.2) & (adx <= 1.0 + (-4.2 - dy) * 0.62)
    # Swept V-wings angling sharply upward and outward like the concept sheet's raven.
    wing_top = 0.6 + adx * 0.95 - (adx ** 2) * 0.03
    wing_bot = -2.2 + adx * 0.62
    feather_gap = (adx > 4.5) & ((np.floor(adx * 1.1) % 2) == 0) & (dy < wing_bot + 1.1)
    wings = (adx >= 1.2) & (adx <= 9.4) & (dy <= wing_top) & (dy >= wing_bot) & ~feather_gap
    emblem = zband & (body | head | tail | wings)
    m.fill(emblem & (m.grid >= 0), color)


def crossing_hearth():
    """The Blue Fire Feather Hearth Waypoint centerpiece (~3.5 x 1.6 x 3.5 m).

    Stepped circular stone plinth with 4 diagonal buttresses, carved bronze-trimmed
    rune tablets, ornate iron & brass fire basket, and pale-blue spirit embers
    waiting for HellfeatherWaypoints' blue flame plume."""
    m = Model(58, 28, 58)
    cx, cz = 28.5, 28.5
    dx, dz = m.x - cx, m.z - cz
    dist = np.hypot(dx, dz)
    theta = np.arctan2(dz, dx)
    yf = m.y.astype(float)

    # Lower circular stone step (y = 0..6, r = 24) and upper drum (y = 6..15, r = 19.5).
    along = (theta + math.pi) * 20.0
    scol, mortar, (row, col) = stone_courses(along, yf, course=3, block=6, seed=410)
    jitter = (hash2(row, col, 411) - 0.5) * 0.7

    lower_r = np.where(yf < 5, 23.5 + jitter * 0.5, 24.0)
    lower = (yf >= 0) & (yf < 6) & (dist <= lower_r)
    lower_col = np.where(yf == 5, STONE[3], scol)
    moss = (yf < 3) & (hash2(np.floor(along).astype(int), m.y, 412) < 0.22)
    lower_col = np.where(moss, pick(MOSS, hash2(m.x, m.z, 413)), lower_col)
    m.fill(lower, lower_col)

    upper_r = np.where(yf < 14, 18.8 + jitter * 0.45, 19.6)
    upper = (yf >= 6) & (yf < 15) & (dist <= upper_r)
    upper_col = np.where((yf == 14) | (yf == 6), STONE[3], scol)
    m.fill(upper, upper_col)

    # Four diagonal carved stone buttress piers (45, 135, 225, 315 deg) clasping the plinth.
    for k, deg in enumerate((45, 135, 225, 315)):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        # Local coordinates along and across the buttress ray.
        u = dx * ca + dz * sa
        v = -dx * sa + dz * ca
        reach = np.where(yf < 6, 26.8, np.where(yf < 12, 23.8 - (yf - 6) * 0.45, 20.8 - (yf - 12) * 0.6))
        pier = (yf >= 0) & (yf < 16) & (u >= 15.0) & (u <= reach) & (np.abs(v) <= 3.6)
        pcol = stone_courses(v * 2.0 + k * 7, yf, course=3, block=5, seed=420 + k)[0]
        trim = (np.abs(v) >= 2.8) & (np.abs(v) <= 3.4) & (yf >= 2) & (yf < 14) & (u > reach - 1.4)
        cap = (yf == 15) | ((yf == 11) & (u > 21.0)) | ((yf == 5) & (u > 24.0))
        m.fill(pier, np.where(cap, STONE[3], np.where(trim, BRASS[1], pcol)))

    # Four cardinal recessed brass rune tablets on the upper drum (N, S, E, W).
    for k, deg in enumerate((0, 90, 180, 270)):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        u = dx * ca + dz * sa
        v = -dx * sa + dz * ca
        tablet = (yf >= 7) & (yf < 14) & (u >= 17.5) & (u <= 20.2) & (np.abs(v) <= 4.2)
        border = tablet & ((np.abs(v) >= 3.2) | (yf == 7) | (yf == 13))
        rune_v = tablet & (np.abs(v) <= 0.7) & (yf >= 8) & (yf <= 12)
        rune_eye = tablet & (np.abs(v) <= 2.4) & (np.abs(yf - 10.0) <= 1.2) & ((np.abs(v) + np.abs(yf - 10.0)) >= 1.6)
        m.fill(tablet, np.where(border, BRASS[1], np.where(rune_v | rune_eye, BRASS[0], STONE[2])))

    # Ornate iron & brass fire basket ring atop the plinth (y = 15..23).
    bowl_r = 14.5 + (yf - 15.0) * 0.42
    ring = (yf >= 15) & (yf < 23) & (dist <= bowl_r) & (dist >= bowl_r - 2.2)
    bars = (np.abs(np.sin(theta * 8.0)) < 0.72) | (yf == 15) | (yf == 16) | (yf == 21) | (yf == 22)
    brass_band = (yf == 16) | (yf == 22)
    rivets = (yf == 21) & (np.abs(np.sin(theta * 8.0 + 0.5)) < 0.18)
    m.fill(ring & bars, np.where(brass_band, BRASS[0], np.where(rivets, BRASS[1], IRON[0])))
    # Pale blue spirit glow peeking through the iron lattice bars!
    m.fill(ring & ~bars, pick(SPIRIT, hash2(m.x, m.y + m.z, 430) * 0.7 + 0.15))

    # Inner hearth floor & heaped charred black quills burning with BLUE spirit embers.
    m.fill((yf >= 15) & (yf < 17) & (dist < bowl_r - 1.8), SPIRIT[2])
    mound_top = 19.5 + 3.8 * np.clip(1.0 - (dist / 13.5) ** 2, 0.0, 1.0) + (hash2(m.x // 2, m.z // 2, 431) - 0.5) * 1.8
    mound = (yf >= 17) & (dist < bowl_r - 1.6) & (yf < mound_top)
    core_glow = (dist < 7.5) | (hash2(m.x, m.y * 5 + m.z, 432) < 0.34)
    ember_col = np.where(dist < 4.5, SPIRIT[0], np.where(dist < 9.0, SPIRIT[1], SPIRIT[2]))
    m.fill(mound, np.where(core_glow, ember_col, pick(QUILL_BLACK, hash2(m.x // 2, m.z // 2, 433))))

    # Subtle glowing blue ash flecks & half-burnt black quills radiating out of the basket.
    for k in range(12):
        a = k * (math.tau / 12.0) + 0.2
        r0 = 6.0 + (k % 3) * 2.2
        m.beam((cx + math.cos(a) * r0, 19.5, cz + math.sin(a) * r0),
               (cx + math.cos(a) * (r0 + 5.5), 22.8 + (k % 2), cz + math.sin(a) * (r0 + 5.5)),
               1, [QUILL_BLACK[0], SPIRIT[1]])
    return m


def crossing_brazier_pillar():
    """Carved stone balustrade pillar topped with a warm-coal wrought-iron fire bowl.
    HellfeatherFires attaches live orange flames and warm point light to this bowl."""
    m = Model(24, 38, 24)
    cx, cz = 11.5, 11.5
    yf = m.y.astype(float)

    # Stepped plinth base (y = 0..5).
    stone_block(m, 3, 21, 0, 5, 3, 21, course=3, block=6, seed=440, moss_below=3)
    # Main carved square pillar shaft (y = 5..23).
    stone_block(m, 5, 19, 5, 23, 5, 19, course=4, block=6, seed=441, moss_below=2)
    # Recessed brass-lined panels on all 4 vertical faces.
    for x0, x1, z0, z1 in ((8, 16, 5, 6), (8, 16, 18, 19), (5, 6, 8, 16), (18, 19, 8, 16)):
        m.fill(m.box(x0, 8, z0, x1, 20, z1), STONE[2])
        m.fill(m.box(x0, 9, z0, x1, 19, z1) & ((m.y == 9) | (m.y == 18)), BRASS[1])
    # Moulded stone capstone (y = 23..26).
    m.fill(m.box(3, 23, 3, 21, 26, 21), STONE[3])
    m.fill(m.box(4, 23, 4, 20, 24, 20), MORTAR[0])

    # Wrought-iron bowl & glowing orange coals (y = 26..36).
    dist = np.hypot(m.x - cx, m.z - cz)
    # Pedestal foot.
    m.fill((yf >= 26) & (yf < 29) & (dist <= 4.2), IRON[0])
    # Flared iron bowl.
    br = 4.6 + (yf - 28.0) * 0.72
    bowl = (yf >= 28) & (yf < 35) & (dist <= br) & (dist >= br - 1.6)
    m.fill(bowl, np.where(yf == 34, BRASS[0], IRON[1]))
    # Warm glowing embers heaped to y = 36.
    coals = (yf >= 29) & (dist < br - 1.2) & (yf < 35.5 - (dist / 9.5) ** 2 * 1.5)
    m.fill(coals, np.where(dist < 3.6, EMBER[0], pick(EMBER, hash2(m.x, m.y + m.z, 442))))
    return m


def crossing_newel_pillar():
    """Carved square stone rim/stair newel pillar without a fire bowl."""
    m = Model(20, 28, 20)
    stone_block(m, 2, 18, 0, 5, 2, 18, course=3, block=5, seed=450, moss_below=3)
    stone_block(m, 4, 16, 5, 22, 4, 16, course=4, block=5, seed=451, moss_below=2)
    for x0, x1, z0, z1 in ((7, 13, 4, 5), (7, 13, 15, 16), (4, 5, 7, 13), (15, 16, 7, 13)):
        m.fill(m.box(x0, 8, z0, x1, 19, z1), STONE[2])
        m.fill(m.box(x0, 13, z0, x1, 14, z1), BRASS[1])
    m.fill(m.box(2, 22, 2, 18, 25, 18), STONE[3])
    m.fill(m.box(5, 25, 5, 15, 27, 15), STONE[0])
    return m


def crossing_banner():
    """Tall dark-timber raven banner standard with hanging brass lantern & perched socket."""
    m = Model(38, 86, 22)
    px, pz = 18, 10
    # Heavy stone & iron post socket at base.
    stone_block(m, px - 5, px + 6, 0, 9, pz - 5, pz + 6, course=3, block=5, seed=460, moss_below=3)
    m.fill(m.box(px - 4, 9, pz - 4, px + 5, 11, pz + 5), IRON[0])

    # Tall weathered timber shaft (y = 8..82) with iron bands & spear finial.
    m.beam((px, 8, pz), (px, 80, pz), 3, [WOOD_DARK[0], WOOD[2]])
    for by in (16, 36, 56, 69):
        m.fill(m.box(px - 2, by, pz - 2, px + 3, by + 2, pz + 3), IRON[1])
    m.beam((px, 80, pz), (px, 85, pz), 1, [IRON[1], BRASS[0]])

    # Horizontal crossbar (x = 4..34, y = 69) with diagonal braces.
    m.beam((5, 70, pz), (33, 70, pz), 2, [WOOD_DARK[0], WOOD[1]])
    m.fill(m.box(4, 69, pz - 1, 6, 72, pz + 2), BRASS[0])
    m.fill(m.box(32, 69, pz - 1, 34, 72, pz + 2), BRASS[0])
    m.beam((px, 62, pz), (px - 7, 69, pz), 2, [WOOD_DARK[1]])
    m.beam((px, 62, pz), (px + 7, 69, pz), 2, [WOOD_DARK[1]])

    # Slate-blue/navy weathered pennant hanging cleanly in front of the post (x = 8..28, y = 26..68, facing +Z).
    yf = m.y.astype(float)
    wave_z = pz + 2.6 + np.sin((68.0 - yf) * 0.14) * 0.9
    # Tapered ragged bottom hem.
    hem_y = 26.0 + np.abs(m.x - px) * 0.45 + hash2(m.x, 0, 461) * 4.0
    cloth = (m.x >= 8) & (m.x <= 28) & (yf <= 67) & (yf >= hem_y) & (np.abs(m.z - wave_z) <= 0.9)
    shades = pick(NAVY, hash2(m.x // 2, m.y // 3, 462))
    border = cloth & ((m.x == 8) | (m.x == 28) | (m.y == 67))
    m.fill(cloth, np.where(border, BRASS[1], shades))

    # Iron hanging loops attaching cloth to crossbar.
    for rx in (10, 14, 18, 22, 26):
        m.fill(m.box(rx, 67, pz, rx + 1, 70, pz + 4), IRON[1])

    # Crisp white soaring raven emblem on the cloth!
    _paint_raven_emblem(m, px, 48.0, pz + 1, pz + 5, scale=0.85, color=CLOTH_PALE[0])

    # Hanging warm iron lantern suspended on the right outer arm (x = 31).
    m.beam((31, 69, pz), (31, 60, pz), 1, [IRON[0]])
    lantern(m, 31, 52, pz)

    # Mark live raven perches on the top bar!
    perch(m, (10, 72, pz))
    perch(m, (27, 72, pz))
    return m


# Pixel bitmap font (height 9, width 4..7) for crisp Roman numerals I..VI on Act banners.
_NUMERAL_GLYPHS = {
    'I': [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "11111",
    ],
    'V': [
        "1100011",
        "0100010",
        "0100010",
        "0110110",
        "0010100",
        "0010100",
        "0011100",
        "0001000",
        "0001000",
    ],
}


def _paint_roman_numeral(m, text, cx, top_y, z0, z1, color=BRASS[0]):
    """Stamps bold Roman numerals (I..VI) centered at (cx, top_y..top_y-8) onto banner cloth."""
    glyphs = [_NUMERAL_GLYPHS[ch] for ch in text]
    gap = 1
    total_w = sum(len(g[0]) for g in glyphs) + gap * (len(glyphs) - 1)
    start_x = int(round(cx - total_w / 2.0))
    cur_x = start_x
    for g in glyphs:
        h = len(g)
        w = len(g[0])
        for ry in range(h):
            row_str = g[ry]
            yy = top_y - ry
            for rx in range(w):
                if row_str[rx] == '1':
                    xx = cur_x + rx
                    mask = (m.x == xx) & (m.y == yy) & (m.z >= z0) & (m.z <= z1) & (m.grid >= 0)
                    m.fill(mask, color)
        cur_x += w + gap


def _paint_act_icon(m, act, cx, cy, z0, z1):
    """Paints the signature Act I..VI emblem cleanly beneath the Roman numeral."""
    dx = m.x - cx
    dy = m.y - cy
    adx = np.abs(dx)
    zband = (m.z >= z0) & (m.z <= z1) & (m.grid >= 0)

    if act == 1:
        # Act I: Slanted Raven Feather Quill.
        s = (dx + dy) * 0.7071
        t = (dy - dx) * 0.7071
        quill = (np.abs(t) <= 0.75) & (s >= -9.0) & (s <= 8.5)
        vane_w = np.clip(3.8 * np.sin(np.clip((s + 4.5) / 13.0, 0.0, 1.0) * math.pi), 0.0, 4.0)
        notch = ((np.floor(s) % 3) == 0) & (np.abs(t) > vane_w - 1.2)
        vane = (s >= -4.2) & (s <= 8.2) & (np.abs(t) <= vane_w) & ~notch
        m.fill(zband & (quill | vane), CLOTH_PALE[0])
        m.fill(zband & quill, SILVER[2])
    elif act == 2:
        # Act II: Pilgrim Lantern with warm amber flame core.
        frame = (
            ((adx <= 4.2) & ((np.abs(dy - 5.0) <= 0.9) | (np.abs(dy + 6.0) <= 0.9)))
            | ((adx <= 2.2) & (dy >= 6.0) & (dy <= 8.0))
            | ((np.abs(adx - 3.6) <= 0.85) & (dy >= -6.0) & (dy <= 5.0))
            | ((adx <= 0.7) & (dy >= -5.5) & (dy <= 4.5))
        )
        glow_core = (adx <= 2.2) & (dy >= -3.8) & (dy <= 3.0)
        m.fill(zband & glow_core, GLOW[0])
        m.fill(zband & frame, CLOTH_PALE[0])
    elif act == 3:
        # Act III: River Anchor.
        ring = (np.abs(np.hypot(dx, dy - 6.8) - 2.0) <= 0.85)
        shaft = (adx <= 0.95) & (dy >= -7.0) & (dy <= 5.2)
        cross = (adx <= 5.0) & (np.abs(dy - 3.0) <= 0.85)
        arc_r = np.hypot(dx, dy + 1.2)
        fluke = (dy <= -1.2) & (arc_r >= 5.2) & (arc_r <= 7.0) & (adx <= 6.8)
        tips = (np.abs(adx - 6.2) <= 1.4) & (dy >= -3.0) & (dy <= -0.5)
        m.fill(zband & (ring | shaft | cross | fluke | tips), CLOTH_PALE[0])
    elif act == 4:
        # Act IV: Crossed Mountain Picks.
        diag1 = (np.abs(dx - dy) <= 1.05) & (adx <= 6.5) & (np.abs(dy) <= 6.5)
        diag2 = (np.abs(dx + dy) <= 1.05) & (adx <= 6.5) & (np.abs(dy) <= 6.5)
        head1 = (dy >= 2.2) & (np.abs((dx + dy) - 8.2) <= 1.35) & (dx >= -1.5) & (dx <= 7.5)
        head2 = (dy >= 2.2) & (np.abs((-dx + dy) - 8.2) <= 1.35) & (dx <= 1.5) & (dx >= -7.5)
        m.fill(zband & (diag1 | diag2 | head1 | head2), CLOTH_PALE[0])
    elif act == 5:
        # Act V: Twin Brass Bells (Bellhaven).
        for bx in (-3.6, 3.6):
            bdx = np.abs(m.x - (cx + bx))
            bell_w = np.where(dy > 2.0, 2.2 - (dy - 2.0) * 0.4, 2.2 + (2.0 - dy) * 0.35)
            body = (dy >= -4.5) & (dy <= 5.2) & (bdx <= bell_w)
            rim = (dy >= -5.5) & (dy < -4.2) & (bdx <= 3.6)
            clapper = (dy >= -7.0) & (dy < -5.2) & (bdx <= 1.0)
            m.fill(zband & (body | rim | clapper), CLOTH_PALE[0])
        yoke = (adx <= 5.0) & (dy >= 5.2) & (dy <= 6.8)
        m.fill(zband & yoke, BRASS[0])
    else:
        # Act VI: Cracked Egg / Seal Ring with pale-blue fracture.
        er = np.hypot(dx / 5.4, dy / 7.0)
        shell = (er <= 1.0) & (er >= 0.72)
        crack = (np.abs(dx - np.sin(dy * 0.75) * 1.4) <= 0.85) & (dy >= -6.2) & (dy <= 6.2)
        m.fill(zband & shell, CLOTH_PALE[1])
        m.fill(zband & crack, SPIRIT[0])


def crossing_act_banner(act):
    """Tall dark-timber Act I..VI standard for The Chalk Yard.
    Displays bold golden Roman numeral (I..VI) above the matching crisp white Act icon."""
    numerals = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI'}
    m = Model(40, 88, 22)
    px, pz = 20, 10
    # Heavy stone & iron post socket at base.
    stone_block(m, px - 5, px + 6, 0, 9, pz - 5, pz + 6, course=3, block=5, seed=500 + act, moss_below=3)
    m.fill(m.box(px - 4, 9, pz - 4, px + 5, 11, pz + 5), IRON[0])

    # Tall timber shaft (y = 8..82) with iron bands & brass spear finial.
    m.beam((px, 8, pz), (px, 82, pz), 3, [WOOD_DARK[0], WOOD[2]])
    for by in (16, 36, 56, 71):
        m.fill(m.box(px - 2, by, pz - 2, px + 3, by + 2, pz + 3), IRON[1])
    m.beam((px, 82, pz), (px, 87, pz), 1, [IRON[1], BRASS[0]])

    # Horizontal crossbar (x = 4..36, y = 72) with brass finials & braces.
    m.beam((5, 72, pz), (35, 72, pz), 2, [WOOD_DARK[0], WOOD[1]])
    m.fill(m.box(4, 71, pz - 1, 6, 74, pz + 2), BRASS[0])
    m.fill(m.box(34, 71, pz - 1, 36, 74, pz + 2), BRASS[0])
    m.beam((px, 64, pz), (px - 7, 71, pz), 2, [WOOD_DARK[1]])
    m.beam((px, 64, pz), (px + 7, 71, pz), 2, [WOOD_DARK[1]])

    # Broad slate-navy weathered pennant (x = 7..33, y = 22..70) hanging cleanly in front of post.
    yf = m.y.astype(float)
    wave_z = pz + 2.6 + np.sin((70.0 - yf) * 0.12) * 0.7
    # Pointed/swallowtail tattered bottom hem like the concept sheet's banners.
    hem_y = 22.0 + np.abs(m.x - px) * 0.42 + hash2(m.x, act, 510) * 3.0
    cloth = (m.x >= 7) & (m.x <= 33) & (yf <= 69) & (yf >= hem_y) & (np.abs(m.z - wave_z) <= 0.9)
    shades = pick(NAVY, hash2(m.x // 2, m.y // 3, 520 + act))
    border = cloth & ((m.x == 7) | (m.x == 33) | (m.y == 69) | (m.y == 54))
    m.fill(cloth, np.where(border, BRASS[1], shades))

    # Iron hanging loops attaching banner to crossbar.
    for rx in (9, 14, 20, 26, 31):
        m.fill(m.box(rx, 69, pz, rx + 1, 72, pz + 4), IRON[1])

    # Top header strip: bold golden-cream Roman numeral (I..VI)!
    _paint_roman_numeral(m, numerals[act], float(px), 66, pz + 1, pz + 5, color=CLOTH_PALE[0])
    # Main emblem field: crisp Act icon right beneath the divider bar!
    _paint_act_icon(m, act, float(px), 41.0, pz + 1, pz + 5)

    perch(m, (10, 74, pz))
    perch(m, (30, 74, pz))
    return m


def crossing_circle_glow():
    """Luminous pale-cyan & silver Orran chalk glow ring (~3.5 x 0.25 x 3.5 m).
    Shown flush above an active Chalk Yard Group Circle alongside its DDGI point light."""
    m = Model(58, 5, 58)
    cx, cz = 28.5, 28.5
    dx, dz = m.x - cx, m.z - cz
    dist = np.hypot(dx, dz)
    theta = np.arctan2(dz, dx)

    # Outer crisp luminous ring (radius 25.5..27.5 voxels = ~1.6..1.72 m).
    outer = (m.y == 0) & (dist >= 24.8) & (dist <= 27.6)
    # Inner bright white-cyan core ring (radius 19.8..21.4 voxels = ~1.24..1.34 m).
    inner = (m.y == 0) & (dist >= 19.6) & (dist <= 21.5)
    # Cardinal diamond rune notches pointing N/S/E/W + pulsing vertical shimmer pips.
    cardinal = (m.y <= 1) & (dist >= 23.0) & (dist <= 28.4) & ((np.abs(dx) <= 1.6) | (np.abs(dz) <= 1.6))
    pips = (m.y == 1) & (dist >= 25.4) & (dist <= 27.0) & (np.abs(np.sin(theta * 12.0)) > 0.88)

    m.fill(outer, np.where(dist > 26.6, SPIRIT[1], SPIRIT[0]))
    m.fill(inner, SPIRIT[0])
    m.fill(cardinal, SILVER[2])
    m.fill(pips, SPIRIT[0])
    return m


def crossing_arena_glow():
    """The glow of the yard's big battle royale circle, 7.4 units across."""
    m = Model(120, 5, 120)
    dx, dz = m.x - 59.5, m.z - 59.5
    dist = np.hypot(dx, dz)
    theta = np.arctan2(dz, dx)
    flat = m.y == 0
    outer = flat & (dist >= 54.0) & (dist <= 58.4)
    m.fill(outer, np.where(dist > 56.6, SPIRIT[1], SPIRIT[0]))
    m.fill(flat & (dist >= 48.0) & (dist <= 50.4), SPIRIT[0])
    # The closing ring, in eight arcs.
    m.fill(flat & (dist >= 41.0) & (dist <= 43.0) & (np.abs(np.sin(theta * 4.0)) > 0.35), SPIRIT[1])
    m.fill((m.y <= 1) & (dist >= 52.0) & (dist <= 59.5) & ((np.abs(dx) <= 2.6) | (np.abs(dz) <= 2.6)), SILVER[2])
    m.fill((m.y == 1) & (dist >= 55.4) & (dist <= 57.2) & (np.abs(np.sin(theta * 24.0)) > 0.88), SPIRIT[0])
    return m


# --- District 3: The Weavers' Arcade ---

def _arcade_pillar(m, cx, cz, top_y, seed=600, has_lantern=True, lantern_dx=0, lantern_dz=5):
    """Carved stone pedestal + heavy dark-timber arcade column with iron collar & optional lantern."""
    stone_block(m, cx - 5, cx + 6, 0, 14, cz - 5, cz + 6, course=4, block=5, seed=seed, moss_below=3)
    m.fill(m.box(cx - 6, 13, cz - 6, cx + 7, 15, cz + 7), STONE[3])
    m.fill(m.box(cx - 3, 15, cz - 3, cx + 4, top_y, cz + 4),
           planks(m.x + m.z, m.y, width=3, seed=seed + 1, shades=WOOD_DARK))
    for by in (20, top_y - 6):
        m.fill(m.box(cx - 4, by, cz - 4, cx + 5, by + 2, cz + 5), IRON[1])
    if has_lantern:
        lx, lz = cx + lantern_dx, cz + lantern_dz
        m.beam((cx, top_y - 10, cz), (lx, top_y - 10, lz), 2, [IRON[0]])
        m.beam((lx, top_y - 10, lz), (lx, top_y - 16, lz), 1, [IRON[0]])
        lantern(m, lx, top_y - 24, lz)


def _arcade_slate_roof(m, x0, x1, z_back, z_front, eave_y, ridge_y, gable_cx=None, gable_half=0, seed=610):
    """Sweeping slate-blue shingle pitched roof with optional front cross-gable dormer."""
    yf = m.y.astype(float)
    z_mid = (z_back + z_front) * 0.5
    half_d = (z_front - z_back) * 0.5
    # Gentle concave medieval sweep from ridge down to front and back eaves.
    t = np.clip(np.abs(m.z - z_mid) / half_d, 0.0, 1.0)
    roof_y = ridge_y - (ridge_y - eave_y) * (t ** 1.18)

    in_x = (m.x >= x0) & (m.x <= x1)
    in_z = (m.z >= z_back) & (m.z <= z_front)
    shell = in_x & in_z & (yf >= roof_y - 2.6) & (yf <= roof_y + 0.8)

    # Blue-slate tinted shingles matching the Weavers' Arcade concept sheet.
    row = np.floor(t * 14.0).astype(int)
    col = np.floor((m.x + (row % 2) * 2.5) / 5.0).astype(int)
    slate_shades = [DYE_BLUE[0], DYE_BLUE[1], NAVY[2], SHINGLE[0], DYE_BLUE[2]]
    scol = pick(slate_shades, hash2(row, col, seed))
    edge = (t * 14.0 - row) < 0.28
    scol = np.where(edge, SHINGLE[3], scol)
    m.fill(shell, scol)

    # Carved ridge timber beam + iron cresting along the top spine.
    ridge_mask = in_x & (np.abs(m.z - z_mid) <= 1.8) & (m.y >= int(ridge_y) - 1) & (m.y <= int(ridge_y) + 2)
    m.fill(ridge_mask, np.where(m.y == int(ridge_y) + 2, BRASS[1], WOOD_DARK[0]))
    # Eave fascia beams front & back.
    m.fill(in_x & (m.z >= z_front - 2) & (m.z <= z_front + 1) & (m.y >= eave_y - 2) & (m.y <= eave_y), WOOD_DARK[0])
    m.fill(in_x & (m.z >= z_back - 1) & (m.z <= z_back + 2) & (m.y >= eave_y - 2) & (m.y <= eave_y), WOOD_DARK[0])

    # Optional prominent front-facing triangular cross-gable dormer (as on all 3 bays!).
    if gable_cx is not None and gable_half > 0:
        gd = np.abs(m.x - gable_cx)
        gt = np.clip(gd / float(gable_half), 0.0, 1.0)
        gy_top = (ridge_y + 4.0) - (ridge_y + 4.0 - eave_y) * gt
        g_in = (gd <= gable_half + 1.5) & (m.z >= z_mid) & (m.z <= z_front + 4)
        g_roof = g_in & (yf >= gy_top - 2.4) & (yf <= gy_top + 1.0)
        grow = np.floor(gt * 9.0).astype(int)
        gcol = pick(slate_shades, hash2(grow, m.z // 4, seed + 5))
        m.fill(g_roof, gcol)
        # Front bargeboard timber framing + dark timber truss triangle underneath.
        barge = (gd <= gable_half + 1.5) & (m.z >= z_front + 2) & (m.z <= z_front + 4) & (yf >= gy_top - 3.2) & (yf <= gy_top + 0.5)
        m.fill(barge, WOOD[1])
        # Truss vertical king-post & struts on the open gable face.
        tymp = (gd <= gable_half - 2.0) & (m.z >= z_front) & (m.z <= z_front + 2) & (yf >= eave_y) & (yf < gy_top - 2.2)
        truss = tymp & ((gd <= 1.5) | (np.abs(yf - (eave_y + 4.0)) <= 1.0) | (np.abs(gd - (yf - eave_y) * 0.7) <= 1.2))
        m.fill(truss, WOOD_DARK[0])
        # Ridge finial atop gable peak.
        m.beam((gable_cx, ridge_y + 4, z_front + 3), (gable_cx, ridge_y + 11, z_front + 3), 2, [WOOD_DARK[0], BRASS[0]])
        perch(m, (gable_cx - 4, ridge_y + 5, z_front + 2))
        perch(m, (gable_cx + 4, ridge_y + 5, z_front + 2))


def _draped_valance(m, x0, x1, top_y, z, sag=7.0, seed=620):
    """Draped slate-navy cloth swag with brass trim hanging between two arcade pillars."""
    mid = (x0 + x1) * 0.5
    half = max(1.0, (x1 - x0) * 0.5)
    t = np.clip((m.x - mid) / half, -1.0, 1.0)
    bot_y = top_y - 3.5 - sag * (1.0 - t * t)
    swag = (m.x >= x0) & (m.x <= x1) & (m.y <= top_y) & (m.y >= bot_y) & (m.z >= z) & (m.z <= z + 1)
    shades = pick(NAVY, hash2(m.x // 2, m.y // 2, seed))
    hem = swag & (m.y <= bot_y + 1.2)
    m.fill(swag, np.where(hem, BRASS[0], shades))


def crossing_arcade_center():
    """Center Hero Bay of The Weavers' Arcade (~7.25 x 6.4 x 4.9 m).

    Open-front timber-and-stone gallery with sweeping purple-slate gable roof,
    large central navy Raven Banner crowning the gable, twin warm lanterns,
    and an open interior ready for the Rune Counter, Act II Lectern, Bookshelf & Corvin's Bench."""
    m = Model(118, 102, 78)
    eave_y, ridge_y = 56, 86
    z_back, z_front = 8, 66

    # Back stone wainscot + dark-timber panelled gallery wall (solid backdrop behind shelves).
    stone_block(m, 4, 114, 0, 16, z_back - 3, z_back + 3, course=4, block=7, seed=630, moss_below=3)
    m.fill(m.box(4, 16, z_back - 2, 114, eave_y, z_back + 2),
           planks(m.x, m.y, width=4, seed=631, shades=WOOD_DARK))
    # Heavy vertical timber posts along the back wall.
    for bx in (8, 58, 109):
        m.fill(m.box(bx - 3, 0, z_back - 3, bx + 4, eave_y + 2, z_back + 4), WOOD_DARK[0])

    # Two grand front arcade columns framing the wide open center entrance (with warm lanterns).
    _arcade_pillar(m, 10, z_front, eave_y + 1, seed=632, has_lantern=True, lantern_dx=0, lantern_dz=6)
    _arcade_pillar(m, 107, z_front, eave_y + 1, seed=633, has_lantern=True, lantern_dx=0, lantern_dz=6)

    # Overhead lintel beam + sweeping curved timber arch braces across the front bay.
    m.fill(m.box(4, eave_y - 4, z_front - 3, 114, eave_y + 1, z_front + 3), WOOD_DARK[0])
    m.beam((10, eave_y - 16, z_front), (28, eave_y - 3, z_front), 3, [WOOD[2], WOOD_DARK[0]])
    m.beam((107, eave_y - 16, z_front), (89, eave_y - 3, z_front), 3, [WOOD[2], WOOD_DARK[0]])
    # Tie beams spanning front-to-back overhead.
    for tx in (10, 107):
        m.beam((tx, eave_y - 3, z_back), (tx, eave_y - 3, z_front), 3, [WOOD_DARK[0]])

    # Sweeping blue-slate roof with grand central gable dormer!
    _arcade_slate_roof(m, 0, 117, z_back - 4, z_front + 4, eave_y, ridge_y, gable_cx=58, gable_half=34, seed=634)

    # Grand central Hero Navy Raven Banner hanging boldly from the central gable peak!
    yf = m.y.astype(float)
    bcx = 58.0
    bz = z_front + 6
    hem_y = 48.0 + np.abs(m.x - bcx) * 0.55
    banner = (m.x >= 44) & (m.x <= 72) & (yf <= 86) & (yf >= hem_y) & (m.z >= bz - 1) & (m.z <= bz + 1)
    bshades = pick(NAVY, hash2(m.x // 2, m.y // 3, 635))
    bborder = banner & ((m.x == 44) | (m.x == 72) | (m.y == 86) | (np.abs(yf - hem_y) <= 1.2))
    m.fill(banner, np.where(bborder, BRASS[0], bshades))
    # Prominent white soaring raven emblem on the center gable banner!
    _paint_raven_emblem(m, bcx, 69.0, bz - 1, bz + 2, scale=1.18, color=CLOTH_PALE[0])
    return m


def crossing_arcade_wing(side='left'):
    """Left (Loom Bay) or Right (Forge Bay) Wing of The Weavers' Arcade (~6.9 x 5.9 x 4.9 m).

    Open-front timber-and-stone bay with gabled blue-slate roof, draped purple valances,
    outer corner raven banner post with warm hanging lantern, and leafy corner ivy."""
    m = Model(112, 96, 78)
    eave_y, ridge_y = 56, 82
    z_back, z_front = 8, 66
    outer_x = 12 if side == 'left' else 99
    inner_x = 104 if side == 'left' else 7
    gable_cx = 46 if side == 'left' else 65

    # Back stone wainscot + dark-timber gallery wall.
    stone_block(m, 4, 108, 0, 16, z_back - 3, z_back + 3, course=4, block=7, seed=640 if side == 'left' else 650, moss_below=3)
    m.fill(m.box(4, 16, z_back - 2, 108, eave_y, z_back + 2),
           planks(m.x, m.y, width=4, seed=641 if side == 'left' else 651, shades=WOOD_DARK))
    # Low stone dwarf wall along the outer flank (open above so light pours in!).
    ox0, ox1 = (4, 12) if side == 'left' else (100, 108)
    stone_block(m, ox0, ox1, 0, 16, z_back, z_front, course=4, block=5, seed=642 if side == 'left' else 652, moss_below=4)
    # Outer flank timber posts + ivy shrub at the front-outer stone foot.
    m.fill(m.box(outer_x - 3, 0, z_back - 3, outer_x + 4, eave_y + 1, z_back + 4), WOOD_DARK[0])
    _arcade_pillar(m, outer_x, z_front, eave_y + 1, seed=643 if side == 'left' else 653,
                   has_lantern=True, lantern_dx=-4 if side == 'left' else 4, lantern_dz=5)
    # Leafy green/autumn bush at the outer base corner (matching concept art!).
    bush_x = 4 if side == 'left' else 107
    bush = ((m.x - bush_x) ** 2 + (m.y - 9) ** 2 + (m.z - (z_front - 3)) ** 2) <= 72
    m.fill(bush & (m.y >= 1) & (m.grid < 0), pick(MOSS + [IVY[2]], hash2(m.x, m.y + m.z, 644)))

    # Overhead front beam & curved timber braces.
    m.fill(m.box(4, eave_y - 4, z_front - 3, 108, eave_y + 1, z_front + 3), WOOD_DARK[0])
    dir_in = 1 if side == 'left' else -1
    m.beam((outer_x, eave_y - 14, z_front), (outer_x + dir_in * 16, eave_y - 3, z_front), 3, [WOOD[2], WOOD_DARK[0]])
    m.beam((outer_x, eave_y - 3, z_back), (outer_x, eave_y - 3, z_front), 3, [WOOD_DARK[0]])

    # Draped purple-navy woven valance swag across the bay opening + mini tabbed pennant near inner side.
    sx0, sx1 = (18, 72) if side == 'left' else (40, 94)
    _draped_valance(m, sx0, sx1, eave_y - 4, z_front + 2, sag=6.5, seed=645 if side == 'left' else 655)
    # Small tabbed banner drape toward the center bay.
    tx0, tx1 = (78, 96) if side == 'left' else (16, 34)
    _draped_valance(m, tx0, tx1, eave_y - 2, z_front + 3, sag=11.0, seed=646 if side == 'left' else 656)

    # Sweeping blue-slate pitched roof with side gable dormer!
    _arcade_slate_roof(m, 0, 111, z_back - 4, z_front + 4, eave_y, ridge_y, gable_cx=gable_cx, gable_half=24, seed=647 if side == 'left' else 657)

    # Outer corner raven pennant pole standing proudly beside the corner pillar!
    bx = 7 if side == 'left' else 104
    m.beam((bx, 12, z_front + 3), (bx, 74, z_front + 3), 2, [WOOD_DARK[0], WOOD[1]])
    m.beam((bx - 6, 66, z_front + 3), (bx + 6, 66, z_front + 3), 2, [WOOD_DARK[0], BRASS[0]])
    yf = m.y.astype(float)
    p_hem = 38.0 + np.abs(m.x - bx) * 0.5
    pen = (np.abs(m.x - bx) <= 5) & (yf <= 65) & (yf >= p_hem) & (m.z >= z_front + 4) & (m.z <= z_front + 5)
    m.fill(pen, pick(NAVY, hash2(m.x, m.y // 2, 648)))
    _paint_raven_emblem(m, float(bx), 54.0, z_front + 4, z_front + 6, scale=0.45, color=CLOTH_PALE[0])
    perch(m, (bx, 75, z_front + 3))
    return m


def crossing_rune_counter():
    """Center Bay carved stone Ringwright's Rune Counter (~3.5 x 1.75 x 1.6 m).

    Low curved stone counter with brass inlays, glowing cyan-violet Orran rune disc
    on top, candles, and ink bottles."""
    m = Model(56, 28, 26)
    yf = m.y.astype(float)
    # Carved stepped stone counter base (x = 4..52, y = 0..16, z = 4..22).
    stone_block(m, 4, 52, 0, 15, 5, 21, course=4, block=6, seed=660, moss_below=2)
    # Bevelled stone counter top slab (y = 15..18).
    m.fill(m.box(2, 15, 3, 54, 18, 23), STONE[3])
    # Brass ornamental front trim & center recessed diamond plaque.
    m.fill(m.box(6, 13, 21, 50, 15, 22), BRASS[1])
    m.fill(m.box(22, 4, 21, 34, 13, 22), STONE[2])
    diamond = (np.abs(m.x - 28) + np.abs(m.y - 8) <= 4) & (m.z == 21)
    m.fill(diamond, BRASS[0])

    # Central elevated glowing Orran Rune Disc (pale cyan-violet spirit light!).
    cx, cz = 28.0, 13.0
    dist = np.hypot(m.x - cx, m.z - cz)
    m.fill((m.y >= 18) & (m.y < 20) & (dist <= 6.5), BRASS[1])
    disc = (m.y >= 19) & (m.y < 24) & (np.abs(m.z - 11.0) <= 1.2) & (np.hypot(m.x - cx, m.y - 22.0) <= 4.4)
    ring = disc & (np.hypot(m.x - cx, m.y - 22.0) >= 3.2)
    m.fill(disc, np.where(ring, SPIRIT[1], SPIRIT[0]))

    # Flanking brass candles & glass rune vials on the counter top.
    for cx_c in (11, 15, 41, 45):
        m.fill(m.box(cx_c, 18, 12, cx_c + 2, 23, 14), PAPER[0])
        m.fill(m.box(cx_c, 23, 12, cx_c + 2, 25, 14), GLOW[0])
    # Small potion/ink bottles.
    m.fill(m.box(19, 18, 15, 22, 22, 18), SPIRIT[1])
    m.fill(m.box(35, 18, 15, 38, 22, 18), DYE_RED[0])
    return m


def crossing_forge():
    """Right Bay Armourer's Stone Forge, Anvil, Sword Rack & Armor Stand (~4.0 x 3.6 x 2.1 m).

    HellfeatherFires attaches live orange fire & warm DDGI bounce light to the glowing hearth!"""
    m = Model(64, 58, 34)
    yf = m.y.astype(float)

    # Stone hearth base & arched fire chamber (x = 4..34, y = 0..28, z = 4..26).
    stone_block(m, 4, 34, 0, 15, 4, 26, course=4, block=6, seed=670, moss_below=2)
    # Recessed fire bed filled with bright orange forge coals (y = 14..18).
    m.fill(m.box(8, 14, 7, 30, 18, 23), pick(EMBER, hash2(m.x, m.y + m.z, 671)))
    m.fill(m.box(12, 16, 10, 26, 19, 20), EMBER[0])
    # Side hearth jambs & back firebrick wall.
    stone_block(m, 4, 10, 15, 29, 4, 24, course=4, block=5, seed=672)
    stone_block(m, 28, 34, 15, 29, 4, 24, course=4, block=5, seed=673)
    stone_block(m, 10, 28, 15, 29, 4, 9, course=4, block=5, seed=674)
    # Tapered iron-trimmed stone chimney hood rising to y = 56!
    hood_half_x = np.where(yf < 42, 15.0 - (yf - 28.0) * 0.55, 7.2)
    hood_half_z = np.where(yf < 42, 11.0 - (yf - 28.0) * 0.42, 5.2)
    hood = (yf >= 28) & (yf < 56) & (np.abs(m.x - 19.0) <= hood_half_x) & (np.abs(m.z - 14.0) <= hood_half_z)
    hcol = stone_courses(m.x + m.z, yf, course=4, block=6, seed=675)[0]
    m.fill(hood, np.where((m.y == 28) | (m.y == 29) | (m.y == 42), IRON[0], hcol))

    # Freestanding blacksmith anvil on a sturdy oak stump in front-right (x = 38..48, z = 18..28).
    m.fill(m.box(39, 0, 19, 47, 11, 27), planks(m.x + m.z, yf, width=3, seed=676, shades=WOOD_DARK))
    m.fill(m.box(40, 11, 21, 46, 14, 25), IRON[0])
    m.fill(m.box(37, 14, 20, 49, 18, 26), IRON[1])
    m.fill(m.box(49, 15, 22, 52, 17, 24), IRON[1])  # anvil horn

    # Standing knight plate-armor display mannequin on the far right (x = 51..61, z = 8..18).
    m.fill(m.box(53, 0, 10, 59, 4, 16), WOOD_DARK[0])
    m.beam((56, 4, 13), (56, 36, 13), 2, [WOOD[2]])
    # Cuirass, pauldrons & helm in iron & brass trim.
    m.fill(m.box(52, 18, 10, 60, 30, 16), IRON[1])
    m.fill(m.box(50, 25, 11, 62, 30, 15), IRON[0])
    m.fill(m.box(53, 21, 15, 59, 27, 17), BRASS[1])
    m.ellipsoid((56.0, 34.0, 13.0), (3.2, 3.8, 3.2), IRON[1])
    m.fill(m.box(55, 33, 15, 57, 36, 17), FRAME[0])  # visor slit

    # Weapon rack along the back-middle wall (x = 36..49, z = 6..12) holding 3 upright swords.
    m.fill(m.box(36, 0, 7, 49, 4, 12), WOOD_DARK[0])
    m.fill(m.box(36, 18, 7, 49, 20, 11), WOOD[1])
    for sx in (38, 42, 46):
        m.beam((sx, 4, 9), (sx, 26, 9), 1, [SILVER[1]])
        m.fill(m.box(sx - 2, 23, 8, sx + 3, 25, 10), BRASS[0])
        m.beam((sx, 25, 9), (sx, 29, 9), 1, [LEATHER[0]])
    return m


# --- District 4: The Quay & Counting Arch ---

def _quay_stone_arch_shell(m, seed=700, hero_banner=False, side_banner_x=None, lantern_x=None):
    """Builds one vaulted Roman stone bridge arch bay with upper stone parapet,
    balusters, keystone, mossy weathering, and optional navy raven banners & lanterns."""
    w, h, d = m.grid.shape
    cx = w * 0.5
    yf = m.y.astype(float)
    z_back, z_front = 6, 56
    deck_y = 54
    parapet_top = 69

    # Solid ashlar stone mass from z_back..z_front, y=0..deck_y, with a deep semicircular Roman arch cut out!
    arch_rx = 42.0
    arch_cy = 18.0
    arch_ry = 30.0
    in_x = (m.x >= 2) & (m.x < w - 2)
    in_z = (m.z >= z_back) & (m.z <= z_front)
    # Semicircular arch cutout from front into deep alcove (stopping at back stone wall z=14).
    arch_norm = np.hypot((m.x - cx) / arch_rx, np.maximum(0.0, yf - arch_cy) / arch_ry)
    vault_cut = (m.z >= 14) & (m.z <= z_front + 2) & (m.x >= cx - arch_rx) & (m.x <= cx + arch_rx) & (yf < arch_cy + arch_ry) & ((yf <= arch_cy) | (arch_norm < 1.0))

    wall_mask = in_x & in_z & (m.y < deck_y) & ~vault_cut
    scol, mortar, _ = stone_courses(m.x + m.z * 0.5, yf, course=4, block=7, seed=seed)
    moss = ((m.y < 10) | ((m.y > deck_y - 8) & (m.z > z_front - 5))) & (hash2(m.x // 2, m.y // 2 + m.z, seed + 1) < 0.24)
    scol = np.where(moss, pick(MOSS, hash2(m.x, m.y, seed + 2)), scol)
    m.fill(wall_mask, scol)

    # Raised stone voussoir arch ring & keystone on the front facade!
    voussoir = (m.z >= z_front - 1) & (m.z <= z_front + 2) & (yf >= arch_cy - 1) & (arch_norm >= 0.96) & (arch_norm <= 1.11)
    keystone = voussoir & (np.abs(m.x - cx) <= 4.0) & (yf > arch_cy + arch_ry - 5)
    m.fill(voussoir, np.where(keystone, STONE[3], STONE[0]))

    # Projecting moulded cornice ledge at deck_y (y = 52..55) & upper stone bridge deck.
    m.fill(in_x & (m.z >= z_back - 1) & (m.z <= z_front + 3) & (m.y >= deck_y - 2) & (m.y <= deck_y + 1), STONE[3])
    m.fill(in_x & (m.z >= z_back) & (m.z <= z_front) & (m.y >= deck_y - 1) & (m.y <= deck_y + 1), STONE[1])

    # Carved stone parapet balustrade along the upper front bridge edge (y = 55..parapet_top).
    bal_z = (m.z >= z_front - 4) & (m.z <= z_front + 2)
    # Corner/pier bollards at left and right ends of the bay.
    for px in (8, w - 9):
        stone_block(m, px - 6, px + 7, deck_y + 1, parapet_top + 4, z_front - 5, z_front + 3, course=4, block=5, seed=seed + 10)
        m.fill(m.box(px - 7, parapet_top + 3, z_front - 6, px + 8, parapet_top + 6, z_front + 4), STONE[3])
        perch(m, (px, parapet_top + 6, z_front - 1))
    # Stone rail with rhythmic carved baluster openings between piers.
    bal_x = (m.x >= 15) & (m.x <= w - 16)
    base_rail = bal_x & bal_z & (m.y >= deck_y + 1) & (m.y <= deck_y + 4)
    top_rail = bal_x & (m.z >= z_front - 5) & (m.z <= z_front + 3) & (m.y >= parapet_top - 3) & (m.y <= parapet_top)
    balusters = bal_x & (m.z >= z_front - 3) & (m.z <= z_front + 1) & (m.y > deck_y + 4) & (m.y < parapet_top - 3) & ((m.x % 7) < 4)
    m.fill(base_rail | balusters, STONE[1])
    m.fill(top_rail, STONE[3])

    # Trailing ivy draping down from the upper cornice on the left & right spandrels.
    for ix in (20, w - 22):
        ivy_m = (np.abs(m.x - ix) <= 5) & (m.z >= z_front) & (m.z <= z_front + 3) & (m.y >= deck_y - 14) & (m.y <= deck_y + 3) & (hash2(m.x, m.y, seed + 20) < 0.58)
        m.fill(ivy_m, pick(MOSS + [IVY[2]], hash2(m.x, m.y, seed + 21)))

    # Hanging hero Raven Banner centered over the Center Arch parapet!
    if hero_banner:
        bz = z_front + 4
        hem = 34.0 + np.abs(m.x - cx) * 0.52
        ban = (m.x >= cx - 14) & (m.x <= cx + 14) & (yf <= parapet_top + 4) & (yf >= hem) & (m.z >= bz - 1) & (m.z <= bz + 1)
        bcol = pick(NAVY, hash2(m.x // 2, m.y // 3, seed + 30))
        bborder = ban & ((np.abs(m.x - cx) >= 13) | (m.y >= parapet_top + 3) | (np.abs(yf - hem) <= 1.2))
        m.fill(ban, np.where(bborder, BRASS[0], bcol))
        _paint_raven_emblem(m, cx, 55.0, bz - 1, bz + 2, scale=1.12, color=CLOTH_PALE[0])
        m.beam((cx - 16, parapet_top + 5, bz), (cx + 16, parapet_top + 5, bz), 2, [WOOD_DARK[0], BRASS[0]])

    # Optional vertical raven banner hanging on a pier face.
    if side_banner_x is not None:
        bz = z_front + 3
        hem = 22.0 + np.abs(m.x - side_banner_x) * 0.45
        ban = (np.abs(m.x - side_banner_x) <= 7) & (yf <= 50) & (yf >= hem) & (m.z >= bz - 1) & (m.z <= bz + 1)
        bcol = pick(NAVY, hash2(m.x // 2, m.y // 2, seed + 31))
        m.fill(ban, np.where((np.abs(m.x - side_banner_x) == 7) | (m.y == 50), BRASS[1], bcol))
        _paint_raven_emblem(m, float(side_banner_x), 38.0, bz - 1, bz + 2, scale=0.58, color=CLOTH_PALE[0])

    # Optional warm stone pedestal lantern beside the arch pier.
    if lantern_x is not None:
        stone_block(m, lantern_x - 4, lantern_x + 5, 0, 14, z_front, z_front + 9, course=4, block=4, seed=seed + 40)
        m.fill(m.box(lantern_x - 5, 13, z_front - 1, lantern_x + 6, 15, z_front + 10), STONE[3])
        lantern(m, lantern_x, 15, z_front + 4)


def _treasure_chest(m, x0, z0, w=14, h=11, d=10, seed=710):
    """Iron-bound oak vault chest with domed lid and brass lock plate."""
    yf = m.y.astype(float)
    body = m.box(x0, 0, z0, x0 + w, h - 3, z0 + d)
    m.fill(body, planks(m.x + m.z, yf, width=2, seed=seed, shades=WOOD_DARK, vertical=False))
    # Domed lid.
    cz = z0 + d * 0.5
    lid_h = (h - 3) + 3.2 * np.clip(1.0 - ((m.z - cz) / (d * 0.52)) ** 2, 0.0, 1.0)
    lid = (m.x >= x0) & (m.x < x0 + w) & (m.z >= z0) & (m.z < z0 + d) & (yf >= h - 3) & (yf <= lid_h)
    m.fill(lid, WOOD[1])
    # Iron straps & brass lock clasp on front (+Z).
    straps = (body | lid) & ((m.x == x0) | (m.x == x0 + w - 1) | (m.x == x0 + 3) | (m.x == x0 + w - 4))
    m.fill(straps, IRON[0])
    m.fill(m.box(x0 + w // 2 - 2, h - 5, z0 + d - 1, x0 + w // 2 + 2, h - 1, z0 + d + 1), BRASS[0])


def crossing_quay_arch_left():
    """Left Arch: Counting House Vault — player-owned Stash vault door & iron-bound chests."""
    m = Model(116, 78, 66)
    _quay_stone_arch_shell(m, seed=710, hero_banner=False, side_banner_x=10, lantern_x=10)
    # Recessed heavy arched timber-and-iron Vault Door at the back of the alcove (z = 14..18).
    cx = 58.0
    yf = m.y.astype(float)
    door_arch = (np.abs(m.x - cx) <= 13) & (m.z >= 14) & (m.z <= 17) & ((yf <= 22) | (np.hypot((m.x - cx) / 13.0, (yf - 22.0) / 12.0) <= 1.0))
    m.fill(door_arch, planks(m.x, yf, width=3, seed=712, shades=WOOD_DARK))
    m.fill(door_arch & ((m.y == 8) | (m.y == 16) | (m.y == 22)), IRON[1])
    m.fill(m.box(55, 13, 17, 61, 18, 19), BRASS[0])  # Vault lock wheel
    # Three heavy iron-bound stash chests lining the vault alcove + stacked gold ingots.
    _treasure_chest(m, 24, 30, w=15, h=12, d=11, seed=713)
    _treasure_chest(m, 50, 26, w=16, h=13, d=12, seed=714)
    _treasure_chest(m, 76, 30, w=15, h=12, d=11, seed=715)
    m.fill(m.box(44, 0, 22, 50, 6, 28), BRASS[0])  # Gold bars / strongbox
    return m


def crossing_quay_arch_center():
    """Center Arch: Escrow Tables & Crossing Trader counter beneath the hero Raven Banner."""
    m = Model(116, 82, 66)
    _quay_stone_arch_shell(m, seed=720, hero_banner=True, side_banner_x=106, lantern_x=106)
    yf = m.y.astype(float)
    # Long carved oak Escrow Table (x = 26..90, y = 0..14, z = 28..42).
    m.fill(m.box(26, 12, 28, 90, 15, 42), planks(m.x, m.z, width=3, seed=721, shades=WOOD, vertical=False))
    m.fill(m.box(26, 11, 41, 90, 13, 42), BRASS[1])
    for lx in (30, 56, 82):
        m.fill(m.box(lx, 0, 30, lx + 5, 12, 40), WOOD_DARK[0])
    # Brass balance scales, gold stacks, parchment ledgers, and glowing candles on the table!
    m.fill(m.box(55, 15, 33, 61, 17, 37), BRASS[0])
    m.beam((58, 17, 35), (58, 25, 35), 1, [BRASS[0]])
    m.beam((53, 23, 35), (63, 23, 35), 1, [BRASS[0]])
    m.fill(m.box(34, 15, 32, 44, 17, 38), pick(PAPER, hash2(m.x, m.z, 722)))
    m.fill(m.box(72, 15, 33, 82, 17, 39), pick(PAPER, hash2(m.x, m.z, 723)))
    for cx_c in (31, 48, 68, 85):
        m.fill(m.box(cx_c, 15, 31, cx_c + 2, 20, 33), PAPER[0])
        m.fill(m.box(cx_c, 20, 31, cx_c + 2, 22, 33), GLOW[0])
    # Two oak trader stools in front of the escrow table.
    for sx in (36, 74):
        m.fill(m.box(sx, 7, 44, sx + 8, 9, 50), WOOD[1])
        m.fill(m.box(sx + 1, 0, 45, sx + 3, 7, 49), WOOD_DARK[0])
        m.fill(m.box(sx + 5, 0, 45, sx + 7, 7, 49), WOOD_DARK[0])
    return m


def crossing_quay_arch_right():
    """Right Arch: Bounty, Leaderboard & Party Board — giant parchment-pinned timber notice board."""
    m = Model(116, 78, 66)
    _quay_stone_arch_shell(m, seed=730, hero_banner=False, side_banner_x=106, lantern_x=10)
    yf = m.y.astype(float)
    # Massive dark-timber framed Notice Board standing prominently inside the right arch!
    # Vertical posts (x = 24 and x = 90, y = 0..40, z = 28..33).
    m.fill(m.box(24, 0, 28, 29, 40, 34), WOOD_DARK[0])
    m.fill(m.box(87, 0, 28, 92, 40, 34), WOOD_DARK[0])
    m.fill(m.box(22, 37, 27, 94, 41, 35), WOOD_DARK[0])
    m.fill(m.box(24, 10, 28, 92, 13, 34), WOOD_DARK[0])
    # Wooden backing planks (x = 28..88, y = 13..37, z = 29..32).
    m.fill(m.box(28, 13, 29, 88, 37, 32), planks(m.x, yf, width=4, seed=731, shades=WOOD))
    # Bright pinned parchment sheets (Party notices on left, Level Leaderboard ledger on right)!
    notices = [
        (31, 25, 41, 35), (44, 26, 54, 35), (32, 15, 43, 23), (46, 16, 56, 24),
        (60, 25, 72, 35), (75, 24, 85, 34), (62, 15, 73, 23), (76, 15, 85, 22),
    ]
    for nx0, ny0, nx1, ny1 in notices:
        m.fill(m.box(nx0, ny0, 32, nx1, ny1, 33), pick(PAPER, hash2(m.x, m.y, 732)))
        # Red wax seal / brass tack at the top of each notice!
        m.fill(m.box((nx0 + nx1) // 2, ny1 - 2, 32, (nx0 + nx1) // 2 + 2, ny1, 34), DYE_RED[0])
    # Reading bench in front of the notice board + flanking crates.
    m.fill(m.box(38, 7, 42, 78, 9, 48), WOOD[1])
    for lx in (42, 72):
        m.fill(m.box(lx, 0, 43, lx + 3, 7, 47), WOOD_DARK[0])
    return m


def crossing_quay_stairs():
    """Left stone staircase descending from the upper bridge deck down to the waterfront quay."""
    m = Model(48, 62, 64)
    yf = m.y.astype(float)
    # 10 broad stone steps rising from z=58 (y=0) up to z=8 (y=54).
    for s in range(10):
        z0 = 8 + s * 5
        z1 = z0 + 6
        top = 54 - s * 5
        stone_block(m, 6, 42, 0, top, z0, z1, course=4, block=6, seed=740 + s)
        m.fill(m.box(6, top - 1, z0, 42, top, z1), STONE[3])
    # Stepped low stone side parapets along left (x=0..6) and right (x=42..48).
    slope_y = np.clip(54.0 - (m.z - 8.0) * 1.0, 4.0, 54.0) + 10.0
    parapet = ((m.x < 6) | (m.x >= 42)) & (m.z >= 6) & (m.z <= 60) & (yf < slope_y)
    m.fill(parapet, stone_courses(m.z, yf, course=4, block=6, seed=749)[0])
    m.fill(parapet & (yf >= slope_y - 2.0), STONE[3])
    return m


def crossing_dock_crane():
    """Heavy timber waterfront cargo crane with diagonal jib & hanging iron basket."""
    m = Model(56, 76, 44)
    yf = m.y.astype(float)
    # Heavy stone & timber wharf base.
    stone_block(m, 8, 28, 0, 10, 12, 32, course=4, block=5, seed=750, moss_below=3)
    # Main vertical crane mast (x = 18, z = 22, y = 8..60) + side braces.
    m.beam((18, 8, 22), (18, 60, 22), 4, [WOOD_DARK[0], WOOD[2]])
    m.beam((10, 10, 22), (18, 30, 22), 3, [WOOD_DARK[1]])
    m.beam((18, 10, 14), (18, 30, 22), 3, [WOOD_DARK[1]])
    # Diagonal crane jib arm reaching out toward +X/+Z over the water (to x=48, y=68, z=28).
    m.beam((18, 34, 22), (48, 68, 28), 3, [WOOD_DARK[0], WOOD[1]])
    m.beam((18, 56, 22), (45, 66, 27), 2, [IRON[0]])
    # Pulley rope dropping down from jib tip (48, 68, 28) to hanging iron cargo basket (48, 32, 28)!
    m.beam((48, 66, 28), (48, 40, 28), 1, [ROPE[0], ROPE[1]])
    bx, by, bz = 48.0, 32.0, 28.0
    dist = np.hypot(m.x - bx, m.z - bz)
    basket = (yf >= by) & (yf <= by + 8) & (dist <= 6.2) & ((dist >= 4.6) | (yf <= by + 1.5))
    m.fill(basket, IRON[0])
    m.fill((yf >= by + 2) & (yf <= by + 6) & (dist < 4.5), pick(BURLAP, hash2(m.x, m.z, 751)))
    # Hanging chains to basket rim.
    for a in (0.0, 2.1, 4.2):
        m.beam((bx, by + 10, bz), (bx + math.cos(a) * 5.2, by + 7, bz + math.sin(a) * 5.2), 1, [IRON[1]])
    return m


def crossing_barge():
    """Moored flat-bottomed wooden Fen/Gall river cargo barge (~8.25 x 1.75 x 2.5 m)."""
    m = Model(132, 28, 40)
    cx, cz = 66.0, 20.0
    yf = m.y.astype(float)
    # Tapered hull width along X: wide flat mid-section, gently pointed bow & stern.
    t = np.abs(m.x - cx) / 62.0
    half_z = np.clip(16.0 * np.sqrt(np.maximum(0.0, 1.0 - (t ** 2.6))) + (yf - 4.0) * 0.28, 0.0, 18.0)
    in_hull = (t <= 1.0) & (np.abs(m.z - cz) <= half_z) & (yf >= 0) & (yf < 15)
    interior = (t <= 0.88) & (np.abs(m.z - cz) <= np.maximum(0.0, half_z - 2.6)) & (yf >= 6) & (yf < 15)
    hull = in_hull & ~interior
    m.fill(hull, planks(m.x, yf, width=3, seed=760, shades=WOOD_DARK, vertical=False))
    # Raised bow/stern prow tips.
    prow = (t >= 0.86) & (t <= 1.0) & (np.abs(m.z - cz) <= np.maximum(1.5, half_z)) & (yf >= 12) & (yf < 19)
    m.fill(prow, WOOD[1])
    # Planked wooden deck floor (y = 5..7) + cargo hatch covers + wooden crates & tarpaulin.
    deck = (t <= 0.88) & (np.abs(m.z - cz) <= np.maximum(0.0, half_z - 2.2)) & (yf >= 5) & (yf <= 7)
    m.fill(deck, planks(m.z, m.x, width=3, seed=761, shades=WOOD, vertical=False))
    # Cargo crates & lashed burlap bundles midship.
    m.fill(m.box(34, 8, 12, 62, 16, 28), planks(m.x, yf, width=3, seed=762, shades=WOOD_LIT, vertical=False))
    m.fill(m.box(68, 8, 13, 92, 15, 27), pick(CANVAS_OILED, hash2(m.x // 2, m.z // 2, 763)))
    m.fill(m.box(74, 8, 12, 76, 16, 28), ROPE[0])
    m.fill(m.box(84, 8, 12, 86, 16, 28), ROPE[0])
    return m


def crossing_skiff():
    """Moored canvas-hooded river skiff (~5.1 x 2.25 x 2.1 m) beside the dock crane."""
    m = Model(82, 36, 34)
    cx, cz = 41.0, 17.0
    yf = m.y.astype(float)
    t = np.abs(m.x - cx) / 38.0
    half_z = np.clip(13.0 * np.sqrt(np.maximum(0.0, 1.0 - (t ** 2.2))) + (yf - 3.0) * 0.25, 0.0, 15.0)
    in_hull = (t <= 1.0) & (np.abs(m.z - cz) <= half_z) & (yf >= 0) & (yf < 13)
    interior = (t <= 0.85) & (np.abs(m.z - cz) <= np.maximum(0.0, half_z - 2.2)) & (yf >= 5) & (yf < 13)
    m.fill(in_hull & ~interior, planks(m.x, yf, width=3, seed=770, shades=WOOD_DARK, vertical=False))
    m.fill((t <= 0.85) & (np.abs(m.z - cz) <= np.maximum(0.0, half_z - 2.0)) & (yf >= 4) & (yf <= 6), WOOD[1])
    # Hooped oiled-canvas canopy covering the aft half of the skiff (x = 36..66, y = 12..32)!
    can_r = np.hypot((m.z - cz) / 11.5, np.maximum(0.0, yf - 12.0) / 18.0)
    canopy = (m.x >= 36) & (m.x <= 66) & (yf >= 12) & (can_r <= 1.0) & (can_r >= 0.84)
    hoops = canopy & ((m.x == 37) | (m.x == 46) | (m.x == 56) | (m.x == 65))
    m.fill(canopy, np.where(hoops, WOOD_DARK[0], pick(CANVAS_OILED, hash2(m.x // 2, m.y // 2, 771))))
    return m


def crossing_quay_bollard():
    """Waterfront timber mooring bollard wrapped in heavy hemp rope."""
    m = Model(18, 24, 18)
    cx, cz = 8.5, 8.5
    dist = np.hypot(m.x - cx, m.z - cz)
    yf = m.y.astype(float)
    m.fill((yf < 4) & (dist <= 6.5), STONE[1])
    m.fill((yf >= 4) & (yf < 22) & (dist <= 4.2), WOOD_DARK[0])
    m.fill((yf >= 21) & (yf < 23) & (dist <= 4.8), IRON[1])
    # Coiled mooring rope around the bollard shaft.
    rope_m = (yf >= 8) & (yf <= 16) & (dist <= 5.4) & (dist >= 4.0)
    m.fill(rope_m, pick(ROPE, hash2(m.x, m.y, 780)))
    return m


def crossing_moth_arch():
    """The Under-Arch Cellar — 'Moth's Ferry' (~8.75 x 4.50 x 4.13 m).

    Heavy vaulted stone bridge arch built flush into the raised island retaining wall
    (deck_y=54 = 3.375 m, matching CrossingQuayArchL/C/R), with flanking navy Moth banners,
    signature glowing golden paper moth globe lantern, carved wooden 'Moth's Ferry' hanging
    sign, arcane violet-blue Moth Sigil Wheel on the back wall, candlelit gambling table
    with stools, apothecary shelves with glowing violet bottles, draped fence counter,
    and dark rune-carved slate board."""
    m = Model(140, 76, 70)
    w = 140
    cx = 70.0
    yf = m.y.astype(float)
    z_back, z_front = 6, 56
    deck_y = 54
    parapet_top = 69

    # Deep semicircular vaulted stone bridge arch (cutout z=14..z_front+2).
    arch_rx = 48.0
    arch_cy = 15.0
    arch_ry = 33.0
    in_x = (m.x >= 2) & (m.x < w - 2)
    in_z = (m.z >= z_back) & (m.z <= z_front)
    arch_norm = np.hypot((m.x - cx) / arch_rx, np.maximum(0.0, yf - arch_cy) / arch_ry)
    vault_cut = (m.z >= 14) & (m.z <= z_front + 2) & (m.x >= cx - arch_rx) & (m.x <= cx + arch_rx) & (yf < arch_cy + arch_ry) & ((yf <= arch_cy) | (arch_norm < 1.0))

    wall_mask = in_x & in_z & (m.y < deck_y) & ~vault_cut
    scol, _, _ = stone_courses(m.x + m.z * 0.5, yf, course=4, block=7, seed=810)
    # Damp river-pier moss & soot shadows in the lower cellar courses.
    moss = ((m.y < 12) | ((m.y > deck_y - 6) & (m.z > z_front - 5))) & (hash2(m.x // 2, m.y // 2 + m.z, 811) < 0.25)
    scol = np.where(moss, pick(MOSS, hash2(m.x, m.y, 812)), scol)
    m.fill(wall_mask, scol)

    # Chunky raised stone voussoir ring & oversized keystone framing the cellar mouth!
    voussoir = (m.z >= z_front - 1) & (m.z <= z_front + 3) & (yf >= arch_cy - 2) & (arch_norm >= 0.96) & (arch_norm <= 1.13)
    v_seam = (np.floor(np.arctan2(yf - arch_cy, m.x - cx) * 14.0) % 2) == 0
    keystone = voussoir & (np.abs(m.x - cx) <= 4.5) & (yf > arch_cy + arch_ry - 6)
    m.fill(voussoir, np.where(keystone, STONE[3], np.where(v_seam, STONE[0], STONE[2])))

    # Heavy timber vault ribs curving inside the ceiling of the arch for warm cellar depth.
    for rz in (24, 36, 47):
        rib = (np.abs(m.z - rz) <= 1) & (yf >= arch_cy) & (arch_norm >= 0.94) & (arch_norm <= 1.02)
        m.fill(rib, WOOD_DARK[0])

    # Stepped ashlar pier bases on left & right flanks + flush stone island deck & parapet matching The Quay!
    stone_block(m, 0, 22, 0, 14, z_front - 4, z_front + 4, course=4, block=6, seed=813, moss_below=4)
    stone_block(m, w - 22, w, 0, 14, z_front - 4, z_front + 4, course=4, block=6, seed=814, moss_below=4)
    m.fill(in_x & (m.z >= z_back - 1) & (m.z <= z_front + 3) & (m.y >= deck_y - 2) & (m.y <= deck_y), STONE[3])
    # Textured weathered stone paving flagstones flush with the Upper Core Island deck (y=54..55)!
    top_deck = in_x & (m.z >= z_back) & (m.z <= z_front) & (m.y == deck_y + 1)
    pave_col, pave_mortar, _ = stone_courses(m.x, m.z.astype(float), course=6, block=9, seed=819)
    top_moss = top_deck & (hash2(m.x // 3, m.z // 3, 818) < 0.18)
    m.fill(top_deck, np.where(top_moss, pick(MOSS, hash2(m.x, m.z, 817)), np.where(pave_mortar, MORTAR[0], pave_col)))
    # Carved stone harbour-overlook balustrade parapet along front (+Z) matching CrossingQuayArchL/C/R!
    for px in (10, w - 11):
        stone_block(m, px - 6, px + 7, deck_y + 1, parapet_top + 4, z_front - 5, z_front + 3, course=4, block=5, seed=815 + px)
        m.fill(m.box(px - 7, parapet_top + 3, z_front - 6, px + 8, parapet_top + 6, z_front + 4), STONE[3])
    bal_x = (m.x >= 17) & (m.x <= w - 18)
    m.fill(bal_x & (m.z >= z_front - 4) & (m.z <= z_front + 2) & (m.y >= deck_y + 1) & (m.y <= deck_y + 4), STONE[1])
    m.fill(bal_x & (m.z >= z_front - 5) & (m.z <= z_front + 3) & (m.y >= parapet_top - 3) & (m.y <= parapet_top), STONE[3])
    m.fill(bal_x & (m.z >= z_front - 3) & (m.z <= z_front + 1) & (m.y > deck_y + 4) & (m.y < parapet_top - 3) & ((m.x % 7) < 4), STONE[2])
    # Trailing moss & ivy draping from the upper cornice over the arch spandrels.
    for ix in (24, w - 26):
        ivy_m = (np.abs(m.x - ix) <= 5) & (m.z >= z_front) & (m.z <= z_front + 3) & (m.y >= deck_y - 12) & (m.y <= deck_y + 2) & (hash2(m.x, m.y, 825) < 0.52)
        m.fill(ivy_m, pick(MOSS + [IVY[2]], hash2(m.x, m.y, 826)))
    perch(m, (10, parapet_top + 6, z_front - 1))
    perch(m, (70, parapet_top + 1, z_front - 1))
    perch(m, (w - 11, parapet_top + 6, z_front - 1))

    # Flanking Navy MOTH BANNERS on left (x=12) and right (x=128) heavy piers!
    for bx in (12, 128):
        bz = z_front + 4
        hem = 21.0 + np.abs(m.x - bx) * 0.55
        ban = (np.abs(m.x - bx) <= 9) & (yf <= 52) & (yf >= hem) & (m.z >= bz - 1) & (m.z <= bz + 1)
        bcol = pick(NAVY, hash2(m.x // 2, m.y // 2, 816 + bx))
        border = ban & ((np.abs(m.x - bx) == 9) | (m.y == 52) | (np.abs(yf - hem) <= 1.2))
        m.fill(ban, np.where(border, BRASS[0], bcol))
        _paint_moth_emblem(m, float(bx), 39.0, bz - 1, bz + 2, scale=0.76, color_idx=CLOTH_PALE[0])
        m.beam((bx - 11, 53, bz), (bx + 11, 53, bz), 2, [WOOD_DARK[0], BRASS[0]])

    # Warm iron wall sconce lantern glowing below the left moth banner beside the stairs!
    m.beam((20, 18, z_front), (20, 18, z_front + 4), 1, [IRON[0]])
    lantern(m, 20, 13, z_front + 3)

    # SIGNATURE GLOWING GOLDEN PAPER GLOBE LANTERN with dark Moth silhouette (left under arch)!
    gx, gy, gz = 39.0, 31.0, 52.0
    m.beam((gx, gy + 7, gz), (gx, 46, gz), 1, [IRON[0]])
    gr = np.hypot(np.hypot((m.x - gx) / 6.0, (m.z - gz) / 6.0), (yf - gy) / 7.2)
    globe = gr <= 1.0
    rib_ring = globe & ((np.abs(yf - gy - 2.8) < 0.7) | (np.abs(yf - gy) < 0.7) | (np.abs(yf - gy + 2.8) < 0.7))
    m.fill(globe, np.where(rib_ring, GLOW[1], GLOW[0]))
    cap_r = np.hypot(m.x - gx, m.z - gz)
    m.fill((cap_r <= 3.5) & (((yf >= gy + 6.2) & (yf <= gy + 8.0)) | ((yf >= gy - 8.0) & (yf <= gy - 6.2))), IRON[0])
    _paint_moth_emblem(m, gx, gy, int(gz + 2), int(gz + 8), scale=0.50, color_idx=WOOD_DARK[0])

    # CARVED WOODEN HANGING SIGN ('Moth's Ferry') crowned by a spread-winged wooden Moth!
    sign_z = z_front + 2
    m.beam((52, 46, sign_z), (52, 53, sign_z), 1, [IRON[0]])
    m.beam((88, 46, sign_z), (88, 53, sign_z), 1, [IRON[0]])
    sign_box = m.box(46, 37, sign_z - 1, 94, 47, sign_z + 2)
    s_border = sign_box & ((m.x <= 47) | (m.x >= 92) | (m.y == 37) | (m.y == 46))
    m.fill(sign_box, np.where(s_border, BRASS[0], WOOD_DARK[0]))
    letters = (m.z == sign_z + 1) & (m.y >= 40) & (m.y <= 43) & (m.x >= 50) & (m.x <= 89) & (((m.x - 50) % 4) < 2) & ((m.x < 68) | (m.x > 71))
    m.fill(letters, PAPER[0])
    crest_back = (np.abs(m.x - cx) <= 10) & (yf >= 47) & (yf <= 54) & (m.z >= sign_z - 1) & (m.z <= sign_z + 1)
    m.fill(crest_back, WOOD_DARK[0])
    _paint_moth_emblem(m, cx, 50.5, sign_z - 1, sign_z + 2, scale=0.80, color_idx=BRASS[0])
    crest_trim = crest_back & (m.grid == WOOD_DARK[0]) & (np.hypot((m.x - cx) / 10.5, (yf - 50.5) / 4.2) > 0.92)
    m.clear(crest_trim)

    # ARCANE VIOLET-BLUE MOTH SIGIL WHEEL glowing on the back stone wall (cx=70, cy=25, z=14..16)!
    wx, wy = cx, 25.0
    wr = np.hypot(m.x - wx, yf - wy)
    wa = np.arctan2(yf - wy, m.x - wx)
    wheel_z = (m.z >= 14) & (m.z <= 16)
    outer_ring = wheel_z & (wr >= 6.8) & (wr <= 8.4)
    inner_ring = wheel_z & (wr >= 4.2) & (wr <= 5.2)
    spokes = wheel_z & (wr <= 7.2) & (np.abs(np.sin(wa * 4.0)) < 0.14)
    core_star = wheel_z & (wr <= 2.1)
    m.fill(outer_ring | inner_ring | spokes | core_star, np.where(core_star | inner_ring, ARCANE_VIOLET[0], ARCANE_VIOLET[1]))
    m.fill(m.box(64, 34, 14, 76, 38, 17), WOOD_DARK[0])
    _paint_moth_emblem(m, wx, 36.0, 14, 17, scale=0.46, color_idx=BRASS[1])

    # APOTHECARY SHELVES & GLOWING VIOLET/AMBER BOTTLES along the back cellar wall!
    for sx0, sx1 in ((28, 56), (84, 114)):
        m.fill(m.box(sx0, 0, 15, sx1, 12, 23), planks(m.x, yf, width=3, seed=820 + sx0, shades=WOOD_DARK, vertical=False))
        m.fill(m.box(sx0, 12, 15, sx1, 13, 24), WOOD[1])
        m.fill(m.box(sx0, 13, 15, sx0 + 2, 32, 20), WOOD_DARK[0])
        m.fill(m.box(sx1 - 2, 13, 15, sx1, 32, 20), WOOD_DARK[0])
        for sy in (20, 26, 32):
            m.fill(m.box(sx0, sy, 15, sx1, sy + 2, 20), WOOD[2])
        for sy in (13, 22, 28):
            for bx in range(sx0 + 3, sx1 - 3, 4):
                bh = 3 + ((bx + sy) % 3)
                col_pick = ARCANE_VIOLET[0] if ((bx // 4 + sy) % 3 == 0) else (SPIRIT[1] if ((bx // 4) % 3 == 1) else GLOW[1])
                m.fill(m.box(bx, sy, 17, bx + 2, sy + bh, 19), col_pick)
                m.fill(m.box(bx, sy + bh, 17, bx + 2, sy + bh + 1, 19), PAPER[0])

    # CENTRAL CANDLELIT GAMBLING / RELIC TABLE & STOOLS (x=48..88, z=32..46, y=0..13)!
    m.fill(m.box(48, 11, 32, 88, 14, 46), planks(m.x, m.z, width=3, seed=830, shades=WOOD, vertical=False))
    m.fill(m.box(48, 10, 45, 88, 11, 46), WOOD_DARK[0])
    for lx in (51, 82):
        for lz in (34, 42):
            m.fill(m.box(lx, 0, lz, lx + 3, 11, lz + 3), WOOD_DARK[0])
    m.beam((52, 3, 39), (84, 3, 39), 2, [WOOD_DARK[0]])
    m.fill(m.box(58, 14, 35, 74, 15, 43), pick(PAPER, hash2(m.x, m.z, 831)))
    m.fill(m.box(64, 14, 38, 68, 16, 41), BRASS[0])
    m.fill(m.box(76, 14, 36, 79, 18, 39), ARCANE_VIOLET[1])
    for cx_c, cz_c, ch in ((52, 41, 5), (55, 39, 3), (82, 41, 4), (72, 34, 4)):
        m.fill(m.box(cx_c, 14, cz_c, cx_c + 2, 14 + ch, cz_c + 2), CANDLE[0])
        m.fill(m.box(cx_c, 14 + ch, cz_c, cx_c + 2, 16 + ch, cz_c + 2), GLOW[0])
    for sx, sz in ((41, 40), (50, 48), (76, 48), (90, 39)):
        m.fill(m.box(sx, 7, sz, sx + 7, 9, sz + 7), WOOD[1])
        m.fill(m.box(sx + 1, 0, sz + 1, sx + 3, 7, sz + 3), WOOD_DARK[0])
        m.fill(m.box(sx + 4, 0, sz + 4, sx + 6, 7, sz + 6), WOOD_DARK[0])
        m.fill(m.box(sx + 1, 0, sz + 4, sx + 3, 7, sz + 6), WOOD_DARK[0])
        m.fill(m.box(sx + 4, 0, sz + 1, sx + 6, 7, sz + 3), WOOD_DARK[0])

    # RIGHT FENCE COUNTER draped with navy Moth cloth & warm hanging lantern!
    m.fill(m.box(94, 0, 24, 118, 13, 36), planks(m.x, yf, width=3, seed=840, shades=WOOD_DARK, vertical=False))
    m.fill(m.box(93, 13, 23, 119, 15, 37), WOOD[1])
    drape = m.box(99, 2, 36, 113, 14, 38)
    m.fill(drape, pick(NAVY, hash2(m.x // 2, m.y // 2, 841)))
    _paint_moth_emblem(m, 106.0, 8.0, 36, 38, scale=0.52, color_idx=BRASS[0])
    m.fill(m.box(97, 15, 27, 100, 20, 30), ARCANE_VIOLET[0])
    m.fill(m.box(102, 15, 29, 104, 19, 31), ARCANE_VIOLET[1])
    m.fill(m.box(112, 15, 30, 114, 19, 32), CANDLE[0])
    m.fill(m.box(112, 19, 30, 114, 21, 32), GLOW[0])
    m.beam((110, 32, 38), (110, 42, 38), 1, [IRON[0]])
    lantern(m, 110, 24, 38)

    # TALL DARK RUNE-CARVED SLATE BOARD & MOTH-STAMPED CRATES on right pier!
    board = m.box(107, 9, 50, 119, 34, 54)
    b_frame = board & ((m.x <= 108) | (m.x >= 117) | (m.y == 9) | (m.y == 33))
    m.fill(board, np.where(b_frame, WOOD_DARK[0], SOOT[0]))
    rz = (m.z == 53) & (np.abs(m.x - 113) <= 3)
    r1 = rz & ((m.y == 29) | ((np.abs(m.x - 113) == 3) & (m.y >= 29) & (m.y <= 31)) | ((m.x == 113) & (m.y >= 26) & (m.y <= 29)))
    r2 = rz & (m.y >= 19) & (m.y <= 24) & ((np.abs((m.x - 113) - (m.y - 21.5)) <= 0.7) | (np.abs((m.x - 113) + (m.y - 21.5)) <= 0.7) | (m.y == 21))
    r3 = rz & (((m.x == 113) & (m.y >= 12) & (m.y <= 17)) | ((m.y >= 15) & (m.y <= 17) & (np.abs(np.abs(m.x - 113) - (17 - m.y)) <= 0.6)))
    m.fill(r1 | r2 | r3, PAPER[0])

    for cx0, cz0, cw, ch, cd in ((107, 54, 12, 10, 10), (120, 55, 11, 8, 10)):
        cbox = m.box(cx0, 0, cz0, cx0 + cw, ch, cz0 + cd)
        m.fill(cbox, planks(m.x + m.z, yf, width=3, seed=850 + cx0, shades=WOOD, vertical=False))
        cframe = cbox & ((m.y == 0) | (m.y == ch - 1) | (m.x == cx0) | (m.x == cx0 + cw - 1))
        m.fill(cframe, WOOD_DARK[0])
        _paint_moth_emblem(m, cx0 + cw * 0.5, ch * 0.5, cz0 + cd - 1, cz0 + cd + 1, scale=0.38, color_idx=BRASS[1])
    return m


def crossing_moth_stairs():
    """Grand stone harbour staircase beside Moth's Ferry climbing flush to the Upper Core Island (y=54)."""
    m = Model(48, 62, 64)
    yf = m.y.astype(float)
    # 10 broad weathered stone steps rising from front (z=58, y=0) up to Upper Core Island (z=8, y=54)!
    for s in range(10):
        z0 = 8 + s * 5
        z1 = z0 + 6
        top = 54 - s * 5
        stone_block(m, 6, 42, 0, top, z0, z1, course=4, block=6, seed=860 + s, moss_below=4)
        m.fill(m.box(6, top - 1, z0, 42, top, z1), STONE[3])
    # Chunky sloped stone balustrades flanking both sides of the staircase.
    slope_y = np.clip(54.0 - (m.z - 8.0) * 1.0, 4.0, 54.0) + 10.0
    parapet = ((m.x < 6) | (m.x >= 42)) & (m.z >= 6) & (m.z <= 60) & (yf < slope_y)
    m.fill(parapet, stone_courses(m.z, yf, course=4, block=6, seed=869)[0])
    m.fill(parapet & (yf >= slope_y - 2.0), STONE[3])
    # Carved stone newel post & warm harbour lantern at the right foot of the stairs.
    stone_block(m, 40, 48, 0, 15, 54, 62, course=4, block=4, seed=870, moss_below=3)
    m.fill(m.box(39, 14, 53, 48, 16, 63), STONE[3])
    lantern(m, 44, 16, 58)
    return m


def crossing_tavern_main():
    """The Dry Feather — Main Two-Storey Half-Timbered Tavern Wing (~8.25 x 6.75 x 5.38 m).

    Stone-footed tavern hall with warm glowing amber mullioned windows, covered timber porch
    with hanging lanterns, jettied upper storey with blooming window flowerboxes, tall navy
    Dry Feather banner, steep slate-shingled roof, tall stone chimney, and Matthew's corner bench."""
    m = Model(132, 108, 86)
    yf = m.y.astype(float)
    x0, x1 = 8, 124
    z0, z1 = 10, 62

    # Ground storey: heavy weathered ashlar stone plinth (y=0..10) + half-timbered tavern hall (y=10..38).
    stone_block(m, x0, x1, 0, 10, z0, z1, course=4, block=7, seed=901, moss_below=4)
    timber_block(m, x0, x1, 10, 38, z0, z1, bay=14, rails=(24,), seed=902)

    # Jettied upper storey overhanging over the porch (z=8..70, y=38..68)!
    timber_block(m, x0 - 2, x1 + 2, 38, 68, z0 - 2, z1 + 8, bay=14, rails=(52,), seed=903)
    # Carved dark oak jetty corbel joist ends under the overhang.
    for jx in range(x0, x1, 6):
        m.fill(m.box(jx, 36, z1, jx + 2, 39, z1 + 8), WOOD_DARK[0])

    # Steep pitched blue-slate tavern gable roof (axis='x', eave=68, rise=34) + timber gable infills.
    roof = Gable(m, x0 - 2, x1 + 2, z0 - 2, z1 + 8, eave=68, rise=34, axis='x', over=4, sag=1.5, seed=904)
    roof.build(lambda mask: timber_block(m, x0 - 2, x1 + 2, 66, 104, z0 - 2, z1 + 8, bay=14, rails=(82,), seed=905, where=mask))
    # Tint roof shingles slightly toward slate-blue / dusk Orran tiles!
    roof_mask = (m.y >= 67) & np.isin(m.grid, SHINGLE)
    m.fill(roof_mask, np.where(hash2(m.x // 2, m.y // 2 + m.z, 906) < 0.45, DYE_BLUE[0], pick(SHINGLE, hash2(m.x, m.z, 907))))
    # Tall weathered stone tavern hearth chimney rising on the back-left slope!
    chimney(m, 20, 30, 18, 28, 60, 106, lean=0.0)
    # Raven perches along the high roof ridge.
    for px in (38, 66, 98):
        perch(m, (px, 103, 39))

    # Ground floor warm glowing leaded tavern windows & heavy arched oak tavern entrance door!
    door(m, '+z', z1 - 1, 56, 74, 0, 30, arch=7, frame=WOOD_DARK[0])
    for wx0 in (18, 36, 82, 100):
        window(m, '+z', z1 - 1, wx0, wx0 + 13, 12, 30)
    # Side & rear warm glowing windows so the tavern feels alive from every angle.
    for wz0 in (20, 40):
        window(m, '-x', x0, wz0, wz0 + 12, 14, 28)
        window(m, '-x', x0 - 2, wz0, wz0 + 12, 44, 60)
    for wx0 in (24, 60, 96):
        window(m, '-z', z0 - 2, wx0, wx0 + 12, 44, 60)

    # Upper jettied floor: 4 large glowing leaded amber windows with mossy blooming flowerboxes!
    for wx0 in (16, 38, 80, 102):
        window(m, '+z', z1 + 7, wx0, wx0 + 14, 44, 63)
        # Wooden flowerbox beneath each upper window filled with ivy & warm blossoms!
        m.fill(m.box(wx0 - 1, 41, z1 + 8, wx0 + 15, 44, z1 + 12), WOOD_DARK[0])
        fol = m.box(wx0, 44, z1 + 8, wx0 + 14, 47, z1 + 12)
        fl_h = hash2(m.x, m.z + m.y * 3, 908 + wx0)
        m.fill(fol, np.where(fl_h < 0.25, GLOW[1], np.where(fl_h < 0.45, DYE_RED[0], pick(MOSS, fl_h))))

    # Tall NAVY DRY-FEATHER BANNER hanging proudly at center between the upper windows!
    bx, bz = 66, z1 + 10
    hem = 34.0 + np.abs(m.x - bx) * 0.55
    ban = (np.abs(m.x - bx) <= 9) & (yf <= 70) & (yf >= hem) & (m.z >= bz - 1) & (m.z <= bz + 1)
    bcol = pick(NAVY, hash2(m.x // 2, m.y // 2, 910))
    border = ban & ((np.abs(m.x - bx) == 9) | (m.y == 70) | (np.abs(yf - hem) <= 1.2))
    m.fill(ban, np.where(border, BRASS[0], bcol))
    _paint_feather_emblem(m, float(bx), 54.0, bz - 1, bz + 2, scale=0.88, color_idx=CLOTH_PALE[0])
    m.beam((bx - 11, 71, bz), (bx + 11, 71, bz), 2, [WOOD_DARK[0], BRASS[0]])

    # Covered front porch arcade (z=62..78) with stone pier bases, braced timber columns & warm lanterns!
    for px in (12, 48, 84, 120):
        stone_block(m, px - 4, px + 5, 0, 10, 70, 79, course=4, block=4, seed=912 + px, moss_below=3)
        m.beam((px, 10, 74), (px, 38, 74), 3, [WOOD_DARK[0], WOOD[2]])
        m.beam((px, 30, 74), (px, 36, 66), 2, [WOOD_DARK[1]])
    # Porch eave timber beam & warm glowing hanging iron lanterns under every bay!
    m.beam((10, 36, 74), (122, 36, 74), 3, [WOOD_DARK[0]])
    for lx in (30, 66, 102):
        m.beam((lx, 35, 74), (lx, 29, 74), 1, [IRON[0]])
        lantern(m, lx, 22, 74)

    # Cozy 'Matthew's Reservation' bench with folded navy coat & barrels tucked under the left porch!
    m.fill(m.box(19, 7, 64, 42, 9, 70), WOOD[1])
    for blx in (21, 38):
        m.fill(m.box(blx, 0, 65, blx + 2, 7, 69), WOOD_DARK[0])
    # Folded navy travel cloak draped over the left half of Matthew's bench!
    m.fill(m.box(21, 9, 64, 31, 13, 71), pick(NAVY, hash2(m.x, m.z, 914)))
    barrel(m, 106, 70)
    barrel(m, 114, 72)
    return m


def crossing_tavern_wing():
    """The Dry Feather — Right Cross-Gable Balcony Wing & Draped Navy Riverside Canopy (~6.0 x 6.25 x 5.75 m).

    Projecting riverside gable storey with carved wooden balcony, glowing amber mullioned windows,
    slate roof, and an open navy-canvas patio awning stretched on timber posts with hanging lanterns."""
    m = Model(96, 100, 92)
    yf = m.y.astype(float)
    x0, x1 = 4, 58
    z0, z1 = 10, 64

    # Ground stone footing + half-timbered wing body + jettied cross-gable upper storey!
    stone_block(m, x0, x1, 0, 10, z0, z1, course=4, block=6, seed=920, moss_below=4)
    timber_block(m, x0, x1, 10, 38, z0, z1, bay=13, rails=(24,), seed=921)
    timber_block(m, x0 - 1, x1 + 1, 38, 66, z0 - 1, z1 + 2, bay=13, rails=(52,), seed=922)
    # Cross-gable slate pitched roof facing +Z toward the patio & river!
    roof = Gable(m, x0 - 1, x1 + 1, z0 - 1, z1 + 4, eave=66, rise=30, axis='z', over=4, seed=923)
    roof.build(lambda mask: timber_block(m, x0 - 1, x1 + 1, 64, 98, z0 - 1, z1 + 4, bay=13, rails=(78,), seed=924, where=mask))
    roof_mask = (m.y >= 65) & np.isin(m.grid, SHINGLE)
    m.fill(roof_mask, np.where(hash2(m.x // 2, m.y // 2 + m.z, 925) < 0.45, DYE_BLUE[0], pick(SHINGLE, hash2(m.x, m.z, 926))))
    perch(m, (31, 97, 38))

    # Glowing mullioned amber windows on ground, balcony, gable attic, and east riverside wall!
    window(m, '+z', z1 - 1, 16, 32, 12, 29)
    window(m, '+z', z1 - 1, 38, 52, 12, 29)
    window(m, '+z', z1 + 1, 18, 44, 44, 62)
    window(m, '+z', z1 + 3, 25, 37, 70, 81)
    for wz0 in (20, 42):
        window(m, '+x', x1, wz0, wz0 + 12, 44, 60)
        window(m, '+x', x1 - 1, wz0, wz0 + 12, 14, 28)

    # Projecting carved timber UPPER BALCONY overlooking the riverside patio (z=64..78, y=36..52)!
    m.fill(m.box(x0 + 2, 36, z1, x1 - 2, 39, 78), planks(m.x, m.z, width=3, seed=927, shades=WOOD_DARK, vertical=False))
    for px in (x0 + 4, 31, x1 - 5):
        stone_block(m, px - 3, px + 4, 0, 9, 71, 78, course=3, block=4, seed=928 + px)
        m.beam((px, 9, 75), (px, 51, 75), 3, [WOOD_DARK[0], WOOD[2]])
    # Balustrade railing along the front & sides of the upper balcony!
    m.beam((x0 + 4, 50, 76), (x1 - 5, 50, 76), 2, [WOOD[1]])
    m.beam((x1 - 5, 50, z1), (x1 - 5, 50, 76), 2, [WOOD[1]])
    for bx in range(x0 + 8, x1 - 6, 4):
        m.beam((bx, 39, 76), (bx, 49, 76), 1, [WOOD[2]])
    for bz in range(z1 + 3, 76, 4):
        m.beam((x1 - 5, 39, bz), (x1 - 5, 49, bz), 1, [WOOD[2]])
    lantern(m, 20, 24, 75)
    lantern(m, 44, 24, 75)

    # DRAPED NAVY CANVAS RIVERSIDE PATIO AWNING stretching east toward the river (x=58..92, z=26..76)!
    for px, pz in ((90, 30), (90, 74)):
        stone_block(m, px - 3, px + 4, 0, 9, pz - 3, pz + 4, course=3, block=4, seed=930 + pz)
        m.beam((px, 9, pz), (px, 34, pz), 3, [WOOD_DARK[0], WOOD[2]])
    m.beam((58, 36, 30), (90, 32, 30), 2, [WOOD_DARK[0]])
    m.beam((58, 36, 74), (90, 32, 74), 2, [WOOD_DARK[0]])
    m.beam((90, 32, 28), (90, 32, 76), 2, [WOOD_DARK[0]])
    # Gently sagging scalloped navy canvas awning overhead!
    tx = np.clip((m.x - 58.0) / 32.0, 0.0, 1.0)
    tz = np.clip((m.z - 30.0) / 44.0, 0.0, 1.0)
    sag = -3.2 * np.sin(tz * math.pi) - 2.4 * np.sin(tx * math.pi)
    canopy_y = 37.0 - tx * 4.5 + sag
    awning = (m.x >= 58) & (m.x <= 91) & (m.z >= 29) & (m.z <= 75) & (np.abs(yf - canopy_y) <= 1.2)
    acol = pick(NAVY, hash2(m.x // 2, m.z // 2, 932))
    aborder = awning & ((m.z <= 30) | (m.z >= 74) | (m.x >= 90))
    m.fill(awning, np.where(aborder, BRASS[1], acol))
    # Hanging warm iron lanterns & small navy dry-feather pennant beneath the riverside awning!
    m.beam((74, 32, 74), (74, 26, 74), 1, [IRON[0]])
    lantern(m, 74, 19, 74)
    m.beam((90, 32, 52), (90, 26, 52), 1, [IRON[0]])
    lantern(m, 90, 19, 52)
    # Small navy feather pennant hanging beside the patio awning corner!
    pbx, pbz = 64, 75
    phem = 17.0 + np.abs(m.x - pbx) * 0.5
    pban = (np.abs(m.x - pbx) <= 5) & (yf <= 34) & (yf >= phem) & (m.z >= pbz - 1) & (m.z <= pbz)
    m.fill(pban, pick(NAVY, hash2(m.x, m.y, 933)))
    _paint_feather_emblem(m, float(pbx), 26.0, pbz - 1, pbz + 1, scale=0.45, color_idx=CLOTH_PALE[0])
    barrel(m, 64, 42)
    barrel(m, 64, 52)
    return m


def crossing_tavern_sign():
    """Ivy-wrapped stone pier & timber gantry sign for 'The Dry Feather' with warm hanging lantern."""
    m = Model(62, 66, 28)
    yf = m.y.astype(float)
    pz = 14
    # Heavy weathered ashlar stone plinth base (x=4..20, y=0..22) draped with lush ivy!
    stone_block(m, 4, 20, 0, 22, pz - 8, pz + 8, course=4, block=5, seed=940, moss_below=6)
    m.fill(m.box(3, 21, pz - 9, 21, 24, pz + 9), STONE[3])
    # Tall carved timber gantry post (x=12, y=22..62) + diagonal brace + horizontal arm (x=12..58, y=56).
    m.beam((12, 22, pz), (12, 62, pz), 4, [WOOD_DARK[0], WOOD[2]])
    m.beam((8, 56, pz), (58, 56, pz), 3, [WOOD_DARK[0], WOOD[1]])
    m.beam((12, 42, pz), (26, 56, pz), 3, [WOOD_DARK[1]])
    # Climbing ivy wrapping around the timber post & stone plinth.
    ivy_m = (np.abs(m.x - 12) <= 5) & (np.abs(m.z - pz) <= 6) & (m.y >= 10) & (m.y <= 54) & (hash2(m.x, m.y, 941) < 0.34) & (m.grid >= 0)
    m.fill(ivy_m, pick(MOSS + [IVY[2]], hash2(m.x, m.y, 942)))

    # Warm glowing hanging iron tavern lantern under the left gantry arm (x=20)!
    m.beam((20, 55, pz), (20, 47, pz), 1, [IRON[0]])
    lantern(m, 20, 38, pz)

    # Carved dark oak hanging signboard ('The Dry Feather') crowned with a golden Dry Feather!
    m.beam((30, 55, pz), (30, 49, pz), 1, [IRON[0]])
    m.beam((52, 55, pz), (52, 49, pz), 1, [IRON[0]])
    sign = m.box(26, 33, pz - 2, 57, 50, pz + 2)
    sborder = sign & ((m.x <= 27) | (m.x >= 55) | (m.y <= 34) | (m.y >= 48))
    m.fill(sign, np.where(sborder, BRASS[0], WOOD_DARK[0]))
    # Crisp carved gold lettering lines on both front (+Z) and back (-Z) faces!
    zface = (m.z == pz + 1) | (m.z == pz - 2)
    line1 = zface & (m.y >= 42) & (m.y <= 45) & (m.x >= 29) & (m.x <= 41) & (((m.x - 29) % 3) < 2)
    line2 = zface & (m.y >= 36) & (m.y <= 39) & (m.x >= 29) & (m.x <= 53) & (((m.x - 29) % 3) < 2) & (m.x != 38)
    m.fill(line1 | line2, PAPER[0])
    # Golden Dry Feather relief carved diagonally across the upper-right of the sign!
    _paint_feather_emblem(m, 47.0, 44.0, pz - 2, pz + 2, scale=0.68, color_idx=BRASS[0])
    # Ale barrel & small crate tucked at the stone pier base.
    barrel(m, 22, pz + 4)
    return m


def crossing_patio_table():
    """Candlelit heavy oak riverside patio table with twin benches, pewter mugs & wax candles."""
    m = Model(54, 24, 38)
    yf = m.y.astype(float)
    # Thick plank tabletop (x=8..46, y=10..13, z=12..26).
    m.fill(m.box(8, 10, 12, 46, 13, 26), planks(m.x, m.z, width=3, seed=950, shades=WOOD, vertical=False))
    m.fill(m.box(8, 9, 12, 46, 10, 26), WOOD_DARK[0])
    # Heavy trestle legs & stretcher bar.
    for lx in (13, 38):
        m.fill(m.box(lx, 0, 14, lx + 3, 10, 24), WOOD_DARK[0])
    m.beam((14, 3, 19), (40, 3, 19), 2, [WOOD_DARK[0]])
    # Twin long oak patio benches flanking front (z=30..36) & back (z=2..8)!
    for bz0 in (2, 30):
        m.fill(m.box(10, 6, bz0, 44, 8, bz0 + 6), planks(m.x, m.z, width=2, seed=951 + bz0, shades=WOOD, vertical=False))
        for lx in (14, 37):
            m.fill(m.box(lx, 0, bz0 + 1, lx + 3, 6, bz0 + 5), WOOD_DARK[0])
    # Pewter ale mugs (TIN/SILVER), glowing wax candles, and wooden plate on tabletop!
    for mx, mz in ((15, 16), (22, 21), (36, 17), (41, 22)):
        m.fill(m.box(mx, 13, mz, mx + 3, 17, mz + 3), TIN[0])
        m.fill(m.box(mx, 16, mz, mx + 3, 17, mz + 3), PAPER[0])  # Ale foam!
    for cx_c, cz_c, ch in ((26, 18, 5), (30, 17, 3)):
        m.fill(m.box(cx_c, 13, cz_c, cx_c + 2, 13 + ch, cz_c + 2), CANDLE[0])
        m.fill(m.box(cx_c, 13 + ch, cz_c, cx_c + 2, 15 + ch, cz_c + 2), GLOW[0])
    return m


def crossing_patio_fire():
    """Circular carved stone riverside patio fire-table with glowing embers & 4 oak tavern stools.
    HellfeatherFires attaches live warm orange flames and DDGI firelight to its center bowl."""
    m = Model(46, 22, 46)
    cx, cz = 22.5, 22.5
    dist = np.hypot(m.x - cx, m.z - cz)
    yf = m.y.astype(float)
    # Circular carved stone hearth plinth & thick stone table rim (y=0..12, r=12.5).
    rim = (yf >= 0) & (yf < 12) & (dist <= 12.2) & ((dist >= 8.2) | (yf < 7))
    scol = stone_courses(np.arctan2(m.z - cz, m.x - cx) * 14.0, yf, course=3, block=5, seed=960)[0]
    m.fill(rim, np.where(yf == 11, STONE[3], scol))
    # Iron brazier fire ring & heaped glowing orange-gold wood embers inside the hearth pit!
    m.fill((yf >= 9) & (yf < 14) & (dist <= 8.6) & (dist >= 7.2), IRON[0])
    mound_top = 11.5 + 2.8 * np.clip(1.0 - (dist / 7.5) ** 2, 0.0, 1.0)
    embers = (yf >= 7) & (dist < 7.4) & (yf < mound_top)
    m.fill(embers, np.where(dist < 3.6, GLOW[0], pick(EMBER, hash2(m.x, m.z + m.y * 3, 961))))
    # Four oak patio stools tucked around the warm stone fire-table!
    for sx, sz in ((2, 19), (37, 19), (19, 2), (19, 37)):
        m.fill(m.box(sx, 6, sz, sx + 7, 8, sz + 7), WOOD[1])
        m.fill(m.box(sx + 1, 0, sz + 1, sx + 3, 6, sz + 3), WOOD_DARK[0])
        m.fill(m.box(sx + 4, 0, sz + 4, sx + 6, 6, sz + 6), WOOD_DARK[0])
        m.fill(m.box(sx + 1, 0, sz + 4, sx + 3, 6, sz + 6), WOOD_DARK[0])
        m.fill(m.box(sx + 4, 0, sz + 1, sx + 6, 6, sz + 3), WOOD_DARK[0])
    return m


def crossing_raven_perch():
    """The Ravenkeeper's Perch & Feather Offering Station (right rim of the plaza).

    Matches the concept art's timber T-frame with perched black raven, hanging lantern,
    small raven pennant, and stacked wooden feather offering crates at the foot."""
    m = Model(48, 66, 32)
    pz = 14
    # Two vertical timber posts (x = 12 and x = 34) framed with a top perch beam at y = 52.
    stone_block(m, 9, 16, 0, 6, pz - 3, pz + 4, course=3, block=4, seed=470, moss_below=2)
    stone_block(m, 31, 38, 0, 6, pz - 3, pz + 4, course=3, block=4, seed=471, moss_below=2)
    m.beam((12, 5, pz), (12, 53, pz), 3, [WOOD_DARK[0], WOOD[2]])
    m.beam((34, 5, pz), (34, 53, pz), 3, [WOOD_DARK[0], WOOD[2]])
    m.beam((6, 53, pz), (41, 53, pz), 3, [WOOD_DARK[0], WOOD[1]])
    m.beam((12, 44, pz), (20, 52, pz), 2, [WOOD_DARK[1]])
    m.beam((34, 44, pz), (26, 52, pz), 2, [WOOD_DARK[1]])
    for bx in (12, 34):
        m.fill(m.box(bx - 2, 51, pz - 2, bx + 3, 55, pz + 3), IRON[1])

    # Small weathered navy pennant hanging on the left side (x = 15..25, y = 28..51).
    yf = m.y.astype(float)
    hem = 29.0 + np.abs(m.x - 20) * 0.4 + hash2(m.x, 1, 472) * 2.5
    pennant = (m.x >= 15) & (m.x <= 25) & (yf <= 51) & (yf >= hem) & (m.z >= pz) & (m.z <= pz + 1)
    m.fill(pennant, pick(NAVY, hash2(m.x // 2, m.y // 2, 473)))
    _paint_raven_emblem(m, 20.0, 41.0, pz, pz + 2, scale=0.45, color=CLOTH_PALE[0])

    # Hanging warm lantern suspended on the right inner beam (x = 29).
    m.beam((29, 52, pz), (29, 42, pz), 1, [IRON[0]])
    lantern(m, 29, 34, pz)

    # Glossy black Orran Raven perched prominently on top of the timber beam!
    raven(m, (24.0, 55.0, float(pz)), math.radians(135.0))
    perch(m, (15, 55, pz))
    perch(m, (36, 55, pz))

    # Wooden offering crate & iron-banded chest stacked at the base with black feathers & scrolls.
    crate = m.box(14, 0, pz - 5, 29, 13, pz + 6)
    m.fill(crate, planks(m.x + m.z, yf, width=3, seed=474, shades=WOOD, vertical=False))
    bands = crate & ((m.y == 2) | (m.y == 10) | ((m.x == 14) & (m.z == pz - 5)) | ((m.x == 28) & (m.z == pz + 5)))
    m.fill(bands, IRON[0])
    # Papers & black feather bundle resting on top of the crate.
    m.fill(m.box(16, 13, pz - 2, 22, 15, pz + 3), pick(PAPER, hash2(m.x, m.z, 475)))
    m.fill(m.box(23, 13, pz - 3, 28, 16, pz + 3), pick(QUILL_BLACK, hash2(m.x, m.y + m.z, 476)))
    # Side small barrel/box on the left foot.
    m.fill(m.box(4, 0, pz - 4, 11, 10, pz + 4), planks(m.x, yf, width=2, seed=477, shades=WOOD_DARK))
    m.fill(m.box(4, 10, pz - 4, 11, 11, pz + 4), WOOD_LIT[0])
    return m


def crossing_bench():
    """Sturdy medieval oak bench for the Feather Hearth Plaza rim."""
    m = Model(42, 16, 16)
    yf = m.y.astype(float)
    # Thick plank seat (y = 9..12).
    seat = m.box(2, 9, 3, 40, 12, 13)
    m.fill(seat, planks(m.z, m.x, width=3, seed=480, shades=WOOD, vertical=False))
    # Back lip trim.
    m.fill(m.box(2, 11, 3, 40, 13, 5), WOOD_DARK[0])
    # Carved stone-and-timber trestle legs on both ends.
    for lx in (6, 33):
        leg = m.box(lx, 0, 4, lx + 4, 9, 12)
        m.fill(leg, np.where(m.y < 3, STONE[1], WOOD_DARK[0]))
        m.fill(m.box(lx - 1, 0, 3, lx + 5, 2, 13), STONE[2])
    # Iron tie-bar connecting the legs.
    m.beam((8, 4, 8), (35, 4, 8), 2, [IRON[0]])
    return m


def crossing_crate_pile():
    """Stacked wooden offering crates, folded linen cloth, and leather pack."""
    m = Model(32, 22, 24)
    yf = m.y.astype(float)
    # Main wide wooden crate.
    c1 = m.box(2, 0, 4, 20, 13, 20)
    m.fill(c1, planks(m.x + m.z, yf, width=3, seed=490, shades=WOOD, vertical=False))
    frame1 = c1 & ((m.y < 2) | (m.y >= 11) | (m.x < 4) | (m.x >= 18))
    m.fill(frame1, WOOD_DARK[0])
    # Folded linen/canvas cloth rolls resting atop crate 1.
    m.fill(m.box(5, 13, 6, 17, 17, 13), pick(CANVAS, hash2(m.x, m.z, 491)))
    m.fill(m.box(6, 17, 7, 15, 19, 12), CLOTH_PALE[1])
    m.fill(m.box(9, 13, 6, 11, 20, 13), ROPE[0])
    # Smaller companion crate & leather satchel beside it.
    c2 = m.box(20, 0, 8, 30, 10, 19)
    m.fill(c2, planks(m.z, yf, width=2, seed=492, shades=WOOD_LIT, vertical=True))
    m.fill(c2 & ((m.y == 1) | (m.y == 8)), IRON[0])
    m.fill(m.box(22, 10, 10, 28, 14, 16), pick(LEATHER, hash2(m.x, m.y, 493)))
    return m


def crossing_lamp_post():
    """Carved stone-footed wrought-iron harbour streetlamp with scrolled arm & warm lantern."""
    m = Model(24, 58, 24)
    cx, cz = 11.5, 11.5
    yf = m.y.astype(float)
    # Stepped carved ashlar stone plinth base (y=0..12) with moss accents.
    stone_block(m, 6, 17, 0, 11, 6, 17, course=3, block=4, seed=970, moss_below=3)
    m.fill(m.box(5, 10, 5, 18, 12, 18), STONE[3])
    # Slender wrought-iron lamp shaft rising from y=12..51 with brass collar rings.
    m.beam((cx, 12, cz), (cx, 51, cz), 2, [IRON[0], IRON[1]])
    for ry in (15, 32, 48):
        m.fill(m.box(10, ry, 10, 14, ry + 2, 14), BRASS[1])
    # Finial spike + perch socket on top so live ravens can land on streetlamps!
    m.beam((cx, 51, cz), (cx, 55, cz), 1, [BRASS[0]])
    perch(m, (cx, 56, cz))
    # Scrolled wrought-iron hanging bracket reaching toward +Z (front) with warm amber lantern!
    m.beam((cx, 48, cz), (cx, 49, cz + 7), 1, [IRON[0]])
    m.beam((cx, 42, cz), (cx, 48, cz + 4), 1, [IRON[1]])
    m.beam((cx, 48, cz + 7), (cx, 44, cz + 7), 1, [IRON[0]])
    # Generous warm glowing 4-pane glass streetlamp hanging cleanly at (cx, 35..44, cz+7)!
    lx, lz = int(cx), int(cz + 7)
    m.fill(m.box(lx - 2, 43, lz - 2, lx + 3, 45, lz + 3), IRON[0])
    m.fill(m.box(lx - 1, 45, lz - 1, lx + 2, 46, lz + 2), BRASS[0])
    m.fill(m.box(lx - 2, 36, lz - 2, lx + 3, 43, lz + 3), GLOW[0])
    m.fill(m.box(lx - 2, 36, lz - 2, lx + 3, 43, lz + 3) & (((m.x == lx - 2) | (m.x == lx + 2)) & ((m.z == lz - 2) | (m.z == lz + 2))), IRON[0])
    m.fill(m.box(lx - 2, 35, lz - 2, lx + 3, 36, lz + 3), IRON[0])
    return m


def crossing_stone_planter():
    """Octagonal carved mossy ashlar planter bed brimming with lush shrubs & twilight blossoms."""
    m = Model(36, 26, 36)
    cx, cz = 17.5, 17.5
    yf = m.y.astype(float)
    dx, dz = np.abs(m.x - cx), np.abs(m.z - cz)
    octo = np.maximum(np.maximum(dx, dz), (dx + dz) * 0.72)
    # Carved ashlar stone basin (y=0..11) with beveled coping stone lip.
    wall = (yf >= 0) & (yf < 11) & (octo <= 14.5) & ((octo >= 10.5) | (yf < 6))
    scol = stone_courses((m.x + m.z) * 1.2, yf, course=3, block=5, seed=975)[0]
    moss_m = wall & (yf < 5) & (hash2(m.x, m.y + m.z, 976) < 0.28)
    m.fill(wall, np.where(yf == 10, STONE[3], np.where(moss_m, pick(MOSS, hash2(m.x, m.z, 977)), scol)))
    # Dark soil bed inside the planter (y=6..10).
    m.fill((yf >= 6) & (yf < 10) & (octo < 10.6), WOOD_DARK[0])
    # Sculpted domed boxwood & trailing ivy shrub mound with crimson & gold twilight blooms!
    r = np.hypot(m.x - cx, m.z - cz)
    canopy_top = 12.0 + 11.5 * np.clip(1.0 - (r / 12.8) ** 1.8, 0.0, 1.0) + (hash2(m.x // 2, m.z // 2, 978) - 0.5) * 3.2
    bush = (yf >= 10) & (r <= 12.6) & (yf <= canopy_top) & (hash2(m.x, m.y * 7 + m.z, 979) < 0.86)
    bh = hash2(m.x, m.y * 3 + m.z * 5, 980)
    # Lush moss-green foliage dotted with warm amber & crimson blossoms!
    bcol = np.where((yf > 15) & (bh < 0.11), GLOW[1], np.where((yf > 14) & (bh < 0.22), DYE_RED[0], pick(MOSS + [IVY[2]], bh)))
    m.fill(bush, bcol)
    # Trailing ivy cascading slightly over the front & side stone lips.
    drape = (octo >= 13.5) & (octo <= 15.4) & (yf >= 4) & (yf <= 11) & (hash2(m.x // 2, m.z // 2, 981) < 0.38) & (hash2(m.x, m.y, 982) < 0.65)
    m.fill(drape, pick(MOSS, hash2(m.x, m.y, 983)))
    return m


def crossing_market_stall():
    """Pilgrim's Market covered timber stall with navy-and-brass striped awning, cloth bolts & wares.

    Built facing +Z, then turned to +X, as the market stands along the island's west wall."""
    m = Model(64, 54, 44)
    yf = m.y.astype(float)
    # Four stone-footed timber corner posts (front slightly taller to pitch the awning!).
    for px, pz, top_y in ((6, 8, 42), (57, 8, 42), (6, 36, 48), (57, 36, 48)):
        stone_block(m, px - 2, px + 3, 0, 5, pz - 2, pz + 3, course=3, block=3, seed=985 + px + pz)
        m.beam((px, 5, pz), (px, top_y, pz), 3, [WOOD_DARK[0], WOOD[2]])
    # Perimeter timber eave beams & back plank wainscot.
    m.beam((6, 42, 8), (57, 42, 8), 2, [WOOD_DARK[0]])
    m.beam((6, 48, 36), (57, 48, 36), 2, [WOOD_DARK[0]])
    m.beam((6, 42, 8), (6, 48, 36), 2, [WOOD_DARK[0]])
    m.beam((57, 42, 8), (57, 48, 36), 2, [WOOD_DARK[0]])
    m.fill(m.box(8, 0, 8, 56, 22, 11), planks(m.x, yf, width=3, seed=986, shades=WOOD_DARK, vertical=False))

    # Striped navy & warm canvas slanted market awning with brass-trimmed scalloped valance!
    tz = np.clip((m.z - 6.0) / 32.0, 0.0, 1.0)
    sag = -1.8 * np.sin(tz * math.pi)
    roof_y = 42.0 + tz * 6.5 + sag
    awning = (m.x >= 4) & (m.x <= 59) & (m.z >= 6) & (m.z <= 38) & (np.abs(yf - roof_y) <= 1.2)
    stripe = ((m.x // 6) % 2) == 0
    acol = np.where(stripe, pick(NAVY, hash2(m.x // 2, m.z // 2, 987)), pick(CANVAS, hash2(m.x // 2, m.z // 2, 988)))
    m.fill(awning, acol)
    # Front scalloped awning valance flap at z=37..39!
    valance = (m.x >= 4) & (m.x <= 59) & (m.z >= 37) & (m.z <= 38) & (yf >= 42.0 + np.abs((m.x % 6) - 3) * 0.6) & (yf <= 48.0)
    m.fill(valance, np.where(yf <= 44.0, BRASS[0], np.where(stripe, NAVY[0], CANVAS[0])))

    # Oak market counter across front (x=8..56, y=0..15, z=22..34) draped with a navy cloth runner!
    m.fill(m.box(8, 0, 22, 56, 13, 33), planks(m.x, yf, width=3, seed=989, shades=WOOD, vertical=False))
    m.fill(m.box(7, 13, 21, 57, 15, 35), WOOD_LIT[0])
    m.fill(m.box(22, 3, 33, 42, 14, 35), pick(NAVY, hash2(m.x, m.y, 990)))
    _paint_feather_emblem(m, 32.0, 9.0, 33, 35, scale=0.45, color_idx=BRASS[0])

    # Market wares on the counter: rolled cloth bolts, woven baskets, potion jars & warm hanging lantern!
    m.fill(m.box(10, 15, 24, 21, 19, 31), pick(DYE_RED, hash2(m.x, m.z, 991)))
    m.fill(m.box(12, 19, 25, 20, 22, 30), pick(CLOTH_PALE, hash2(m.x, m.z, 992)))
    m.fill(m.box(26, 15, 24, 38, 18, 31), pick(BURLAP, hash2(m.x, m.z, 993)))
    for bx, col_i in ((42, GLOW[1]), (46, SPIRIT[1]), (50, ARCANE_VIOLET[1]), (53, DYE_RED[0])):
        m.fill(m.box(bx, 15, 25, bx + 2, 20, 28), col_i)
        m.fill(m.box(bx, 20, 25, bx + 2, 21, 28), PAPER[0])
    m.beam((14, 46, 35), (14, 38, 35), 1, [IRON[0]])
    lantern(m, 14, 30, 35)
    perch(m, (32, 50, 36))
    return m.turned()


def crossing_shrine():
    """The market's wayside shrine: a steep little slate roof on four posts over
    a stone back wall with a navy hanging, and before it an altar where a tall
    pale feather stands in a brass bowl among candles.

    Built facing +Z, then turned to +X, as it stands in line with the stalls."""
    m = Model(56, 76, 44)
    cx = 27.5
    yf = m.y.astype(float)
    # Two broad steps under everything, worn pale along the front edges.
    for x0, x1, z0, z1, y0, y1 in ((2, 54, 2, 42, 0, 3), (5, 51, 3, 37, 3, 6)):
        _, mortar, (row, col) = stone_courses(m.x + m.z * 1.0, yf, course=3, block=9, seed=1201 + y0)
        tone = pick([STONE[0], STONE[1], STONE[4]], hash2(row, col, 1203))
        rim = (m.x == x0) | (m.x == x1 - 1) | (m.z == z1 - 1)
        tone = np.where((m.y == y1 - 1) & rim, STONE[3], np.where(mortar & (m.y < y1 - 1), MORTAR[0], tone))
        m.fill(m.box(x0, y0, z0, x1, y1, z1), tone)
    moss = (m.grid >= 0) & (m.y < 3) & (hash2(m.x // 2, m.z // 2 + m.y, 1204) < 0.16)
    m.fill(moss, pick(MOSS, hash2(m.x, m.z, 1205)))

    # The back wall, and on it the hanging with the feather.
    stone_block(m, 9, 47, 6, 46, 5, 10, course=5, block=9, seed=1206, moss_below=5)
    cloth = m.box(17, 17, 11, 39, 46, 13) & (yf >= 20 - np.abs(m.x - cx) * 0.28)
    hem = (m.x <= 18) | (m.x >= 37) | (yf <= 22 - np.abs(m.x - cx) * 0.28)
    m.fill(cloth, np.where(hem, BRASS[0], pick(NAVY, hash2(m.x // 2, m.y // 2, 1207))))
    _paint_feather_emblem(m, cx, 33.5, 12, 12, scale=1.15, color_idx=CLOTH_PALE[0])
    m.beam((14, 46, 12), (41, 46, 12), 2, [BRASS[1]])

    # Four posts on stone feet, with knee braces up to the roof's plates.
    for px in (8, 47):
        for pz in (7, 27):
            stone_block(m, px - 2, px + 3, 6, 11, pz - 2, pz + 3, course=3, block=3, seed=1210 + px + pz, moss_below=0)
            m.beam((px, 11, pz), (px, 47, pz), 4, [WOOD[1], WOOD[0], WOOD[2]])
        inward = 1 if px < cx else -1
        m.beam((px, 36, 27), (px + inward * 9, 47, 27), 2, [WOOD[2]])
        m.beam((px, 47, 4), (px, 47, 31), 4, [WOOD_DARK[0]])
    m.beam((6, 48, 27), (49, 48, 27), 4, [WOOD[1]])

    # The roof: ridge from back to front, sweeping out at the eaves.
    off = np.abs(m.x - cx)
    share = np.clip(off / 27.0, 0.0, 1.0)
    top = 47.0 + 23.0 * (1.0 - share) ** 1.25
    over = (m.z >= 2) & (m.z <= 32) & (off <= 26.0)
    row = np.floor(share * 11.0).astype(int)
    col = np.floor((m.z + (row % 2) * 2.0) / 4.0).astype(int)
    slate = pick([DYE_BLUE[0], DYE_BLUE[1], NAVY[2], SHINGLE[0], DYE_BLUE[2]], hash2(row, col, 1215))
    slate = np.where(share * 11.0 - row > 0.72, SHINGLE[3], slate)
    m.fill(over & (yf <= top) & (yf >= top - 3.4), slate)
    # Carved boards along the front edge, a gilded ridge and its finial.
    m.fill((m.z >= 32) & (m.z <= 33) & (off <= 26.0) & (yf <= top + 0.6) & (yf >= top - 4.0), np.where(yf > top - 0.8, BRASS[0], WOOD[0]))
    m.beam((cx, 70, 3), (cx, 70, 33), 2, [BRASS[1], BRASS[0]])
    m.beam((cx, 70, 33), (cx, 75, 33), 2, [BRASS[0]])
    perch(m, (int(cx), 72, 14))

    # The altar, with a runner over its front, stands out from under the roof.
    stone_block(m, 15, 41, 6, 17, 20, 33, course=4, block=8, seed=1220, moss_below=0)
    m.fill(m.box(13, 17, 18, 43, 19, 35), STONE[3])
    m.fill(m.box(22, 9, 33, 34, 19, 36), np.where(m.y <= 10, BRASS[0], pick(DYE_RED, hash2(m.x // 2, m.y // 2, 1221))))
    m.fill(m.box(22, 18, 18, 34, 20, 36), pick(DYE_RED, hash2(m.x // 2, m.z // 2, 1222)))
    # The bowl of ash, and the great feather standing in it.
    bz = 27
    ring = np.hypot(m.x - cx, m.z - bz)
    m.fill((m.y >= 20) & (m.y <= 24) & (ring <= 2.4 + (yf - 20) * 0.7) , np.where(m.y == 24, np.where(ring > 3.6, BRASS[0], QUILL_ASH[2]), BRASS[1]))
    s = (yf - 24.0) / 20.0
    bend = cx + 2.4 * np.sin(np.clip(s, 0.0, 1.0) * math.pi * 0.8) - 1.2
    half = np.where((s > 0.2) & (s <= 1.0), 4.2 * np.sin(np.clip((s - 0.2) / 0.8, 0.0, 1.0) * math.pi) ** 0.7 + 0.4, 0.0)
    vane = (np.abs(m.x - bend) <= half) & (np.abs(m.z - bz) <= 0.6)
    notch = ((m.y + (np.abs(m.x - bend)).astype(int)) % 7 == 0) & (np.abs(m.x - bend) > half * 0.55)
    m.fill(vane & ~notch, np.where(yf + np.abs(m.x - bend) * 0.6 > 42, SILVER[1], np.where(np.abs(m.x - bend) > half * 0.6, CLOTH_PALE[0], SILVER[2])))
    m.fill((s >= 0.0) & (s <= 0.95) & (np.abs(m.x - bend) <= 0.6) & (np.abs(m.z - bz) <= 1.0), BRASS[0])

    # Candles on the altar and down the steps, some burnt lower than others.
    for x, z, y, tall in ((15, 31, 19, 6), (18, 28, 19, 4), (16, 24, 19, 8), (40, 31, 19, 5), (37, 28, 19, 7), (39, 23, 19, 4),
                          (9, 34, 6, 5), (12, 35, 6, 3), (45, 34, 6, 4), (42, 35, 6, 6), (4, 39, 3, 4), (8, 40, 3, 3), (50, 39, 3, 5), (46, 40, 3, 3)):
        m.fill(m.box(x - 1, y, z - 1, x + 2, y + 1, z + 2), CANDLE[0])
        m.fill(m.box(x, y, z, x + 2, y + tall, z + 2), CANDLE[0])
        m.fill(m.box(x, y + tall, z, x + 1, y + tall + 2, z + 1), GLOW[0])
    # Black feathers left as offerings at the altar's foot.
    for x, z, dx, dz in ((20, 39, 7, 1), (30, 40, 6, -2), (36, 38, 4, 2)):
        m.beam((x, 3, z), (x + dx, 3, z + dz), 1, [QUILL_BLACK[1]])
        m.beam((x + 1, 3, z + 1), (x + dx - 2, 3, z + dz + 1), 1, [QUILL_BLACK[2]])
    return m.turned()


def crossing_signpost():
    """Carved stone-footed oak crossroads directional signpost for Orra's Crossing promenades."""
    m = Model(28, 50, 28)
    cx, cz = 14, 14
    yf = m.y.astype(float)
    # Compact ashlar stone plinth base (y=0..8) & sturdy square oak post (y=8..48).
    stone_block(m, 9, 19, 0, 8, 9, 19, course=3, block=4, seed=995, moss_below=3)
    m.fill(m.box(12, 8, 12, 16, 47, 16), planks(m.x + m.z, yf, width=2, seed=996, shades=WOOD_DARK))
    m.fill(m.box(11, 46, 11, 17, 48, 17), BRASS[1])
    # Four directional wooden arrow planks pointing N/S/E/W at staggered heights!
    # +X arrow (y=38..43)
    ax_p = (m.x >= 16) & (m.x <= 26) & (m.y >= 38) & (m.y <= 43) & (m.z >= 13) & (m.z <= 15) & (np.abs(yf - 40.5) <= np.maximum(0.5, (26.5 - m.x) * 0.75))
    m.fill(ax_p, WOOD[1])
    m.fill(ax_p & (m.y == 40) & (m.x >= 18) & (m.x <= 23), PAPER[0])
    # -X arrow (y=32..37)
    ax_n = (m.x >= 2) & (m.x <= 12) & (m.y >= 32) & (m.y <= 37) & (m.z >= 13) & (m.z <= 15) & (np.abs(yf - 34.5) <= np.maximum(0.5, (m.x - 1.5) * 0.75))
    m.fill(ax_n, WOOD[1])
    m.fill(ax_n & (m.y == 34) & (m.x >= 5) & (m.x <= 10), PAPER[0])
    # +Z arrow (y=26..31)
    az_p = (m.z >= 16) & (m.z <= 26) & (m.y >= 26) & (m.y <= 31) & (m.x >= 13) & (m.x <= 15) & (np.abs(yf - 28.5) <= np.maximum(0.5, (26.5 - m.z) * 0.75))
    m.fill(az_p, WOOD[2])
    m.fill(az_p & (m.y == 28) & (m.z >= 18) & (m.z <= 23), PAPER[0])
    # -Z arrow (y=20..25)
    az_n = (m.z >= 2) & (m.z <= 12) & (m.y >= 20) & (m.y <= 25) & (m.x >= 13) & (m.x <= 15) & (np.abs(yf - 22.5) <= np.maximum(0.5, (m.z - 1.5) * 0.75))
    m.fill(az_n, WOOD[2])
    m.fill(az_n & (m.y == 22) & (m.z >= 5) & (m.z <= 10), PAPER[0])
    perch(m, (14, 49, 14))
    return m


# --- The island's outer wall: stone facing over the terrain's flat faces ---
# The terrain (OrrasCrossing.OutsideWall) gives the wall its bulk in 0.125 cells.
# These pieces put real blocks on it, each standing out by its own depth over
# recessed mortar. y = 0 is the water, 5 cells below the quay, so in these fine
# voxels the footing's top is at 12, the deck at 64, the parapet's top at 76 and a
# pier's at 82. Pieces are cut in multiples of 4 voxels, as placements stand on
# whole cells. Only the sides toward the camera, +X and +Z, are ever seen.

def _facing(m, where_, out, along, y, course, long_, seed, deep=(3, 5), damp=20):
    """Lays blocks on a face in a plain running bond: deep dark joints, and each
    block standing out by its own depth. where_ is the room for them, out the
    distance from the face (1 is the first voxel), along the way along it."""
    row = np.floor(y / course).astype(int)
    shifted = along + (row % 2) * (long_ // 2)
    col = np.floor(shifted / long_).astype(int)
    in_x = shifted - col * long_
    in_y = y - row * course
    joint = (in_x < 2.0) | (in_y < 2.0)
    depth = deep[0] + np.floor(hash2(row, col, seed + 2) * (deep[1] - deep[0] + 0.999))
    # The outermost layer is cut back at the block's edges, so they look dressed.
    edge = (in_x < 3.0) | (in_x >= long_ - 1.0) | (in_y < 3.0) | (in_y >= course - 1.0)
    solid = where_ & ~joint & (out <= np.where(edge, depth - 1, depth))
    tone = pick([STONE[1], STONE[0], STONE[4], STONE[0], STONE[2]], hash2(row, col, seed + 4))
    # Worn pale along the top edge, dark along the bottom one.
    tone = np.where(in_y >= course - 1.0, STONE[3], np.where(in_y < 3.0, STONE[5], tone))
    moss = hash2(np.floor(along / 4).astype(int), np.floor(y / 2).astype(int), seed + 6) < np.clip((damp - y) / 16.0, 0.0, 0.6)
    tone = np.where(moss, pick(MOSS[:2], hash2(np.floor(along).astype(int), np.floor(y).astype(int), seed + 5)), tone)
    m.fill(where_ & (out <= 1), PITCH[0])
    m.fill(solid, tone)


def crossing_wall(length, seed):
    """A stretch of wall between two piers, facing +Z."""
    m = Model(length, 76, 8)
    out = m.z + 1
    _facing(m, (m.y >= 12) & (m.y < 60), out, m.x, m.y - 10 + 800, 10, 19, seed, damp=808)
    # The band at the deck, the parapet above it and its coping.
    _facing(m, (m.y >= 64) & (m.y < 73), out, m.x, m.y - 63, 10, 19, seed + 20, deep=(3, 4), damp=-50)
    for low, high, deep, step, at in ((60, 64, 6, 19, 5), (73, 76, 6, 19, 14)):
        course = (m.y >= low) & (m.y < high) & (out <= deep)
        joint = (m.x + at) % step == 0
        rounded = (out == deep) & ((m.y == low) | joint)
        block = np.floor((m.x + at) / step).astype(int)
        m.fill(course & ~rounded, np.where(joint, STONE[5], np.where(m.y == high - 1, STONE[3], pick([STONE[0], STONE[3], STONE[0]], hash2(block, low, seed)))))
    # The footing: big rough stones, dark and mossy, just out of the water.
    block = np.floor((m.x + hash2(m.y * 0, seed, 3) * 9) / 15).astype(int)
    tall = 11 + np.floor(hash2(block, 1, seed + 30) * 2.99)
    deep = 7 + np.floor(hash2(block, 2, seed + 31) * 1.99)
    joint = np.floor(m.x + hash2(m.y * 0, seed, 3) * 9) % 15 == 0
    rock = (m.y < tall) & (m.z < deep) & ~(joint & ((m.z >= 6) | (m.y >= 12)))
    grain = hash2(m.x * 3 + m.z, m.y, seed + 32)
    m.fill(rock, np.where((grain < 0.3) & (m.y > 6), pick(MOSS[:2], hash2(m.x, m.y, seed + 33)), pick([STONE[5], STONE[2]], hash2(block, 4, seed + 34))))
    # Hold the full size, so trimming cannot move the piece off its cells.
    for x in (0, length - 1):
        m.grid[x, 0, 0] = m.grid[x, 0, 7] = m.grid[x, 75, 0] = STONE[5]
    return m


def _wall_pier(m, core_x, core_z, face_x, face_z, seed):
    """Facing for a pier and the buttress below it. core_x and core_z tell how
    far a voxel is outside the buttress on each axis, face_x and face_z how far
    it is past the wall's faces."""
    past = np.maximum(np.maximum(face_x, face_z), 0)
    outside = np.maximum(core_x, core_z)
    front = core_z >= core_x
    along = np.where(front, m.x, m.z + 40)
    body = (m.y < 56 - past) & (outside >= 1)
    _facing(m, body, outside, along, m.y + 800, 10, 14, seed, deep=(2, 3), damp=818)
    # Sloped slabs shed the rain off the buttress.
    slope = (m.y >= 55 - past) & (m.y < 58 - past) & (outside <= 2) & (past >= 1)
    m.fill(slope, np.where(past % 6 == 0, STONE[5], STONE[3]))
    # The pier over the parapet, and its cap.
    out = np.maximum(face_x, face_z)
    upper = (m.y >= 58) & (m.y < 78) & (out >= 1) & (core_x <= 1)
    along = np.where(face_z >= face_x, m.x, m.z + 40)
    _facing(m, upper, out, along, m.y - 58, 10, 14, seed + 40, deep=(3, 4), damp=-50)
    cap = (m.y >= 78) & (m.y < 82) & (out >= 1) & (out <= 5) & ~((out == 5) & (m.y == 78))
    m.fill(cap, np.where(m.y == 81, STONE[3], STONE[0]))
    # A rough plinth in the water.
    grain = hash2(m.x * 3 + m.z, m.y, seed + 50)
    m.fill((m.y < 13) & (outside >= 1) & (outside <= 4) & ~((outside == 4) & (m.y == 12)), np.where((grain < 0.3) & (m.y > 6), pick(MOSS[:2], grain * 3), STONE[5]))


def crossing_wall_pier():
    """A pier along the wall, facing +Z."""
    m = Model(28, 82, 16)
    side = np.maximum(4 - m.x, m.x - 23)
    side = np.maximum(side, 0)
    _wall_pier(m, side, m.z - 11, np.zeros_like(m.z), m.z + 1, 901)
    m.fill((m.y >= 58) & ((m.x < 3) | (m.x > 24)), -1)
    for x in (0, 27):
        m.grid[x, 0, 0] = m.grid[x, 0, 15] = STONE[5]
    return m


def crossing_wall_corner():
    """The pier at the island's south corner, seen from both sides."""
    m = Model(28, 82, 20)
    # From 30.0, 18.0: the wall's faces are at 12 and 6, the buttress's at 24 and 18.
    _wall_pier(m, np.maximum(m.x - 23, 0), np.maximum(m.z - 17, 0), m.x - 11, m.z - 5, 911)
    m.fill((m.x < 12) & (m.z < 6), -1)
    m.grid[0, 0, 19] = m.grid[27, 0, 0] = m.grid[27, 0, 19] = STONE[5]
    return m


def crossing_cherry(seed):
    """A great cherry tree. The trunk forks into crooked limbs, the limbs into
    boughs and the boughs into twigs, and the blossom sits on the twigs: many
    small flat sprays, in loose tiers with dark gaps between them, where the
    wood shows. 7.8 units wide and about 7 tall. A spray reaches the model's
    edge on every side, so the trunk's foot stays in the middle."""
    rng = np.random.default_rng(seed)
    reach = 62
    size = reach * 2 + 1
    m = Model(size, 124, size)
    c = float(reach)
    bark = [CHERRY_BARK[0], CHERRY_BARK[1], CHERRY_BARK[0], CHERRY_BARK[2], CHERRY_BARK[3]]
    sprays = []

    def limb(points, thick, thin):
        """A crooked timber through the points, thinning along the way."""
        for k in range(len(points) - 1):
            share = k / max(1, len(points) - 2)
            m.beam(points[k], points[k + 1], max(1, int(round(thick + (thin - thick) * share))), bark)

    def spray(at, wide):
        sprays.append((at, wide, wide * rng.uniform(0.42, 0.58)))

    def grow(start, angle, rise, length, thick, level):
        """A bough from start, bending a little at every joint. It gives off
        side boughs to the left and right in turn, and ends in blossom."""
        joints = 4 if level < 2 else 3
        step = length / joints
        points = [start]
        side = rng.choice([-1.0, 1.0])
        x, y, z = start
        for k in range(joints):
            angle += rng.uniform(-0.30, 0.30)
            # Limbs climb out of the fork, level off, and bow down at the tip.
            climb = rise * (1.0 - 0.45 * k)
            x += math.cos(angle) * step
            z += math.sin(angle) * step
            y += climb * step
            y = max(y, 54.0)
            # A bough ends where it would leave the crown's round outline.
            if math.hypot(x - c, z - c) > reach - 8.0:
                x, y, z = points[-1]
                break
            points.append((x, y, z))
            if level < 2 and (k > 0 or level > 0):
                side = -side
                grow((x, y, z), angle + side * rng.uniform(0.65, 1.05), rise * 0.5 + rng.uniform(0.10, 0.35),
                     length * rng.uniform(0.42, 0.58), thick * 0.55, level + 1)
            if level == 2 and k > 0:
                spray((x + rng.uniform(-2.0, 2.0), y + 1.0, z + rng.uniform(-2.0, 2.0)), rng.uniform(5.0, 8.0))
        if len(points) > 1:
            limb(points, thick, max(1.0, thick * 0.4))
        spray((x, y + 1.0, z), rng.uniform(6.5, 9.5))

    # Roots flaring into the trunk, which leans one way and back.
    lean = rng.uniform(0.0, 2.0 * math.pi)
    lx, lz = math.cos(lean), math.sin(lean)
    for k in range(6):
        a = lean + k * math.pi / 3.0 + rng.uniform(-0.25, 0.25)
        far = rng.uniform(9.0, 12.0)
        limb([(c + math.cos(a) * far, 1, c + math.sin(a) * far), (c + math.cos(a) * 5.0, 4, c + math.sin(a) * 5.0), (c, 10, c)], 4, 6)
    low = (c + lx * 2.0, 18, c + lz * 2.0)
    fork = (c - lx * 3.0, 38, c - lz * 3.0)
    limb([(c, 0, c), low, fork], 11, 9)

    # The lower tier: long limbs, reaching far out and almost level at the end.
    count = 6
    for k in range(count):
        a = lean + k * 2.0 * math.pi / count + rng.uniform(-0.2, 0.2)
        grow((fork[0], fork[1] - rng.uniform(0.0, 8.0), fork[2]), a, rng.uniform(0.75, 1.05), rng.uniform(50.0, 60.0), 6.5, 0)
    # The leader carries an upper tier of shorter, steeper limbs, and the top.
    mid = (c + lx * 3.0, 58, c + lz * 3.0)
    crown = (c + lx * 1.0, 80, c + lz * 1.0)
    limb([fork, mid, crown], 8, 4)
    for k in range(4):
        a = lean + 0.5 + k * 0.5 * math.pi + rng.uniform(-0.25, 0.25)
        grow((mid[0], mid[1] + k * 3.0, mid[2]), a, rng.uniform(1.0, 1.3), rng.uniform(32.0, 38.0), 4.5, 0)
    for k in range(3):
        a = lean + k * 2.0 * math.pi / 3.0 + rng.uniform(-0.3, 0.3)
        grow(crown, a, rng.uniform(1.1, 1.5), rng.uniform(16.0, 21.0), 3.0, 1)
    # A twig from the outermost spray to the model's edge, on all four sides.
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        at = max((s[0] for s in sprays), key=lambda q: (q[0] - c) * dx + (q[2] - c) * dz)
        tip = (c + dx * (reach - 6.0) if dx else at[0], at[1] - 2.0, c + dz * (reach - 6.0) if dz else at[2])
        limb([at, tip], 2, 1)
        limb([tip, (c + dx * reach if dx else at[0], tip[1], c + dz * reach if dz else at[2])], 1, 1)
        sprays.append((tip, 6.5, 3.2))

    # Each spray is a loose pad of tufts, small blocks of petals on a twig: close
    # together in the middle, apart at the rim, where they also hang lower. A
    # tuft's tone falls from pale on top to deep underneath.
    rough = hash2((m.x // 2) * 131 + m.y // 2, (m.z // 2) * 17 + (m.y // 2) * 7, seed)
    speck = hash2(m.x * 7 + m.y, m.z * 3 + m.y * 11, seed + 1)
    blossom = np.zeros(m.grid.shape, dtype=bool)
    strand = np.zeros(m.grid.shape, dtype=bool)
    shade = np.full(m.grid.shape, 9.0)
    for (x, y, z), wide, tall in sprays:
        for _ in range(int(wide * 1.7)):
            turn = rng.uniform(0.0, 2.0 * math.pi)
            out = math.sqrt(rng.uniform(0.0, 1.0))
            half = rng.uniform(1.3, 2.6) - out * 0.5
            at = (x + math.cos(turn) * out * wide, y + (1.0 - out * out) * tall * rng.uniform(0.3, 1.0) - out * 1.5, z + math.sin(turn) * out * wide)
            at = [min(max(v, half), size - 1 - half) if n != 1 else v for n, v in enumerate(at)]
            box = tuple(slice(max(0, int(round(v - h))), int(round(v + h)) + 1) for v, h in zip(at, (half, half * 0.75, half)))
            # The tuft's corners are knocked off.
            far = (np.abs(m.x[box] - at[0]) + np.abs(m.z[box] - at[2])) / half + np.abs(m.y[box] - at[1]) / (half * 1.4)
            here = far <= 2.1
            blossom[box] |= here
            lift = (at[1] - y) / tall
            shade[box] = np.where(here, np.minimum(shade[box], 0.46 - lift * 0.30 - (m.y[box] - at[1]) / half * 0.30), shade[box])
            # A strand of petals hangs off some of the tufts at the rim.
            if out > 0.75 and rng.uniform() < 0.10:
                px, py, pz = int(at[0]), int(at[1]), int(at[2])
                strand[px, max(40, py - int(rng.uniform(4.0, 10.0))):py, pz] = True
    # Blossom with more blossom close above it lies in the shade.
    above = np.cumsum(blossom[:, ::-1, :], axis=1)[:, ::-1, :] - blossom
    tone = np.clip(shade + np.minimum(above, 12) * 0.036 + (rough - 0.5) * 0.14 + (speck - 0.5) * 0.10, 0.0, 0.999)
    m.fill(strand & (m.grid < 0) & (m.y > 40), CHERRY[2])
    # The wood runs through the sprays and shows here and there.
    m.fill(blossom & ((m.grid < 0) | (speck > 0.35)), pick(CHERRY, tone))
    # Mark the four sides, so trimming cannot shift the trunk off center.
    for x, z in ((0, reach), (size - 1, reach), (reach, 0), (reach, size - 1)):
        if not (m.grid[x, :, :] if z == reach else m.grid[:, :, z]).max() >= 0:
            raise ValueError(f'cherry {seed}: no blossom reaches the side at {x}, {z}')
    # The raven's perch: the highest blossom.
    top = np.argwhere(m.grid >= 0)
    top = top[top[:, 1].argmax()]
    print('top', top, 'sprays', len(sprays))
    perch(m, (int(top[0]), int(top[1]), int(top[2])))
    return m


RECIPES = {
    'CrossingHearth': crossing_hearth,
    'CrossingBrazierPillar': crossing_brazier_pillar,
    'CrossingNewelPillar': crossing_newel_pillar,
    'CrossingBanner': crossing_banner,
    'CrossingRavenPerch': crossing_raven_perch,
    'CrossingBench': crossing_bench,
    'CrossingCratePile': crossing_crate_pile,
    'CrossingActBanner1': lambda: crossing_act_banner(1),
    'CrossingActBanner2': lambda: crossing_act_banner(2),
    'CrossingActBanner3': lambda: crossing_act_banner(3),
    'CrossingActBanner4': lambda: crossing_act_banner(4),
    'CrossingActBanner5': lambda: crossing_act_banner(5),
    'CrossingActBanner6': lambda: crossing_act_banner(6),
    'CrossingCircleGlow': crossing_circle_glow,
    'CrossingArenaGlow': crossing_arena_glow,
    'CrossingArcadeCenter': crossing_arcade_center,
    'CrossingArcadeWingL': lambda: crossing_arcade_wing('left'),
    'CrossingArcadeWingR': lambda: crossing_arcade_wing('right'),
    'CrossingRuneCounter': crossing_rune_counter,
    'CrossingForge': crossing_forge,
    'CrossingQuayArchL': crossing_quay_arch_left,
    'CrossingQuayArchC': crossing_quay_arch_center,
    'CrossingQuayArchR': crossing_quay_arch_right,
    'CrossingQuayStairs': crossing_quay_stairs,
    'CrossingDockCrane': crossing_dock_crane,
    'CrossingBarge': crossing_barge,
    'CrossingSkiff': crossing_skiff,
    'CrossingQuayBollard': crossing_quay_bollard,
    'CrossingMothArch': crossing_moth_arch,
    'CrossingMothStairs': crossing_moth_stairs,
    'CrossingTavernMain': crossing_tavern_main,
    'CrossingTavernWing': crossing_tavern_wing,
    'CrossingTavernSign': crossing_tavern_sign,
    'CrossingPatioTable': crossing_patio_table,
    'CrossingPatioFire': crossing_patio_fire,
    'CrossingLampPost': crossing_lamp_post,
    'CrossingStonePlanter': crossing_stone_planter,
    'CrossingMarketStall': crossing_market_stall,
    'CrossingShrine': crossing_shrine,
    'CrossingSignpost': crossing_signpost,
    'CrossingWallZ': lambda: crossing_wall(76, 871),
    'CrossingWallZB': lambda: crossing_wall(76, 877),
    'CrossingWallX': lambda: crossing_wall(76, 881).turned(),
    'CrossingWallXB': lambda: crossing_wall(76, 887).turned(),
    'CrossingWallXShort': lambda: crossing_wall(36, 891).turned(),
    'CrossingWallPierZ': crossing_wall_pier,
    'CrossingWallPierX': lambda: crossing_wall_pier().turned(),
    'CrossingWallCorner': crossing_wall_corner,
    'CrossingCherryA': lambda: crossing_cherry(11),
    'CrossingCherryB': lambda: crossing_cherry(29),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    for name in args.names or RECIPES:
        buildings.build(name, args.preview, RECIPES)


if __name__ == '__main__':
    main()
