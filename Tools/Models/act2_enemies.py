"""Procedural jointed recipes for the 18 Act II enemies (replacing the old
act2.py visual-hull models). Built in the same style as enemies.py using
figure.py, people.py and kit.py, with per-voxel emissive (`glow`) marks.

    python Tools/Models/act2_enemies.py                  build all 18
    python Tools/Models/act2_enemies.py LoomWight ...    build some of them
    python Tools/Models/act2_enemies.py --preview        also save previews
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enemies import (Bird, attack_clip, bird_clips, feathered, human_clips, legs, merged, quilted, ragged, sword)  # noqa: E402
from figure import Rig, build, capsule, column, ellipsoid, fit, minus, union, where  # noqa: E402
from kit import (BILL, BILL_DARK, BLOOD, BRASS, BURLAP, CLOTH_BROWN, CLOTH_GREY, CLOTH_PALE, CLOTH_RED, COAT_BROWN,  # noqa: E402
                 DYE_BLUE, DYE_RED, DYE_YELLOW, EYE_AMBER, EYE_CYAN, EYE_GOLD, EYE_MINT, EYE_PALE, EYE_RED, FACE_DARK,
                 FEATHER_BROWN, FEATHER_GREY, FEATHER_PALE, FEET, GAMBESON, HABIT, HAIR_DARK, HAIR_GREY, IRON, LEATHER,
                 LIPS_RED, MOSS, MUD, NAVY, PAPER, PITCH, RAVEN, ROPE, SCARF, SILVER, SKIN, SKIN_PALE, SMOCK, STRAW,
                 TIN, TROUSERS, WIMPLE, WOOD, WOOD_DARK, WOOL, hash2)
from people import Body, flat, speckled  # noqa: E402


# ---------------------------------------------------------------------------
# 1. HighwayCuff — stocky toll-collector in quilted buff gambeson, dark cloak,
#    crimson feathered cap, horn slung on chest, leather satchel and sword.
# ---------------------------------------------------------------------------
def highway_cuff():
    b = Body(shoulder=11.0, waist=10.5, depth=7.4, belly=1.2)
    legs(b, speckled(TROUSERS, 509, 2, 2), LEATHER[2], gap=4.4, thigh=(3.8, 3.2), shin=(3.0, 2.4))
    tunic = quilted(GAMBESON, 510, 4)
    cloak = speckled([CLOTH_BROWN[1], RAVEN[1], WOOL[1]], 511, 2, 3)
    b.torso(tunic, low=32, high=56, grow=0.8)
    b.skirt(tunic, hem=20, top=34, flare=3.0, grow=1.0)
    # Heavy shoulder mantle / cloak.
    b.part('chest', where(column(42, 57, lambda y: 11.2 + (57 - y) * 0.12, lambda y: 8.6 + (57 - y) * 0.1, b.torso_c, power=2.2),
                          lambda x, y, z: (y > 47) | (z < 2.0)), cloak)
    b.part('chest', ragged(where(column(18, 48, lambda y: 11.8, lambda y: 8.4, flat(-3.5), power=2.3),
                                 lambda x, y, z: z < -2.2), 18, 512, depth=3.0, holes=0.02), cloak)
    b.belt(LEATHER[2], y=33, buckle=BRASS[0], height=3.4)
    # Leather satchel on right hip + curved brass/horn across chest.
    b.part('root', ellipsoid((-10.2, 29, 3.5), (3.2, 3.8, 2.6)), LEATHER[0])
    b.part('root', ellipsoid((-10.2, 31.2, 4.6), (3.0, 1.4, 2.0)), LEATHER[2])
    b.part('chest', capsule((-6.5, 46, 7.6), (0.5, 42, 8.8), 1.4, 2.2), BURLAP[0])
    b.part('chest', capsule((0.5, 42, 8.8), (5.5, 45, 7.8), 2.2, 1.0), BRASS[0])
    # Arms with red cuffs and sword.
    b.arm(-1, (-10.4, 52, 0), (-12.2, 42, 2.0), (-11.6, 33, 4.8), tunic, tunic, SKIN[1], r=3.3, cuff=CLOTH_RED[0])
    b.arm(1, (10.4, 52, 0), (12.2, 42, 2.0), (11.2, 33, 5.2), tunic, tunic, SKIN[1], r=3.3, cuff=CLOTH_RED[0])
    sword(b, 'l_elbow', (11.2, 32, 6.0), (12.0, 10, 14.0))
    b.head(SKIN, beard=HAIR_DARK[:2], eyes=EYE_RED[0])
    # Crimson beret cap with small pale plume.
    b.part('head', ellipsoid((0, 68.5, 0.4), (6.4, 2.8, 6.2)), CLOTH_RED[0])
    b.part('head', ellipsoid((0, 66.2, 0.4), (5.2, 1.2, 5.2)), LEATHER[2])
    b.part('head', capsule((3.2, 69.5, 2.0), (6.5, 74.0, -0.5), 1.1, 0.5), PAPER[0])
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 2.0, 63.4, 5.1), (0.95, 0.85, 0.85)), EYE_RED[0])
    fit(b.rig, 72)
    attack = ({'r_shoulder': (-80, 0, -25), 'r_elbow': (-50, 0, 0), 'l_shoulder': (-30, 0, 10), 'chest': (-6, 8, 0)},
              {'r_shoulder': (-110, 0, -20), 'r_elbow': (-60, 0, 0), 'l_shoulder': (-90, 0, 20), 'chest': (-8, 12, 0)},
              {'l_shoulder': (-50, 0, -10), 'l_elbow': (10, 0, 0), 'r_shoulder': (-20, 0, 0), 'chest': (14, -14, 0)},
              {'l_shoulder': (-25, 0, -15), 'chest': (16, -16, 0)}, {'chest': (4, 0, 0)})
    return b.rig, human_clips({}, attack, lean=5, stride=20, swing=12)


# ---------------------------------------------------------------------------
# 2. SwanMatriarch — huge dark-plumaged boss swan with wide spread wings,
#    long S-neck, gaping crimson bill, iron ankle shackle, glowing red eyes.
# ---------------------------------------------------------------------------
def swan_matriarch():
    dark = [RAVEN[1], FEATHER_BROWN[1], RAVEN[0]]
    wing_shades = [FEATHER_BROWN[0], RAVEN[1], DYE_RED[2]]
    b = Bird(feathered(dark, 520, 1.2), feathered(wing_shades, 521, 1.2), leg=20,
             body=(18, 16, 26), neck=((0, 50, 20), (0, 88, 22)), neck_r=(5.4, 3.8),
             head=(5.2, 5.6, 8.0), bill=('duck', 12), bill_color=[BLOOD[0], BILL_DARK[0]],
             feet=[RAVEN[0], RAVEN[1]], gap=8, eye=EYE_RED[0], eye_r=1.6, seed=522)
    # Wide feathered boss wings arched out on both sides.
    for side in (-1, 1):
        wing_bone = 'l_wing' if side > 0 else 'r_wing'
        for k in range(6):
            ang = 0.25 + k * 0.22
            span = 26 + k * 3.5
            tip = (side * (18 + span * math.cos(ang * 0.6)), 54 - k * 3.8, 2 - k * 3.8)
            root = (side * 14, 52 - k * 1.4, 6 - k * 2.2)
            b.part(wing_bone, capsule(root, tip, 4.0, 1.6), feathered(wing_shades, 525 + k))
    # Iron ankle shackle on left leg.
    b.part('l_leg', ellipsoid((8.0, 9.0, 1.0), (3.4, 2.2, 3.4)), IRON[1])
    b.part('l_leg', capsule((8.0, 8.0, 4.0), (9.5, 2.5, 6.5), 0.9, 0.8), IRON[0])
    fit(b.rig, 72)
    base = {'l_wing': (0, 0, 14), 'r_wing': (0, 0, -14), 'head': (14, 0, 0)}
    return b.rig, bird_clips('wingslam', base=base)


# ---------------------------------------------------------------------------
# 3. CygnetBrood — small fuzzy pale-grey cygnet with dark mask & red eyes.
# ---------------------------------------------------------------------------
def cygnet_brood():
    down = [FEATHER_GREY[2], FEATHER_PALE[1], FEATHER_GREY[0]]
    b = Bird(speckled(down, 530, 1, 1), feathered([FEATHER_GREY[1], FEATHER_GREY[0], FEATHER_PALE[1]], 531),
             leg=22, body=(15, 15, 20), neck=((0, 52, 10), (0, 74, 13)), neck_r=(6.4, 5.4),
             head=(8.2, 8.4, 9.2), bill=('duck', 10), bill_color=[BILL_DARK[0], RAVEN[0]],
             feet=[RAVEN[0], RAVEN[1]], gap=7, eye=EYE_RED[0], eye_r=2.1, seed=532)
    fit(b.rig, 30)
    return b.rig, bird_clips('peck')


# ---------------------------------------------------------------------------
# 4. ReedDrowner — gaunt fen-drowned figure draped in wet moss, tangled reeds
#    and tattered dark robes, spectral mint eyes peeking under wet hair.
# ---------------------------------------------------------------------------
def reed_drowner():
    b = Body(shoulder=9.2, waist=8.6, depth=6.2)
    legs(b, speckled([MUD[1], RAVEN[0]], 539, 2, 2), MUD[1], gap=3.6, thigh=(2.8, 2.4), shin=(2.3, 1.9))
    drape = speckled([MOSS[1], MUD[0], MOSS[0], RAVEN[1]], 540, 2, 3)
    b.torso(drape, low=32, high=56, grow=0.8)
    b.skirt(drape, hem=12, top=36, flare=2.8, grow=1.0)
    b.part('chest', ragged(column(26, 56, lambda y: b.torso_x(y) + 1.8, lambda y: b.torso_z(y) + 1.8, b.torso_c, power=2.3),
                           26, 541, depth=6.0, holes=0.06), drape)
    # Hanging reeds and marsh fronds across shoulders.
    for k in range(8):
        sx = -8.5 + k * 2.4
        b.part('chest', capsule((sx, 54, 4.5 if k % 2 else -4.5), (sx * 1.1, 34 - (k % 3) * 4, 5.2 if k % 2 else -5.2), 0.9, 0.4),
               STRAW[k % 2] if k % 3 == 0 else MOSS[k % 3])
    b.arm(-1, (-8.8, 53, 0), (-10.6, 41, 2.5), (-9.8, 30, 5.5), drape, drape, MOSS[2], r=2.5, flare=1.0)
    b.arm(1, (8.8, 53, 0), (10.6, 41, 2.5), (9.8, 30, 5.5), drape, drape, MOSS[2], r=2.5, flare=1.0)
    b.head([MOSS[2], HABIT[0], MOSS[1]], lips=FACE_DARK[0], eyes=EYE_MINT[0])
    # Thick wet curtain of dark-green hair hanging over face.
    b.hair([MOSS[1], RAVEN[1], MUD[1]], 'wavy')
    curtain = minus(column(46, 68, lambda y: 5.8 + np.clip(60 - y, 0, None) * 0.12, lambda y: 5.6, flat(0.0)),
                    column(45, 69, flat(4.5), flat(4.5), flat(0.6)))
    b.part('head', minus(curtain, lambda x, y, z: (z > 2.0) & (np.abs(x) < 2.2) & (y > 60)), speckled([MOSS[1], RAVEN[1]], 542, 1, 3))
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.9, 63.0, 5.3), (0.95, 0.85, 0.85)), EYE_MINT[0])
    fit(b.rig, 72)
    reach = {'r_shoulder': (-75, 0, -10), 'l_shoulder': (-75, 0, 10), 'chest': (12, 0, 0)}
    attack = ({'r_shoulder': (-30, 0, -20), 'l_shoulder': (-30, 0, 20), 'chest': (-8, 0, 0)},
              {'r_shoulder': (-95, 0, -14), 'l_shoulder': (-95, 0, 14), 'chest': (-4, 0, 0)},
              {'r_shoulder': (-65, 0, 8), 'l_shoulder': (-65, 0, -8), 'chest': (20, 0, 0)},
              {'r_shoulder': (-45, 0, 14), 'l_shoulder': (-45, 0, -14), 'chest': (14, 0, 0)},
              {'chest': (4, 0, 0)})
    return b.rig, human_clips(reach, attack, lean=8, stride=18, swing=8)


# ---------------------------------------------------------------------------
# 5. LoomWight — wooden T-frame scarecrow effigy with cloth target-cross head,
#    padded quilted body, rope belt, tattered crimson bands, and a bright
#    glowing red rune sigil on its chest.
# ---------------------------------------------------------------------------
def loom_wight():
    r = Rig()
    r.bone('root', (0, 26, 0))
    r.bone('chest', (0, 34, 0), 'root')
    r.bone('head', (0, 58, 0), 'chest')
    r.bone('l_arm', (10, 52, 0), 'chest')
    r.bone('r_arm', (-10, 52, 0), 'chest')
    r.bone('l_leg', (4.5, 26, 0), 'root')
    r.bone('r_leg', (-4.5, 26, 0), 'root')

    wood = speckled(WOOD, 550, 2, 3)
    cloth = quilted(GAMBESON, 551, 4)
    # Peg legs & wooden frame spine.
    for side, bone in ((-1, 'r_leg'), (1, 'l_leg')):
        r.part(bone, capsule((side * 4.5, 26, 0), (side * 4.5, 2, 0), 2.4, 1.8), wood)
        r.part(bone, ellipsoid((side * 4.5, 16, 0), (3.0, 2.2, 3.0)), ROPE[0])
    r.part('chest', capsule((0, 26, -2.5), (0, 72, -2.5), 2.4), wood)
    r.part('chest', capsule((-22, 52, -1.5), (22, 52, -1.5), 2.2), wood)
    # Torso & lower tattered apron.
    r.part('chest', column(30, 56, flat(9.2), flat(6.8), flat(0.5), power=2.6), cloth)
    r.part('root', ragged(column(16, 32, lambda y: 9.6 + (32 - y) * 0.08, lambda y: 7.0, flat(0.5), power=2.5), 16, 552, depth=4.0), cloth)
    r.part('chest', column(31, 35, flat(9.8), flat(7.4), flat(0.5), power=2.6), ROPE[0])
    # Outstretched crossbar arms wrapped in cloth & hanging red ribbons.
    for side, bone in ((-1, 'r_arm'), (1, 'l_arm')):
        r.part(bone, capsule((side * 9, 52, 0), (side * 22, 52, 0), 3.4, 2.4), cloth)
        r.part(bone, capsule((side * 18, 52, 0), (side * 18, 38, 1.0), 1.6, 1.0), CLOTH_RED[0])
        r.part(bone, capsule((side * 22, 52, 0), (side * 25, 52, 0), 1.8, 1.2), wood)
    # Glowing red chest rune disc & cross sigil!
    r.part('chest', ellipsoid((0, 45, 7.0), (5.2, 5.2, 1.4)), RAVEN[0])
    r.part('chest', where(ellipsoid((0, 45, 7.6), (4.6, 4.6, 1.2)),
                          lambda x, y, z: (np.abs(x) < 1.1) | (np.abs(y - 45) < 1.1) | (np.abs(np.hypot(x, y - 45) - 3.6) < 0.85)),
           EYE_RED[0])
    # Cloth-wrapped round target-mask head (no eyes — cross painted in dark red).
    r.part('head', ellipsoid((0, 64, 0.5), (6.0, 6.4, 5.6)), speckled(CLOTH_PALE, 553, 1, 2))
    r.part('head', where(ellipsoid((0, 64, 5.4), (4.6, 4.8, 1.4)),
                         lambda x, y, z: (np.abs(x) < 0.7) | (np.abs(y - 64) < 0.7) | (np.abs(np.hypot(x, y - 64) - 3.6) < 0.65)),
           BLOOD[0])
    fit(r, 72)
    idle = [({'chest': (0, 0, a), 'head': (0, 0, -a)}, 320) for a in (-3, 0, 3, 0)]
    walk = [({'l_leg': (s, 0, 0), 'r_leg': (-s, 0, 0), 'chest': (4, s * 0.4, s * 0.15)}, 150) for s in (18, 0, -18, 0)]
    attack = attack_clip({}, {'chest': (-10, -24, 0), 'r_arm': (0, -20, 0), 'l_arm': (0, -20, 0)},
                         {'chest': (-16, -34, 0), 'r_arm': (0, -30, 0), 'l_arm': (0, -30, 0)},
                         {'chest': (14, 32, 0), 'r_arm': (0, 26, 0), 'l_arm': (0, 26, 0)},
                         {'chest': (10, 20, 0)}, {})
    hit = [({'chest': (-14, 0, 0), 'head': (-10, 0, 0)}, 110), ({'chest': (-5, 0, 0)}, 110)]
    death = [({'chest': (-24, 0, 0)}, 130), ({'root': (-56, 0, 0), 'offset': (0, -10, 0)}, 150),
             ({'root': (-86, 0, 0), 'offset': (0, -22, 0)}, 480)]
    return r, [('idle', True, idle), ('walk', True, walk), attack, ('hit', False, hit), ('death', False, death)]


# ---------------------------------------------------------------------------
# 6. NoviceWeaver — hooded cloister novice in dark-grey habit, clasped hands,
#    scroll satchel at hip, glowing pale-cyan eyes.
# ---------------------------------------------------------------------------
def novice_weaver():
    b = Body(shoulder=8.8, waist=8.4, depth=6.2)
    legs(b, speckled(HABIT[1:], 559, 2, 2), LEATHER[2], gap=3.2, thigh=(2.6, 2.2), shin=(2.1, 1.8))
    robe = speckled([HABIT[1], HABIT[0], CLOTH_GREY[1]], 560, 2, 3)
    b.torso(robe, low=30, high=56, grow=0.8)
    b.skirt(robe, hem=5, top=34, flare=3.4, grow=1.0)
    # Pale embroidered hem band + satchel at hip.
    b.part('root', column(5, 9, lambda y: 10.6, lambda y: 8.8, flat(0.0), power=2.3), CLOTH_PALE[1])
    b.part('root', ellipsoid((8.8, 30, 3.0), (2.2, 3.4, 2.4)), LEATHER[1])
    b.part('root', capsule((8.8, 32.5, 3.0), (8.8, 35.0, 3.2), 1.1), PAPER[0])
    # Wide hooded sleeves, hands clasped forward.
    b.arm(-1, (-8.4, 52, 0), (-9.2, 42, 4.0), (-3.5, 45, 7.6), robe, robe, SKIN_PALE[1], r=2.6, flare=1.2)
    b.arm(1, (8.4, 52, 0), (9.2, 42, 4.0), (3.5, 45, 7.6), robe, robe, SKIN_PALE[1], r=2.6, flare=1.2)
    b.head(SKIN_PALE, lips=FACE_DARK[1], eyes=EYE_PALE[0])
    b.hair(HAIR_GREY, 'wavy')
    # Deep monastic hood framing the face.
    hood = minus(ellipsoid((0, 64.5, -0.4), (6.8, 7.6, 7.0)), ellipsoid((0, 63.5, 4.2), (4.6, 5.2, 4.4)))
    b.part('head', hood, robe)
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.8, 63.6, 5.1), (0.95, 0.85, 0.85)), EYE_PALE[0])
    fit(b.rig, 70)
    attack = ({'r_shoulder': (-40, 0, -10), 'l_shoulder': (-40, 0, 10), 'chest': (-6, 0, 0)},
              {'r_shoulder': (-85, 0, -6), 'l_shoulder': (-85, 0, 6), 'chest': (-10, 0, 0)},
              {'r_shoulder': (-70, 0, 12), 'l_shoulder': (-70, 0, -12), 'chest': (12, 0, 0)},
              {'r_shoulder': (-45, 0, 8), 'l_shoulder': (-45, 0, -8), 'chest': (6, 0, 0)},
              {'chest': (0, 0, 0)})
    return b.rig, human_clips({}, attack, lean=6, stride=16, swing=6)


# ---------------------------------------------------------------------------
# 7. AnimatedShuttle — pointed wooden weaving shuttle with wound silver bobbin,
#    trailing thread, and small glowing gold rune spark at tip & bobbin core.
# ---------------------------------------------------------------------------
def animated_shuttle():
    r = Rig()
    r.bone('root', (0, 12, 0))
    r.bone('tail', (0, 12, -16), 'root')
    wood = speckled(WOOD, 570, 2, 2)
    # Boat-shaped wooden hull pointing +Z.
    hull = ellipsoid((0, 12, 0), (8.2, 5.2, 18.0))
    cavity = ellipsoid((0, 13.5, 0), (4.8, 4.4, 9.6))
    r.part('root', minus(hull, cavity), wood)
    r.part('root', capsule((0, 12, 14), (0, 12, 21), 2.8, 0.8), IRON[1])
    r.part('root', capsule((0, 12, -14), (0, 12, -21), 2.8, 0.8), IRON[1])
    # Wound silver-white bobbin inside cavity.
    r.part('root', capsule((0, 13.0, -7.2), (0, 13.0, 7.2), 3.6, 3.6), speckled(SILVER, 571, 1, 2))
    r.part('root', ellipsoid((0, 16.4, 0), (1.8, 1.2, 1.8)), EYE_GOLD[0])
    r.part('root', ellipsoid((0, 14.2, 12.2), (1.6, 1.2, 1.6)), EYE_GOLD[0])
    # Trailing thread tail.
    r.part('tail', capsule((0, 12, -18), (4, 10, -28), 0.9, 0.6), SILVER[2])
    r.part('tail', capsule((4, 10, -28), (-2, 8, -36), 0.7, 0.5), SILVER[0])
    fit(r, 14)
    idle = [({'root': (0, 0, a), 'tail': (0, a * 2, 0), 'offset': (0, b, 0)}, 200) for a, b in ((-4, 0), (0, 1.5), (4, 0), (0, -1.0))]
    walk = [({'root': (-8, a, 0), 'tail': (0, -a * 2, 0), 'offset': (0, b, 0)}, 110) for a, b in ((-10, 2), (0, 0), (10, 2), (0, 0))]
    attack = attack_clip({}, {'root': (-14, 0, 0), 'offset': (0, 2, -4)}, {'root': (-20, 0, 0), 'offset': (0, 4, -6)},
                         {'root': (12, 0, 0), 'offset': (0, 2, 10)}, {'root': (6, 0, 0), 'offset': (0, 1, 5)}, {})
    hit = [({'root': (-22, 0, 12)}, 110), ({'root': (-8, 0, 4)}, 110)]
    death = [({'root': (0, 0, 45), 'offset': (0, -3, 0)}, 140), ({'root': (0, 0, 90), 'offset': (0, -6, 0)}, 420)]
    return r, [('idle', True, idle), ('walk', True, walk), attack, ('hit', False, hit), ('death', False, death)]


# ---------------------------------------------------------------------------
# 8. InkBlot (and InkSmear) — glossy black ink ooze mass with spreading
#    tendrils and tiny glowing gold glyph flecks on its upper front surface.
# ---------------------------------------------------------------------------
def ink_blot():
    r = Rig()
    r.bone('root', (0, 0, 0))
    r.bone('crest', (0, 12, 0), 'root')
    ink = speckled([PITCH[0], RAVEN[0], NAVY[1], PITCH[1]], 580, 2, 2)
    # Spreading puddle base & tendrils.
    r.part('root', ellipsoid((0, 3.0, 0), (18, 3.5, 16)), ink)
    for k, (x, z, rx, rz) in enumerate(((-14, 9, 6, 4), (15, 7, 5, 4), (-11, -12, 5, 5), (12, -11, 6, 4), (0, 15, 5, 4))):
        r.part('root', ellipsoid((x, 2.2, z), (rx, 2.4, rz)), ink)
    # Rising viscous black dome.
    r.part('crest', ellipsoid((0, 11, 0), (12.5, 10.5, 11.5)), ink)
    r.part('crest', ellipsoid((-5, 16, 3), (5.5, 6.0, 5.2)), ink)
    r.part('crest', ellipsoid((6, 14, -2), (6.0, 6.5, 5.5)), ink)
    r.part('crest', ellipsoid((0, 19, -1), (6.2, 5.4, 5.6)), ink)
    # Small glowing gold ink-glyph flecks suspended on the front surface.
    for gx, gy, gz in ((-4.2, 16.5, 7.6), (3.8, 13.5, 10.2), (-1.0, 21.0, 4.4), (5.2, 17.5, 3.6)):
        r.part('crest', ellipsoid((gx, gy, gz), (1.3, 1.3, 1.3)), EYE_GOLD[0])
    fit(r, 24)
    idle = [({'crest': (a, 0, b), 'offset': (0, c, 0)}, 260) for a, b, c in ((0, -4, 0), (4, 0, 1), (0, 4, 0), (-4, 0, -0.5))]
    walk = [({'crest': (a, 0, 0), 'offset': (0, b, c)}, 140) for a, b, c in ((-10, 1, -2), (10, 2, 3), (14, 0, 4), (-4, 0, 0))]
    attack = attack_clip({}, {'crest': (-18, 0, 0), 'offset': (0, 2, -3)}, {'crest': (-26, 0, 0), 'offset': (0, 3, -4)},
                         {'crest': (28, 0, 0), 'offset': (0, 1, 9)}, {'crest': (16, 0, 0), 'offset': (0, 0, 5)}, {})
    hit = [({'crest': (-20, 0, 10)}, 110), ({'crest': (-8, 0, 4)}, 110)]
    death = [({'crest': (0, 0, 0), 'offset': (0, -8, 0)}, 150), ({'crest': (0, 0, 0), 'offset': (0, -14, 0)}, 460)]
    return r, [('idle', True, idle), ('walk', True, walk), attack, ('hit', False, hit), ('death', False, death)]


# ---------------------------------------------------------------------------
# 9. FailedLoom — Act II boss: four spider-like wooden loom legs carrying a
#    tall timber weaving frame, torn dyed cloth banners, trapped pale skeleton
#    in the center with glowing red eyes + glowing red rune seal at top.
# ---------------------------------------------------------------------------
def failed_loom():
    r = Rig()
    r.bone('root', (0, 24, 0))
    r.bone('frame', (0, 28, 0), 'root')
    wood = speckled(WOOD, 590, 2, 3)
    dark_wood = speckled(WOOD_DARK, 591, 2, 2)
    # Four articulated spider-like wooden legs.
    for idx, (sx, sz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        leg_b = f'leg{idx}'
        hip = (sx * 16, 26, sz * 8)
        knee = (sx * 28, 22, sz * 15)
        foot = (sx * 32, 1.5, sz * 18)
        r.bone(leg_b, hip, 'root')
        r.part(leg_b, capsule(hip, knee, 3.2, 2.4), wood)
        r.part(leg_b, capsule(knee, foot, 2.6, 1.6), dark_wood)
        r.part(leg_b, ellipsoid(knee, (3.2, 3.2, 3.2)), IRON[0])
    # Heavy rectangular timber loom frame.
    r.part('frame', capsule((-20, 24, 0), (-20, 72, 0), 3.0), wood)
    r.part('frame', capsule((20, 24, 0), (20, 72, 0), 3.0), wood)
    r.part('frame', capsule((-24, 70, 0), (24, 70, 0), 3.2), wood)
    r.part('frame', capsule((-22, 28, 0), (22, 28, 0), 3.0), wood)
    r.part('frame', capsule((-20, 48, -2), (20, 48, -2), 1.8), dark_wood)
    # Vertical warp threads & torn dyed cloth banners.
    for x in range(-14, 15, 4):
        r.part('frame', capsule((x, 28, -1.5), (x, 69, -1.5), 0.55), ROPE[0])
    for x, col in ((-16, DYE_RED[0]), (-8, DYE_BLUE[0]), (8, CLOTH_PALE[1]), (16, DYE_RED[1])):
        r.part('frame', capsule((x, 28, 2.5), (x, 14, 3.0), 2.4, 1.2), col)
    # Trapped pale skeleton strung inside the frame!
    bone = PAPER[0]
    r.part('frame', capsule((0, 36, 1.5), (0, 54, 1.5), 2.2), bone)
    for ry in (42, 46, 50):
        r.part('frame', capsule((-4.5, ry, 2.0), (4.5, ry, 2.0), 1.1), bone)
    r.part('frame', capsule((-2, 52, 2.0), (-14, 58, 1.0), 1.4), bone)
    r.part('frame', capsule((2, 52, 2.0), (14, 44, 1.0), 1.4), bone)
    r.part('frame', ellipsoid((0, 58.5, 2.4), (3.8, 4.4, 3.6)), bone)
    # Glowing red skull eyes + top crossbar rune seal!
    for s in (-1, 1):
        r.part('frame', ellipsoid((s * 1.5, 58.8, 5.6), (0.95, 0.95, 0.9)), EYE_RED[0])
    r.part('frame', ellipsoid((0, 70, 3.2), (2.4, 2.4, 1.2)), EYE_RED[0])
    fit(r, 72)
    idle = [({'frame': (a, 0, b), 'offset': (0, c, 0)}, 280) for a, b, c in ((0, -2, 0), (3, 0, 1), (0, 2, 0), (-2, 0, 0))]
    walk = [({'leg0': (s, 0, 0), 'leg3': (s, 0, 0), 'leg1': (-s, 0, 0), 'leg2': (-s, 0, 0), 'frame': (4, s * 0.2, 0)}, 140)
            for s in (18, 0, -18, 0)]
    attack = attack_clip({}, {'frame': (-14, 0, 0), 'leg0': (-24, 0, 0), 'leg1': (-24, 0, 0)},
                         {'frame': (-24, 0, 0), 'leg0': (-38, 0, 0), 'leg1': (-38, 0, 0), 'offset': (0, 4, 0)},
                         {'frame': (22, 0, 0), 'leg0': (12, 0, 0), 'leg1': (12, 0, 0), 'offset': (0, -2, 6)},
                         {'frame': (12, 0, 0), 'offset': (0, 0, 3)}, {})
    hit = [({'frame': (-14, 0, 6)}, 110), ({'frame': (-5, 0, 2)}, 110)]
    death = [({'frame': (-20, 0, 0), 'offset': (0, -8, 0)}, 150),
             ({'frame': (-50, 0, 0), 'offset': (0, -18, 0)}, 180),
             ({'frame': (-78, 0, 0), 'offset': (0, -24, 0)}, 520)]
    return r, [('idle', True, idle), ('walk', True, walk), attack, ('hit', False, hit), ('death', False, death)]


# ---------------------------------------------------------------------------
# 10. ArchiveRat — scruffy cellar rat with big ears, chewed paper scrap under
#     chin, long tail, and glowing red eyes.
# ---------------------------------------------------------------------------
def archive_rat():
    r = Rig()
    r.bone('root', (0, 6, 0))
    r.bone('head', (0, 7, 10), 'root')
    r.bone('tail', (0, 5, -10), 'root')
    fur = speckled([FEATHER_BROWN[1], RAVEN[1], FEATHER_BROWN[0]], 600, 1, 2)
    r.part('root', ellipsoid((0, 7.5, -1), (7.5, 6.2, 11.5)), fur)
    for sx in (-5.5, 5.5):
        for sz in (-6.5, 5.5):
            r.part('root', ellipsoid((sx, 2.0, sz), (2.2, 2.0, 2.8)), SKIN[2])
    # Head, snout, ears, chewed parchment scrap, glowing red eyes.
    r.part('head', ellipsoid((0, 7.8, 12), (5.2, 4.6, 5.6)), fur)
    r.part('head', capsule((0, 6.6, 15), (0, 5.6, 20), 2.8, 1.4), fur)
    r.part('head', ellipsoid((0, 5.6, 20.6), (1.3, 1.1, 1.1)), SKIN[0])
    for s in (-1, 1):
        r.part('head', ellipsoid((s * 4.4, 11.5, 10.0), (2.2, 2.8, 1.2)), SKIN[1])
        r.part('head', ellipsoid((s * 3.0, 9.0, 15.8), (1.2, 1.1, 1.1)), EYE_RED[0])
    # Chewed parchment scrap tucked under chin.
    r.part('head', ellipsoid((0, 3.6, 15.5), (3.4, 2.2, 1.2)), PAPER[0])
    # Long segmented tail.
    r.part('tail', capsule((0, 5.2, -10), (3, 3.2, -22), 1.6, 0.9), SKIN[2])
    r.part('tail', capsule((3, 3.2, -22), (-1, 2.2, -32), 0.9, 0.5), SKIN[2])
    fit(r, 14)
    idle = [({'head': (a, 0, 0), 'tail': (0, b, 0)}, 220) for a, b in ((-4, -10), (4, 0), (-4, 10), (0, 0))]
    walk = [({'root': (a, 0, 0), 'tail': (0, b, 0), 'offset': (0, c, 0)}, 100) for a, b, c in ((-6, -14, 1), (4, 0, 0), (-6, 14, 1), (4, 0, 0))]
    attack = attack_clip({}, {'root': (-12, 0, 0), 'head': (-10, 0, 0)}, {'root': (-18, 0, 0), 'offset': (0, 2, -2)},
                         {'root': (12, 0, 0), 'head': (14, 0, 0), 'offset': (0, 2, 7)}, {'root': (4, 0, 0), 'offset': (0, 0, 3)}, {})
    hit = [({'root': (-18, 0, 10)}, 100), ({'root': (-6, 0, 4)}, 100)]
    death = [({'root': (0, 0, 70), 'offset': (0, -2, 0)}, 140), ({'root': (0, 0, 110), 'offset': (0, -3, 0)}, 420)]
    return r, [('idle', True, idle), ('walk', True, walk), attack, ('hit', False, hit), ('death', False, death)]


# ---------------------------------------------------------------------------
# 11. CellarWatchman — heavy hooded watchman in dark layered coat, scarf over
#     lower face, wooden cudgel in left hand, glowing warm-amber lantern in right.
# ---------------------------------------------------------------------------
def cellar_watchman():
    b = Body(shoulder=10.6, waist=10.2, depth=7.2)
    legs(b, speckled(TROUSERS, 609, 2, 2), LEATHER[2], gap=4.0)
    coat = speckled([COAT_BROWN[1], CLOTH_BROWN[1], LEATHER[2]], 610, 2, 3)
    b.torso(coat, low=30, high=56, grow=1.0)
    b.skirt(coat, hem=12, top=34, flare=3.4, grow=1.2)
    b.belt(LEATHER[2], y=33, buckle=BRASS[0], height=3.2)
    b.part('chest', capsule((-9, 53, 6.2), (8, 34, 7.2), 1.4), LEATHER[1])
    # Right arm holds the glowing iron lantern out; left arm holds heavy cudgel.
    b.arm(-1, (-9.8, 52, 0), (-12.5, 44, 4.0), (-13.5, 42, 10.0), coat, coat, LEATHER[2], r=3.0)
    b.arm(1, (9.8, 52, 0), (11.8, 42, 2.0), (11.2, 32, 5.2), coat, coat, LEATHER[2], r=3.0)
    # Lantern hanging from right hand!
    b.part('r_elbow', capsule((-13.5, 42, 10.5), (-13.5, 37, 10.5), 0.7), IRON[1])
    b.part('r_elbow', ellipsoid((-13.5, 35.8, 10.5), (3.4, 1.2, 3.4)), IRON[0])
    b.part('r_elbow', ellipsoid((-13.5, 29.2, 10.5), (3.2, 1.2, 3.2)), IRON[0])
    b.part('r_elbow', ellipsoid((-13.5, 32.5, 10.5), (2.4, 2.8, 2.4)), EYE_AMBER[0])
    for sx in (-2.6, 2.6):
        b.part('r_elbow', capsule((-13.5 + sx, 29.5, 10.5), (-13.5 + sx, 35.5, 10.5), 0.55), IRON[0])
    # Wooden cudgel in left hand.
    b.part('l_elbow', capsule((11.2, 31, 6.0), (13.0, 14, 13.0), 1.3, 2.4), WOOD[1])
    b.head(SKIN, eyes=FACE_DARK[0])
    # Scarf over mouth & deep hood shadowing face.
    b.part('head', column(57, 62.5, flat(5.2), flat(5.2), flat(0.5)), SCARF[1])
    hood = minus(ellipsoid((0, 64.5, -0.4), (7.0, 7.6, 7.2)), ellipsoid((0, 63.0, 4.4), (4.6, 4.8, 4.2)))
    b.part('head', hood, coat)
    fit(b.rig, 72)
    guard = {'r_shoulder': (-18, 0, -8)}
    attack = (merged(guard, {'l_shoulder': (-75, 0, 25), 'l_elbow': (-40, 0, 0), 'chest': (-6, -12, 0)}),
              merged(guard, {'l_shoulder': (-145, 0, 20), 'l_elbow': (-30, 0, 0), 'chest': (-10, -18, 0)}),
              merged(guard, {'l_shoulder': (-60, 0, -10), 'chest': (16, 16, 0)}),
              merged(guard, {'l_shoulder': (-30, 0, -14), 'chest': (14, 12, 0)}),
              guard)
    return b.rig, human_clips(guard, attack, lean=5, stride=18, swing=10)


# ---------------------------------------------------------------------------
# 12. ClerkShade — floating legless spectral clerk in tattered slate-blue coat,
#     white pleated ruff, flat scholar cap, brass hand-bell, icy-cyan eyes.
# ---------------------------------------------------------------------------
def clerk_shade():
    b = Body()
    coat = speckled([NAVY[0], DYE_BLUE[0], NAVY[1], CLOTH_GREY[1]], 620, 2, 3)
    b.torso(coat, low=32, high=56, grow=1.0)
    # Floating ragged spectral tail below waist (no legs!).
    b.part('root', ragged(column(14, 34, lambda y: 9.8 * (0.45 + 0.55 * (y - 14) / 20),
                                 lambda y: 7.4 * (0.45 + 0.55 * (y - 14) / 20), flat(0.0), power=2.2),
                          14, 621, depth=8.0, holes=0.12), coat)
    # White pleated collar ruff.
    b.part('chest', ellipsoid((0, 56.5, 1.5), (5.8, 2.2, 5.2)), CLOTH_PALE[0])
    # Arms + brass hand-bell in right hand.
    b.arm(-1, (-9.4, 52, 0), (-11.0, 42, 3.0), (-9.0, 38, 8.2), coat, coat, SILVER[1], r=2.8, flare=1.2)
    b.arm(1, (9.4, 52, 0), (11.2, 42, 2.0), (10.5, 33, 4.5), coat, coat, SILVER[1], r=2.8, flare=1.2)
    b.part('r_elbow', capsule((-9.0, 38, 8.8), (-9.0, 34, 8.8), 1.0, 2.6), BRASS[0])
    b.part('r_elbow', ellipsoid((-9.0, 33.4, 8.8), (2.8, 1.0, 2.8)), BRASS[1])
    b.head([SILVER[1], SILVER[0], CLOTH_GREY[0]], lips=NAVY[1], eyes=EYE_CYAN[0])
    b.hair([SILVER[0], HAIR_GREY[0]], 'wavy')
    # Flat dark scholar cap.
    b.part('head', ellipsoid((0, 68.5, 0.2), (7.2, 2.6, 6.8)), NAVY[1])
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.9, 63.5, 5.1), (1.0, 0.9, 0.9)), EYE_CYAN[0])
    fit(b.rig, 72)
    base = {'offset': (0, 6, 0)}
    idle = [(merged(base, {'chest': (3 * math.sin(a), 0, 4 * math.cos(a)), 'offset': (0, 6 + 2 * math.sin(a), 0)}), 260)
            for a in (0, 1.57, 3.14, 4.71)]
    walk = [(merged(base, {'chest': (10, 0, s * 0.2), 'offset': (0, 6 + abs(s) * 0.1, 0)}), 160) for s in (-10, 0, 10, 0)]
    attack = attack_clip(base, {'r_shoulder': (-80, 0, -10), 'chest': (-6, 0, 0)},
                         {'r_shoulder': (-110, 0, -16), 'chest': (-10, 0, 0)},
                         {'r_shoulder': (-50, 0, 12), 'chest': (14, 0, 0)},
                         {'r_shoulder': (-30, 0, 6), 'chest': (8, 0, 0)}, {})
    hit = [(merged(base, {'chest': (-18, 0, 8)}), 110), (merged(base, {'chest': (-6, 0, 2)}), 110)]
    death = [(merged(base, {'chest': (-24, 0, 0), 'offset': (0, 0, 0)}), 140),
             ({'root': (-70, 0, 0), 'offset': (0, -10, 0)}, 480)]
    return b.rig, [('idle', True, idle), ('walk', True, walk), attack, ('hit', False, hit), ('death', False, death)]


# ---------------------------------------------------------------------------
# 13. StitchedPatient — hunched, kneeling stitched patient in bloodied torn
#     shift, heavy shackles & chains, matted pale hair, glowing red eyes.
# ---------------------------------------------------------------------------
def stitched_patient():
    b = Body(shoulder=9.6, waist=9.0, depth=6.6)
    # Kneeling bent legs + trailing iron shackle frame.
    legs(b, speckled([SKIN_PALE[1], SKIN_PALE[2]], 629, 2, 2), SKIN_PALE[2], gap=4.2, hip=22, knee=10, thigh=(3.2, 2.8), shin=(2.6, 2.2))
    shift = speckled([CLOTH_PALE[1], BURLAP[1], BLOOD[1]], 630, 2, 3)
    b.torso(shift, low=20, high=46, grow=0.8)
    b.skirt(shift, hem=8, top=24, flare=3.0, grow=1.0)
    # Iron wrist shackles and rear chain.
    b.arm(-1, (-9.0, 44, 2), (-10.4, 30, 5.0), (-9.2, 16, 7.0), speckled(SKIN_PALE, 632, 2), SKIN_PALE, SKIN_PALE[2], r=2.6)
    b.arm(1, (9.0, 44, 2), (10.4, 30, 5.0), (9.2, 16, 7.0), speckled(SKIN_PALE, 632, 2), SKIN_PALE, SKIN_PALE[2], r=2.6)
    for sx, bone in ((-9.2, 'r_elbow'), (9.2, 'l_elbow')):
        b.part(bone, ellipsoid((sx, 19, 7.0), (2.4, 1.4, 2.4)), IRON[0])
    b.part('root', capsule((-12, 6, -8), (12, 6, -8), 1.4), IRON[0])
    # Bowed head at lower height with matted pale hair & glowing red eyes.
    b.rig.bones['head'] = (np.array((0, 46, 3.0)), 'chest')
    b.part('head', ellipsoid((0, 52, 4.0), (5.0, 5.6, 5.0)), SKIN_PALE[1])
    b.part('head', ellipsoid((0, 53.5, 3.2), (5.8, 5.6, 5.6)), speckled(HAIR_GREY, 631, 1, 2))
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.9, 51.4, 8.6), (0.95, 0.85, 0.85)), EYE_RED[0])
    fit(b.rig, 60)
    hunch = {'chest': (14, 0, 0), 'head': (12, 0, 0)}
    attack = (merged(hunch, {'r_shoulder': (-85, 0, -10), 'l_shoulder': (-85, 0, 10), 'chest': (-6, 0, 0)}),
              merged(hunch, {'r_shoulder': (-130, 0, -8), 'l_shoulder': (-130, 0, 8), 'chest': (-12, 0, 0)}),
              merged(hunch, {'r_shoulder': (-30, 0, 6), 'l_shoulder': (-30, 0, -6), 'chest': (26, 0, 0)}),
              merged(hunch, {'r_shoulder': (-10, 0, 0), 'l_shoulder': (-10, 0, 0), 'chest': (20, 0, 0)}),
              hunch)
    return b.rig, human_clips(hunch, attack, lean=10, stride=14, swing=8)


# ---------------------------------------------------------------------------
# 14. WardScreamer — gaunt wraith-like patient in tattered stained shift,
#     hands raised clutching head, wide glowing pale-cyan eyes.
# ---------------------------------------------------------------------------
def ward_screamer():
    b = Body(shoulder=8.2, waist=7.4, depth=5.6)
    legs(b, speckled(SKIN_PALE, 639, 2, 2), SKIN_PALE[2], gap=3.0, thigh=(2.3, 2.0), shin=(1.9, 1.6))
    rag = speckled([HABIT[1], CLOTH_BROWN[1], BLOOD[1]], 640, 2, 3)
    b.torso(rag, low=32, high=56, grow=0.2)
    b.part('root', ragged(column(14, 34, lambda y: 6.4 + (34 - y) * 0.08, lambda y: 5.2, flat(0.0), power=2.2),
                          14, 641, depth=6.0, holes=0.08), rag)
    # Arms raised clutching both temples.
    b.arm(-1, (-7.6, 53, 0), (-9.8, 56, 3.0), (-5.8, 63, 3.2), speckled(SKIN_PALE, 642, 2), SKIN_PALE, SKIN_PALE[1], r=2.0)
    b.arm(1, (7.6, 53, 0), (9.8, 56, 3.0), (5.8, 63, 3.2), speckled(SKIN_PALE, 642, 2), SKIN_PALE, SKIN_PALE[1], r=2.0)
    b.head(SKIN_PALE, lips=FACE_DARK[0], eyes=EYE_PALE[0])
    b.hair(HAIR_DARK, 'wavy')
    # Wide open screaming mouth + bright pale eyes.
    b.part('head', ellipsoid((0, 60.4, 4.8), (1.4, 1.5, 1.0)), FACE_DARK[0])
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.9, 63.6, 5.1), (1.05, 0.95, 0.9)), EYE_PALE[0])
    fit(b.rig, 72)
    attack = ({'chest': (-8, 0, 0), 'head': (-12, 0, 0)},
              {'chest': (-16, 0, 0), 'head': (-24, 0, 0)},
              {'chest': (18, 0, 0), 'head': (-18, 0, 0), 'r_shoulder': (12, 0, -18), 'l_shoulder': (12, 0, 18)},
              {'chest': (10, 0, 0), 'head': (-8, 0, 0)},
              {'chest': (0, 0, 0)})
    return b.rig, human_clips({}, attack, lean=6, stride=20, swing=6)


# ---------------------------------------------------------------------------
# 15. HospiceOrderly — bald hulking orderly in rolled-sleeve tunic, heavy
#     leather butcher's apron, two-handed wooden restraint bar with noose,
#     glowing red eyes.
# ---------------------------------------------------------------------------
def hospice_orderly():
    b = Body(shoulder=12.2, waist=11.0, depth=7.8, belly=1.0)
    legs(b, speckled(TROUSERS, 649, 2, 2), LEATHER[2], gap=4.8, thigh=(4.2, 3.5), shin=(3.3, 2.6))
    shirt = speckled(CLOTH_PALE, 650, 2, 2)
    apron = speckled([LEATHER[2], LEATHER[1], CLOTH_BROWN[1]], 651, 2, 3)
    b.torso(shirt, low=32, high=58, grow=1.2)
    b.part('chest', where(column(32, 56, lambda y: b.torso_x(y) + 2.8, lambda y: b.torso_z(y) + 2.8, b.torso_c, power=2.4),
                          lambda x, y, z: z > 1.0), apron)
    b.part('root', where(column(14, 34, lambda y: 10.6, lambda y: 8.8, flat(1.2), power=2.4),
                         lambda x, y, z: z > 0.5), apron)
    b.belt(LEATHER[2], y=33, buckle=IRON[1], height=3.4)
    # Thick muscular arms holding horizontal restraint bar across front.
    b.arm(-1, (-11.8, 53, 0), (-14.2, 42, 3.5), (-11.0, 32, 8.2), shirt, SKIN, SKIN[1], r=3.8)
    b.arm(1, (11.8, 53, 0), (14.2, 42, 3.5), (11.0, 32, 8.2), shirt, SKIN, SKIN[1], r=3.8)
    b.part('r_elbow', capsule((-16, 31.5, 9.2), (18, 31.5, 9.2), 1.4), WOOD[1])
    # Hanging restraint loop at left end of pole.
    b.part('r_elbow', capsule((17, 31.5, 9.2), (17, 23, 9.2), 0.9), LEATHER[1])
    b.part('r_elbow', minus(ellipsoid((17, 19.5, 9.2), (3.0, 3.6, 1.4)), ellipsoid((17, 19.5, 9.2), (1.6, 2.2, 2.0))), LEATHER[1])
    # Bald broad head with glowing red eyes.
    b.head(SKIN, eyes=EYE_RED[0])
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 2.0, 63.6, 5.1), (0.95, 0.85, 0.85)), EYE_RED[0])
    fit(b.rig, 72)
    both = lambda p, e=0: {'r_shoulder': (p, 0, -6), 'l_shoulder': (p, 0, 6), 'r_elbow': (e, 0, 0), 'l_elbow': (e, 0, 0)}  # noqa: E731
    attack = (merged(both(-70, -30), {'chest': (-6, 0, 0)}),
              merged(both(-125, -40), {'chest': (-12, 0, 0)}),
              merged(both(-40, 0), {'chest': (20, 0, 0)}),
              merged(both(-20, 0), {'chest': (14, 0, 0)}),
              {})
    return b.rig, human_clips({}, attack, lean=4, stride=18, swing=6)


# ---------------------------------------------------------------------------
# 16. OrderlyBrann — massive bearded boss orderly in bloodied white apron,
#     iron key ring at hip, heavy timber-and-iron restraint chair shield on
#     left arm, glowing red eyes.
# ---------------------------------------------------------------------------
def orderly_brann():
    b = Body(shoulder=13.0, waist=11.8, depth=8.2, belly=1.6)
    legs(b, speckled(TROUSERS, 659, 2, 2), LEATHER[2], gap=5.2, thigh=(4.6, 3.8), shin=(3.6, 2.8))
    shirt = speckled([HABIT[1], CLOTH_GREY[1], TROUSERS[0]], 660, 2, 2)
    def blood_apron(x, y, z, pose):
        base = speckled(CLOTH_PALE, 661, 2, 2)(x, y, z, pose)
        stain = hash2(np.floor(x * 0.6).astype(int), np.floor(y * 0.45).astype(int), 662) < 0.34
        return np.where(stain & (y < 46), BLOOD[0], base)
    b.torso(shirt, low=32, high=58, grow=1.4)
    b.part('chest', where(column(32, 56, lambda y: b.torso_x(y) + 3.4, lambda y: b.torso_z(y) + 3.4, b.torso_c, power=2.4),
                          lambda x, y, z: z > 0.5), blood_apron)
    b.part('root', where(column(14, 34, lambda y: 11.6, lambda y: 9.6, flat(1.2), power=2.4),
                         lambda x, y, z: z > 0.0), blood_apron)
    b.belt(LEATHER[2], y=33, buckle=BRASS[0], height=3.6)
    # Heavy ring of keys on right hip.
    b.part('root', ellipsoid((-11.8, 30, 4.5), (2.2, 2.4, 1.4)), IRON[1])
    for kx in (-13.0, -11.5, -10.2):
        b.part('root', capsule((kx, 29, 4.8), (kx, 22, 5.0), 0.7), TIN[1])
    # Muscular arms + heavy timber restraint chair mounted on left forearm.
    b.arm(-1, (-12.6, 53, 0), (-15.0, 42, 2.5), (-14.2, 31, 5.5), shirt, SKIN, SKIN[1], r=4.0)
    b.arm(1, (12.6, 53, 0), (15.5, 43, 4.0), (14.5, 36, 9.5), shirt, SKIN, SKIN[1], r=4.0)
    # Restraint chair shield!
    chair_wood = speckled(WOOD_DARK, 663, 2, 2)
    b.part('l_elbow', where(column(22, 56, flat(8.0), flat(3.2), flat(12.5), power=6.0),
                            lambda x, y, z: (x > 8) & (x < 24)), chair_wood)
    for cx in (10.5, 21.5):
        b.part('l_elbow', capsule((cx, 18, 12.5), (cx, 58, 12.5), 1.8), WOOD[1])
    for cy in (28, 40, 52):
        b.part('l_elbow', capsule((9.5, cy, 14.5), (22.5, cy, 14.5), 1.1), IRON[0])
    b.head(SKIN, beard=HAIR_DARK[:2], eyes=EYE_RED[0])
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 2.1, 63.6, 5.1), (1.0, 0.9, 0.9)), EYE_RED[0])
    fit(b.rig, 72)
    guard = {'l_shoulder': (-12, 0, 8)}
    attack = (merged(guard, {'l_shoulder': (-45, -18, 12), 'chest': (-8, -14, 0)}),
              merged(guard, {'l_shoulder': (-65, -26, 16), 'chest': (-12, -20, 0)}),
              merged(guard, {'l_shoulder': (-20, 22, -6), 'chest': (18, 18, 0), 'offset': (0, 0, 5)}),
              merged(guard, {'l_shoulder': (-10, 12, 0), 'chest': (12, 10, 0), 'offset': (0, 0, 2)}),
              guard)
    return b.rig, human_clips(guard, attack, lean=4, stride=16, swing=8)


# ---------------------------------------------------------------------------
# 17. LatticeHost — pale hollow patient in ragged grey gown, arms outstretched
#     forward, tangled dark hair, glowing spectral mint eyes.
# ---------------------------------------------------------------------------
def lattice_host():
    b = Body(shoulder=8.8, waist=8.2, depth=6.0)
    legs(b, speckled(SKIN_PALE, 669, 2, 2), SKIN_PALE[2], gap=3.4, thigh=(2.6, 2.2), shin=(2.1, 1.8))
    gown = speckled([CLOTH_PALE[1], HABIT[0], BLOOD[1]], 670, 2, 3)
    b.torso(gown, low=32, high=56, grow=0.6)
    b.part('root', ragged(column(10, 34, lambda y: 8.6 + (34 - y) * 0.1, lambda y: 6.8, flat(0.0), power=2.3),
                          10, 671, depth=6.0, holes=0.06), gown)
    # Outstretched zombie-like arms.
    b.arm(-1, (-8.6, 53, 0), (-11.0, 46, 7.0), (-11.5, 44, 14.5), gown, SKIN_PALE, SKIN_PALE[1], r=2.3, flare=1.0)
    b.arm(1, (8.6, 53, 0), (11.0, 46, 7.0), (11.5, 44, 14.5), gown, SKIN_PALE, SKIN_PALE[1], r=2.3, flare=1.0)
    b.head(SKIN_PALE, lips=FACE_DARK[0], eyes=EYE_MINT[0])
    b.hair(HAIR_DARK, 'wavy')
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.9, 63.5, 5.1), (1.0, 0.9, 0.9)), EYE_MINT[0])
    fit(b.rig, 72)
    attack = ({'r_shoulder': (-30, 0, -16), 'l_shoulder': (-30, 0, 16), 'chest': (-8, 0, 0)},
              {'r_shoulder': (-55, 0, -24), 'l_shoulder': (-55, 0, 24), 'chest': (-12, 0, 0)},
              {'r_shoulder': (-10, 0, 18), 'l_shoulder': (-10, 0, -18), 'chest': (18, 0, 0)},
              {'r_shoulder': (-5, 0, 10), 'l_shoulder': (-5, 0, -10), 'chest': (10, 0, 0)},
              {})
    return b.rig, human_clips({}, attack, lean=8, stride=18, swing=6)


# ---------------------------------------------------------------------------
# 18. RedWarden — Boss Sister Carmine in crimson-and-black monastic habit,
#     white wimple, leather belt with glowing red vial, raised silver surgical
#     blade, fierce glowing crimson eyes.
# ---------------------------------------------------------------------------
def red_warden():
    b = Body(shoulder=9.2, waist=8.6, depth=6.4, bust=0.6)
    legs(b, speckled([RAVEN[0], RAVEN[1]], 679, 2, 2), RAVEN[0], gap=3.4)
    crimson = speckled([CLOTH_RED[0], CLOTH_RED[1], BLOOD[0]], 680, 2, 3)
    dark_cloak = speckled([RAVEN[1], RAVEN[0], CLOTH_GREY[1]], 681, 2, 3)
    b.torso(crimson, low=32, high=56, grow=0.8)
    b.skirt(crimson, hem=5, top=34, flare=3.6, grow=1.0)
    # Dark outer mantle open at the front to show the crimson tabard.
    b.part('root', where(column(6, 34, lambda y: 11.4 + (34 - y) * 0.08, lambda y: 9.2, flat(-0.8), power=2.3),
                         lambda x, y, z: (z < 2.2) | (np.abs(x) > 5.8)), dark_cloak)
    b.belt(LEATHER[2], y=35, buckle=BRASS[0], height=3.0)
    # Crimson vial at right hip.
    b.part('root', capsule((-8.8, 30, 4.5), (-8.8, 34, 4.5), 1.4), BLOOD[0])
    # Right arm raised with gleaming silver blade; left arm poised at waist.
    b.arm(-1, (-8.8, 53, 0), (-11.2, 46, 4.0), (-10.5, 52, 8.5), dark_cloak, dark_cloak, SKIN_PALE[0], r=2.6, cuff=CLOTH_RED[0])
    b.arm(1, (8.8, 53, 0), (10.8, 43, 2.0), (8.8, 37, 6.2), dark_cloak, dark_cloak, SKIN_PALE[0], r=2.6, cuff=CLOTH_RED[0])
    b.part('r_elbow', capsule((-10.5, 53, 8.8), (-10.5, 64, 9.2), 0.85, 0.3), SILVER[2])
    b.head(SKIN_PALE, lips=LIPS_RED[0], eyes=EYE_RED[0])
    # White wimple + crimson-trimmed dark veil hood.
    b.part('head', minus(ellipsoid((0, 63.5, 0.2), (5.8, 6.4, 5.6)), ellipsoid((0, 63.2, 4.0), (3.8, 4.4, 3.6))), WIMPLE[0])
    b.part('head', minus(ellipsoid((0, 64.5, -0.8), (6.6, 7.2, 6.4)), ellipsoid((0, 63.2, 4.2), (4.4, 5.0, 4.2))), dark_cloak)
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.85, 63.6, 5.1), (1.0, 0.85, 0.85)), EYE_RED[0])
    fit(b.rig, 72)
    attack = ({'r_shoulder': (-85, 0, -20), 'r_elbow': (-30, 0, 0), 'chest': (-6, -12, 0)},
              {'r_shoulder': (-145, 0, -16), 'r_elbow': (-25, 0, 0), 'chest': (-10, -18, 0)},
              {'r_shoulder': (-55, 0, 22), 'r_elbow': (10, 0, 0), 'chest': (16, 18, 0)},
              {'r_shoulder': (-30, 0, 14), 'chest': (12, 12, 0)},
              {'chest': (2, 0, 0)})
    return b.rig, human_clips({}, attack, lean=4, stride=18, swing=10)


ENEMIES = {
    'HighwayCuff':     (highway_cuff,     (68, 100, 100)),
    'SwanMatriarch':   (swan_matriarch,   (136, 116, 130)),
    'CygnetBrood':     (cygnet_brood,     (44, 42, 48)),
    'ReedDrowner':     (reed_drowner,     (64, 96, 96)),
    'LoomWight':       (loom_wight,       (80, 100, 96)),
    'NoviceWeaver':    (novice_weaver,    (60, 96, 96)),
    'AnimatedShuttle': (animated_shuttle, (40, 34, 66)),
    'InkBlot':         (ink_blot,         (56, 40, 56)),
    'FailedLoom':      (failed_loom,      (104, 104, 104)),
    'ArchiveRat':      (archive_rat,      (40, 30, 66)),
    'CellarWatchman':  (cellar_watchman,  (72, 100, 104)),
    'ClerkShade':      (clerk_shade,      (64, 100, 96)),
    'StitchedPatient': (stitched_patient, (64, 86, 96)),
    'WardScreamer':    (ward_screamer,    (60, 96, 96)),
    'HospiceOrderly':  (hospice_orderly,  (80, 100, 104)),
    'OrderlyBrann':    (orderly_brann,    (84, 100, 108)),
    'LatticeHost':     (lattice_host,     (64, 96, 104)),
    'RedWarden':       (red_warden,       (64, 96, 100)),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    for name in args.names or ENEMIES:
        make, size = ENEMIES[name]
        rig, clips = make()
        build(name, rig, clips, size, args.preview)


if __name__ == '__main__':
    main()
