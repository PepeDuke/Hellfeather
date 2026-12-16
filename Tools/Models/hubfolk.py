"""Builds the background townsfolk of Orra's Crossing from figure.py rigs, the
way people.py builds the story's people. They replace the Act II models that
stood here before, which are cut from concept sheets and look rough up close.

    python Tools/Models/hubfolk.py              build everyone
    python Tools/Models/hubfolk.py HubScribe    build some of them
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure import build, capsule, column, ellipsoid, minus, shell, union, where  # noqa: E402
from kit import (BRASS, BURLAP, CANVAS, CLOTH_BROWN, CLOTH_GREY, CLOTH_PALE, COAT_BROWN, DRESS_MILL, DYE_BLUE,  # noqa: E402
                 DYE_RED, DYE_YELLOW, FACE_DARK, FELT, GLOW, HABIT, HAIR_DARK, HAIR_GREY, IRON, LEATHER, NAVY, PAPER,
                 PITCH, RAVEN, ROPE, SILVER, SKIN, SKIN_PALE, SMOCK, TROUSERS, VELVET, WAISTCOAT, WIMPLE, WOOD,
                 WOOD_DARK, WOOL, hash2, pick)
from people import (Body, bump, coat_front, cowl, flat, hood_down, hood_up, orran_eye, robe, robe_skirt, rope_belt,  # noqa: E402,F401
                    speckled)

EIGHT = 72 / 70


def quill(b, bone, hand, tip):
    """A white quill from the hand up to its tip, dark at the nib."""
    hand, tip = np.array(hand, float), np.array(tip, float)
    b.part(bone, capsule(tuple(hand - (tip - hand) * 0.25), tuple(hand), 0.4), RAVEN[0])
    b.part(bone, capsule(tuple(hand), tuple(tip), 0.6, 1.2), WIMPLE[0])


def scribe():
    """A cloister scribe: a tall novice in grey wool with the hood up and a blue
    stole, an open book on the left forearm, writing with a white quill. An ink
    horn and a scroll case at the belt."""
    b = Body(scale=EIGHT, shoulder=9.0, waist=7.6, depth=5.8)
    wool = speckled(HABIT, 701)
    b.boots(top=7)
    b.skirt(wool, hem=4, flare=3.6, wave=0.6)
    b.torso(wool)
    # The stole: two blue bands down the front, edged in brass.
    for side in (-1, 1):
        band = lambda x, y, z, s=side: (z > 2.0) & (np.abs(x - s * 3.4) < 1.5)  # noqa: E731
        def stole(x, y, z, pose, s=side):
            hem = (y < 18) & (y > 15.5)
            return np.where(hem, BRASS[0], pick(DYE_BLUE, hash2(np.floor(x).astype(int), np.floor(y / 4).astype(int), 702)))
        skirt_in = column(13, 40, lambda y: 8.0 + 3.6 * np.clip((39 - y) / 35, 0, 1), lambda y: 6.0 + 2.9 * np.clip((39 - y) / 35, 0, 1), flat(0.3))
        skirt_out = column(14, 39, lambda y: 9.2 + 3.6 * np.clip((39 - y) / 35, 0, 1), lambda y: 7.2 + 2.9 * np.clip((39 - y) / 35, 0, 1), flat(0.3))
        b.part('root', where(shell(skirt_in, skirt_out), band), stole)
        chest_in = column(36, 56, lambda y: b.torso_x(y) + 0.1, lambda y: b.torso_z(y) + 0.1, b.torso_c, power=2.3)
        chest_out = column(37, 55, lambda y: b.torso_x(y) + 1.1, lambda y: b.torso_z(y) + 1.1, b.torso_c, power=2.3)
        b.part('chest', where(shell(chest_in, chest_out), band), stole)
    rope_belt(b, y=38, tails=(0.6, -0.8), length=13)
    b.part('root', capsule((-8.8, 36, 4.0), (-9.8, 28, 4.6), 1.4), LEATHER[1])
    b.part('root', ellipsoid((9.0, 33.5, 4.4), (1.5, 2.2, 1.5)), PITCH[1])
    cowl(b, speckled(HABIT[:2], 703), 47, 704, depth=1.5)
    hood_up(b, wool, 705)
    b.arm(-1, (-9.0, 53, 0), (-10.8, 44, 2.6), (-3.0, 45.6, 8.8), wool, wool, SKIN_PALE[1], r=2.8, flare=0.9, cuff=HABIT[1])
    b.arm(1, (9.0, 53, 0), (10.8, 43, 2.4), (4.6, 42.0, 8.6), wool, wool, SKIN_PALE[1], r=2.8, flare=0.9, cuff=HABIT[1])

    # The open book, tilted toward her: a dark cover, two pages, a line of ink.
    def slab(low, high, half):
        def shape(x, y, z):
            rise = y - 43.4 - (z - 11.0) * -0.35
            return (np.abs(x - 1.4) < half) & (np.abs(z - 11.4) < 3.6) & (rise >= low) & (rise < high)
        shape.box = (np.array([-5.0, 40.0, 7.0]), np.array([8.0, 48.0, 15.5]))
        return shape
    b.part('l_elbow', slab(-0.4, 0.8, 5.4), LEATHER[2])

    def page(x, y, z, pose):
        ink = (np.floor(z * 1.0).astype(int) % 2 == 0) & (np.abs(np.abs(x - 1.4) - 2.5) < 1.6)
        spine = np.abs(x - 1.4) < 0.5
        return np.where(spine, PAPER[1], np.where(ink, CLOTH_GREY[0], PAPER[0]))
    b.part('l_elbow', slab(0.8, 2.0, 4.8), page)
    quill(b, 'r_elbow', (-1.4, 47.2, 10.8), (-4.0, 54.0, 10.4))
    b.head(SKIN_PALE, eyes_down=True)
    write = {'head': (8, 4, 0), 'r_elbow': (4, -6, 0)}
    idle = [({'head': (8, 4, 0)}, 420), (write, 300), ({'head': (8, 2, 0), 'r_elbow': (-3, 5, 0)}, 320), (write, 300),
            ({'head': (8, 4, 0)}, 500), ({'head': (-2, -10, 0), 'r_elbow': (-8, 0, 0)}, 900)]
    return b.rig, [('idle', True, idle), b.talking({'r_elbow': (-18, -10, 0)})[1]]


def ringwright():
    """The arcade's ringwright: a stout bald man with a grey beard, shirt sleeves
    rolled, a brass-brown waistcoat under a leather apron, a small hammer in his right hand and a glowing ring held up in his left."""
    b = Body(scale=EIGHT, shoulder=10.4, waist=10.0, depth=7.0, belly=1.8)
    shirt = speckled([CLOTH_PALE[1], SMOCK[2], CLOTH_PALE[1]], 711)
    b.boots(top=12)
    b.legs(speckled(TROUSERS, 712))
    b.skirt(shirt, hem=29, flare=1.0, wave=0.0)

    def chest(x, y, z, pose):
        vest = np.abs(x) < 8.6
        return np.where(vest, pick(WAISTCOAT, hash2(np.floor(x / 2).astype(int), np.floor(y / 4).astype(int), 713)), shirt(x, y, z, pose))
    b.torso(chest)

    def apron(x, y, z, pose):
        out = pick(LEATHER[:3], hash2(np.floor(x / 2).astype(int), np.floor(y / 6).astype(int), 714) * 0.8)
        pocket = (y > 24) & (y < 31) & (np.abs(x) < 4.6)
        rim = pocket & (y > 30)
        return np.where(rim, LEATHER[3], np.where(pocket, LEATHER[2], out))
    b.apron(apron, hem=15, low_half=8.2, bib_half=5.6, straps=LEATHER[2], flare=1.4)
    b.belt(LEATHER[2], y=37, height=2)
    for k, shade in enumerate((IRON[1], BRASS[0], IRON[1])):
        b.part('root', capsule((-2.6 + k * 2.4, 29, 10.0), (-2.8 + k * 2.6, 34 - k % 2, 10.3), 0.5), shade)
    b.arm(-1, (-10.4, 53, 0), (-12.2, 43, 1.6), (-9.4, 40.0, 8.8), shirt, SKIN, SKIN[1], r=3.2, cuff=CLOTH_PALE[0])
    b.arm(1, (10.4, 53, 0), (12.2, 43, 2.0), (7.4, 48.2, 8.8), shirt, SKIN, SKIN[1], r=3.2, cuff=CLOTH_PALE[0])
    b.part('r_elbow', capsule((-8.6, 35.0, 10.6), (-8.6, 45.0, 10.6), 0.8), WOOD[3])
    b.part('r_elbow', capsule((-8.6, 45.4, 8.6), (-8.6, 45.4, 13.2), 1.5), IRON[1])
    b.part('l_elbow', minus(ellipsoid((5.8, 53.2, 10.6), (2.1, 2.1, 0.9)), ellipsoid((5.8, 53.2, 10.6), (1.1, 1.1, 2.0))), GLOW[0])
    b.head(SKIN, beard=HAIR_GREY)
    b.hair(HAIR_GREY, 'fringe')
    b.part('head', capsule((0, 59.0, 4.2), (0, 54.6, 5.4), 3.2, 1.8), speckled(HAIR_GREY, 715, 1, 2))
    # A mustache under the nose.
    for side in (-1, 1):
        b.part('head', capsule((side * 0.8, 60.9, 5.8), (side * 2.6, 60.2, 5.0), 0.7), HAIR_GREY[2])
    look = {'head': (3, 12, 0)}
    idle = [(look, 900), ({'head': (3, 12, 0), 'l_elbow': (-6, 8, 0)}, 400), (look, 600), ({'r_elbow': (-16, 0, 0)}, 260), ({'r_elbow': (6, 0, 0)}, 160), ({}, 700)]
    return b.rig, [('idle', True, idle), b.talking({'r_elbow': (-30, 0, 0), 'r_shoulder': (-6, 0, -6)})[1]]


def weaver():
    """The arcade's weaver: a woman in a blue dress with rolled sleeves and a
    pale apron, a yellow kerchief over dark hair, spools of thread at her belt,
    drawing a length of red cloth between her hands."""
    b = Body(scale=EIGHT, shoulder=8.8, waist=7.2, depth=5.6, bust=1.2)
    dress = speckled(DYE_BLUE, 721)
    b.boots(top=7)
    b.skirt(dress, hem=5, flare=3.8, wave=0.6)
    b.torso(dress)

    def apron(x, y, z, pose):
        out = speckled([CLOTH_PALE[1], WIMPLE[1]], 722)(x, y, z, pose)
        # Two woven stripes above the hem.
        return np.where((y > 15) & (y < 16.2), DYE_RED[0], np.where((y > 17.4) & (y < 18.6), DYE_BLUE[1], out))
    b.apron(apron, hem=12, low_half=7.4, bib_half=4.8, straps=CLOTH_PALE[1], flare=3.8)
    b.belt(LEATHER[1], y=37.5, buckle=BRASS[0], height=2)
    for x, shade in ((-7.2, DYE_YELLOW), (7.2, DYE_RED)):
        b.part('root', capsule((x, 30.4, 6.6), (x, 34.0, 6.2), 1.5), lambda cx, y, z, pose, s=shade: np.where((y > 34.4) | (y < 30.0), WOOD[3], pick(s, hash2(np.floor(y * 1.5).astype(int), 0, 723))))
    b.arm(-1, (-8.8, 53, 0), (-10.8, 43.5, 2.0), (-6.4, 43.0, 9.2), dress, SKIN_PALE, SKIN_PALE[1], r=2.7, cuff=DYE_BLUE[0])
    b.arm(1, (8.8, 53, 0), (10.8, 43.5, 2.0), (6.4, 43.0, 9.2), dress, SKIN_PALE, SKIN_PALE[1], r=2.7, cuff=DYE_BLUE[0])

    # The cloth: sagging between her hands, hanging in folds.
    def cloth(x, y, z):
        sag = 43.6 - (1.0 - (x / 7.0) ** 2) * 1.8
        fold = 10.9 + np.sin(x * 1.5) * 0.7
        return (np.abs(x) < 7.4) & (y < sag) & (y > 29.0 + 1.5 * hash2(np.floor(x / 2).astype(int), 0, 724)) & (np.abs(z - fold - (43 - y) * 0.06) < 0.8)
    cloth.box = (np.array([-7.6, 28.0, 9.0]), np.array([7.6, 45.0, 14.0]))

    def red(x, y, z, pose):
        out = pick(DYE_RED, hash2(np.floor(x * 0.7 + 0.5).astype(int), 0, 725))
        return np.where((y > 31.0) & (y < 32.4), DYE_YELLOW[0], out)
    b.part('chest', cloth, red)
    b.head(SKIN_PALE)
    b.hair(HAIR_DARK, 'bun')
    # The kerchief, tied at the nape.
    scarf = minus(ellipsoid((0, 65.2, 0.2), (5.7, 5.5, 5.9)), lambda x, y, z: ((z > 1.6) & (y < 66.6)) | (y < 62.0))
    b.part('head', scarf, speckled(DYE_YELLOW, 726))
    b.part('head', capsule((0, 62.4, -5.4), (1.4, 57.0, -6.4), 1.3, 0.8), DYE_YELLOW[1])
    return b.rig, b.talking({'head': (4, 0, 0)}, idle_extra={'head': (5, 0, 0)})


def dyer(dye, skin, seed, woman):
    """A dyer: a pale work shirt, arms stained to the elbow with dye, a splashed
    leather apron, a kerchief in the dye's color and wet cloth over one arm."""
    b = Body(scale=EIGHT, shoulder=8.9 if woman else 10.0, waist=7.4 if woman else 8.8, depth=5.7 if woman else 6.4, bust=1.1 if woman else 0.0)
    shirt = speckled([CANVAS[2], CLOTH_PALE[1], CANVAS[0]], seed)
    b.boots(top=8 if woman else 14)
    if woman:
        b.skirt(speckled(DRESS_MILL, seed + 1), hem=6, flare=3.4, wave=0.6)
    else:
        b.legs(speckled(CLOTH_BROWN, seed + 1))
        b.skirt(shirt, hem=30, flare=1.2, wave=0.3)
    b.torso(lambda x, y, z, pose: np.where((z > 2) & (np.abs(x) < 0.7) & (y > 49), skin[1], shirt(x, y, z, pose)))

    def apron(x, y, z, pose):
        out = pick(LEATHER[:3], hash2(np.floor(x / 2).astype(int), np.floor(y / 6).astype(int), seed + 2) * 0.8)
        # Dye run down from the waist and a stained hem.
        lane = np.floor(x / 1.5).astype(int)
        run = (hash2(lane, 0, seed + 3) < 0.5) & (y < 34) & (y > 34 - 16 * hash2(lane, 1, seed + 4))
        hem = y < 17 + 4 * hash2(lane, 2, seed + 5)
        return np.where(run | hem, pick(dye, hash2(lane, np.floor(y / 4).astype(int), seed + 6)), out)
    b.apron(apron, hem=13, low_half=7.6, bib_half=5.2, straps=LEATHER[2], flare=3.4 if woman else 1.6)
    b.belt(LEATHER[2], y=37, buckle=IRON[1], height=2)

    def stained(x, y, z, pose):
        own = speckled(skin[:2], seed + 7, 3)(x, y, z, pose)
        edge = 41.0 + 1.5 * hash2(np.floor(x).astype(int), np.floor(z).astype(int), seed + 8)
        return np.where(y < edge, pick(dye, hash2(np.floor(x).astype(int), np.floor(y / 2).astype(int), seed + 9)), own)
    s = b.shoulder
    b.arm(-1, (-s, 53, 0), (-s * 1.18, 43, 0.8), (-s * 1.14, 33, 2.8), shirt, stained, dye[0], r=2.9)
    b.arm(1, (s, 53, 0), (s * 1.2, 43, 2.4), (s * 0.62, 41.0, 9.2), shirt, stained, dye[0], r=2.9)

    # A dyed length hung over the left forearm, dripping.
    def length(x, y, z):
        low = 22.0 + 3.0 * hash2(np.floor(x / 1.6).astype(int), 3, seed + 10)
        return (np.abs(x - s * 0.95) < 3.0) & (y > low) & (y < 45.4) & (np.abs(z - 8.0 - np.sin(x * 1.7) * 0.6) < 1.5)
    length.box = (np.array([s * 0.95 - 3.2, 21.0, 5.5]), np.array([s * 0.95 + 3.2, 46.0, 10.8]))
    b.part('l_elbow', length, lambda x, y, z, pose: np.where(y < 26, dye[-1], pick(dye, hash2(np.floor(x * 0.8).astype(int), 0, seed + 11))))
    if woman:
        b.head(skin)
        b.hair(HAIR_DARK, 'bun')
    else:
        b.head(skin, beard=HAIR_DARK[:2])
        b.hair(HAIR_DARK, 'short')
    band = minus(ellipsoid((0, 65.4, 0.3), (5.7, 5.2, 5.9)), lambda x, y, z: ((z > 1.6) & (y < 66.4)) | (y < 63.0))
    b.part('head', band, speckled(dye, seed + 12))
    b.part('head', capsule((0, 63.4, -5.4), (-1.8, 58.6, -6.4), 1.2, 0.7), dye[1])
    return b.rig, b.talking({'r_elbow': (-60, 10, 0), 'r_shoulder': (-12, 0, -10)})


def clerk():
    """The counting arch's clerk: thin and upright in a long navy coat with brass
    buttons over a waistcoat, a white neckcloth, round spectacles, combed grey
    hair, a ledger under the left arm and a quill in the right hand."""
    b = Body(scale=EIGHT, shoulder=9.0, waist=7.0, depth=5.2)
    coat = speckled(NAVY, 751)
    b.boots(top=13, shades=[FACE_DARK[0], LEATHER[2]])
    b.legs(speckled(TROUSERS, 752), r=2.7)
    opening = coat_front(1.8, 4.2, hem=10)
    b.skirt(coat, hem=10, flare=3.0, wave=0.0, front_cut=opening)

    def chest(x, y, z, pose):
        out = coat(x, y, z, pose)
        front = z > 1.8
        out = np.where(front & (np.abs(x) < opening(y)), pick(WAISTCOAT, hash2(np.floor(x).astype(int), np.floor(y / 2).astype(int), 753)), out)
        lapel = front & (np.abs(x) >= opening(y)) & (np.abs(x) < opening(y) + 1.6)
        out = np.where(lapel, NAVY[2], out)
        button = front & (np.abs(np.abs(x) - opening(y) - 2.6) < 0.6) & (np.floor(y).astype(int) % 4 == 0) & (y < 52)
        return np.where(button, BRASS[0], out)
    b.torso(chest)
    b.part('chest', ellipsoid((0, 53.6, 4.6), (2.0, 3.0, 1.4)), CLOTH_PALE[0])
    b.part('chest', ellipsoid((0, 56.4, 0.8), (4.4, 1.5, 4.0)), CLOTH_PALE[0])
    b.arm(-1, (-9.0, 53, 0), (-10.4, 43.4, 1.8), (-6.8, 46.2, 8.8), coat, coat, SKIN_PALE[1], r=2.7, cuff=CLOTH_PALE[0])
    b.arm(1, (9.0, 53, 0), (11.4, 43, 0.6), (8.6, 37.4, 6.8), coat, coat, SKIN_PALE[1], r=2.7, cuff=CLOTH_PALE[0])
    quill(b, 'r_elbow', (-5.6, 48.6, 10.6), (-7.2, 56.0, 10.4))

    def ledger(x, y, z):
        return (np.abs(x - 9.0) < 1.6) & (np.abs(y - 41.5) < 6.2) & (np.abs(z - 5.6) < 4.4)
    ledger.box = (np.array([7.2, 35.0, 1.0]), np.array([10.8, 48.0, 10.2]))
    b.part('l_elbow', ledger, lambda x, y, z, pose: np.where((np.abs(x - 9.0) < 0.9) & ((z > 9.0) | (np.abs(y - 41.5) > 5.4)), PAPER[0], DYE_RED[0]))
    b.head(SKIN_PALE)
    b.hair(HAIR_GREY, 'bun')
    for side in (-1, 1):
        ring = minus(ellipsoid((side * 2.0, 63.4, 6.0), (1.7, 1.6, 0.7)), ellipsoid((side * 2.0, 63.4, 6.0), (0.9, 0.9, 2.0)))
        b.part('head', ring, BRASS[0])
    return b.rig, b.talking({'r_elbow': (-25, 0, 0), 'r_shoulder': (-6, 0, -8)})


def watchman():
    """The quay's night watchman: a broad man in a short hooded cape over a
    quilted coat, dark stubble, a lit lantern held out in his left hand, a
    cudgel in the right and a horn at his belt."""
    b = Body(scale=EIGHT, shoulder=10.6, waist=9.2, depth=6.6)
    b.boots(top=15, shades=LEATHER[1:3])
    b.legs(speckled(TROUSERS, 761))

    def quilted(x, y, z, pose):
        seam = (np.floor(x + y).astype(int) % 6 == 0) | (np.floor(x - y).astype(int) % 6 == 0)
        return np.where(seam, COAT_BROWN[1], pick(COAT_BROWN, hash2(np.floor(x / 3).astype(int), np.floor(y / 3).astype(int), 762)))
    b.skirt(quilted, hem=20, flare=2.4, wave=0.0, front_cut=coat_front(0.5, 2.2, hem=20, top=40))
    b.torso(quilted)
    b.belt(LEATHER[2], y=37, height=3)
    b.part('root', union(capsule((-7.0, 33.5, 7.2), (-9.4, 31.0, 5.6), 1.6, 1.0), capsule((-7.0, 33.5, 7.2), (-5.0, 35.4, 8.0), 1.6, 2.1)), CANVAS[2])
    cape = speckled([FELT[1], FELT[0], FELT[1]], 763)
    b.arm(-1, (-10.6, 53, 0), (-12.4, 42, 1.0), (-12.0, 33, 4.0), quilted, quilted, SKIN[1], r=3.2, cuff=LEATHER[1])
    b.arm(1, (10.6, 53, 0), (12.6, 43.5, 2.0), (11.4, 43.5, 10.0), quilted, quilted, SKIN[1], r=3.2, cuff=LEATHER[1])
    cowl(b, cape, 43, 764, grow=2.2, depth=2.0)
    hood_up(b, cape, 765)
    b.part('chest', ellipsoid((0, 53.0, b.torso_z(np.array(53.0)) + 2.4), (1.5, 1.5, 0.8)), BRASS[0])
    # The cudgel, banded in iron.
    b.part('r_elbow', capsule((-11.8, 33.0, 3.0), (-11.6, 24.0, 15.0), 1.0, 1.7), lambda x, y, z, pose: np.where((z > 11.5) & (np.floor(z).astype(int) % 3 == 0), IRON[1], WOOD[1]))
    # The lantern: a hoop, a cap, four bars round the light and a base.
    lx, lz = 11.2, 13.4
    b.part('l_elbow', capsule((lx, 42.4, lz), (lx, 39.6, lz), 0.6), IRON[0])
    b.part('l_elbow', column(37.0, 39.6, lambda y: 3.6 - (y - 37.0) * 0.9, lambda y: 3.6 - (y - 37.0) * 0.9), IRON[0])
    case = column(30.0, 37.0, flat(2.9), flat(2.9), power=6.0)

    def shifted(shape):
        def moved(x, y, z):
            return shape(x - lx, y, z - lz)
        lo, hi = shape.box
        moved.box = (lo + np.array([lx, 0, lz]), hi + np.array([lx, 0, lz]))
        return moved
    b.rig.parts[-1] = (b.rig.parts[-1][0], shifted(b.rig.parts[-1][1])) + tuple(b.rig.parts[-1][2:])
    b.part('l_elbow', shifted(case), lambda x, y, z, pose: np.where(
        (np.abs(x - lx) > 1.9) & (np.abs(z - lz) > 1.9) | (y < 31.2), IRON[0], np.where(y > 35.4, GLOW[1], GLOW[0])))
    b.head(SKIN, beard=HAIR_DARK[:2])
    b.hair(HAIR_DARK, 'short')
    return b.rig, b.talking({'r_elbow': (-35, 0, 0), 'r_shoulder': (-8, 0, -8)})


HUBFOLK = {
    'HubScribe': (scribe, (64, 80, 64)),
    'HubRingwright': (ringwright, (64, 80, 64)),
    'HubWeaver': (weaver, (64, 80, 64)),
    'HubDyerMadder': (lambda: dyer(DYE_RED, SKIN, 730, False), (64, 80, 64)),
    'HubDyerWoad': (lambda: dyer(DYE_BLUE, SKIN_PALE, 740, True), (64, 80, 64)),
    'HubClerk': (clerk, (64, 80, 64)),
    'HubWatchman': (watchman, (68, 80, 68)),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    for name in args.names or HUBFOLK:
        make, size = HUBFOLK[name]
        rig, clips = make()
        build(name, rig, clips, size, args.preview)


if __name__ == '__main__':
    main()
