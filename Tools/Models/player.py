"""Builds the player, Wren Carrow, as a split Lower + Upper voxel rig.

Lower body (`Assets/WarriorLower*.qvox`, 5 armor variants):
  Legs, boots/feet, shorts/trousers, riding coat tails, belt, and a rounded
  waist core so rotating the upper body +-45 deg never leaves a gap. Exports a
  `waist` socket on every frame carrying walk bob and crouch offset. Plays 2D
  locomotion and turn clips (`idle`, `walk`, `run`, `strafe_l`, `strafe_r`,
  `walk_back`, `turn_l`, `turn_r`, `turn_180`, `pain`) with `footstep` calls.

Upper body (`Assets/WarriorUpper*.qvox`, 10 armor x marked variants):
  Torso, coat/jerkin, sleeves, Tithe-mark, scarf, head and hair. Exports a
  `grip` socket at the waist pivot (`root` at y=38) so the engine attaches it
  to Lower's `waist` socket and rotates it smoothly in [-45, +45] deg without
  canceling chest pitch/lean. Also exports `hand_r`, `hand_l`, `head`, `mark` and `back`
  sockets on every frame. Plays matching locomotion clips when idle/moving and
  clean single action clips (`attack`, `cleave`, `shout`, `thrust`, `shield`,
  `cast`, `summon`, `wave`, `pain`) with zero `*_walk` duplicate clips.

    python Tools/Models/player.py --preview
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enemies import legs  # noqa: E402
from figure import build_variants, capsule, column, ellipsoid, fit, minus, union, where  # noqa: E402
from kit import (BRASS, CLOTH_RED, FACE_DARK, HAIR_DARK, IRON, LEATHER, MUD, SCARF, SILVER, SKIN, SMOCK,  # noqa: E402
                 TROUSERS, color, hash2, pick)
from people import Body, coat_front, flat, speckled  # noqa: E402

HEIGHT = 78
WAIST_Y = 38.0
OILCLOTH = [MUD[0], MUD[1], SCARF[1]]
VEST = [SMOCK[1], SMOCK[0], SCARF[0]]
SHORTS = [SCARF[1], MUD[0]]
BRONZE = color('bronze scale', (156, 112, 60), (128, 90, 48), (176, 132, 76))
BRONZE_DARK = color('bronze gap', (62, 44, 28))


def ring_mail(x, y, z, pose):
    """Riveted rings, light and dark in alternate rows and columns."""
    row = np.floor(y).astype(int)
    column_idx = np.floor((x + z) * 0.9).astype(int)
    lit = (row + column_idx) % 2 == 0
    return np.where(lit, IRON[1], np.where(hash2(column_idx, row, 451) < 0.25, SILVER[1], IRON[0]))


def scale_mail(x, y, z, pose):
    """Overlapping bronze scales in rows two voxels tall."""
    row = np.floor(y / 2.0).astype(int)
    along = (x + z) * 0.8 + (row % 2) * 1.0
    gap_below = (y - row * 2.0) < 0.55
    gap_side = (np.floor(along).astype(int) % 2 == 0) & ((along % 1.0) < 0.25)
    out = pick(BRONZE, hash2(np.floor(along).astype(int), row, 452))
    return np.where(gap_below | gap_side, BRONZE_DARK[0], out)


def plate_mail(x, y, z, pose):
    """Bands of polished steel, three voxels tall, with dark seams between."""
    band = np.floor(y / 3.0).astype(int)
    out = np.where(band % 2 == 0, SILVER[1], SILVER[0])
    seam = (y - band * 3.0) < 0.6
    return np.where(seam, IRON[0], out)


ARMOR = {
    'ring': (ring_mail, IRON[0]),
    'scale': (scale_mail, BRONZE_DARK[0]),
    'plate': (plate_mail, IRON[0]),
}

HEAD = (0.0, 63.0, 1.2)

# Each arm's shoulder, elbow and wrist in the rest pose.
R_ARM = ((-9.0, 53, 0), (-10.6, 42, 1.0), (-10.8, 32.5, 3.0))
L_ARM = ((9.0, 53, 0), (10.6, 42, 1.0), (10.6, 32.5, 2.6))
# Half the gap between her legs: each ankle stands this far out in X.
LEG_GAP = 3.4


def hand_socket(arm):
    """Where a glove goes: the middle of the hand people.Body.arm draws, two
    voxels on from the wrist along the forearm, and the pitch that leans a
    glove's +Y up the forearm toward the elbow."""
    _, elbow, wrist = (np.array(p, float) for p in arm)
    reach = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    return tuple(round(float(v), 2) for v in wrist + reach * 2.0), math.degrees(math.asin(-reach[2]))


def _armor_materials(armor):
    coat = speckled(OILCLOTH, 400, 2, 4)
    jerkin = speckled(LEATHER[1:3], 401, 2, 3)
    trim = MUD[1]
    if armor in ARMOR:
        coat, trim = ARMOR[armor]
        jerkin = coat
    return coat, jerkin, trim


def _add_lower_parts(b, armor):
    r = b.rig
    skin = speckled(SKIN[:2], 406, 2, 3)
    shorts = speckled(SHORTS, 408, 2, 2)
    legs(b, skin, SKIN[1], gap=LEG_GAP, thigh=(2.9, 2.2), shin=(2.1, 1.5))
    # Boots stand on the ground under each ankle, toes to +Z.
    r.socket('boot_r', 'r_knee', (-LEG_GAP, 0.0, 0.0))
    r.socket('boot_l', 'l_knee', (LEG_GAP, 0.0, 0.0))
    r.bone('r_coat', (-3.6, 39, 0), 'root')
    r.bone('l_coat', (3.6, 39, 0), 'root')
    for name, sx in (('r_hip', -3.6), ('l_hip', 3.6)):
        b.part(name, capsule((sx * 1.05, 34, 0), (sx, 27.5, 0.2), 3.7, 3.4), shorts)
    b.part('root', column(29, 39.2, flat(7.5), flat(5.5), flat(0.2)), shorts)
    # Rounded waist plug inside the belt seam so upper-body yaw/pitch never reveals a gap.
    b.part('root', column(36.0, 39.6, flat(6.6), flat(4.8), flat(0.1)), LEATHER[2] if armor else shorts)

    if armor:
        coat, _, _ = _armor_materials(armor)
        for side, hip, knee in ((-3.6, 'r_hip', 'r_knee'), (3.6, 'l_hip', 'l_knee')):
            b.part(hip, capsule((side, 34, 0), (side, 18, 0.4), 3.6, 3.1), speckled(TROUSERS, 402))
            b.part(knee, capsule((side, 17, 0.4), (side, 3, 0), 2.9, 2.4),
                   lambda x, y, z, pose: np.where(np.floor(y) % 4 == 0, LEATHER[2], LEATHER[1]))
            b.part(knee, capsule((side, 17.5, 0.4), (side, 16.0, 0.4), 3.3), LEATHER[3])
            b.part(knee, union(ellipsoid((side, 1.6, 1.9), (2.5, 1.7, 3.6)), capsule((side, 3, 0), (side, 1.2, 0.5), 2.1)), FACE_DARK[0])
        opening = coat_front(1.8, 5.0, hem=14)
        tails, _, _ = b.skirt(coat, hem=14, flare=3.6, wave=0.4, front_cut=opening, grow=0.6)
        r.parts.pop()
        b.part('r_coat', where(tails, lambda x, y, z: x < 0.6), coat)
        b.part('l_coat', where(tails, lambda x, y, z: x > -0.6), coat)
        b.belt(LEATHER[2], y=37, buckle=BRASS[0], height=2.4)
        b.part('l_coat', ellipsoid((6.8, 34.0, 6.8), (2.6, 3.0, 1.8)), LEATHER[1])
        b.part('r_coat', ellipsoid((-6.0, 33.6, 7.2), (2.0, 2.4, 1.6)), LEATHER[1])


def _add_upper_parts(b, armor, marked):
    r = b.rig
    skin = speckled(SKIN[:2], 406, 2, 3)
    vest = speckled(VEST, 407, 2, 3)

    def top(x, y, z, pose):
        out = vest(x, y, z, pose)
        neck = (z > 0) & (y > 51.5) & (np.abs(x) < 4.0 - (56 - y) * 0.25)
        shoulders = (np.abs(x) > 5.6) & (y > 50.5)
        return np.where(neck | shoulders, SKIN[0], out)
    b.torso(top, low=35.5)
    b.arm(-1, *R_ARM, skin, SKIN, SKIN[1], r=2.6, cuff=SKIN[0])
    b.arm(1, *L_ARM, skin, SKIN, SKIN[1], r=2.6, cuff=SKIN[0])

    def lattice(x, y, z, pose):
        return np.full(np.shape(x), SILVER[1])

    def woven(x, y, z):
        u = np.arctan2(z - 2.0, x + 10.7) * 2.6
        return (np.abs(((u + y * 0.55) % 2.0) - 1.0) < 0.28) | (np.abs(((u - y * 0.55) % 2.0) - 1.0) < 0.28)
    if marked:
        b.part('r_elbow', where(capsule((-10.65, 40.0, 1.3), (-10.8, 33.5, 2.8), 2.15, 1.85), woven), lattice)
    b.head(SKIN)
    b.hair(HAIR_DARK, 'bun')
    b.part('head', ellipsoid((-4.2, 61.5, 1.0), (1.0, 2.6, 1.4)), HAIR_DARK[1])

    if armor:
        coat, jerkin, trim = _armor_materials(armor)
        opening = coat_front(1.8, 5.0, hem=14)

        def chest(x, y, z, pose):
            out = coat(x, y, z, pose)
            front = z > 1.8
            inside = front & (np.abs(x) < opening(y))
            lapel = front & (np.abs(x) >= opening(y)) & (np.abs(x) < opening(y) + 1.8) & (y > 44)
            out = np.where(lapel, trim, out)
            out = np.where(inside, jerkin(x, y, z, pose), out)
            strap = inside & ((np.abs(y - 47) < 0.7) | (np.abs(y - 42.5) < 0.7))
            return np.where(strap, LEATHER[2], out)
        b.torso(chest, grow=0.7, low=36.0)
        b.part('chest', capsule((-6.5, 54.5, 4.8), (6.5, 38.5, 7.2), 0.9), LEATHER[2])
        b.part('r_shoulder', capsule((-9.0, 53, 0), (-10.6, 42, 1.0), 3.3, 3.0), coat)
        b.part('r_elbow', capsule((-10.6, 42.5, 1.0), (-10.65, 40.6, 1.2), 3.4), trim)
        b.part('l_shoulder', capsule((9.0, 53, 0), (10.6, 42, 1.0), 3.3, 3.0), coat)
        b.part('l_elbow', capsule((10.6, 42, 1.0), (10.6, 32.5, 2.6), 2.9, 2.6), coat)
        b.part('l_elbow', capsule((10.6, 34.5, 2.3), (10.6, 32.5, 2.6), 3.1), trim)
        b.part('l_elbow', ellipsoid((10.6, 30.3, 2.9), (2.2, 2.6, 2.2)), LEATHER[2])
        b.part('chest', ellipsoid((0, 55.4, 0.6), (5.6, 2.0, 5.0)), CLOTH_RED[1])
        scarf = minus(ellipsoid((0, 59.8, 1.4), (5.0, 3.6, 5.4)), lambda x, y, z: (z < -1.0) & (y > 61))
        b.part('head', where(scarf, lambda x, y, z: y < 62.6), speckled(SCARF, 403, 1, 2))

    r.socket('hand_r', 'r_elbow', (-11.0, 30.6, 3.4), yaw=180, pitch=30, roll=180)
    r.socket('hand_l', 'l_elbow', (13.4, 37.0, 1.8), yaw=90)
    # Gloves ride the hands themselves (hand_r and hand_l are where she holds
    # a weapon and a shield); one glove model, drawn with its cuff up +Y,
    # fits either hand.
    for name, bone, arm in (('glove_r', 'r_elbow', R_ARM), ('glove_l', 'l_elbow', L_ARM)):
        point, pitch = hand_socket(arm)
        r.socket(name, bone, point, pitch=pitch)
    r.socket('head', 'head', HEAD)
    r.socket('mark', 'r_elbow', (-10.7, 36.8, 3.6))
    # Between her shoulder blades, facing out behind her, tipped so a quiver's
    # mouth rides over her right shoulder where her right hand can reach it.
    r.socket('back', 'chest', (0.0, 47.0, -5.4), yaw=180, roll=-25)


def wren_full(armor=False, marked=True):
    """Combined rig used only to compute the canonical standing height scale."""
    b = Body(shoulder=9.0, waist=7.0, depth=5.0, bust=1.0)
    _add_lower_parts(b, armor)
    _add_upper_parts(b, armor, marked)
    return b


def wren_lower(armor=False):
    b = Body(shoulder=9.0, waist=7.0, depth=5.0, bust=1.0)
    _add_lower_parts(b, armor)
    b.rig.socket('waist', 'root', (0.0, WAIST_Y, 0.0))
    return b


def wren_upper(armor=False, marked=True):
    b = Body(shoulder=9.0, waist=7.0, depth=5.0, bust=1.0)
    _add_upper_parts(b, armor, marked)
    # Grip on `root` (not `chest`) so torso pitch/hunch/twist authored in upper
    # clips is preserved when the engine rotates UpperVisual on Lower's `waist`.
    b.rig.socket('grip', 'root', (0.0, WAIST_Y, 0.0))
    return b


# ---------------------------------------------------------------------------
# Declarative clip definitions
# ---------------------------------------------------------------------------

COAT_FOLLOW = 0.8
WALK_FRAME_MS = 84
RUN_FRAME_MS = 66
STRAFE_FRAME_MS = 76
BACK_FRAME_MS = 84
TURN_FRAME_MS = 65
PIVOT_FRAME_MS = 64

HUNCH = {'chest': (5, 0, 0), 'head': (-4, 0, 0)}


def _add_coat_follow(pose):
    out = dict(pose)
    for side in ('r', 'l'):
        hip = out.get(f'{side}_hip', (0, 0, 0))
        out[f'{side}_coat'] = (hip[0] * COAT_FOLLOW, 0, hip[2] * 0.5)
    return out


def _with_hunch(pose):
    out = dict(HUNCH)
    for k, v in pose.items():
        if isinstance(v, tuple) and k in out and isinstance(out[k], tuple):
            out[k] = tuple(a + b for a, b in zip(out[k], v))
        else:
            out[k] = v
    return out


def _stride_legs(a, swing=24.0, knee_lift=24.0, bob=0.8):
    s = math.sin(a)
    return {
        'r_hip': (-swing * s, 0, 0),
        'l_hip': (swing * s, 0, 0),
        'r_knee': (6 + knee_lift * max(0.0, -math.sin(a - 0.6)), 0, 0),
        'l_knee': (6 + knee_lift * max(0.0, math.sin(a - 0.6)), 0, 0),
        'offset': (0, -bob * (1 - abs(math.cos(a))), 0),
    }


def _strafe_legs(a, sign):
    """Lateral crossover stride. sign=+1 moves left (+X), sign=-1 moves right (-X)."""
    s = math.sin(a)
    c = math.cos(a)
    lead = 'l' if sign > 0 else 'r'
    trail = 'r' if sign > 0 else 'l'
    return {
        f'{lead}_hip': (-10 * c, 8 * sign, sign * (14 + 14 * s)),
        f'{trail}_hip': (10 * c, -6 * sign, sign * (-8 + 12 * s)),
        f'{lead}_knee': (12 + 20 * max(0.0, -s), 0, 0),
        f'{trail}_knee': (12 + 20 * max(0.0, s), 0, 0),
        'offset': (0, -0.9 * (1 - abs(c)), 0),
    }


def _backpedal_legs(a):
    """Retreating stride: reversed sweep with slightly lower defensive knees."""
    s = math.sin(a)
    return {
        'r_hip': (20 * s - 4, 0, 0),
        'l_hip': (-20 * s - 4, 0, 0),
        'r_knee': (12 + 22 * max(0.0, math.sin(a + 0.5)), 0, 0),
        'l_knee': (12 + 22 * max(0.0, -math.sin(a + 0.5)), 0, 0),
        'offset': (0, -0.7 - 0.7 * (1 - abs(math.cos(a))), 0),
    }


def lower_clips():
    idle = [
        ({}, 500),
        ({'offset': (0, -0.2, 0)}, 500),
        ({}, 500),
        ({'offset': (0, -0.2, 0)}, 500),
    ]
    walk = [(_stride_legs(k * math.pi / 4, swing=22.0, knee_lift=22.0, bob=0.7), WALK_FRAME_MS) for k in range(8)]
    run = [(_stride_legs(k * math.pi / 4, swing=33.0, knee_lift=34.0, bob=1.25), RUN_FRAME_MS) for k in range(8)]
    strafe_l = [(_strafe_legs(k * math.pi / 4, +1.0), STRAFE_FRAME_MS) for k in range(8)]
    strafe_r = [(_strafe_legs(k * math.pi / 4, -1.0), STRAFE_FRAME_MS) for k in range(8)]
    walk_back = [(_backpedal_legs(k * math.pi / 4), BACK_FRAME_MS) for k in range(8)]

    turn_l = [
        ({'l_hip': (-10, 12, 6), 'l_knee': (16, 0, 0), 'r_hip': (4, -4, 0), 'r_knee': (8, 0, 0), 'offset': (0, -0.6, 0)}, TURN_FRAME_MS),
        ({'l_hip': (-18, 20, 10), 'l_knee': (24, 0, 0), 'r_hip': (8, -8, -4), 'r_knee': (12, 0, 0), 'offset': (0, -1.1, 0)}, TURN_FRAME_MS),
        ({'l_hip': (-10, 10, 6), 'l_knee': (14, 0, 0), 'r_hip': (-8, 8, 4), 'r_knee': (16, 0, 0), 'offset': (0, -0.8, 0)}, TURN_FRAME_MS),
        ({'l_hip': (-3, 4, 2), 'l_knee': (6, 0, 0), 'r_hip': (-2, 2, 0), 'r_knee': (6, 0, 0), 'offset': (0, -0.2, 0)}, TURN_FRAME_MS),
    ]
    turn_r = [
        ({'r_hip': (-10, -12, -6), 'r_knee': (16, 0, 0), 'l_hip': (4, 4, 0), 'l_knee': (8, 0, 0), 'offset': (0, -0.6, 0)}, TURN_FRAME_MS),
        ({'r_hip': (-18, -20, -10), 'r_knee': (24, 0, 0), 'l_hip': (8, 8, 4), 'l_knee': (12, 0, 0), 'offset': (0, -1.1, 0)}, TURN_FRAME_MS),
        ({'r_hip': (-10, -10, -6), 'r_knee': (14, 0, 0), 'l_hip': (-8, -8, -4), 'l_knee': (16, 0, 0), 'offset': (0, -0.8, 0)}, TURN_FRAME_MS),
        ({'r_hip': (-3, -4, -2), 'r_knee': (6, 0, 0), 'l_hip': (-2, -2, 0), 'l_knee': (6, 0, 0), 'offset': (0, -0.2, 0)}, TURN_FRAME_MS),
    ]
    turn_180 = [
        # Hard brake plant: wide braced stance, deep knee bend.
        ({'l_hip': (-26, 8, 8), 'r_hip': (16, -6, -6), 'l_knee': (28, 0, 0), 'r_knee': (20, 0, 0), 'offset': (0, -1.8, 0)}, PIVOT_FRAME_MS),
        ({'l_hip': (-22, 18, 10), 'r_hip': (12, -16, -8), 'l_knee': (32, 0, 0), 'r_knee': (26, 0, 0), 'offset': (0, -2.2, 0)}, PIVOT_FRAME_MS),
        # Mid-pivot whip through the hips.
        ({'l_hip': (-10, 26, 8), 'r_hip': (-12, -20, -6), 'l_knee': (22, 0, 0), 'r_knee': (24, 0, 0), 'offset': (0, -1.6, 0)}, PIVOT_FRAME_MS),
        # Push-off into the new heading.
        ({'l_hip': (18, 8, 4), 'r_hip': (-24, -4, -4), 'l_knee': (14, 0, 0), 'r_knee': (18, 0, 0), 'offset': (0, -1.1, 0)}, PIVOT_FRAME_MS),
        ({'l_hip': (10, 0, 0), 'r_hip': (-12, 0, 0), 'l_knee': (10, 0, 0), 'r_knee': (10, 0, 0), 'offset': (0, -0.4, 0)}, PIVOT_FRAME_MS),
    ]
    crouch = {'l_hip': (-14, 0, 0), 'r_hip': (-10, 0, 0), 'l_knee': (18, 0, 0), 'r_knee': (16, 0, 0), 'offset': (0, -1.6, 0)}
    pain = [
        ({}, 110),
        ({}, 160),
        (crouch, 140),
        (crouch, 320),
        (crouch, 120),
        (crouch, 120),
        (crouch, 120),
        (crouch, 420),
        ({'l_knee': (8, 0, 0), 'r_knee': (6, 0, 0), 'offset': (0, -0.6, 0)}, 260),
        ({}, 240),
    ]
    out = [
        ('idle', True, idle),
        ('walk', True, walk),
        ('run', True, run),
        ('strafe_l', True, strafe_l),
        ('strafe_r', True, strafe_r),
        ('walk_back', True, walk_back),
        ('turn_l', False, turn_l),
        ('turn_r', False, turn_r),
        ('turn_180', False, turn_180),
        ('pain', False, pain),
    ]
    return [(name, looping, [(_add_coat_follow(p), ms) for p, ms in frames]) for name, looping, frames in out]


def lower_calls(clips):
    calls = {}
    for name, _, frames in clips:
        if name in ('walk', 'run', 'strafe_l', 'strafe_r', 'walk_back'):
            calls[name] = {2: ['footstep'], 6: ['footstep']}
        elif name in ('turn_l', 'turn_r'):
            calls[name] = {2: ['footstep']}
        elif name == 'turn_180':
            calls[name] = {1: ['footstep'], 3: ['footstep']}
    return calls


def upper_clips():
    idle = [
        ({}, 500),
        ({'chest': (1, 0, 0)}, 500),
        ({'chest': (2, 0, 0), 'head': (2, 8, 0)}, 500),
        ({'chest': (1, 0, 0), 'head': (1, 4, 0)}, 500),
        # The Grey Cough: doubled forward, gloved hand to scarf.
        ({'chest': (14, 0, 0), 'head': (12, 0, 0), 'l_shoulder': (-55, 0, 14), 'l_elbow': (-80, 0, 0)}, 160),
        ({'chest': (18, 0, 0), 'head': (16, 0, 0), 'l_shoulder': (-60, 0, 16), 'l_elbow': (-85, 0, 0)}, 160),
        ({'chest': (10, 0, 0), 'head': (8, 0, 0), 'l_shoulder': (-40, 0, 10), 'l_elbow': (-60, 0, 0)}, 220),
        ({'chest': (2, 0, 0)}, 500),
    ]
    walk = []
    run = []
    strafe_l = []
    strafe_r = []
    walk_back = []
    for k in range(8):
        a = k * math.pi / 4
        s = math.sin(a)
        walk.append(({
            'chest': (6, 0, 2.5 * s), 'head': (-3, 0, -1.5 * s),
            'r_shoulder': (14 * s, 0, 0), 'l_shoulder': (-14 * s, 0, 0),
            'l_elbow': (-12, 0, 0), 'r_elbow': (-14, 0, 0),
        }, WALK_FRAME_MS))
        run.append(({
            'chest': (12, 3 * s, 4 * s), 'head': (-6, -2 * s, -2 * s),
            'r_shoulder': (26 * s - 8, 0, -4), 'l_shoulder': (-26 * s - 8, 0, 4),
            'l_elbow': (-32, 0, 0), 'r_elbow': (-34, 0, 0),
        }, RUN_FRAME_MS))
        strafe_l.append(({
            'chest': (5, 4, -5 - 2 * s), 'head': (-3, -4, 3),
            'r_shoulder': (-12 + 8 * s, 0, -8), 'l_shoulder': (-16 - 8 * s, 0, 10),
            'r_elbow': (-28, 0, 0), 'l_elbow': (-30, 0, 0),
        }, STRAFE_FRAME_MS))
        strafe_r.append(({
            'chest': (5, -4, 5 + 2 * s), 'head': (-3, 4, -3),
            'r_shoulder': (-16 - 8 * s, 0, -10), 'l_shoulder': (-12 + 8 * s, 0, 8),
            'r_elbow': (-30, 0, 0), 'l_elbow': (-28, 0, 0),
        }, STRAFE_FRAME_MS))
        walk_back.append(({
            'chest': (-3, 0, 2 * s), 'head': (3, 0, -1 * s),
            'r_shoulder': (-10 - 10 * s, 0, -4), 'l_shoulder': (-10 + 10 * s, 0, 4),
            'r_elbow': (-24, 0, 0), 'l_elbow': (-24, 0, 0),
        }, BACK_FRAME_MS))

    turn_l = [
        ({'chest': (4, 10, -3), 'head': (0, 10, 0), 'r_shoulder': (-6, 0, -6), 'l_shoulder': (-6, 0, 6)}, TURN_FRAME_MS),
        ({'chest': (6, 16, -4), 'head': (0, 14, 0), 'r_shoulder': (-12, 0, -8), 'l_shoulder': (-12, 0, 8)}, TURN_FRAME_MS),
        ({'chest': (4, 8, -2), 'head': (0, 6, 0), 'r_shoulder': (-6, 0, -4), 'l_shoulder': (-6, 0, 4)}, TURN_FRAME_MS),
        ({'chest': (2, 2, 0), 'head': (0, 2, 0)}, TURN_FRAME_MS),
    ]
    turn_r = [
        ({'chest': (4, -10, 3), 'head': (0, -10, 0), 'r_shoulder': (-6, 0, -6), 'l_shoulder': (-6, 0, 6)}, TURN_FRAME_MS),
        ({'chest': (6, -16, 4), 'head': (0, -14, 0), 'r_shoulder': (-12, 0, -8), 'l_shoulder': (-12, 0, 8)}, TURN_FRAME_MS),
        ({'chest': (4, -8, 2), 'head': (0, -6, 0), 'r_shoulder': (-6, 0, -4), 'l_shoulder': (-6, 0, 4)}, TURN_FRAME_MS),
        ({'chest': (2, -2, 0), 'head': (0, -2, 0)}, TURN_FRAME_MS),
    ]
    turn_180 = [
        ({'chest': (14, -10, 6), 'head': (-4, -12, 0), 'r_shoulder': (-20, 0, -14), 'l_shoulder': (-22, 0, 14), 'r_elbow': (-35, 0, 0), 'l_elbow': (-35, 0, 0)}, PIVOT_FRAME_MS),
        ({'chest': (18, -18, 8), 'head': (-4, -16, 0), 'r_shoulder': (-28, 0, -18), 'l_shoulder': (-30, 0, 18), 'r_elbow': (-45, 0, 0), 'l_elbow': (-45, 0, 0)}, PIVOT_FRAME_MS),
        ({'chest': (14, 14, -6), 'head': (-4, 16, 0), 'r_shoulder': (-24, 0, -14), 'l_shoulder': (-26, 0, 14), 'r_elbow': (-36, 0, 0), 'l_elbow': (-36, 0, 0)}, PIVOT_FRAME_MS),
        ({'chest': (10, 8, -3), 'head': (-4, 6, 0), 'r_shoulder': (-14, 0, -8), 'l_shoulder': (-16, 0, 8), 'r_elbow': (-22, 0, 0), 'l_elbow': (-22, 0, 0)}, PIVOT_FRAME_MS),
        ({'chest': (4, 2, 0), 'head': (-2, 2, 0), 'r_shoulder': (-6, 0, -4), 'l_shoulder': (-6, 0, 4)}, PIVOT_FRAME_MS),
    ]

    # Single clean upper-body action clips (automatically mixed over ANY lower clip + yaw twist).
    attack = [
        ({'r_shoulder': (-30, -6, -10), 'r_elbow': (-40, 0, 0), 'chest': (4, -6, 0)}, 72),
        ({'r_shoulder': (-125, -8, -14), 'r_elbow': (-70, 0, 0), 'chest': (-6, -10, 0), 'head': (-4, -6, 0), 'l_shoulder': (-30, 0, 10)}, 95),
        ({'r_shoulder': (-165, -8, -10), 'r_elbow': (-80, 0, 0), 'chest': (-12, -12, 0), 'head': (-6, -6, 0), 'l_shoulder': (-40, 0, 14)}, 48),
        # Frame 3: blow lands.
        ({'r_shoulder': (-75, 8, 0), 'r_elbow': (-8, 0, 0), 'chest': (22, 8, 0), 'head': (6, 4, 0), 'l_shoulder': (10, 0, 8)}, 48),
        ({'r_shoulder': (-25, 10, 8), 'r_elbow': (0, 0, 0), 'chest': (28, 10, 0), 'head': (8, 4, 0), 'l_shoulder': (16, 0, 8)}, 80),
        ({'r_shoulder': (-20, 0, 0), 'r_elbow': (-20, 0, 0), 'chest': (14, 4, 0)}, 85),
        ({'r_shoulder': (-8, 0, 0), 'chest': (6, 2, 0)}, 70),
    ]
    cleave = [
        ({'r_shoulder': (-50, -40, -20), 'r_elbow': (-30, 0, 0), 'chest': (4, -8, 0), 'l_shoulder': (-20, 0, 10)}, 70),
        ({'r_shoulder': (-80, -95, 0), 'r_elbow': (-15, 0, 0), 'chest': (2, -14, 0), 'head': (0, -8, 0), 'l_shoulder': (-35, 20, 20), 'l_elbow': (-30, 0, 0)}, 110),
        ({'r_shoulder': (-88, -55, 0), 'r_elbow': (-5, 0, 0), 'chest': (4, -8, 0), 'head': (0, -4, 0), 'l_shoulder': (-30, 10, 18), 'l_elbow': (-30, 0, 0)}, 40),
        # Frame 3: blow lands.
        ({'r_shoulder': (-90, 5, 0), 'r_elbow': (0, 0, 0), 'chest': (8, 4, 0), 'head': (2, 2, 0), 'l_shoulder': (-10, 0, 14), 'l_elbow': (-20, 0, 0)}, 45),
        ({'r_shoulder': (-85, 60, 0), 'r_elbow': (-5, 0, 0), 'chest': (10, 12, 0), 'head': (4, 6, 0), 'l_shoulder': (10, 0, 12)}, 60),
        ({'r_shoulder': (-70, 80, 10), 'r_elbow': (-20, 0, 0), 'chest': (10, 14, 0), 'head': (4, 6, 0), 'l_shoulder': (12, 0, 10)}, 90),
        ({'r_shoulder': (-35, 30, 0), 'r_elbow': (-25, 0, 0), 'chest': (8, 6, 0)}, 85),
        ({'r_shoulder': (-10, 0, 0), 'chest': (4, 2, 0)}, 70),
    ]
    shout = [
        ({'chest': (16, 0, 0), 'head': (8, 0, 0), 'r_shoulder': (-30, 0, 20), 'l_shoulder': (-30, 0, -20), 'r_elbow': (-70, 0, 0), 'l_elbow': (-70, 0, 0)}, 110),
        ({'chest': (-14, 0, 0), 'head': (-18, 0, 0), 'r_shoulder': (-20, 0, -70), 'l_shoulder': (-20, 0, 70), 'r_elbow': (-50, 0, 0), 'l_elbow': (-50, 0, 0), 'mouth': 2}, 90),
        ({'chest': (-16, 0, 0), 'head': (-20, 0, 0), 'r_shoulder': (-25, 0, -75), 'l_shoulder': (-25, 0, 75), 'r_elbow': (-60, 0, 0), 'l_elbow': (-60, 0, 0), 'mouth': 2}, 260),
        ({'chest': (-8, 0, 0), 'head': (-10, 0, 0), 'r_shoulder': (-15, 0, -45), 'l_shoulder': (-15, 0, 45), 'r_elbow': (-35, 0, 0), 'l_elbow': (-35, 0, 0), 'mouth': 1}, 120),
        ({'chest': (2, 0, 0), 'r_shoulder': (-8, 0, -10), 'l_shoulder': (-8, 0, 10)}, 110),
    ]
    clutch = {'chest': (26, 0, 0), 'head': (16, 0, 0), 'r_shoulder': (-34, 0, 16), 'r_elbow': (-78, 0, 0),
              'l_shoulder': (-48, 0, -26), 'l_elbow': (-58, 0, 0), 'mouth': 1}
    pain = [
        ({'r_shoulder': (-22, 0, 14), 'r_elbow': (-55, 0, 0), 'chest': (-8, 0, 0), 'head': (-12, 0, 0), 'mouth': 2}, 110),
        ({'r_shoulder': (-28, 0, 18), 'r_elbow': (-70, 0, 0), 'chest': (-12, 4, 0), 'head': (-16, 4, 0), 'l_shoulder': (-20, 0, -10), 'mouth': 2}, 160),
        (dict(clutch, chest=(18, 0, 0), head=(10, 0, 0)), 140),
        (clutch, 320),
        (dict(clutch, chest=(28, 0, 3), head=(18, 0, 2)), 120),
        (dict(clutch, chest=(25, 0, -3), head=(15, 0, -2)), 120),
        (dict(clutch, chest=(28, 0, 2), head=(18, 0, 1)), 120),
        (clutch, 420),
        ({'chest': (14, 0, 0), 'head': (6, 0, 0), 'r_shoulder': (-24, 0, 8), 'r_elbow': (-50, 0, 0), 'l_shoulder': (-22, 0, -10), 'l_elbow': (-30, 0, 0)}, 260),
        ({'chest': (4, 0, 0), 'r_elbow': (-20, 0, 0)}, 240),
    ]
    thrust = [
        ({'chest': (6, -12, 0), 'r_shoulder': (-35, -35, -18), 'r_elbow': (-85, 0, 0), 'l_shoulder': (-25, 10, 14), 'l_elbow': (-40, 0, 0)}, 60),
        ({'chest': (24, 10, 0), 'head': (-8, 4, 0), 'r_shoulder': (-92, 6, 0), 'r_elbow': (-4, 0, 0), 'l_shoulder': (28, 0, 18), 'l_elbow': (-20, 0, 0)}, 95),
        ({'chest': (28, 12, 0), 'head': (-10, 4, 0), 'r_shoulder': (-96, 8, 0), 'r_elbow': (0, 0, 0), 'l_shoulder': (34, 0, 22), 'l_elbow': (-15, 0, 0)}, 140),
        ({'chest': (12, 4, 0), 'r_shoulder': (-45, 4, 0), 'r_elbow': (-30, 0, 0), 'l_shoulder': (8, 0, 10)}, 85),
        ({'chest': (4, 0, 0), 'r_shoulder': (-10, 0, 0)}, 70),
    ]
    shield = [
        ({'chest': (8, 8, 0), 'l_shoulder': (-35, -20, 25), 'l_elbow': (-70, 0, 0), 'r_shoulder': (12, 0, -10)}, 75),
        ({'chest': (10, -16, 0), 'head': (-4, -8, 0), 'l_shoulder': (-88, -32, -8), 'l_elbow': (-36, 0, 0), 'r_shoulder': (26, -10, -18), 'r_elbow': (-40, 0, 0)}, 110),
        ({'chest': (12, -18, 0), 'head': (-4, -8, 0), 'l_shoulder': (-92, -36, -10), 'l_elbow': (-30, 0, 0), 'r_shoulder': (28, -10, -20), 'r_elbow': (-40, 0, 0)}, 200),
        ({'chest': (6, -8, 0), 'l_shoulder': (-45, -14, 0), 'l_elbow': (-25, 0, 0), 'r_shoulder': (10, 0, -8)}, 100),
        ({'chest': (2, 0, 0), 'l_shoulder': (-10, 0, 0)}, 80),
    ]
    cast = [
        ({'chest': (4, 12, 0), 'head': (0, 6, 0), 'l_shoulder': (-35, 35, 22), 'l_elbow': (-80, 0, 0), 'r_shoulder': (10, 0, -10)}, 55),
        ({'chest': (16, -14, 0), 'head': (-4, -6, 0), 'l_shoulder': (-94, -8, 0), 'l_elbow': (-4, 0, 0), 'r_shoulder': (24, 0, -16), 'r_elbow': (-25, 0, 0)}, 85),
        ({'chest': (18, -16, 0), 'head': (-4, -6, 0), 'l_shoulder': (-98, -10, 0), 'l_elbow': (0, 0, 0), 'r_shoulder': (28, 0, -18), 'r_elbow': (-20, 0, 0)}, 110),
        ({'chest': (8, -6, 0), 'l_shoulder': (-48, -4, 0), 'l_elbow': (-28, 0, 0), 'r_shoulder': (10, 0, -8)}, 75),
        ({'chest': (2, 0, 0), 'l_shoulder': (-12, 0, 0)}, 60),
    ]
    summon = [
        ({'chest': (18, 0, 0), 'head': (12, 0, 0), 'r_shoulder': (-40, 0, 18), 'l_shoulder': (-40, 0, -18), 'r_elbow': (-45, 0, 0), 'l_elbow': (-45, 0, 0)}, 95),
        ({'chest': (-10, 0, 0), 'head': (-16, 0, 0), 'r_shoulder': (-145, 0, -24), 'l_shoulder': (-145, 0, 24), 'r_elbow': (-18, 0, 0), 'l_elbow': (-18, 0, 0)}, 110),
        ({'chest': (-14, 0, 0), 'head': (-20, 0, 0), 'r_shoulder': (-158, 0, -30), 'l_shoulder': (-158, 0, 30), 'r_elbow': (-12, 0, 0), 'l_elbow': (-12, 0, 0)}, 220),
        ({'chest': (-4, 0, 0), 'head': (-6, 0, 0), 'r_shoulder': (-80, 0, -14), 'l_shoulder': (-80, 0, 14), 'r_elbow': (-25, 0, 0), 'l_elbow': (-25, 0, 0)}, 110),
        ({'chest': (2, 0, 0), 'r_shoulder': (-18, 0, -4), 'l_shoulder': (-18, 0, 4)}, 85),
    ]
    wave = [
        ({'chest': (20, 0, 0), 'head': (10, 0, 0), 'r_shoulder': (-55, 0, 38), 'l_shoulder': (-55, 0, -38), 'r_elbow': (-75, 0, 0), 'l_elbow': (-75, 0, 0)}, 90),
        ({'chest': (12, 0, 0), 'head': (-4, 0, 0), 'r_shoulder': (-85, 0, -68), 'l_shoulder': (-85, 0, 68), 'r_elbow': (-10, 0, 0), 'l_elbow': (-10, 0, 0)}, 95),
        ({'chest': (10, 0, 0), 'head': (-6, 0, 0), 'r_shoulder': (-88, 0, -82), 'l_shoulder': (-88, 0, 82), 'r_elbow': (0, 0, 0), 'l_elbow': (0, 0, 0)}, 170),
        ({'chest': (6, 0, 0), 'r_shoulder': (-45, 0, -36), 'l_shoulder': (-45, 0, 36), 'r_elbow': (-20, 0, 0), 'l_elbow': (-20, 0, 0)}, 100),
        ({'chest': (2, 0, 0), 'r_shoulder': (-12, 0, -10), 'l_shoulder': (-12, 0, 10)}, 80),
    ]

    out = [
        ('idle', True, idle),
        ('walk', True, walk),
        ('run', True, run),
        ('strafe_l', True, strafe_l),
        ('strafe_r', True, strafe_r),
        ('walk_back', True, walk_back),
        ('turn_l', False, turn_l),
        ('turn_r', False, turn_r),
        ('turn_180', False, turn_180),
        ('attack', False, attack),
        ('cleave', False, cleave),
        ('shout', False, shout),
        ('thrust', False, thrust),
        ('shield', False, shield),
        ('cast', False, cast),
        ('summon', False, summon),
        ('wave', False, wave),
        ('pain', False, pain),
    ]
    return [(name, looping, [(_with_hunch(p), ms) for p, ms in frames]) for name, looping, frames in out]


SWING_CALLS = {0: ['swing_start'], 2: ['swing_whoosh']}


def upper_calls(clips):
    calls = {}
    for name, _, frames in clips:
        if name in ('attack', 'cleave'):
            calls[name] = {k: list(names) for k, names in SWING_CALLS.items() if k < len(frames)}
    return calls


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()

    # Compute one canonical scale from the full bare standing figure.
    canonical = wren_full().rig
    fit(canonical, HEIGHT)
    scale = canonical.scale

    armor_specs = [
        ('', False),
        ('LeatherArmor', True),
        ('RingMail', 'ring'),
        ('ScaleMail', 'scale'),
        ('PlateMail', 'plate'),
    ]

    lower_rigs = {}
    for suffix, armor in armor_specs:
        rig = wren_lower(armor=armor).rig
        rig.scale = scale
        lower_rigs[f'WarriorLower{suffix}'] = rig

    upper_rigs = {}
    for suffix, armor in armor_specs:
        for marked_suffix, marked in (('', True), ('Unmarked', False)):
            rig = wren_upper(armor=armor, marked=marked).rig
            rig.scale = scale
            upper_rigs[f'WarriorUpper{suffix}{marked_suffix}'] = rig

    l_clips = lower_clips()
    u_clips = upper_clips()
    build_variants(lower_rigs, l_clips, (64, 96, 72), args.preview, lower_calls(l_clips), trim_bottom=False)
    build_variants(upper_rigs, u_clips, (64, 96, 72), args.preview, upper_calls(u_clips), trim_bottom=True)


if __name__ == '__main__':
    main()
