"""Act II's Hospice Road and Thornmere props, and Act I's Orra's Hill
waymarks (FeatherShrine, Gibbet): recipes built from kit.py, house.py and
camp.py parts, as buildings.py's are. 0.0625-unit voxels, +Z toward the
camera. act2.MODELS lists each one, so inspect_models.py scores it against its
sheet in Assets/Reference/Act2.

    python Tools/Models/road.py                        build every recipe
    python Tools/Models/road.py RoadGibbet --preview   build some, with renders
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buildings  # noqa: E402
from camp import canvas_colors, cloth_drape, feather, hooped_cover, iron_lantern, plank_box, ribbon, staved_barrel, studs, wheel  # noqa: E402
from kit import (CANDLE, CLOTH_GREY, CLOTH_PALE, DYE_BLUE, DYE_RED, DYE_YELLOW, FEATHER_GREY, FEATHER_PALE, FELT, IRON, MOSS, MUD, RAVEN,  # noqa: E402
                 ROPE, SHINGLE, SOOT, STONE, WATER, WOOD, WOOD_DARK, CANVAS, CANVAS_OILED, Model, hash2, perch, pick,
                 shingles)
from house import stone_block  # noqa: E402


def timber(m, x0, x1, y0, y1, z0, z1, seed):
    """A squared beam: dark grain running along its longest side, iron-dark
    checks where it has split."""
    size = (x1 - x0, y1 - y0, z1 - z0)
    run = 'xyz'[int(np.argmax(size))]
    across = 'y' if run != 'y' else 'x'
    plank_box(m, x0, x1, y0, y1, z0, z1, seed, run=run, across=across, width=2)
    axes = {'x': m.x, 'y': m.y, 'z': m.z}
    split = m.box(x0, y0, z0, x1, y1, z1) & (hash2(axes[run] // 5, axes[across], seed + 1) < 0.06)
    m.fill(split, WOOD_DARK[1])


def iron_band(m, x0, x1, y0, y1, z0, z1):
    """An iron strap round a beam, a voxel proud, with rivet heads."""
    band = m.box(x0 - 1, y0, z0 - 1, x1 + 1, y1, z1 + 1) & ~m.box(x0, y0, z0, x1, y1, z1)
    m.fill(band, np.where(hash2(m.x + m.z, m.y, 600) < 0.2, IRON[1], IRON[0]))


def post(m, cx, cz, top, half=2, seed=610, bands=(14, 40)):
    """An upright gallows post on a foot of fieldstone, braced by four
    diagonal struts, iron bands round it."""
    stone_block(m, cx - half - 4, cx + half + 5, 0, 5, cz - half - 3, cz + half + 4, course=2, block=4, seed=seed, moss_below=3)
    timber(m, cx - half, cx + half + 1, 4, top, cz - half, cz + half + 1, seed + 1)
    for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        m.beam((cx + dx * 6, 5, cz + dz * 4), (cx + dx * (half + 0.5), 15, cz + dz * (half + 0.5)), 2, [WOOD[1], WOOD[2]])
    for y in bands:
        iron_band(m, cx - half, cx + half + 1, y, y + 2, cz - half, cz + half + 1)


def banner(m, x, top, z, length, seed):
    """A ragged madder banner with a pale cross hung from a beam."""
    cloth_drape(m, x - 2, x + 3, z, top, length, DYE_RED, seed, mark=CLOTH_PALE[1])


def noose(m, x, top, z, drop):
    """A rope from a beam to a loop."""
    m.beam((x, top, z), (x, top - drop, z), 1, [ROPE[0], ROPE[1]])
    m.fill((np.abs(np.hypot(m.x - x, m.y - (top - drop - 2.5)) - 2.0) < 0.7) & (m.z == z), ROPE[1])
    m.fill(m.box(x - 1, top - drop, z - 1, x + 2, top - drop + 2, z + 2), ROPE[0])


def hanged(m, x, top, z, seed):
    """A hooded body in grey pilgrim wool hung from a rope, head lolled to
    one side, a red tithe cloth at the waist, bare grey feet."""
    yf = m.y.astype(float)
    m.beam((x, top, z - 4), (x, top - 3, z), 1, [ROPE[0], ROPE[1]])
    m.beam((x, top - 3, z), (x, top - 6, z), 1, [ROPE[0], ROPE[1]])
    head_y = top - 9
    m.ellipsoid((x + 0.8, head_y, z), (2.6, 3.0, 2.6), FELT[1])
    m.fill((np.hypot(m.x - x - 1.2, m.z - z - 1.6) < 1.6) & (np.abs(yf - head_y + 0.5) < 1.6), SOOT[0])
    robe_r = 2.8 + np.clip(head_y - 3 - yf, 0, None) * 0.12
    body = (np.hypot(m.x - x, (m.z - z) * 1.25) <= robe_r) & (yf < head_y - 2) & (yf > head_y - 25 + hash2(m.x, m.z, seed) * 3)
    m.fill(body, pick([CLOTH_GREY[1], FELT[1], CLOTH_GREY[0]], hash2(m.x, m.y // 3, seed + 1)))
    m.fill(body & (np.abs(yf - (head_y - 12)) < 1.0), ROPE[1])
    m.fill(body & (yf < head_y - 13) & (yf > head_y - 20) & (m.z > z) & (np.abs(m.x - x) < 1.5), DYE_RED[1])
    for dx in (-1, 1):
        m.beam((x + dx, head_y - 25, z), (x + dx, head_y - 28, z + 0.5), 1, [CLOTH_PALE[1]])


def road_gibbet():
    """A gibbet by the Hospice Road: a stout post on a stone foot, braced, a
    beam across its top with a hooded pilgrim hanged in front of the post and a
    madder banner with a pale cross from each end. 36 x 61 x 14 voxels."""
    m = Model(38, 66, 20)
    cx, cz = 18, 9
    post(m, cx, cz, 58, seed=620, bands=(16, 44))
    timber(m, 1, 37, 56, 60, cz - 1, cz + 2, 621)
    for side in (-1, 1):
        m.beam((cx + side * 1, 46, cz), (cx + side * 9, 56, cz), 2, [WOOD[1], WOOD[2]])
        iron_band(m, cx + side * 12, cx + side * 12 + 2, 56, 60, cz - 1, cz + 2) if side > 0 else iron_band(m, cx - 13, cx - 11, 56, 60, cz - 1, cz + 2)
    iron_band(m, cx - 2, cx + 3, 55, 61, cz - 1, cz + 2)
    banner(m, 3, 55, cz + 2, 18, 622)
    banner(m, 34, 55, cz + 2, 15, 623)
    hanged(m, cx, 55, cz + 6, 624)
    return m


def road_gibbet_empty():
    """An empty gibbet: two braced posts and a beam across them, two nooses
    hanging, torn madder rags wound round the posts. 58 x 61 x 13 voxels."""
    m = Model(58, 66, 20)
    cz = 9
    for cx in (6, 51):
        post(m, cx, cz, 58, seed=630 + cx, bands=(14, 40))
        for y in (22, 41):
            m.fill(m.box(cx - 3, y, cz - 3, cx + 4, y + 3 + int(hash2(cx, y, 631) * 3), cz + 4) & ~m.box(cx - 2, 0, cz - 2, cx + 3, 99, cz + 3) & (hash2(m.x, m.y + m.z, 632) < 0.8),
                   pick(DYE_RED + [CLOTH_GREY[1]], hash2(m.x + m.z, m.y, 633)))
    timber(m, 1, 57, 56, 60, cz - 1, cz + 2, 634)
    for cx, side in ((6, 1), (51, -1)):
        m.beam((cx + side * 2, 46, cz), (cx + side * 10, 56, cz), 2, [WOOD[1], WOOD[2]])
        iron_band(m, cx - 2, cx + 3, 55, 61, cz - 1, cz + 2)
    noose(m, 22, 55, cz + 2, 12)
    noose(m, 36, 55, cz + 2, 16)
    cloth_drape(m, 13, 17, cz + 2, 55, 9, DYE_RED, 635)
    return m


def tilted(src, pitch, roll, drop):
    """src's grid turned `pitch` degrees about x (its +Z end down) and `roll`
    about z, then sunk `drop` voxels, as a cart nose-down in the shallows."""
    w, h, d = src.grid.shape
    # Room above for the end that rises.
    out = Model(w, h + int(d * math.sin(math.radians(abs(pitch))) * 0.6) + 2, d)
    c = np.array([w / 2.0, 0.0, d / 2.0])
    a, b = math.radians(pitch), math.radians(roll)
    rx = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
    rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    turn = rz @ rx
    p = np.stack([out.x, out.y + drop, out.z], axis=-1).astype(float) + 0.5 - c
    back = p @ turn + c
    i, j, k = (np.floor(back[..., n]).astype(int) for n in range(3))
    ok = (i >= 0) & (i < w) & (j >= 0) & (j < h) & (k >= 0) & (k < d)
    out.grid[ok] = src.grid[i[ok], j[ok], k[ok]]
    return out


def drowned_cart():
    """A pilgrims' cart gone off the road into the shallows: a hooded cart
    nose-down and listing, its canvas sagging and stained with a red cross
    over the opening, a front wheel broken off and lying against it, rags
    hanging, moss and mud up its sides, a lantern still hung inside, mud
    pushed up round its nose. 34 x 32 x 44 voxels."""
    src = Model(34, 36, 44)
    cx = 16.0
    z0, z1 = 6, 38
    bed = 8
    plank_box(src, 5, 28, bed, bed + 2, z0, z1, 640, run='z', across='x')
    for xa, xb in ((4, 6), (27, 29)):
        plank_box(src, xa, xb, bed, bed + 6, z0, z1, 641 + xa, run='z', across='y', width=2)
    plank_box(src, 4, 29, bed, bed + 12, z0, z0 + 2, 643, run='x', across='y', width=2)
    hooped_cover(src, cx, 13.0, z0 + 1, z1, bed + 4, 20.0, 31.0, 644, hoops=4, hem=3)
    yf = src.y.astype(float)
    # A canvas valance over the front opening, a red cross on it, its hem torn.
    t = np.clip((yf - 20.0) / 11.0, 0.0, 1.0)
    arch = np.where(yf < 20.0, 13.0, 13.0 * np.sqrt(np.clip(1.0 - t ** 2, 0.0, 1.0)))
    valance = (src.z == z1 - 1) & (np.abs(src.x - cx) < arch) & (yf > 19 + hash2(src.x, 0, 650) * 3) & (yf < 31)
    cross = ((np.abs(src.x - cx) < 1.0) & (np.abs(yf - 25.5) < 3.5)) | ((np.abs(yf - 26.5) < 1.0) & (np.abs(src.x - cx) < 3))
    src.fill(valance, np.where(cross, DYE_RED[0], pick([CANVAS[2], CANVAS[0], CANVAS[1]], hash2(src.x // 2, src.y // 3, 651))))
    # Inside: dark, a chest, a lantern hung from the front hoop.
    src.fill(src.box(int(cx) - 4, bed + 2, z1 - 12, int(cx) + 4, bed + 7, z1 - 6), WOOD[2])
    src.fill(src.box(int(cx) - 4, bed + 5, z1 - 12, int(cx) + 4, bed + 6, z1 - 6), IRON[0])
    iron_lantern(src, int(cx) + 6, 18, z1 - 2, hang=6)
    # The back wheels still on their axle.
    # The big back wheels stand up past the canvas once the nose goes down.
    src.beam((1, 10, 10), (32, 10, 10), 2, [WOOD_DARK[0]])
    for x in (1, 32):
        wheel(src, (x, 10.0, 10.0), 10.0, axis='x', thick=2, spokes=8)
    studs(src, [(x, bed + 3, z) for x in (3, 29) for z in range(z0 + 3, z1, 7)])
    # Rags hanging off the sides.
    for k, z in enumerate((14, 22, 30)):
        cloth_drape(src, z, z + 3, 3 if k % 2 else 30, bed + 8, 7 + k, DYE_RED if k != 1 else [CLOTH_PALE[1], CANVAS[3]], 645 + k, axis='z')
    m = tilted(src, -22.0, -5.0, 3)
    yf = m.y.astype(float)
    # Mud and moss where the water has been: the lowest rows of everything.
    low = (m.grid >= 0) & (yf < 3 + hash2(m.x // 2, m.z // 2, 646) * 3)
    m.fill(low, np.where(hash2(m.x, m.y + m.z, 647) < 0.5, MOSS[1], MUD[0]))
    # The broken front wheel lying against the +X side.
    wheel(m, (31.0, 8.0, 30.0), 7.0, axis='x', thick=2, spokes=8, colors=[WOOD[2], WOOD_DARK[0]])
    m.fill(m.box(29, 0, 28, 33, 2, 33) & (m.grid < 0), MUD[1])
    # Mud pushed up round its nose where it ploughed in.
    ridge = (m.y == 0) & (m.grid < 0) & (np.abs(np.hypot((m.x - 16) / 16.0, (m.z - 30) / 12.0) - 1.0) < 0.15) & (hash2(m.x, m.z, 648) < 0.7)
    m.fill(ridge, pick([MUD[0], MUD[1], MOSS[1]], hash2(m.x, m.z, 649)))
    return m


# Act I: the waymarks lining every road over Orra's Hill, 32 x 64 x 22 voxels
# at a sixteenth of a unit, as the sheet-cut models they replace were. Live
# ravens (Source/World/Ravens.dk) land on their perch sockets.

def feather_shrine():
    """A wayside feather shrine: a fieldstone foot, a squared post, and a little
    gabled box on top holding a carved feather behind a candle, its shingle roof
    capped with a perching bar. Pale offering feathers are wedged in the post
    and grey ones hang on cords from the eaves. 24 x 62 x 18 voxels."""
    m = Model(32, 66, 22)
    cx, cz = 16, 10
    stone_block(m, cx - 7, cx + 8, 0, 6, cz - 6, cz + 7, course=2, block=4, seed=700, moss_below=4)
    timber(m, cx - 2, cx + 2, 5, 44, cz - 2, cz + 2, 701)
    for y in (12, 30):
        iron_band(m, cx - 2, cx + 2, y, y + 2, cz - 2, cz + 2)
    # The box: plank sides and back, open at the front (+Z).
    x0, x1, y0, y1, z0, z1 = cx - 7, cx + 8, 42, 54, cz - 5, cz + 6
    plank_box(m, x0, x1, y0, y0 + 2, z0, z1, 702, run='x', across='z')
    plank_box(m, x0, x0 + 1, y0, y1, z0, z1, 703, run='y', across='z', width=2)
    plank_box(m, x1 - 1, x1, y0, y1, z0, z1, 704, run='y', across='z', width=2)
    plank_box(m, x0, x1, y0, y1, z0, z0 + 1, 705, run='y', across='x', width=2)
    m.fill(m.box(x0 + 1, y0 + 2, z0 + 1, x1 - 1, y1, z0 + 2), SOOT[0])
    # The carved feather on the back wall and a candle stub before it.
    for i in range(8):
        m.grid[cx, y0 + 3 + i, z0 + 1] = FEATHER_PALE[i % 2]
        if 2 <= i <= 6:
            for dx in (-1, 1):
                m.grid[cx + dx, y0 + 3 + i, z0 + 1] = FEATHER_PALE[2]
    m.fill(m.box(cx - 1, y0 + 2, z1 - 4, cx + 1, y0 + 5, z1 - 2), CANDLE[0])
    # A gable roof of shingles from front to back, with eaves past the box.
    yf = m.y.astype(float)
    ridge = y1 + 6
    roof_top = ridge - np.abs(m.x - (cx + 0.5)) * 0.75
    roof = (yf >= roof_top - 2) & (yf < roof_top) & (yf >= y1 - 1) & (m.x >= x0 - 2) & (m.x < x1 + 2) & (m.z >= z0 - 1) & (m.z < z1 + 2)
    m.fill(roof, shingles(m.z + m.x * 0.0, (roof_top - yf) * 1.4 + np.abs(m.x - cx) * 0.5, seed=706))
    gable = (yf >= y1) & (yf < roof_top - 1) & ((m.z == z0) | (m.z == z1 - 1)) & (m.x > x0 - 1) & (m.x < x1)
    m.fill(gable & (m.z == z0), WOOD[2])
    # The perching bar along the ridge.
    m.beam((cx - 3, ridge, cz - 6), (cx - 3, ridge, cz + 7), 1, [WOOD_DARK[0]])
    m.beam((cx - 3, ridge - 1, cz), (cx - 3, ridge, cz), 1, [WOOD_DARK[0]])
    perch(m, (cx - 3, ridge, cz - 3))
    perch(m, (cx - 3, ridge, cz + 4))
    # Offerings: feathers in the post, cords of grey feathers from the eaves.
    for k, (y, dx, dz) in enumerate(((18, 1, 1), (24, -1, 1), (34, 1, 0), (27, 0, 1))):
        feather(m, (cx + dx * 2, y, cz + dz * 2), (dx * 0.6, 0.7, dz * 0.6), length=5)
    for x in (x0 - 1, x1):
        ribbon(m, x, y1 - 1, cz + 3, 6, ROPE[1])
        m.beam((x, y1 - 8, cz + 3), (x, y1 - 12, cz + 3), 1, [FEATHER_GREY[0], FEATHER_GREY[2]])
    return m


def hill_gibbet():
    """The gibbet the Gallows Rooks keep: a braced post on a stone foot, an arm
    out over the road with an iron cage swinging from it, empty but for rags,
    and a madder rag round the post. Perches on the arm and the cage's top.
    30 x 64 x 16 voxels."""
    m = Model(34, 68, 20)
    cx, cz = 8, 9
    post(m, cx, cz, 60, seed=710, bands=(14, 42))
    # The arm, braced, out along +X.
    timber(m, cx - 2, 33, 56, 60, cz - 1, cz + 2, 711)
    m.beam((cx + 2, 44, cz), (cx + 12, 56, cz), 2, [WOOD[1], WOOD[2]])
    iron_band(m, cx - 2, cx + 3, 55, 61, cz - 1, cz + 2)
    # The chain and the cage: an open lattice of iron bars round a hoop.
    gx = 26
    m.beam((gx, 56, cz), (gx, 49, cz), 1, [IRON[0], IRON[1]])
    yf = m.y.astype(float)
    r = np.hypot(m.x - gx, m.z - cz)
    shell = (np.abs(r - 4.0) < 0.7) & (yf >= 30) & (yf < 49)
    bars = shell & ((np.round(np.degrees(np.arctan2(m.z - cz, m.x - gx))) % 45 < 12) | (m.y % 6 == 0))
    m.fill(bars, pick(IRON, hash2(m.x, m.y, 712)))
    m.fill((r < 4.6) & ((m.y == 48) | (m.y == 30)), IRON[0])
    m.fill((r < 3.4) & (m.y == 31) & (hash2(m.x, m.z, 713) < 0.7), pick([CLOTH_GREY[1], DYE_RED[1]], hash2(m.x, m.z, 714)))
    # Rags hanging through the bars and wound round the post.
    cloth_drape(m, gx - 2, gx + 1, cz + 4, 34, 6, DYE_RED, 715)
    rag = m.box(cx - 3, 24, cz - 3, cx + 4, 28, cz + 4) & ~m.box(cx - 2, 0, cz - 2, cx + 3, 99, cz + 3) & (hash2(m.x, m.y + m.z, 716) < 0.8)
    m.fill(rag, pick(DYE_RED + [CLOTH_GREY[1]], hash2(m.x + m.z, m.y, 717)))
    # Where the rooks land: on the arm either side of the chain. The cage hangs
    # under the arm, where a bird coming down from above cannot reach it.
    perch(m, (16, 60, cz))
    perch(m, (31, 60, cz))
    return m


# Act II props that were visual hulls (act2.py) and came out puffed up, the
# gaps between their parts filled in. Sizes match the hulls they replace.

def stake(m, cx, cz, top, radius, seed):
    """A sharpened log: a round trunk of grey-brown wood with a pale cut point."""
    yf = m.y.astype(float)
    taper = np.clip((top - yf) / 7.0, 0.0, 1.0)
    trunk = (np.hypot(m.x - cx, m.z - cz) <= radius * taper + 0.25) & (yf < top)
    shade = pick([WOOD[1], WOOD[2], WOOD_DARK[0], WOOD[0]], hash2(m.x + m.z, m.y // 3, seed))
    m.fill(trunk, np.where(yf > top - 7, pick([WOOD[3], WOOD[0]], hash2(m.x, m.y, seed + 1)), shade))
    m.fill(trunk & (yf < 3 + hash2(m.x, m.z, seed + 2) * 3), MOSS[1])


def stake_palisade():
    """A length of the encampment's palisade: four sharpened stakes lashed by
    two bands of rope, a black feather tucked under one. 27 x 32 x 8 voxels."""
    m = Model(28, 34, 9)
    for k, cx in enumerate((3.5, 10.0, 16.5, 23.0)):
        stake(m, cx, 4.0, 31 - (k % 2) * 3, 3.2, 800 + k)
    for y in (9, 22):
        band = (np.abs(m.y - y) < 1.2) & (m.z >= 0) & (m.z <= 8) & (m.grid < 0)
        near = np.zeros_like(band)
        for cx in (3.5, 10.0, 16.5, 23.0):
            near |= np.hypot(m.x - cx, m.z - 4.0) <= 4.2
        rope = band & near & ((m.z == 0) | (m.z == 8) | (np.abs(m.z - 4.0) > 2.5))
        m.fill(rope, pick(ROPE, hash2(m.x // 2, m.y, 810)))
    m.beam((19, 24, 8), (22, 14, 8), 1, [RAVEN[0], RAVEN[1]])
    return m


def roadside_shrine():
    """A wayside shrine on the Hospice Road: a stone foot, a plank box with
    Orra's carved feather between two candles, a madder banner with a pale
    feather hung below it, a slate roof hung with red rags and a small cross
    on its ridge. 28 x 48 x 17 voxels."""
    m = Model(30, 52, 18)
    cx, cz = 14, 8
    stone_block(m, cx - 9, cx + 10, 0, 8, cz - 6, cz + 7, course=3, block=5, seed=820, moss_below=4)
    x0, x1, y0, y1, z0, z1 = cx - 8, cx + 9, 8, 34, cz - 5, cz + 6
    plank_box(m, x0, x0 + 2, y0, y1, z0, z1, 821, run='y', across='z', width=2)
    plank_box(m, x1 - 2, x1, y0, y1, z0, z1, 822, run='y', across='z', width=2)
    plank_box(m, x0, x1, y0, y1, z0, z0 + 2, 823, run='y', across='x', width=2)
    plank_box(m, x0, x1, y0, y0 + 2, z0, z1, 824, run='x', across='z')
    m.fill(m.box(x0 + 2, y0 + 2, z0 + 2, x1 - 2, y1, z0 + 3), SOOT[0])
    # The carved feather and two candles before it.
    for i in range(10):
        m.grid[cx, 18 + i, z0 + 2] = CLOTH_PALE[i % 2]
        if 2 <= i <= 8:
            m.grid[cx - 1, 18 + i, z0 + 2] = CLOTH_PALE[1]
            m.grid[cx + 1, 18 + i, z0 + 2] = CLOTH_PALE[0]
    for x in (cx - 5, cx + 5):
        m.fill(m.box(x, y0 + 2, z1 - 4, x + 2, y0 + 7, z1 - 2), CANDLE[0])
    # A banner hanging from the box's floor, over the stone foot.
    cloth_drape(m, cx - 4, cx + 5, z1, y0 + 1, 11, DYE_RED, 825, mark=CLOTH_PALE[1])
    # A slate gable roof, its ridge front to back, with red rags off the eaves.
    yf = m.y.astype(float)
    ridge = y1 + 9
    roof_top = ridge - np.abs(m.x - (cx + 0.5)) * 0.8
    roof = (yf >= roof_top - 2) & (yf < roof_top) & (yf >= y1 - 2) & (m.x >= x0 - 3) & (m.x < x1 + 3) & (m.z >= z0 - 2) & (m.z < z1 + 2)
    m.fill(roof, pick(STONE[2:5] + [SHINGLE[3]], hash2(m.z // 2, (roof_top - yf).astype(int) + m.x // 3, 826)))
    m.fill((yf >= y1) & (yf < roof_top - 1) & (m.z == z0) & (m.x > x0) & (m.x < x1), WOOD[2])
    for x in (x0 - 2, x1 + 1):
        ribbon(m, x, y1 - 1, z1, 7, DYE_RED[1], sway=0.6)
    m.beam((cx, ridge, cz), (cx, ridge + 5, cz), 1, [WOOD_DARK[0]])
    m.beam((cx - 2, ridge + 3, cz), (cx + 2, ridge + 3, cz), 1, [WOOD_DARK[0]])
    return m


def drying_rack():
    """A rack for drying dyed cloth: an A-frame of lashed poles at each end, two
    rails between them and rags of grey, madder, woad and weld hung over both.
    48 x 40 x 16 voxels."""
    m = Model(48, 42, 16)
    cz = 8
    for cx in (2, 45):
        for side in (-1, 1):
            m.beam((cx, 0, cz + side * 6), (cx, 38, cz), 2, [WOOD[1], WOOD[2], WOOD_DARK[0]])
        m.beam((cx, 10, cz - 4), (cx, 10, cz + 4), 1, [WOOD[2]])
        m.fill(m.box(cx - 1, 34, cz - 2, cx + 2, 37, cz + 2), ROPE[1])
    for y in (36, 22):
        m.beam((1, y, cz), (47, y, cz), 2, [WOOD[1], WOOD[3], WOOD[2]])
    shades = [CLOTH_GREY, DYE_RED, DYE_BLUE, DYE_YELLOW, CLOTH_GREY, DYE_RED]
    for row, y in enumerate((35, 21)):
        u = 5
        k = 0
        while u < 42:
            width = 4 + int(hash2(u, row, 830) * 5)
            length = 9 + int(hash2(u, row, 831) * 6) - row * 2
            cloth_drape(m, u, min(u + width, 43), cz + 1, y, length, shades[(k + row * 2) % len(shades)], 832 + u + row)
            u += width + 1
            k += 1
    return m


def jetty():
    """A short jetty into the Shallows: grey plank decking on four mossy posts,
    rope round the end posts and a flat-bottomed boat tied alongside.
    26 x 20 x 37 voxels."""
    m = Model(28, 22, 38)
    deck = 9
    x0, x1 = 2, 15
    for x in (x0, x1 - 2):
        for z in (1, 34):
            m.fill(m.box(x, 0, z, x + 3, deck + (6 if z == 34 else 2), z + 3), pick([WOOD_DARK[0], WOOD[2]], hash2(m.y // 2, x + z, 840)))
            m.fill(m.box(x, 0, z, x + 3, 4, z + 3), MOSS[1])
    plank_box(m, x0, x1 + 1, deck, deck + 2, 0, 37, 841, run='x', across='z', width=3)
    # A missing board, and moss creeping along the edges.
    m.clear(m.box(x0 + 1, deck, 15, x1, deck + 2, 18))
    m.fill(m.box(x0, deck, 0, x1 + 1, deck + 2, 37) & (m.grid >= 0) & ((m.x == x0) | (m.x == x1)) & (hash2(m.y, m.z, 842) < 0.3), MOSS[0])
    for z in (35,):
        m.fill(m.box(x0 - 1, deck + 2, z - 1, x0 + 4, deck + 4, z + 4) & (m.grid < 0), ROPE[1])
    # The boat beside it, low in the water.
    bx, bz = 21.5, 18.0
    yf = m.y.astype(float)
    hull_r = np.hypot((m.x - bx) / 4.5, (m.z - bz) / 15.0)
    shell = (hull_r <= 1.0) & (yf < 5) & ((hull_r > 0.78) | (yf < 1))
    m.fill(shell, pick([WOOD[1], WOOD[2], WOOD_DARK[0]], hash2(m.y, m.z // 4, 843)))
    for z in (12, 24):
        m.fill(m.box(18, 3, z, 26, 4, z + 2), WOOD[1])
    m.beam((x1, deck + 4, 34), (bx, 4, 32), 1, [ROPE[0], ROPE[1]])
    return m


def ridge_tent(m, cx, z0, z1, half, peak, seed, cross=True):
    """A small A-frame pilgrim tent: canvas over a ridge pole running front to
    back (along z), its two slopes down to the ground at cx +- half, the front
    end (+Z) open and dark inside, a madder cross sewn on the closed back
    flap and the right slope."""
    yf = m.y.astype(float)
    across = np.abs(m.x - cx)
    roof = peak * (1.0 - across / float(half))
    skin = (m.z >= z0) & (m.z < z1) & (across <= half) & (yf <= roof) & (yf > roof - 1.6) & (yf >= 0)
    shade = canvas_colors(m, m.z.astype(float), CANVAS, seed, ground=0, peak=peak, patches=0.12, patch_shades=CANVAS_OILED)
    m.fill(skin, shade)
    end = (across <= half) & (yf <= roof) & (yf >= 0)
    m.fill(end & (m.z == z0), CANVAS[3])
    # The open front: flaps tied back either side of a dark doorway.
    door = end & (m.z == z1 - 1)
    m.fill(door & (across < half * 0.5) & (yf < roof - 1), SOOT[0])
    m.fill(door & ~((across < half * 0.5) & (yf < roof - 1)), CANVAS[1])
    m.fill((m.z == z1) & (across >= half * 0.5) & (across < half * 0.75) & (yf < roof) & (yf >= 0), CANVAS[2])
    m.beam((cx, peak + 1, z0 - 1), (cx, peak + 1, z1), 1, [WOOD[1], WOOD[2]])
    for z in (z0 - 1, z1):
        m.beam((cx, 0, z), (cx, peak + 2, z), 1, [WOOD[2]])
    if cross:
        mz = (z0 + z1) // 2
        slope = skin & (m.x > cx)
        m.fill(slope & (np.abs(m.z - mz) < 0.8) & (np.abs(yf - peak * 0.5) < 3.5), DYE_RED[0])
        m.fill(slope & (np.abs(m.z - mz) < 3.0) & (np.abs(yf - peak * 0.6) < 0.8), DYE_RED[0])


def pilgrim_camp_roadside():
    """A pilgrims' camp by the Hospice Road: two A-frame tents with madder
    crosses, a worn stone wayside cross between them, a gibbet post behind
    with one hanged pilgrim, a lantern on a crook, and barrels, a crate,
    rolled bedding and a cold fire ring between them. 60 x 46 x 47 voxels."""
    m = Model(62, 50, 52)
    ridge_tent(m, 12, 22, 44, 10, 16, 900)
    ridge_tent(m, 48, 20, 42, 11, 18, 901)
    # The gibbet post at the back, an arm out over the camp, two hanged.
    cx, cz = 33, 4
    timber(m, cx - 1, cx + 2, 0, 46, cz - 1, cz + 2, 902)
    timber(m, cx - 10, cx + 2, 42, 45, cz - 1, cz + 2, 903)
    m.beam((cx, 34, cz), (cx - 6, 42, cz), 1, [WOOD[1], WOOD[2]])
    hanged(m, cx - 8, 42, cz + 1, 904)
    # The stone cross behind it, half sunk and mossy.
    stone_block(m, 27, 32, 0, 20, 12, 16, course=3, block=3, seed=906, moss_below=6)
    stone_block(m, 24, 35, 13, 16, 12, 16, course=3, block=3, seed=907, moss_below=0)
    # A lantern hung from a crook in front of the right tent.
    m.beam((36, 0, 46), (36, 26, 46), 1, [WOOD[2], WOOD_DARK[0]])
    m.beam((36, 26, 46), (33, 26, 46), 1, [WOOD[2]])
    iron_lantern(m, 33, 22, 46, hang=3)
    # Stores: two casks, a crate, bedding, and a ring of fire stones.
    staved_barrel(m, 4, 48, 0, 3.0, 8, 908, water=False)
    staved_barrel(m, 10, 49, 0, 2.6, 7, 909, water=False)
    plank_box(m, 52, 59, 0, 6, 45, 51, 910, run='x', across='y', width=2)
    for k, (x, z) in enumerate(((24, 46), (27, 48))):
        m.ellipsoid((x, 1.6, z), (3.5, 1.6, 2.0), DYE_RED[1] if k == 0 else CLOTH_GREY[0])
    ring = (np.abs(np.hypot(m.x - 30, m.z - 36) - 3.0) < 0.8) & (m.y <= 1) & (hash2(m.x, m.z, 911) < 0.8)
    m.fill(ring, pick(STONE, hash2(m.x, m.z, 912)))
    m.fill((np.hypot(m.x - 30, m.z - 36) < 2.0) & (m.y == 0), SOOT[0])
    return m


RECIPES = {
    'PilgrimCampRoadside': pilgrim_camp_roadside,
    'StakePalisade': stake_palisade,
    'RoadsideShrine': roadside_shrine,
    'DryingRack': drying_rack,
    'Jetty': jetty,
    'FeatherShrine': feather_shrine,
    'Gibbet': hill_gibbet,
    'RoadGibbet': road_gibbet,
    'RoadGibbetEmpty': road_gibbet_empty,
    'DrownedCart': drowned_cart,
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
