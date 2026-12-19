"""Builds the player, Wren Carrow, as a split Lower + Upper voxel rig.

The lower and upper clips animate the trunk and export per-link sockets for
IK, the fitted wrap and the coat panels. The split links use these same bones.

Lower body (`Assets/WarriorLower*.qvox`, 5 armor variants):
  Legs, boots/feet, shorts/trousers, riding coat tails, belt, and a rounded
  waist core so rotating the upper body +-45 deg never leaves a gap. Exports a
  `waist` socket on every frame carrying walk bob and crouch offset. Plays 2D
  eight-way locomotion, turns, collision brace and pain. Gaits share
  the same left and right `footstep` phases across directions.

Upper body (`Assets/WarriorUpper*.qvox`, 10 armor x marked variants):
  Torso, coat/jerkin, sleeves, Tithe-mark, scarf, head and hair. Exports a
  `grip` socket at the waist pivot (`root` at y=38) so the engine attaches it
  to Lower's `waist` socket and rotates it smoothly in [-45, +45] deg without
  canceling chest pitch/lean. Also exports `hand_r`, `hand_l`, `head`, `mark` and `back`
  sockets on every frame. Plays matching locomotion clips when idle/moving and
  weapon and ability clips from wren_actions.py over any leg movement.

    python Tools/Models/player.py --preview
    python Tools/Models/gear.py
    python Tools/Models/inspect_wren.py --check
    python Tools/Models/inspect_wren.py
    python Tools/Models/inspect_wren_actions.py
"""
import argparse
import math
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wren_actions  # noqa: E402
from figure import Rig, build_variants, capsule, column, ellipsoid, fit, minus, union, where  # noqa: E402
from kit import BRASS, FACE_DARK, LEATHER, SILVER, SKIN, TROUSERS, color, hash2  # noqa: E402
from people import Body, speckled  # noqa: E402

HEIGHT = 78
WAIST_Y = 38.0
HEAD = (0.0, 63.0, 1.2)
R_ARM = ((-8.6, 51.45, 0), (-10.6, 41.4, 1.0), (-10.8, 32.5, 3.0))
L_ARM = ((8.6, 51.45, 0), (10.6, 41.4, 1.0), (10.6, 32.5, 2.6))
LEG_GAP = 3.4
WRAP_PIVOT = (0, 51.8, 2.0)
TAIL_PIVOTS = {'r': (-3.6, 36.0, -0.5), 'l': (3.6, 36.0, -0.5)}
OUTFITS = [('', False), ('LeatherArmor', True), ('RingMail', 'ring'), ('ScaleMail', 'scale'), ('PlateMail', 'plate')]

# Repeated accents tie her miner's kit to the later metal sets. Keep the
# scarlet scarf and the silver mark legible from the overhead camera.
OILCLOTH = color('black waxed canvas', (42, 48, 51), (52, 59, 61), (68, 72, 72))
OXBLOOD = color('madder', (77, 20, 27), (141, 37, 38), (181, 53, 46))
LINEN = color('flax wrap', (196, 171, 130), (214, 193, 157), (145, 112, 82))
COPPER = color('hammered copper', (138, 72, 40), (174, 98, 54), (217, 152, 72))
STEEL = color('blued steel', (65, 73, 88), (101, 114, 132), (146, 161, 171))
HAIR = color('chestnut', (49, 28, 29), (78, 42, 33), (110, 59, 39))
GILT = color('gilt', (225, 175, 79))
WEATHERED = color('weathered', (152, 108, 86), (128, 79, 62), (197, 149, 117))
EYES = color('hazel', (61, 58, 39), (185, 157, 127))
MARK = color('lattice', (143, 196, 214), (221, 236, 242))
CANVAS = speckled(OILCLOTH[:2], 400, 2, 4)
HIDE = speckled(LEATHER[1:3], 401, 2, 3)
FLESH = speckled(SKIN[:2], 406, 3, 5)


def ring_mail(x, y, z, pose):
    row = np.floor(y).astype(int)
    link = np.floor(x * 0.9 + z * 0.8).astype(int)
    return np.where((row + link) % 2, STEEL[0], np.where(hash2(link, row, 451) < 0.3, STEEL[2], STEEL[1]))


def scale_mail(x, y, z, pose):
    row = np.floor(y / 2.4).astype(int)
    along = x * 0.85 + z * 0.65 + (row % 2) * 1.3
    edge = np.abs(along % 2.6 - 1.3)
    shadows = (y % 2.4 < edge * 0.7) | (edge > 1.05)
    return np.where(shadows, LEATHER[2], np.where(y % 2.4 < 1.3, COPPER[2], COPPER[1]))


def plate_mail(x, y, z, pose):
    edge = (y - np.abs(x) * 0.38) % 4.0
    return np.where(edge < 0.8, STEEL[0], np.where(edge < 1.7, SILVER[1], STEEL[2]))


def armor_material(armor):
    return {'ring': ring_mail, 'scale': scale_mail, 'plate': plate_mail}.get(armor, HIDE)


def sections(rows, grow=0.0):
    """Y, half width, half depth, depth bias. The same cut grades up to armour."""
    ys, widths, depths, offsets = zip(*rows)
    return column(ys[0], ys[-1], lambda y: np.interp(y, ys, widths) + grow,
                  lambda y: np.interp(y, ys, depths) + grow, lambda y: np.interp(y, ys, offsets))


def hand_socket(arm):
    _, elbow, wrist = (np.array(p, float) for p in arm)
    reach = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    return tuple(round(float(v), 2) for v in wrist + reach * 2.0), math.degrees(math.asin(-reach[2]))


def _add_lower_parts(b, armor):
    r = b.rig
    shorts = speckled(TROUSERS, 408, 2, 3)

    def thigh_material(x, y, z, pose):
        fabric = y > 27.02 + np.abs(x) * 0.17
        return np.where(fabric, shorts(x, y, z, pose), FLESH(x, y, z, pose))

    for side, sign in (('r', -1), ('l', 1)):
        sx = sign * LEG_GAP
        hip, knee = side + '_hip', side + '_knee'
        r.bone(hip, (sx, 34, 0), 'root')
        r.bone(knee, (sx, 18, 0.4), hip)
        r.bone(side + '_coat', TAIL_PIVOTS[side], 'root')
        r.socket('boot_' + side, knee, (sx, 0, 0))
        r.socket('coat_' + side, side + '_coat', TAIL_PIVOTS[side])

        # Sweep from the outside of the thigh into the kneecap and back out
        # along the calf. Leave breathing room for the foot of the passing leg.
        thigh = union(ellipsoid((sign * 4.25, 30, -0.63), (4.52, 6.1, 4.5)),
                      capsule((sign * 4.3, 27.25, 0), (sx, 18, 0.4), 4.36, 2.31))
        calf = union(capsule((sx, 18, 0.4), (sign * 3.65, 12.8, -0.4), 2.17, 2.61),
                     capsule((sign * 3.65, 13, -0.4), (sx, 2.6, 0), 2.61, 1.44))
        ankle = capsule((sx, 3, 0), (sx, 1.3, 0.5), 1.42, 1.63)
        b.part(hip, thigh, shorts if armor else thigh_material)
        b.part(knee, calf, TROUSERS[0] if armor else FLESH)
        b.part(knee, union(ankle, ellipsoid((sx, 1.18, 1.65), (1.85, 1.32, 3.68))),
               FACE_DARK[0] if armor else SKIN[1])

        if armor:
            b.part(knee, capsule((sx, 12.0, -0.2), (sx, 2, 0), 2.62, 1.95), HIDE)
            b.part(knee, ellipsoid((sx, 1.4, 1.7), (2.12, 1.49, 3.75)), LEATHER[2])
            b.part(knee, where(ellipsoid((sx, 17.7, 1.3), (2.58, 2.95, 2.22)),
                               lambda x, y, z: z > 0.0), armor_material(armor))
        else:
            cuff = capsule((sign * 4.15, 31.0, -0.4), (sign * 4.14, 28.82, -0.15), 4.53, 4.58)
            b.part(hip, where(cuff, lambda x, y, z: y > 27.04 + np.abs(x) * 0.17),
                   lambda x, y, z, p: np.where(y < 27.94 + np.abs(x) * 0.17, OILCLOTH[2], shorts(x, y, z, p)))

    pelvis = sections([(29, 7.3, 4.2, -0.4), (32, 8.6, 5.3, -0.65), (34, 8.2, 5.0, -0.4),
                       (37, 6.7, 4.45, 0), (38.8, 5.75, 4.1, 0)])
    b.part('root', pelvis, CANVAS if armor else shorts)
    # This waist plug overlaps both halves even when the spine twists.
    belt = sections([(35.6, 7.6, 5.25, 0), (37, 7.2, 5.1, 0), (39.0, 6.25, 4.7, 0)])
    b.part('root', belt, LEATHER[2] if armor else OXBLOOD[0])
    b.part('root', ellipsoid((0, 37.2, 5.0), (1.6, 1.27, 0.98)), GILT[0] if armor else BRASS[0])
    if armor:
        # Pouches stay with the belt, independent of the two split tails.
        for sx in (-5.85, 5.85):
            b.part('root', ellipsoid((sx, 33.65, 4.5), (2.12, 2.55, 1.65)), LEATHER[2])
            b.part('root', ellipsoid((sx, 34.6, 5.25), (2.0, 1.52, 1.23)), LEATHER[0])
            b.part('root', ellipsoid((sx, 34.3, 6.36), (0.65, 0.7, 0.57)), BRASS[0])


def coat_panel(rig, bone, side, armor):
    """Split, lined riding coat. A thin shell leaves room for the moving legs."""
    sign = -1 if side == 'r' else 1
    rows = [(11, 11.6, 8.3, -2.35), (20, 10.4, 7.3, -1.55), (31, 9.3, 6.02, -0.44),
            (34, 8.95, 5.74, -0.35), (37.6, 6.88, 4.75, -0.05)]
    shell = minus(sections(rows), sections(rows, -1.54))

    def hem(x, z):
        return 12.2 + 0.52 * np.maximum(z + 5.0, 0) + np.maximum(3.2 - np.abs(x), 0)

    def cut(x, y, z):
        back = sign * x > np.maximum((24 - y) * 0.12 - 0.3, -0.5)
        front = (z < 1) | (np.abs(x) >= 1.7 + np.clip(34 - y, 0, 24) * 0.37)
        return back & front & (y >= hem(x, z))

    mail = armor_material(armor)

    def lining(x, y, z, pose):
        rise = y - hem(x, z)
        edge = (z > 1) & (np.abs(x) < 2.9 + np.clip(34 - y, 0, 24) * 0.37)
        folds = (np.arctan2(x, -z) * 2.8 + 0.25) % 1
        cloth = np.where(folds < 0.24, OILCLOTH[0], CANVAS(x, y, z, pose))
        band = y > (26.0 if armor == 'plate' else 22.0) + np.abs(x) * 0.26
        out = np.where(band, mail(x, y, z, pose), cloth)
        trim = COPPER[2] if armor == 'scale' else STEEL[2] if armor == 'plate' else LEATHER[0]
        border = (rise < 1.15) | edge
        return np.where(border, trim, np.where(rise < 3, OXBLOOD[1], out))

    rig.part(bone, where(shell, cut), lining)


def _face_and_hair(b, armor):
    # Taper below the cheekbones. The eyes and lips are painted in local
    # space so the cough, shout and idle all share the same features.
    def face(x, y, z, pose):
        front = z > 3.9
        ax = np.abs(x)
        out = np.where((z > 2.1) & (y > 59.4), SKIN[0], SKIN[1])
        ridge = front & (ax > 1.1) & (ax < 3.65)
        out = np.where(ridge & (y > 62.0) & (y < 64.7), WEATHERED[0], out)
        out = np.where(ridge & (y > 61.1) & (y < 62.02), WEATHERED[2], out)
        # Angled brows, light at the outside corner and a healed nick on
        # her left cheek. A shallow shadow sits under the cheekbones.
        eyes = ridge & (ax < 2.98) & (np.abs(y - 63.02 - 0.10 * (ax - 1)) < 0.49)
        brow = ridge & (np.abs(y - 64.03 - 0.25 * (ax - 1.0) - 0.035 * x) < 0.46)
        out = np.where(eyes, np.where(ax < 1.98, EYES[0], EYES[1]), out)
        out = np.where(brow, HAIR[1], out)
        scar = front & (y > 60.7) & (y < 63.2) & (np.abs(x - 2.52 + 0.39 * (y - 62)) < 0.41)
        out = np.where(scar, WEATHERED[1], out)
        opened = pose.get('mouth', 0)
        # A full voxel of coverage keeps the mouth visible through the idle bob.
        lips = front & (np.abs(x + 0.1) < 1.36) & (np.abs(y - 60.38 - x * 0.07 + opened * 0.22) < 0.44 + opened * 0.22)
        return np.where(lips, FACE_DARK[0] if opened else WEATHERED[1], out)

    b.part('chest', capsule((0, 54, 0), (0, 59, 0.9), 2.45, 2.12), SKIN[1])
    b.part('head', sections([(57.7, 1.62, 2.45, 2.03), (60, 3.30, 4.0, 1.48),
                             (62.1, 4.34, 4.87, 1.29), (63.2, 4.03, 4.49, 1.29), (65.5, 4.25, 4.66, 1.25),
                             (68.5, 2.62, 2.53, 1.25)]), face)
    b.part('head', capsule((0.08, 63.72, 5.54), (0.03, 61.82, 6.26), 0.51, 0.71), SKIN[0])

    # The low braided knot clears the helmet rim. An asymmetrical swept fringe
    # and loose strands frame the face even with the cough scarf pulled up.
    hair = speckled(HAIR, 405, 1, 4)
    crown = ellipsoid((0, 64.33, 0.47), (5.0, 5.73, 5.46))
    b.part('head', minus(crown, lambda x, y, z: (z > 1.32) & (y < 65.85 - x * 0.19)), hair)
    b.part('head', capsule((-2.15, 67.15, 4.3), (3.72, 65.1, 4.15), 1.48, 1.17), hair)
    b.part('head', capsule((-3.75, 65, 3.65), (-4.2, 60.9, 3.38), 1.09, 0.74), HAIR[1])
    b.part('head', capsule((3.86, 65.1, 3.8), (4.38, 59.1, 3.1), 1.24, 0.64), hair)
    b.part('head', ellipsoid((-4.55, 61.1, 1.86), (0.68, 0.91, 0.81)), GILT[0])
    b.part('head', ellipsoid((0, 61, -3.48), (3.9, 2.97, 2.37)), hair)
    b.part('head', ellipsoid((-1.4, 61.3, -5.0), (2.12, 1.14, 1.0)), OXBLOOD[1])
    b.part('head', capsule((-2.2, 61.0, -5.0), (-4.95, 57.4, -3.35), 1.32, 0.77), hair)
    b.part('head', ellipsoid((-3.9, 59.4, -4.25), (0.85, 0.76, 0.91)), GILT[0])
    if armor:
        def scarf(x, y, z, pose):
            fold = (y + x * 0.24 - z * 0.25) % 3.3
            return np.where(fold < 0.85, OXBLOOD[0], np.where(fold < 2.77, OXBLOOD[1], OXBLOOD[2]))

        # Plate's gorget holds the scarf below the jaw. Keep the higher
        # wind wrap on the other outfits.
        if armor == 'plate':
            b.part('head', sections([(56.2, 3.6, 3.5, 0.8), (57.6, 4.0, 4.1, 1.1),
                                     (58.5, 3.64, 3.72, 1.0)]), scarf)
        else:
            b.part('head', sections([(56.2, 3.6, 3.5, 0.8), (58.8, 4.25, 4.67, 1.34),
                                     (61.3, 4.5, 5.15, 1.53)]), scarf)
        b.part('chest', ellipsoid((0, 56.0, 0.7), (5.02, 2.53, 4.52)), scarf)
        b.part('chest', capsule((2.3, 55.8, -3.0), (6.2, 50.7, -3.5), 1.83, 1.05), scarf)


def _arms(b, armor, marked):
    for side, sign, arm in (('r', -1, R_ARM), ('l', 1, L_ARM)):
        shoulder, elbow, wrist = arm
        upper, lower = side + '_shoulder', side + '_elbow'
        b.rig.bone(upper, shoulder, 'chest')
        b.rig.bone(lower, elbow, upper)
        point, pitch = hand_socket(arm)
        b.rig.socket('glove_' + side, lower, point, pitch=pitch)
        # Taper into the joint instead of a cuff bulging out of a bare elbow.
        b.part(upper, capsule(shoulder, elbow, 2.14, 1.69), FLESH)
        b.part(lower, capsule(elbow, wrist, 1.87, 1.28), FLESH)
        hand = LEATHER[2] if armor and sign > 0 else SKIN[1]
        b.part(lower, ellipsoid(point, (1.51, 2.57, 1.67)), hand)
        b.part(lower, capsule((point[0] - sign, 31.7, 4), (point[0] - sign, 30.2, 4.72), 0.73), hand)
        if armor:
            metal = armor_material(armor)
            b.part(upper, capsule(shoulder, elbow, 2.64, 2.34), CANVAS)
            b.part(upper, capsule(shoulder, (sign * 9.25, 49.5, 0.1), 2.86, 2.95), metal)
            b.part(upper, where(ellipsoid((sign * 9.38, 48.8, 0.26), (3.21, 1.39, 3.12)),
                                lambda x, y, z: y > 48.31), LEATHER[2] if armor is True else BRASS[0])
            if sign < 0:
                b.part(lower, capsule(elbow, (-10.64, 41.5, 1.04), 2.62), LEATHER[1])
            else:
                b.part(lower, capsule(elbow, wrist, 2.45, 1.86), HIDE)
                b.part(lower, capsule((10.62, 39.3, 1.6), (10.61, 35, 2.25), 2.47, 2.22), metal)
                b.part(lower, ellipsoid((10.6, 34.3, 2.24), (2.3, 1.13, 2.32)), BRASS[1])

    if marked:
        def weave(x, y, z, pose):
            u = np.arctan2(z - 2.0, x + 10.7) * 2.55
            line = (np.abs((u + y * 0.71) % 3.1 - 1.55) < 0.48) | (np.abs((u - y * 0.71) % 3.1 - 1.55) < 0.48)
            return np.where(line, np.where(z > 2.0, MARK[1], MARK[0]), SKIN[1])

        b.part('r_elbow', capsule((-10.65, 38.8, 1.55), (-10.8, 34.2, 2.6), 1.96, 1.61), weave)


def _linen(x, y, z, pose):
    fold = (y + np.abs(x + 0.25) * 0.45) % 3.6
    out = np.where(fold < 0.7, LINEN[2], np.where(fold < 1.6, LINEN[1], LINEN[0]))
    edge = (np.abs(x) < 0.83) & (z > 3.55)
    return np.where(y < 44.86, OXBLOOD[0], np.where(edge, LINEN[0], out))


def add_wrap(rig, bone):
    # A continuous overlapping band under both straps. The inner vest stays
    # in the torso so small spring travel never uncovers the chest.
    support = ellipsoid((0, 48.26, 3.1), (6.17, 3.50, 2.19))
    curved = [ellipsoid((sx, 48.43, 3.75), (3.58, 3.61, 3.22)) for sx in (-3.03, 3.03)]
    rig.part(bone, union(support, *curved), _linen)


def _add_upper_parts(b, armor, marked):
    r = b.rig

    def vest(x, y, z, pose):
        cloth = ((y >= 43.9) & (y <= 50.6 + np.abs(x) * 0.31)) | ((y > 50) & (np.abs(np.abs(x) - 4.54) < 1.14))
        fabric = np.where(cloth, _linen(x, y, z, pose), FLESH(x, y, z, pose))
        return np.where(y < 38.9, OXBLOOD[0], fabric)

    # Bias the ribs rearward and bring the belt in under the rib cage. The
    # throat and trapezius bridge the neck to the sloping shoulder line.
    body = [(35.85, 6.66, 4.37, 0), (40.4, 4.97, 3.56, 0.06), (43, 5.44, 3.93, 0.07),
            (47.5, 6.83, 4.39, -0.07), (51, 8.18, 4.34, -0.16), (52.5, 8.87, 3.85, -0.2),
            (53.62, 8.21, 3.52, -0.1), (54.85, 5.05, 2.95, 0), (56.3, 2.42, 2.34, 0)]
    b.part('chest', sections(body), vest)
    if armor:
        mail = armor_material(armor)

        def cuirass(x, y, z, pose):
            ax = np.abs(x)
            face = z > 1.2
            front = ax < 2.5 + (y - 43) * 0.2
            edge = np.abs(ax - (2.5 + (y - 43) * 0.2)) < 0.65
            out = mail(x, y, z, pose)
            if armor is True:
                out = np.where(face & front, out, CANVAS(x, y, z, pose))
                out = np.where(face & edge, LEATHER[0], out)
            cinch = (y < 43.65) & ((np.abs(y - 40.1) < 0.85) | (np.abs(y - 42.6) < 0.7))
            out = np.where(cinch, LEATHER[2], out)
            out = np.where(cinch & face & (ax < 0.85), GILT[0], out)
            # A fitted shoulder-to-hip baldric, painted flush on both sides.
            strap = np.abs(x + (y - 46.7) * 0.69) < 1.04
            clasp = np.abs(y - 52) < 0.67
            return np.where(strap, np.where(clasp, GILT[0], LEATHER[1]), out)

        shell = sections(body, 0.72)
        front = ellipsoid((0, 48.3, 3.22), (6.85, 5.39, 4.16))
        b.part('chest', union(shell, front), cuirass)

    _arms(b, armor, marked)
    _face_and_hair(b, armor)
    r.socket('hand_r', 'r_elbow', (-11.0, 30.6, 3.4), yaw=180, pitch=30, roll=180)
    r.socket('hand_l', 'l_elbow', (13.4, 37.0, 1.8), yaw=90)
    r.socket('head', 'head', HEAD)
    r.socket('mark', 'r_elbow', (-10.7, 36.8, 3.6))
    r.socket('wrap', 'chest', WRAP_PIVOT)
    r.socket('back', 'chest', (0.0, 47.0, -4.7), yaw=180, roll=-25)


def wren_full(armor=False, marked=True):
    """Assembled rig for the standing scale and turnarounds."""
    b = Body()
    _add_lower_parts(b, armor)
    _add_upper_parts(b, armor, marked)
    if armor:
        for side in TAIL_PIVOTS:
            coat_panel(b.rig, side + '_coat', side, armor)
    else:
        add_wrap(b.rig, 'chest')
    return b


def wren_lower(armor=False):
    b = Body()
    _add_lower_parts(b, armor)
    b.rig.socket('waist', 'root', (0.0, WAIST_Y, 0.0))
    return b


def wren_upper(armor=False, marked=True):
    b = Body()
    _add_upper_parts(b, armor, marked)
    b.rig.socket('grip', 'root', (0.0, WAIST_Y, 0.0))
    return b


def write_costume(scale):
    from gear import write

    def attached(pivot):
        rig = Rig(scale)
        rig.bone('root', (0, 0, 0))
        rig.socket('grip', 'root', pivot)
        return rig

    wrap = attached(WRAP_PIVOT)
    add_wrap(wrap, 'root')
    write('WrenWrap', wrap)
    for suffix, armor in OUTFITS:
        if armor:
            for side, pivot in TAIL_PIVOTS.items():
                coat = attached(pivot)
                coat_panel(coat, 'root', side, armor)
                write('WarriorTail' + side.upper() + suffix, coat)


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


# One shared clock per direction. The right heel lands on frame 2, the
# left on 6, even in retreat. X is left, Z is forward in the hips' frame.
# Name -> (lateral weight, forward weight, frame duration in milliseconds).
GAITS = {
    'walk': (0, 1, WALK_FRAME_MS), 'run': (0, 1, RUN_FRAME_MS),
    'strafe_l': (1, 0, STRAFE_FRAME_MS), 'strafe_r': (-1, 0, STRAFE_FRAME_MS),
    'walk_back': (0, -1, BACK_FRAME_MS),
    'walk_fl': (0.71, 0.71, STRAFE_FRAME_MS), 'walk_fr': (-0.71, 0.71, STRAFE_FRAME_MS),
    'walk_bl': (0.71, -0.71, BACK_FRAME_MS), 'walk_br': (-0.71, -0.71, BACK_FRAME_MS),
}


def _plant(pose, side, across, forward, lift):
    """Solve the hip and knee against a sole target relative to the hip.
    The rest knee is 0.4 units ahead of the straight line from y=34 to 0.
    Abduct the entire bend plane before taking the two sagittal angles.
    """
    down = 34.0 + pose['offset'][1] - lift
    vertical = math.hypot(down, across)
    reach = math.hypot(vertical, forward)
    thigh, shin = math.hypot(16, 0.4), math.hypot(18, 0.4)
    cosine = (reach**2 - thigh**2 - shin**2) / (2 * thigh * shin)
    bend = math.acos(max(-1, min(1, cosine)))
    lead = math.atan2(shin * math.sin(bend), thigh + shin * math.cos(bend))
    pitch = math.atan2(0.4, 16) - lead - math.atan2(forward, vertical)
    knee = bend - math.atan2(0.4, 16) - math.atan2(0.4, 18)
    pose[side + '_hip'] = (math.degrees(pitch), 0, math.degrees(math.atan2(across, down)))
    pose[side + '_knee'] = (math.degrees(knee), 0, 0)


def _gait_legs(angle, lateral, forward, run):
    stride, transfer = math.sin(angle), math.cos(angle)
    # Sway toward the stance leg as the other knee passes. For side steps
    # open the stance on the lead foot and collect on the other, never cross.
    sway = (0.65 if run else 1.12) * transfer
    travel = 15.0 if run else (10.5 if forward > 0 else 8.5)
    spread = 6.8 * abs(lateral)
    drop = 0.65 + 0.95 * abs(lateral) + (3.0 if run else 1.25) * stride**2
    pose = {'offset': (sway, -drop, 0)}
    for side, sign in (('r', -1), ('l', 1)):
        swing = max(0, -sign * transfer)
        lift = swing**1.5 * (7.4 if run else 4.2)
        across = sign * spread - stride * sign * lateral * 6.8 - sway
        advance = -sign * stride * forward * travel
        # Trailing heel pushes off first. Leave room for the toe of the
        # unarticulated voxel boot as the shin angles back.
        toe = max(0, -advance / travel) * 0.95
        _plant(pose, side, across, advance, lift + toe)
    return pose


def _gait_torso(angle, lateral, forward, run):
    stride, transfer = math.sin(angle), math.cos(angle)
    # Shoulder counter-rotation and relaxed wrists lag behind the hips.
    # Head compensates for the lean, keeping the sight line steady.
    swing = (25 if run else 15) * forward * math.sin(angle - 0.18)
    guard = 7 * abs(lateral) + 6 * max(0, -forward)
    twist = (7 if run else 5) * stride * forward + lateral * 6
    lean = 2.8 * transfer - 6 * lateral
    pitch = (8 if run else 3) * forward - 2 + 1.1 * math.cos(2 * angle)
    elbow = (36 if run else 14) + guard
    return {
        'chest': (pitch, twist, lean),
        'head': (-0.7 * pitch, -0.78 * twist, -0.7 * lean),
        'r_shoulder': (swing - guard, 0, -3 - 5 * abs(lateral)),
        'l_shoulder': (-swing - guard, 0, 3 + 5 * abs(lateral)),
        'r_elbow': (-elbow + 5 * transfer, 0, 0),
        'l_elbow': (-elbow - 5 * transfer, 0, 0),
    }


def _gait_clips(upper):
    animate = _gait_torso if upper else _gait_legs
    for name, (lateral, forward, ms) in GAITS.items():
        frames = [(animate(k * math.pi / 4, lateral, forward, name == 'run'), ms) for k in range(8)]
        yield name, True, frames
    # Catch the impact, recoil, then hold a staggered stance against the
    # obstruction. No footsteps while pushing against a wall.
    brace = []
    for drop, pitch, reach, ms in [(1.4, 5, 16, 55), (3.1, -6, 32, 85), (1.8, 3, 25, 100)]:
        if upper:
            pose = {'chest': (pitch, 7, -3), 'head': (-pitch, -6, 2),
                    'l_shoulder': (-reach, 0, 10), 'l_elbow': (-52, 0, 0),
                    'r_shoulder': (6, 0, -6), 'r_elbow': (-24, 0, 0)}
        else:
            pose = {'offset': (0.5, -drop, 0)}
            _plant(pose, 'r', -2.5, -7, 0.8)
            _plant(pose, 'l', 1.5, 5, 0)
        brace.append((pose, ms))
    yield 'brace', False, brace


def lower_clips():
    idle = []
    for shift in (0.7, 1.0, 0.8, 0.4):
        pose = {'offset': (shift, -0.3, 0)}
        _plant(pose, 'r', -shift, 3.5, 0)
        _plant(pose, 'l', -shift, -1.5, 0.15)
        idle.append((pose, 500))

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
        *_gait_clips(False),
        ('turn_l', False, turn_l),
        ('turn_r', False, turn_r),
        ('turn_180', False, turn_180),
        ('pain', False, pain),
    ]
    return [(name, looping, [(_add_coat_follow(p), ms) for p, ms in frames]) for name, looping, frames in out]


def lower_calls(clips):
    calls = {}
    for name, _, frames in clips:
        if name in GAITS:
            calls[name] = {2: ['footstep'], 6: ['footstep']}
        elif name in ('turn_l', 'turn_r'):
            calls[name] = {2: ['footstep']}
        elif name == 'turn_180':
            calls[name] = {1: ['footstep'], 3: ['footstep']}
    return calls


def upper_clips():
    idle = [
        ({'chest': (-3, -4, 1), 'head': (2, 4, -1), 'l_elbow': (-8, 0, 0)}, 500),
        ({'chest': (-4, -5, 2), 'head': (3, 5, -2), 'l_elbow': (-10, 0, 0)}, 500),
        ({'chest': (-2, -3, 1), 'head': (3, 10, -1), 'l_elbow': (-9, 0, 0)}, 500),
        ({'chest': (-1, 0, 0), 'head': (1, 4, 0), 'l_elbow': (-6, 0, 0)}, 500),
        # The Grey Cough: doubled forward, gloved hand to scarf.
        ({'chest': (14, 0, 0), 'head': (12, 0, 0), 'l_shoulder': (-55, 0, 14), 'l_elbow': (-80, 0, 0)}, 160),
        ({'chest': (18, 0, 0), 'head': (16, 0, 0), 'l_shoulder': (-60, 0, 16), 'l_elbow': (-85, 0, 0)}, 160),
        ({'chest': (10, 0, 0), 'head': (8, 0, 0), 'l_shoulder': (-40, 0, 10), 'l_elbow': (-60, 0, 0)}, 220),
        ({'chest': (2, 0, 0)}, 500),
    ]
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
    out = [
        ('idle', True, idle),
        *_gait_clips(True),
        ('turn_l', False, turn_l),
        ('turn_r', False, turn_r),
        ('turn_180', False, turn_180),
        *wren_actions.clips(),
        ('pain', False, pain),
    ]
    pitch = {'r': hand_socket(R_ARM)[1], 'l': hand_socket(L_ARM)[1]}
    return [(name, looping, [(wren_actions.articulate(name, _with_hunch(p), pitch), ms)
                            for p, ms in frames]) for name, looping, frames in out]


SWING_CALLS = {0: ['swing_start'], 2: ['swing_whoosh']}


def upper_calls(clips):
    calls = {}
    for name, _, frames in clips:
        if name in wren_actions.SWINGS:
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

    lower_rigs = {}
    for suffix, armor in OUTFITS:
        rig = wren_lower(armor=armor).rig
        rig.scale = scale
        lower_rigs[f'WarriorLower{suffix}'] = rig

    upper_rigs = {}
    for suffix, armor in OUTFITS:
        for marked_suffix, marked in (('', True), ('Unmarked', False)):
            rig = wren_upper(armor=armor, marked=marked).rig
            rig.scale = scale
            upper_rigs[f'WarriorUpper{suffix}{marked_suffix}'] = rig

    l_clips = lower_clips()
    u_clips = upper_clips()
    import act1
    from wren_limbs import split_limbs
    write_costume(scale)
    split_limbs(lower_rigs, upper_rigs)
    build_variants(lower_rigs, l_clips, (64, 96, 72), args.preview, lower_calls(l_clips), trim_bottom=False)
    # The Tithe-mark lives on the detached forearm. Keep both torso file
    # names for the wardrobe, without rendering every pose twice.
    trunks = {key: rig for key, rig in upper_rigs.items() if not key.endswith('Unmarked')}
    build_variants(trunks, u_clips, (64, 96, 72), args.preview, upper_calls(u_clips), trim_bottom=True)
    for key in trunks:
        shutil.copyfile(act1.ASSETS / (key + '.qvox'), act1.ASSETS / (key + 'Unmarked.qvox'))
        if args.preview:
            shutil.copyfile(act1.PREVIEW / (key + '.png'), act1.PREVIEW / (key + 'Unmarked.png'))


if __name__ == '__main__':
    main()
