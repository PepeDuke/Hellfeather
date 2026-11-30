"""Builds summoned skeleton models for the Necromancer's Summon Skeleton skill:
  - Assets/SkeletonWarrior.qvox : risen humanoid skeleton with a rusty blade
  - Assets/SkeletonBird.qvox    : risen skeletal bird for avian enemy corpses
  - Assets/SkeletonUnique.qvox  : horned, crowned unique skeleton with a glowing
                                  soul-fire core inside its ribcage
  - Assets/SkeletonBirdUnique.qvox : the bird with a crown, horns, soul-fire
                                  sockets and a soul core, for unique bird bosses
  - Assets/SkeletonBeast.qvox   : risen four-legged skeleton for hound and rat corpses

Uses the same figure.py rig and five clips (idle, walk, attack, hit, death) as
Tools/Models/enemies.py, with strike on frame 2.

    python Tools/Models/skeleton.py
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enemies import Bird, beast_clips, bird_clips, human_clips, legs, sword  # noqa: E402
from figure import Rig, build, capsule, ellipsoid, fit, minus, union, where  # noqa: E402
from kit import (BRASS, CLOTH_RED, EYE_WHITE, FACE_DARK, GLOW, IRON, PAPER, RAVEN, SILVER, STONE, WIMPLE, color, hash2, pick)  # noqa: E402
from people import Body, flat, speckled  # noqa: E402

BONE = color('bone', (224, 214, 192), (196, 184, 158), (156, 144, 122), (242, 236, 218))
SOUL = color('soul fire', (198, 120, 255), (120, 224, 255), (128, 48, 210))


def bone_mat(seed):
    return speckled(BONE, seed, 2, 1)


def skeleton_human(unique=False):
    """A skeletal warrior: hollow ribcage, spine, pelvis, skull with dark eye
    sockets, bony limbs, and a blade. When unique=True, adds a horned dark-iron
    crown, bone pauldrons, a glowing violet-cyan soul core inside the ribcage,
    and a heavy greatsword."""
    r = Rig()
    r.bone('root', (0, 0, 0))
    r.bone('chest', (0, 36, 0), 'root')
    r.bone('head', (0, 58, 0.5), 'chest')
    for side, name in ((-1, 'r'), (1, 'l')):
        r.bone(f'{name}_shoulder', (side * 9.5, 55, 0), 'chest')
        r.bone(f'{name}_elbow', (side * 10.5, 43, 0.8), f'{name}_shoulder')

    class Holder:
        def __init__(self, rig):
            self.rig = rig
        def part(self, bone, shape, material):
            self.rig.part(bone, shape, material)

    b = Holder(r)
    mat = bone_mat(810 if not unique else 820)
    dark = FACE_DARK[0]

    # Bony legs.
    legs(b, mat, BONE[1], gap=4.0, hip=34, knee=18, thigh=(2.0, 1.6), shin=(1.6, 1.3))
    # Pelvis.
    b.part('root', ellipsoid((0, 34, 0), (6.5, 2.8, 3.8)), mat)
    b.part('root', minus(ellipsoid((0, 33.5, 0), (5.0, 2.0, 4.4)), ellipsoid((0, 33.5, 0), (2.4, 2.2, 5.0))), BONE[2])

    # Spine and collarbones.
    b.part('chest', capsule((0, 35, -1.8), (0, 57, -1.2), 1.7, 1.5), mat)
    b.part('chest', capsule((-9.0, 54.5, 0.2), (9.0, 54.5, 0.2), 1.4, 1.4), mat)
    # Ribcage: four distinct curved rib pairs plus sternum.
    b.part('chest', capsule((0, 43.0, 3.6), (0, 53.0, 3.8), 1.5, 1.2), mat)
    for ry, rx, rz in ((52.5, 7.2, 4.4), (49.0, 7.6, 4.6), (45.5, 6.8, 4.2), (42.2, 5.6, 3.6)):
        rib = minus(ellipsoid((0, ry, 0.6), (rx, 1.15, rz)), ellipsoid((0, ry, 0.6), (rx - 1.9, 1.5, rz - 1.7)))
        b.part('chest', rib, mat)

    if unique:
        # Glowing soul-fire core suspended inside the ribcage.
        b.part('chest', ellipsoid((0, 47.5, 0.8), (3.4, 4.4, 2.6)), speckled(SOUL, 825, 1, 1))
        # Dark-iron pauldrons with bone spikes.
        for side in (-1, 1):
            b.part('chest', ellipsoid((side * 10.5, 55.8, 0.0), (4.4, 3.2, 4.2)), speckled(IRON, 826, 1, 2))
            b.part('chest', capsule((side * 11.0, 57.5, 0.0), (side * 14.5, 62.5, -1.0), 1.4, 0.4), BONE[3])
            b.part('chest', capsule((side * 10.5, 56.5, 2.0), (side * 13.5, 60.0, 4.0), 1.1, 0.35), BONE[3])
        # Tattered dark mantle hanging down the back.
        b.part('chest', where(ellipsoid((0, 44.0, -4.6), (7.5, 12.0, 1.6)), lambda x, y, z: z < -3.2), RAVEN[1])

    # Skull with recessed eye sockets and jaw.
    b.part('head', ellipsoid((0, 63.5, 0.8), (4.6, 5.2, 5.0)), mat)
    b.part('head', ellipsoid((0, 59.2, 2.2), (3.1, 2.0, 3.2)), BONE[1])
    for side in (-1, 1):
        b.part('head', ellipsoid((side * 1.9, 63.6, 4.8), (1.35, 1.45, 1.4)), SOUL[0] if unique else dark)
    b.part('head', ellipsoid((0, 61.5, 5.2), (0.7, 0.9, 0.9)), dark)

    if unique:
        # Crown of dark iron and sweeping curved horns.
        crown = minus(ellipsoid((0, 66.8, 0.8), (5.1, 2.2, 5.4)), ellipsoid((0, 66.8, 0.8), (3.8, 3.0, 4.0)))
        b.part('head', crown, IRON[0])
        for side in (-1, 1):
            b.part('head', capsule((side * 4.2, 67.2, 1.0), (side * 9.5, 72.5, 1.5), 1.5, 0.6), BONE[2])
            b.part('head', capsule((side * 9.5, 72.5, 1.5), (side * 7.8, 78.5, 3.2), 0.9, 0.3), BONE[3])
        b.part('head', ellipsoid((0, 67.6, 5.8), (1.1, 1.3, 1.0)), SOUL[1])

    # Bony arms.
    for side, name in ((-1, 'r'), (1, 'l')):
        b.part(f'{name}_shoulder', capsule((side * 9.5, 55, 0), (side * 10.5, 43, 0.8), 1.5, 1.3), mat)
        b.part(f'{name}_elbow', capsule((side * 10.5, 43, 0.8), (side * 10.2, 32, 2.5), 1.3, 1.1), mat)
        b.part(f'{name}_elbow', ellipsoid((side * 10.2, 31.2, 2.8), (1.7, 1.6, 2.0)), BONE[1])

    # Weapon in right hand.
    if unique:
        sword(b, 'r_elbow', (-10.2, 31.2, 3.8), (-10.2, 27.0, 31.0))
        b.part('r_elbow', capsule((-10.2, 30.8, 5.0), (-10.2, 27.4, 27.0), 0.7, 0.35), SOUL[1])
    else:
        sword(b, 'r_elbow', (-10.2, 31.2, 3.4), (-10.2, 28.5, 22.0))

    fit(r, 76 if unique else 68)
    attack = (
        {'r_shoulder': (-75, 0, -10), 'r_elbow': (-25, 0, 0), 'chest': (-8, -14, 0)},
        {'r_shoulder': (-118, 0, -12), 'r_elbow': (-30, 0, 0), 'chest': (-12, -20, 0)},
        {'r_shoulder': (26, 0, 6), 'r_elbow': (8, 0, 0), 'chest': (18, 22, 0)},
        {'r_shoulder': (42, 0, 10), 'r_elbow': (12, 0, 0), 'chest': (20, 26, 0)},
        {'r_shoulder': (12, 0, 4), 'chest': (6, 8, 0)},
    )
    return r, human_clips({'l_shoulder': (-12, 0, 8), 'l_elbow': (-22, 0, 0)}, attack)


def skeleton_bird(unique=False):
    """A skeletal bird for risen ducks, drakes, rooks and swans, built from
    bones alone: a vertebra neck, a skull with empty sockets and a bone beak,
    an open ribcage over a keeled breastbone, folded wing bones, a pelvis with
    a tail spike, and bare leg bones with clawed toes. It uses the same bones
    as enemies.Bird (root, body, tail, l_wing, r_wing, neck, head, jaw, l_leg,
    r_leg), so bird_clips animate it. When unique=True, for risen bird bosses,
    it adds a dark-iron crown with swept horns, soul-fire in the sockets, a
    soul core inside the ribs and bone spikes along the wings."""
    r = Rig()
    mat = bone_mat(830 if not unique else 840)
    worn = bone_mat(831 if not unique else 841)
    dark = FACE_DARK[0]
    leg, gap = 15, 5.5
    cy = 22.0          # middle of the ribcage
    spine_y = cy + 6.5  # back line the ribs hang from

    r.bone('root', (0, 0, 0))
    # Legs: thigh, shin and the bare foot bones with three forward claws and a spur.
    for side, name in ((-gap, 'r'), (gap, 'l')):
        r.bone(f'{name}_leg', (side, leg + 2, 0), 'root')
        r.part(f'{name}_leg', ellipsoid((side, leg + 2.5, 0.5), (1.9, 1.9, 1.9)), BONE[1])
        r.part(f'{name}_leg', capsule((side, leg + 2.5, 0.5), (side, 8.5, -1.5), 1.25, 1.0), mat)
        r.part(f'{name}_leg', ellipsoid((side, 8.5, -1.5), (1.4, 1.4, 1.4)), BONE[1])
        r.part(f'{name}_leg', capsule((side, 8.5, -1.5), (side, 1.8, 1.2), 0.95, 0.8), mat)
        for dx, dz in ((-2.8, 5.5), (0, 6.5), (2.8, 5.5), (0, -3.5)):
            r.part(f'{name}_leg', capsule((side, 1.2, 1.2), (side + dx, 0.6, 1.2 + dz), 0.7, 0.45), BONE[2])

    # Body: spine along the back, keeled breastbone underneath, and separate
    # rib hoops between them so the inside shows dark through the gaps.
    r.bone('body', (0, leg, 0), 'root')
    r.part('body', capsule((0, spine_y, -15), (0, spine_y + 0.5, 12), 1.6, 1.4), mat)
    for k in range(9):
        z = -14 + k * 3.3
        r.part('body', ellipsoid((0, spine_y + 1.6, z), (0.9, 1.3, 0.9)), BONE[1])
    # Breastbone with its keel blade facing down and forward.
    r.part('body', ellipsoid((0, cy - 5.5, 3.0), (5.0, 1.3, 9.0)), mat)
    r.part('body', where(ellipsoid((0, cy - 7.0, 3.5), (0.9, 4.0, 9.5)), lambda x, y, z: y < cy - 5.5), worn)
    # Ribs: thin hollow hoops, one every 3.2 units, curving from spine to breastbone.
    shell = minus(ellipsoid((0, cy, -1.0), (9.0, 7.6, 14.0)), ellipsoid((0, cy, -1.0), (7.4, 6.0, 15.0)))
    ribs = where(shell, lambda x, y, z: (((z + 13.0) % 3.2) < 1.15) & (z > -12.0) & (z < 9.5) & (y > cy - 6.2))
    r.part('body', ribs, mat)
    # Wishbone across the chest front.
    r.part('body', capsule((-5.5, cy + 4.5, 10.5), (0, cy - 1.5, 12.5), 0.8, 0.8), BONE[1])
    r.part('body', capsule((5.5, cy + 4.5, 10.5), (0, cy - 1.5, 12.5), 0.8, 0.8), BONE[1])
    # Pelvis: a flared bone plate over the hips, open underneath.
    pelvis = minus(ellipsoid((0, cy + 3.0, -12.0), (7.0, 4.0, 6.5)), ellipsoid((0, cy + 1.0, -12.0), (5.6, 4.0, 7.5)))
    r.part('body', pelvis, worn)
    for side in (-1, 1):
        r.part('body', ellipsoid((side * gap, leg + 3.0, -1.0), (1.6, 1.6, 1.6)), BONE[2])
        r.part('body', capsule((side * 5.0, cy + 1.0, -9.0), (side * gap, leg + 3.0, -1.0), 1.0, 0.9), BONE[1])

    # Tail: a short chain of vertebrae ending in the upturned tail spike.
    r.bone('tail', (0, cy, -17), 'body')
    for k in range(4):
        r.part('tail', ellipsoid((0, spine_y - 0.5 + k * 0.6, -17.5 - k * 2.4), (1.4 - k * 0.15, 1.2, 1.1)), BONE[1] if k % 2 else mat)
    r.part('tail', capsule((0, spine_y + 1.5, -26.5), (0, spine_y + 5.5, -31.0), 1.3, 0.5), worn)

    # Wings folded along the sides in a Z: upper arm back, forearm forward
    # (two parallel bones), hand bones sweeping back to a point.
    for side, name in ((-1, 'r'), (1, 'l')):
        sx = side * 9.0
        r.bone(f'{name}_wing', (sx, cy + 5.5, 7.0), 'body')
        r.part(f'{name}_wing', ellipsoid((sx, cy + 5.5, 7.0), (1.8, 1.8, 1.8)), BONE[1])
        r.part(f'{name}_wing', capsule((sx, cy + 5.5, 7.0), (side * 10.4, cy + 1.0, -6.0), 1.3, 1.1), mat)
        r.part(f'{name}_wing', ellipsoid((side * 10.4, cy + 1.0, -6.0), (1.4, 1.4, 1.4)), BONE[1])
        r.part(f'{name}_wing', capsule((side * 10.4, cy + 1.0, -6.0), (side * 10.6, cy + 5.0, 6.0), 0.9, 0.8), mat)
        r.part(f'{name}_wing', capsule((side * 11.0, cy + 0.0, -5.5), (side * 11.2, cy + 3.8, 6.2), 0.7, 0.6), worn)
        r.part(f'{name}_wing', ellipsoid((side * 10.8, cy + 4.6, 6.4), (1.2, 1.2, 1.2)), BONE[1])
        r.part(f'{name}_wing', capsule((side * 10.8, cy + 4.6, 6.4), (side * 11.2, cy + 2.0, -18.0), 0.9, 0.4), mat)
        # A few bare quill shafts left on the hand, fanning back.
        for k, dy in enumerate((-1.0, -2.6, -4.2)):
            z0 = 2.0 - k * 5.0
            r.part(f'{name}_wing', capsule((side * 11.2, cy + 3.4 - k * 0.6, z0), (side * 11.6, cy + dy - 1.0, z0 - 11.0), 0.5, 0.3), BONE[2])

    # Neck: a curved stack of vertebrae, each with a little side process.
    n0, n1 = np.array((0.0, 29.0, 14.0)), np.array((0.0, 42.0, 20.0))
    r.bone('neck', tuple(n0), 'body')
    r.part('neck', capsule(tuple(n0), tuple(n1), 1.0, 0.9), BONE[2])
    for k in range(6):
        t = (k + 0.5) / 6
        p = n0 + (n1 - n0) * t + np.array((0.0, 0.0, -1.2 * math.sin(t * math.pi)))
        r.part('neck', ellipsoid(tuple(p), (2.0 - t * 0.4, 1.0, 1.8 - t * 0.3)), mat if k % 2 == 0 else BONE[1])

    # Skull: rounded braincase, deep dark sockets, nostril holes, bone beak and lower jaw.
    r.bone('head', tuple(n1), 'neck')
    hx, hy, hz = 5.2, 5.0, 6.2
    hc = (0.0, 42.0 + hy * 0.5, 20.0 + hz * 0.25)
    skull = minus(ellipsoid(hc, (hx, hy, hz)), union(*[ellipsoid((s * hx * 0.72, hc[1] + 0.8, hc[2] + 1.6), (2.2, 2.3, 2.4)) for s in (-1, 1)]))
    r.part('head', skull, mat)
    for s in (-1, 1):
        r.part('head', ellipsoid((s * hx * 0.5, hc[1] + 0.8, hc[2] + 1.4), (1.5, 1.7, 1.7)), SOUL[0] if unique else dark)
    front = hc[2] + hz * 0.8
    beak = minus(ellipsoid((0, hc[1] - 1.0, front + 5.0), (3.0, 1.7, 6.5)),
                 union(*[ellipsoid((s * 1.2, hc[1] - 0.2, front + 2.5), (0.7, 0.9, 1.6)) for s in (-1, 1)]))
    r.part('head', beak, worn)
    r.part('head', ellipsoid((0, hc[1] - 0.6, front + 2.5), (0.6, 0.9, 1.6)), dark)
    r.bone('jaw', (0, hc[1] - hy * 0.25, front - 1), 'head')
    jaw = union(*[capsule((s * 3.0, hc[1] - 2.4, front - 2.0), (s * 0.6, hc[1] - 2.8, front + 9.0), 0.8, 0.5) for s in (-1, 1)])
    r.part('jaw', jaw, BONE[1])

    if unique:
        # Soul core hanging inside the ribs.
        r.part('body', ellipsoid((0, cy + 0.5, 0.0), (3.2, 3.4, 4.2)), speckled(SOUL, 845, 1, 1))
        # Dark-iron crown and horns sweeping back over the skull.
        crown = minus(ellipsoid((0, hc[1] + 3.6, hc[2]), (4.4, 1.8, 4.8)), ellipsoid((0, hc[1] + 3.6, hc[2]), (3.2, 2.6, 3.6)))
        r.part('head', crown, IRON[0])
        r.part('head', ellipsoid((0, hc[1] + 4.4, hc[2] + 4.4), (0.9, 1.1, 0.8)), SOUL[1])
        for s in (-1, 1):
            r.part('head', capsule((s * 3.4, hc[1] + 3.8, hc[2] - 1.0), (s * 7.0, hc[1] + 7.5, hc[2] - 6.0), 1.2, 0.5), BONE[2])
            r.part('head', capsule((s * 7.0, hc[1] + 7.5, hc[2] - 6.0), (s * 6.0, hc[1] + 11.0, hc[2] - 9.0), 0.7, 0.3), BONE[3])
        # Bone spikes along the top of each folded wing.
        for side, name in ((-1, 'r'), (1, 'l')):
            for k in range(3):
                z = 4.0 - k * 6.0
                r.part(f'{name}_wing', capsule((side * 10.8, cy + 4.6 - k * 0.8, z), (side * 12.5, cy + 9.0 - k * 1.2, z - 3.0), 0.8, 0.25), BONE[3])

    fit(r, 58 if unique else 48)
    return r, bird_clips('peck')


def skeleton_beast():
    """A skeletal four-legged beast for risen hounds and rats: a long skull
    with fangs and empty sockets, a vertebra neck, a spine with spinous
    processes, an open ribcage, shoulder blades and a pelvis, two-bone legs
    with paws of toe bones, and a tail of shrinking vertebrae. It uses the
    same bones as enemies.Beast (root, body, neck, head, jaw, tail and
    {fl,fr,hl,hr}_hip/_knee), so beast_clips animate it."""
    r = Rig()
    mat = bone_mat(850)
    worn = bone_mat(851)
    dark = FACE_DARK[0]
    shoulder, half, gap = 27.0, 16.0, 4.8
    spine_y = shoulder + 5.0

    r.bone('root', (0, 0, 0))
    r.bone('body', (0, shoulder, 0), 'root')
    # Spine with a ridge of processes, taller over the shoulders.
    r.part('body', capsule((0, spine_y, 12.0), (0, spine_y - 0.5, -half - 1.0), 1.5, 1.3), mat)
    for k in range(11):
        z = 11.0 - k * 2.9
        tall = 3.2 if z > 4 else 1.6
        r.part('body', capsule((0, spine_y + 0.5, z), (0, spine_y + 0.5 + tall, z - 1.2), 0.8, 0.4), BONE[1])
    # Ribcage: hoops hanging from the spine to a breastbone, deep at the chest.
    chest = (0.0, shoulder, half * 0.4)
    shell = minus(ellipsoid(chest, (7.0, 8.5, 10.5)), ellipsoid(chest, (5.6, 7.1, 11.5)))
    ribs = where(shell, lambda x, y, z: (((z + 20.0) % 2.9) < 1.1) & (z > half * 0.4 - 9.0) & (z < half * 0.4 + 7.5) & (y > shoulder - 7.6))
    r.part('body', ribs, mat)
    r.part('body', capsule((0, shoulder - 7.6, half * 0.4 - 6.0), (0, shoulder - 6.5, half * 0.4 + 8.0), 1.1, 1.0), worn)
    # Shoulder blades and the pelvis.
    for side in (-1, 1):
        r.part('body', where(ellipsoid((side * 6.0, shoulder + 2.5, half * 0.55), (0.9, 4.2, 3.0)), lambda x, y, z: y > shoulder - 2.0), worn)
    pelvis = minus(ellipsoid((0, shoulder + 1.0, -half * 0.8), (5.8, 3.4, 5.0)), ellipsoid((0, shoulder - 0.6, -half * 0.8), (4.4, 3.4, 6.0)))
    r.part('body', pelvis, worn)

    # Neck vertebrae and the skull: braincase, long muzzle, sockets, fangs.
    n0, n1 = np.array((0.0, 31.0, 12.0)), np.array((0.0, 33.0, 21.0))
    r.bone('neck', tuple(n0), 'body')
    r.part('neck', capsule(tuple(n0), tuple(n1), 1.0, 0.9), BONE[2])
    for k in range(4):
        t = (k + 0.5) / 4
        p = n0 + (n1 - n0) * t
        r.part('neck', ellipsoid(tuple(p), (2.0, 1.8, 1.0)), mat if k % 2 == 0 else BONE[1])
        r.part('neck', capsule(tuple(p + np.array((0.0, 1.2, 0.0))), tuple(p + np.array((0.0, 3.0, -1.0))), 0.6, 0.3), BONE[1])
    r.bone('head', tuple(n1), 'neck')
    hc = (0.0, 34.0, 23.5)
    sockets = union(*[ellipsoid((s * 2.6, hc[1] + 1.2, hc[2] + 3.2), (1.6, 1.5, 1.6)) for s in (-1, 1)])
    r.part('head', minus(ellipsoid(hc, (4.2, 4.0, 5.2)), sockets), mat)
    for s in (-1, 1):
        r.part('head', ellipsoid((s * 2.0, hc[1] + 1.2, hc[2] + 3.0), (1.0, 1.1, 1.0)), dark)
        # Cheekbones flaring out under the sockets.
        r.part('head', capsule((s * 3.6, hc[1] - 0.6, hc[2] + 1.0), (s * 2.2, hc[1] - 1.2, hc[2] + 6.0), 0.8, 0.6), BONE[1])
    tip = (0.0, hc[1] - 1.6, hc[2] + 13.0)
    r.part('head', capsule((0, hc[1] - 0.4, hc[2] + 3.0), tip, 2.4, 1.4), worn)
    r.part('head', ellipsoid((0, tip[1] + 0.6, tip[2] - 0.6), (0.9, 0.7, 1.0)), dark)
    for s in (-1, 1):
        r.part('head', capsule((s * 1.2, tip[1] - 0.6, tip[2] - 1.5), (s * 1.1, tip[1] - 3.0, tip[2] - 1.0), 0.5, 0.25), BONE[3])
    r.bone('jaw', (0, hc[1] - 2.6, hc[2] + 2.0), 'head')
    jaw = union(*[capsule((s * 2.4, hc[1] - 2.8, hc[2] + 1.0), (s * 0.7, tip[1] - 2.6, tip[2] - 0.8), 0.8, 0.5) for s in (-1, 1)])
    r.part('jaw', jaw, BONE[1])
    for k in range(4):
        z = hc[2] + 6.0 + k * 1.8
        for s in (-1, 1):
            r.part('jaw', ellipsoid((s * 1.2, tip[1] - 1.6, z), (0.35, 0.7, 0.35)), BONE[3])

    # Tail: shrinking vertebrae curving down and back.
    r.bone('tail', (0, shoulder + 2, -half - 2), 'body')
    for k in range(7):
        t = k / 6
        p = (0.0, shoulder + 2.0 - 10.0 * t, -half - 2.0 - 12.0 * t)
        rr = 1.3 - 0.7 * t
        r.part('tail', ellipsoid(p, (rr, rr, rr * 1.1)), mat if k % 2 == 0 else BONE[1])

    # Legs: upper and lower bones with knobbed joints and paws of toe bones.
    for name, z, side in (('fl', half * 0.55, 1), ('fr', half * 0.55, -1), ('hl', -half * 0.8, 1), ('hr', -half * 0.8, -1)):
        front = name[0] == 'f'
        x = side * gap
        hip = (x, shoulder - 2, z)
        knee = (x, shoulder * 0.46, z + (1.0 if front else -5.0))
        paw = (x, 1.6, z + (2.0 if front else -2.0))
        r.bone(f'{name}_hip', hip, 'body')
        r.bone(f'{name}_knee', knee, f'{name}_hip')
        r.part(f'{name}_hip', ellipsoid(hip, (1.9, 1.9, 1.9)), BONE[1])
        r.part(f'{name}_hip', capsule(hip, knee, 1.3, 1.1), mat)
        r.part(f'{name}_knee', ellipsoid(knee, (1.4, 1.4, 1.4)), BONE[1])
        r.part(f'{name}_knee', capsule(knee, paw, 1.0, 0.85), mat)
        for dx in (-1.1, -0.35, 0.35, 1.1):
            r.part(f'{name}_knee', capsule((x + dx * 0.6, 1.4, paw[2]), (x + dx * 1.3, 0.6, paw[2] + 3.6), 0.55, 0.35), BONE[2])

    fit(r, 44)
    return r, beast_clips({'jaw': (10, 0, 0), 'neck': (6, 0, 0)})


MODELS = {
    'SkeletonWarrior': (lambda: skeleton_human(False), (64, 90, 96)),
    'SkeletonBird': (lambda: skeleton_bird(False), (76, 64, 88)),
    'SkeletonBirdUnique': (lambda: skeleton_bird(True), (90, 80, 104)),
    'SkeletonBeast': (skeleton_beast, (60, 70, 110)),
    'SkeletonUnique': (lambda: skeleton_human(True), (72, 104, 110)),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    for name in args.names or MODELS:
        make, size = MODELS[name]
        rig, clips = make()
        build(name, rig, clips, size, args.preview)


if __name__ == '__main__':
    main()
