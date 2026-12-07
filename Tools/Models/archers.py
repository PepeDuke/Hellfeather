"""Builds Ravenford's gate archers on the figure.py rig, from the archer concept
sheet: a man in a dark, ragged hooded cape over a quilted leather jerkin and a
black tabard with the town's pale raven, bracers, fingerless gloves, belts and
pouches, brown trousers and tall boots, a quiver over his right shoulder and a
recurve bow in his left hand.

Two of them stand on the gatehouse span (Source/Acts/ActOne/GateArchers.dk):
GateArcher with his hood down, GateArcherHooded with it up. Both share bones,
clips and box, so the game treats them alike. Clips:

    idle   looping: the bow at his side, he breathes and scans the road.
    shoot  once: nock, raise, draw to the cheek, hold, loose, follow through,
           lower. The arrow leaves on the loose frame, LOOSE_MS in.

The draw is posed by aiming the hands (two-bone IK), not by hand-tuned angles,
so the left hand holds the grip and the right hand holds the string at the
nock in every frame. 72 tall at Cast's 0.025 voxel.

    python Tools/Models/archers.py --preview
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure import build_variants, capsule, column, ellipsoid, minus, rotation, shell, union, where  # noqa: E402
from kit import (BRASS, CLOTH_BROWN, CLOTH_PALE, COAT_BROWN, FACE_DARK, FEATHER_PALE, FELT, HAIR_DARK, IRON,  # noqa: E402
                 LEATHER, PITCH, SKIN, TIN, TROUSERS, WOOD, WOOD_DARK, hash2, pick)
from people import Body, bump, cowl, flat, hood_down, hood_up, ragged, speckled  # noqa: E402

# How long each shoot frame lasts, and when the arrow leaves: the game's
# HellfeatherGateArchers.LooseSeconds and ShootSeconds must match.
SHOOT_MS = [180, 200, 240, 220, 80, 180, 240]
LOOSE_FRAME = 4
LOOSE_MS = sum(SHOOT_MS[:LOOSE_FRAME])

# The bow: half the limb length, and how far the limbs bend toward the string
# at brace, half draw and full draw.
LIMB = 27.0
BEND = (4.0, 6.0, 8.0)
# How far the string is pulled back from the grip at each draw level.
DRAW = (BEND[0] + 0.6, 12.0, 21.0)
ARROW = 30.0

# The arms in the rest pose, hanging straight: shoulder, elbow, wrist.
LEFT = ((10.0, 53.0, 0.0), (10.6, 41.5, 0.4), (10.8, 31.0, 1.0))
RIGHT = ((-10.0, 53.0, 0.0), (-10.6, 41.5, 0.4), (-10.8, 31.0, 1.0))


def hand_center(arm):
    _, elbow, wrist = (np.array(p, float) for p in arm)
    reach = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    return wrist + reach * 2.0


GRIP = hand_center(LEFT)


# Rotations.

def decompose(m):
    """pitch, yaw, roll with figure.rotation(pitch, yaw, roll) == m."""
    roll = math.asin(max(-1.0, min(1.0, m[1][0])))
    pitch = math.atan2(-m[1][2], m[1][1])
    yaw = math.atan2(-m[2][0], m[0][0])
    return math.degrees(pitch), math.degrees(yaw), math.degrees(roll)


def between(a, b):
    """The smallest rotation turning direction a onto direction b."""
    a = np.asarray(a, float) / np.linalg.norm(a)
    b = np.asarray(b, float) / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        if c > 0:
            return np.eye(3)
        # Opposite: half a turn about any axis square to a.
        axis = np.cross(a, [1.0, 0.0, 0.0])
        if np.linalg.norm(axis) < 1e-6:
            axis = np.cross(a, [0.0, 0.0, 1.0])
        axis /= np.linalg.norm(axis)
        return 2.0 * np.outer(axis, axis) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k * (1.0 / (1.0 + c))


def reach(rig, pose, side, arm, target, pole):
    """Turns one arm's shoulder and elbow so its hand's center lands on target,
    the elbow bending toward pole. Writes the angles into pose."""
    s0, e0, w0 = (np.array(p, float) for p in arm)
    h0 = hand_center(arm)
    posed = rig.transforms(pose)
    chest = posed['chest'][1]
    shoulder = posed[f'{side}_shoulder'][0]
    upper, lower = np.linalg.norm(e0 - s0), np.linalg.norm(h0 - e0)
    target = np.asarray(target, float)
    span = target - shoulder
    d = min(np.linalg.norm(span), upper + lower - 0.05)
    u = span / np.linalg.norm(span)
    p = np.asarray(pole, float) - (np.asarray(pole, float) @ u) * u
    p /= np.linalg.norm(p)
    a = (upper * upper - lower * lower + d * d) / (2.0 * d)
    elbow = shoulder + u * a + p * math.sqrt(max(upper * upper - a * a, 0.0))
    hand = shoulder + u * d
    turn_upper = between(e0 - s0, elbow - shoulder)
    turn_lower = between(turn_upper @ (h0 - e0), hand - elbow) @ turn_upper
    pose[f'{side}_shoulder'] = decompose(chest.T @ turn_upper)
    pose[f'{side}_elbow'] = decompose(turn_upper.T @ turn_lower)


# The bow faces: limbs along +Y, the string toward -X, the arrow toward +X.
# Drawn, it should stand upright with the arrow toward +Z.
BOW_AIMED = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])


def hold_bow(rig, pose, world):
    """Turns the bow in the left hand so it has the world rotation given."""
    hand = rig.transforms(pose)['l_elbow'][1]
    pose['bow'] = decompose(hand.T @ world)


# Materials.

def quilted(shades, seed, seam=None):
    """Quilted leather or cloth: speckled, with a darker seam every 3 voxels."""
    base = speckled(shades, seed, 2, 3)
    seam = seam if seam is not None else shades[-1]

    def material(x, y, z, pose):
        return np.where(np.floor(y) % 3 == 0, seam, base(x, y, z, pose))
    return material


def raven(x, y, cx, cy, size=1.0):
    """The town's raven, wings spread, as a mask in the plane of x and y."""
    u, v = (x - cx) / size, (y - cy) / size
    body = (u / 0.9) ** 2 + ((v + 0.4) / 2.3) ** 2 <= 1.0
    head = u ** 2 + (v - 2.5) ** 2 <= 0.8
    wing = (np.abs(u) < 4.6) & (v > -0.6 + np.abs(u) * 0.25) & (v < 1.8 - np.abs(u) * 0.12) \
        & ~((np.abs(u) > 2.5) & (np.floor(np.abs(u) * 1.4) % 2 == 1) & (v < 0.2 + np.abs(u) * 0.25))
    tail = (v < -2.4) & (v > -4.2) & (np.abs(u) < 0.6 + (-2.4 - v) * 0.5)
    return body | head | wing | tail


CAPE = [FELT[3], PITCH[1], FELT[1], FELT[3]]


def cape_material(seed):
    base = speckled(CAPE, seed, 2, 5)

    def material(x, y, z, pose):
        out = base(x, y, z, pose)
        worn = hash2(np.floor(x / 2).astype(int) * 5 + np.floor(z / 2).astype(int), np.floor(y / 2).astype(int), seed + 1) < 0.05
        out = np.where(worn, FELT[0], out)
        # The pale raven worked into the back, a little faded.
        bird = (z < -4.0) & raven(x, y, 0.0, 31.0, 1.5)
        return np.where(bird, pick([FEATHER_PALE[1], CLOTH_PALE[1]], hash2(np.floor(x).astype(int), np.floor(y).astype(int), seed + 2) * 0.6 + 0.2), out)
    return material


# The archer.

def gate_archer(hooded):
    b = Body(scale=72 / 70, shoulder=10.0, waist=8.6, depth=6.2)
    r = b.rig
    leather = speckled([LEATHER[1], LEATHER[2], COAT_BROWN[0]], 600, 2, 4)
    dark_leather = speckled([LEATHER[2], CLOTH_BROWN[0], LEATHER[2]], 601, 1, 2)
    cape = cape_material(602)

    # Tall boots with a turned-down cuff and a strap.
    b.boots(top=18, shades=[LEATHER[2], COAT_BROWN[1]])
    for side in (-3.8, 3.8):
        b.part('root', shell(capsule((side, 15.5, -0.3), (side, 18.5, -0.3), 2.6), capsule((side, 15.5, -0.3), (side, 18.5, -0.3), 3.2)), LEATHER[3])
        b.part('root', shell(capsule((side, 8.5, 0), (side, 9.6, 0), 2.6), capsule((side, 8.5, 0), (side, 9.6, 0), 3.0)), LEATHER[2])
        b.part('root', ellipsoid((side + (1.6 if side > 0 else -1.6), 9.0, 2.0), (0.6, 0.7, 0.6)), IRON[1])
    b.legs(speckled([COAT_BROWN[1], CLOTH_BROWN[0], COAT_BROWN[0]], 603), r=2.9)

    # The long cape behind: from the shoulders to the calves, open at the
    # front, its hem torn. It hangs from the chest, so it turns with him.
    def cape_x(y, grow):
        return np.where(y < 38, b.waist + 2.4 + grow + 3.0 * np.clip((38 - y) / 26, 0, 1), b.torso_x(y) + 2.0 + grow)

    def cape_z(y, grow):
        return np.where(y < 38, b.depth + 2.4 + grow + 2.6 * np.clip((38 - y) / 26, 0, 1), b.torso_z(y) + 2.0 + grow)
    outer = column(10, 55, lambda y: cape_x(y, 0.0), lambda y: cape_z(y, 0.0), flat(-0.8), power=2.2)
    inner = column(9, 56, lambda y: cape_x(y, -1.3), lambda y: cape_z(y, -1.3), flat(-0.8), power=2.2)
    behind = lambda x, y, z: z < 0.6 + np.clip(y - 40, 0, None) * 0.12  # noqa: E731
    r.part('chest', ragged(where(shell(inner, outer), behind), 10, 5.0, 604, teeth=6.0), cape)

    # The jerkin's skirt in leather strips, and the black tabard over it.
    def strips(x, y, z, pose):
        out = leather(x, y, z, pose)
        lane = np.floor((np.arctan2(z, x) + math.pi) * 5.5).astype(int)
        return np.where(np.abs(((np.arctan2(z, x) + math.pi) * 5.5) - lane - 0.5) > 0.42, LEATHER[2], out)
    b.skirt(strips, hem=24, flare=2.2, wave=0.0)

    def jerkin(x, y, z, pose):
        out = quilted([LEATHER[0], LEATHER[1], COAT_BROWN[2], LEATHER[2]], 605)(x, y, z, pose)
        rivet = (np.floor(x) % 3 == 0) & (np.floor(y) % 3 == 1) & (hash2(np.floor(x).astype(int), np.floor(y).astype(int), 606) < 0.35)
        return np.where(rivet, BRASS[1], out)
    b.torso(jerkin)

    def tabard(x, y, z, pose):
        out = pick([FELT[3], PITCH[1], FELT[1]], hash2(np.floor(x / 2).astype(int), np.floor(y / 4).astype(int), 607) * 0.9)
        trim = (np.abs(x) > 3.9) | (y < 21.5)
        bird = raven(x, y, 0.0, 44.0, 0.85)
        out = np.where(trim, LEATHER[2], out)
        return np.where(bird & ~trim, pick([FEATHER_PALE[0], CLOTH_PALE[1]], hash2(np.floor(x).astype(int), np.floor(y).astype(int), 608) * 0.5), out)
    b.apron(tabard, hem=20, low_half=4.6, bib_half=4.6, bib_top=51, flare=2.2, grow=1.0)

    # Two belts, one slung lower, with pouches.
    b.belt(LEATHER[2], y=37.5, buckle=IRON[1], height=2.0)
    belt_x, belt_z = b.waist + 1.2, b.depth + 1.2
    slung = shell(column(30, 36, flat(belt_x - 0.8), flat(belt_z - 0.8)), column(30, 36, flat(belt_x + 0.4), flat(belt_z + 0.4)))
    r.part('root', where(slung, lambda x, y, z: np.abs(y - 34.6 + x * 0.16) < 0.8), LEATHER[1])
    for sx, sy in ((-5.4, 33.0), (6.4, 31.6)):
        b.part('root', ellipsoid((sx, sy, belt_z + 1.0), (2.2, 2.6, 1.6)), LEATHER[1])
        b.part('root', ellipsoid((sx, sy + 1.8, belt_z + 1.6), (2.3, 1.0, 1.0)), LEATHER[2])
        b.part('root', ellipsoid((sx, sy + 1.0, belt_z + 2.5), (0.5, 0.5, 0.4)), BRASS[0])

    # The quiver strap, from the right shoulder across the chest to the left hip.
    band = shell(column(34, 57, lambda y: b.torso_x(y) + 0.1, lambda y: b.torso_z(y) + 0.1, b.torso_c, power=2.3),
                 column(34, 57, lambda y: b.torso_x(y) + 1.3, lambda y: b.torso_z(y) + 1.3, b.torso_c, power=2.3))
    b.part('chest', where(band, lambda x, y, z: np.abs(x + (y - 46.0) * 0.72) < 1.3), LEATHER[2])

    # The mantle over the shoulders, the hood and the clasp.
    cowl(b, cape, 45, 609, grow=1.8, depth=4.0)
    if hooded:
        hood_up(b, cape, 610)
    else:
        hood_down(b, cape)
    b.part('chest', ellipsoid((3.4, 54.2, b.torso_z(np.array(54.0)) + 2.4), (1.3, 1.3, 0.7)), TIN[1])
    b.part('chest', ellipsoid((3.4, 54.2, b.torso_z(np.array(54.0)) + 2.9), (0.6, 0.6, 0.4)), IRON[0])

    # The quiver over his right shoulder, its arrows' fletchings at the top.
    q0, q1 = np.array([-2.6, 35.0, -11.0]), np.array([-7.6, 60.0, -11.6])

    def quiver(x, y, z, pose):
        out = pick([LEATHER[1], LEATHER[0], COAT_BROWN[1]], hash2(np.floor(x).astype(int), np.floor(y / 3).astype(int), 611))
        band = (np.abs(y - 39.0) < 0.8) | (np.abs(y - 56.0) < 0.8)
        return np.where(band, LEATHER[2], out)
    b.part('chest', capsule(q0, q1, 2.6, 2.9), quiver)
    b.part('chest', capsule(q1 - (q1 - q0) * 0.02, q1 + (q1 - q0) * 0.02, 3.3), LEATHER[2])
    rise = (q1 - q0) / np.linalg.norm(q1 - q0)
    for k, (dx, dz) in enumerate(((-1.2, -0.8), (1.0, -0.6), (0.0, 0.9), (-1.6, 0.8), (1.4, 0.9), (0.2, -1.4))):
        foot = q1 + np.array([dx, 0.0, dz])
        tip = foot + rise * (5.0 + (k % 3))
        b.part('chest', capsule(foot, tip, 0.5), WOOD[3])
        b.part('chest', capsule(tip - rise * 3.4, tip, 0.9), [CLOTH_PALE[1], FEATHER_PALE[1], CLOTH_PALE[0]][k % 3])

    # Arms: quilted sleeves, laced bracers and fingerless gloves.
    def bracer(x, y, z, pose):
        out = dark_leather(x, y, z, pose)
        lace = (np.floor(y) % 3 == 0) & (z > 0.5)
        return np.where(lace, LEATHER[3], out)

    def glove(x, y, z, pose):
        return np.where(hash2(np.floor(x).astype(int), np.floor(z).astype(int), 612) < 0.35, SKIN[1], LEATHER[2])
    sleeve = quilted([LEATHER[1], COAT_BROWN[0], LEATHER[0], LEATHER[2]], 613)
    b.arm(-1, *RIGHT, sleeve, bracer, glove, r=2.8, cuff=LEATHER[2])
    b.arm(1, *LEFT, sleeve, bracer, glove, r=2.8, cuff=LEATHER[2])

    # Head: brown hair, stubble.
    b.head(SKIN, beard=[HAIR_DARK[1], COAT_BROWN[1], SKIN[2]])
    if not hooded:
        b.hair([HAIR_DARK[1], COAT_BROWN[1], HAIR_DARK[0]], 'wavy')

    # The bow, in the left hand: limbs along Y, the string toward -X (his
    # body, at rest), the arrow toward +X.
    r.bone('bow', tuple(GRIP), 'l_elbow')
    gx, gy, gz = GRIP

    def limbs(bend):
        def shape(x, y, z):
            t = np.clip(np.abs(y - gy) / LIMB, 0.0, 1.0)
            # Bent toward the string, the last stretch curling back: a recurve.
            cx = gx - bend * t * t + 2.6 * np.clip((t - 0.8) / 0.2, 0, 1) ** 2
            rad = 1.35 - 0.7 * t
            return (np.abs(y - gy) <= LIMB) & ((x - cx) ** 2 + (z - gz) ** 2 <= rad * rad)
        shape.box = (np.array([gx - bend - 2, gy - LIMB, gz - 1.5]), np.array([gx + 3, gy + LIMB, gz + 1.5]))
        return shape

    def bow_wood(x, y, z, pose):
        out = pick([WOOD[1], WOOD[2], WOOD_DARK[0]], hash2(np.floor(y / 3).astype(int), 0, 614))
        out = np.where(x > gx - 0.2 + 0 * y, np.where(np.abs(y - gy) > 4, WOOD[0], out), out)
        return np.where(np.abs(y - gy) < 3.0, LEATHER[2], out)

    def tip(bend, sign):
        return np.array([gx - bend + 2.6, gy + sign * LIMB, gz])

    for level, bend in enumerate(BEND):
        r.part('bow', limbs(bend), bow_wood, when=lambda pose, level=level: pose.get('draw', 0) == level)
        nock = np.array([gx - DRAW[level], gy, gz])
        if level == 0:
            r.part('bow', capsule(tip(bend, 1), tip(bend, -1), 0.5), CLOTH_PALE[1], when=lambda pose: pose.get('draw', 0) == 0)
        else:
            for sign in (1, -1):
                r.part('bow', capsule(tip(bend, sign), nock, 0.5), CLOTH_PALE[1], when=lambda pose, level=level: pose.get('draw', 0) == level)
        # The arrow on the string, while one is nocked.
        head = nock + np.array([ARROW, 0.0, 0.0])
        nocked = lambda pose, level=level: pose.get('arrow', False) and pose.get('draw', 0) == level  # noqa: E731
        r.part('bow', capsule(nock, head, 0.55), WOOD[3], when=nocked)
        r.part('bow', capsule(head - np.array([2.2, 0, 0]), head + np.array([0.6, 0, 0]), 1.0, 0.3), IRON[1], when=nocked)
        for dy, dz in ((1.0, 0.0), (-0.6, 0.8), (-0.6, -0.8)):
            r.part('bow', capsule(nock + np.array([1.2, dy, dz]), nock + np.array([5.0, dy * 0.6, dz * 0.6]), 0.6), CLOTH_PALE[0], when=nocked)
    return r


# Clips.

def idle_clip(rig):
    """The bow upright at his side; he breathes and looks along the road."""
    base = {'l_elbow': (-12, 0, 0), 'bow': (14, 0, 0), 'r_elbow': (-8, 0, 0)}

    def with_(**extra):
        out = dict(base)
        out.update(extra)
        return out
    return [
        (with_(), 900),
        (with_(chest=(-1.5, 0, 0), head=(-2, 18, 0)), 700),
        (with_(chest=(-1.5, 0, 0), head=(-3, 30, 0)), 800),
        (with_(head=(0, 12, 0)), 400),
        (with_(chest=(-1.5, 0, 0), head=(-1, -22, 0)), 800),
        (with_(head=(2, -10, 0)), 500),
    ]


def shoot_clip(rig):
    """Nock, raise, draw to the cheek, hold, loose, follow through, lower.
    Drawn, he turns his left shoulder toward the target and his head back to it."""
    turn = -40.0
    # Where the string comes to at full draw: his right cheek, with his head
    # turned to look along +Z.
    anchor = np.array([-1.0, 60.0, 4.6])
    frames = []
    # (draw level, arrow on, grip target, right hand target or None for the
    # string, head pitch, how far turned)
    keys = [
        (0, True, (4.0, 49.0, 19.0), None, 4, 0.6),
        (1, True, (0.0, 56.5, 22.0), None, 1, 0.9),
        (2, True, anchor + (0.0, 0.0, DRAW[2]), None, 0, 1.0),
        (2, True, anchor + (0.0, 0.4, DRAW[2]), None, -2, 1.0),
        (0, False, anchor + (0.0, 0.6, DRAW[2] + 0.5), anchor + (-3.5, 1.5, -6.0), -3, 1.0),
        (0, False, anchor + (0.2, -0.6, DRAW[2]), anchor + (-4.5, -1.0, -7.0), 0, 1.0),
        (0, False, (5.0, 44.0, 16.0), (-7.0, 38.0, 6.0), 4, 0.4),
    ]
    for (level, arrow, grip, hand, nod, amount), ms in zip(keys, SHOOT_MS):
        pose = {'root': (0.0, turn * amount, 0.0), 'head': (nod, -turn * amount, 0.0), 'draw': level, 'arrow': arrow}
        grip = np.asarray(grip, float)
        reach(rig, pose, 'l', LEFT, grip, (1.0, -0.6, -0.2))
        hold_bow(rig, pose, BOW_AIMED)
        if hand is None:
            # The right hand on the string, at the nock.
            hand = grip - np.array([0.0, 0.0, DRAW[level]]) + np.array([0.0, -0.4, -1.4])
        reach(rig, pose, 'r', RIGHT, np.asarray(hand, float), (-1.0, 0.5, -0.6))
        frames.append((pose, ms))
    return frames


VARIANTS = {'GateArcher': False, 'GateArcherHooded': True}


def check_decompose():
    for angles in ((10, 20, 30), (-107, 16, 0), (40, -70, 12)):
        m = rotation(*angles)
        assert np.allclose(rotation(*decompose(m)), m, atol=1e-6), angles


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    check_decompose()
    rigs = {name: gate_archer(hooded) for name, hooded in VARIANTS.items()}
    first = next(iter(rigs.values()))
    clips = [('idle', True, idle_clip(first)), ('shoot', False, shoot_clip(first))]
    build_variants(rigs, clips, (104, 104, 104), args.preview)
    print(f'loose at {LOOSE_MS} ms of {sum(SHOOT_MS)}')


if __name__ == '__main__':
    main()
