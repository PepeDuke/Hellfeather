"""Wren's upper-body actions. The lower rig continues its own contact cycle.

The opening three delays are gameplay timing. All primary weapon attacks hit
at 215 ms, cleave at 220 ms. Only the simulator decides if a blow connected.
"""

import math

from figure import engine_angles, engine_rotation, rotation


PRIMARY = (72, 95, 48, 48, 80, 85, 70)
SWINGS = ('attack', 'sword', 'crush', 'jab', 'wand', 'shoot', 'cleave', 'cleave_finish')
LOW = (8, 0, 5, 14)
READY = (19, 0, 9, 49)


def pose(chest, right, left, weapon=None, *, head=None, shield=None, mouth=0):
    """Chest and head use bone Euler angles. Arms use lift, yaw, outward flare,
    elbow flexion. Counter-rotate the default gaze toward the target.
    Weapons use absolute yaw, pitch, roll in the rig's aiming space. A wrist
    can turn the edge or cant the bow without twisting the whole forearm.
    """
    pitch, yaw, roll = chest
    p = {'chest': chest, 'head': head or (-pitch * .66, -yaw * .8, -roll * .7)}
    for side, sign, arm in (('r', -1, right), ('l', 1, left)):
        lift, turn, flare, bend = arm
        p[side + '_shoulder'] = (-lift, turn, sign * flare)
        p[side + '_elbow'] = (-bend, 0, 0)
    if weapon is not None:
        p['socket_hand_r'] = weapon
    if shield is not None:
        p['socket_hand_l'] = shield
    if mouth:
        p['mouth'] = mouth
    return p


def articulate(clip, p, glove_pitch):
    """Align the hand and glove together around their shared centre. Grip
    slant is different for a straight stave and a forward-pointed blade.
    The wrist can only absorb a small part of an oblique weapon angle.
    """
    for side in ('r', 'l'):
        shoulder = p.get(side + '_shoulder', (0, 0, 0))
        elbow = p.get(side + '_elbow', (0, 0, 0))
        lift, yaw, flare = shoulder
        # Reserve eight degrees for the elbow already bent in the rest rig.
        if not (-148 <= lift <= 44 and abs(yaw) <= 75 and abs(flare) <= 75
                and -132 <= elbow[0] <= 0 and elbow[1:] == (0, 0)):
            raise ValueError(f'{clip}: {side} arm outside its limits: {shoulder}, {elbow}')
        grip = p.get('socket_hand_' + side)
        if grip is None or clip == 'jab':
            continue
        arm = rotation(*p['chest']) @ rotation(*shoulder) @ rotation(*elbow)
        palm = arm @ rotation(glove_pitch[side])
        # Suppress axial spin as the shaft falls in line with the forearm.
        x, y, z = palm.T @ engine_rotation(*grip)[:, 1]
        twist = math.degrees(math.atan2(x, z)) * min(1.0, math.hypot(x, z) ** 2 * 1.8)
        upright = clip.removesuffix('_finish') in ('shoot', 'pierce', 'multishot', 'volley', 'shield')
        flex = math.degrees(math.asin(max(-1, min(1, -y)))) - (0 if upright else 52)
        twist = max(-58, min(58, twist))
        flex = max(-23, min(23, flex))
        p['socket_glove_' + side] = engine_angles(palm @ engine_rotation(twist, flex, 0))
    return p


def melee():
    # The axe rolls over the shoulder, the sword crosses the body, the mace
    # falls almost vertically. The left arm counters the different inertias.
    axe = [
        pose((3, -9, 2), (36, -4, 9, 44), READY, (-8, 38, 0)),
        pose((-6, -21, 6), (98, 3, 10, 55), (35, 0, 14, 34), (-14, -17, 10)),
        pose((-9, -15, 5), (123, 8, 8, 25), (29, 0, 16, 29), (-11, -34, 8)),
        pose((16, 12, -4), (77, 9, 2, 5), (-6, 0, 8, 28), (5, 92, -3)),
        pose((20, 20, -7), (40, 22, 4, 3), (-21, 0, 10, 20), (17, 124, -9)),
        pose((11, 11, -4), (24, 10, 2, 16), LOW, (9, 117, 0)),
        pose((3, 2, 0), LOW, LOW),
    ]
    blade = [
        pose((2, -15, 5), (38, -20, 12, 35), READY, (-35, 42, 18)),
        pose((-4, -26, 6), (74, -37, 16, 34), READY, (-52, 18, 45)),
        pose((0, -13, 5), (90, -14, 8, 17), READY, (-32, 54, 29)),
        pose((8, 18, -6), (84, 5, 1, 4), (-11, 0, 15, 14), (3, 82, -4)),
        pose((10, 26, -8), (69, 34, 5, 9), (-28, 0, 13, 12), (53, 109, -22)),
        pose((6, 16, -3), (36, 24, 4, 32), LOW, (31, 77, -10)),
        pose((2, 6, 0), LOW, LOW),
    ]
    mace = [
        pose((7, -13, 3), (29, -7, 17, 65), READY, (-17, 38, 22)),
        pose((-8, -16, 3), (111, 8, 8, 46), (52, -5, 8, 28), (-6, -35, 5)),
        pose((-13, -9, 1), (139, 14, 6, 19), (52, 0, 10, 23), (0, -53, 4)),
        pose((17, 15, -3), (86, 4, 2, 2), (-15, 0, 14, 12), (0, 89, 0)),
        pose((26, 19, -4), (52, 7, 3, 2), (-25, 0, 17, 13), (0, 133, 0)),
        pose((18, 14, -2), (30, 2, 8, 8), LOW, (2, 127, 3)),
        pose((7, 4, 0), LOW, LOW),
    ]
    wand = [
        pose((0, 5, 3), (43, 19, 4, 62), READY, (20, 9, -21)),
        pose((-6, -12, 7), (55, -10, 9, 73), READY, (-18, 6, 28)),
        pose((-3, -10, 5), (80, 6, 8, 42), READY, (-6, 33, 14)),
        pose((8, 17, -3), (85, 6, 2, 6), (-9, 0, 13, 24), (1, 81, -6)),
        pose((5, 11, -2), (68, 0, 2, 33), LOW, (0, 41, 5)),
        pose((1, 7, 0), (32, -4, 3, 38), LOW, (-4, 60, 9)),
        pose((0, 0, 0), LOW, LOW),
    ]
    guard = (31, -15, 8, 95)
    jab = [
        pose((4, -9, 2), READY, guard),
        pose((2, -17, 6), (2, 12, 14, 105), guard),
        pose((6, 3, 2), (47, 21, 12, 59), guard),
        pose((12, 23, -5), (90, 2, 0, 1), (6, -10, 6, 87), (0, 0, 0)),
        pose((7, 13, -2), (53, 8, 7, 67), guard),
        pose((4, 0, 0), (26, 10, 7, 80), guard),
        pose((1, 0, 0), LOW, LOW),
    ]
    return {'attack': axe, 'sword': blade, 'crush': mace, 'wand': wand, 'jab': jab}


def archery():
    # Main hand holds the stave. The left reaches across to nock, draws to
    # the cheek, then slips back past the ear. Hunt skills release instantly
    # in combat so start those clips at release, never wind up after firing.
    def draw(lift=0, cant=0):
        return pose((-4 - lift * .45, 28, -3), (90 + lift * .5, -4, 7, 7),
                    (55, -46, 49, 98), (0, -lift, cant), head=(-lift * .7, -25, 2))

    def loose(lift=0, cant=0):
        return pose((-6 - lift * .45, 32, -5), (86 + lift * .43, -9, 7, 6),
                    (51 - lift * .4, -28 - lift * .4, 44, 114 + lift * .31), (0, -lift, cant), head=(-lift * .7, -28, 3))

    def follow(lift=0, cant=0):
        return pose((-4 - lift * .45, 28, -4), (83 + lift * .43, -5, 12, 8),
                    (39 - lift * .3, 9 - lift * .5, 35, 131), (0, 6 - lift, cant), head=(-lift * .7, -24, 2))

    carry = pose((0, 5, 0), (14, 3, 8, 16), LOW, (0, 117, 4))
    lower = pose((1, 14, -2), (42, -4, 7, 24), READY, (0, 36, 11))
    nock = pose((4, 4, -3), (40, 21, 12, 43), (34, -56, 20, 54), (0, 9, 18))
    pull = pose((0, 16, -4), (68, 5, 5, 22), (30, -64, 27, 92), (0, 3, 9))
    return {
        'shoot': list(zip([nock, pull, draw(), loose(), follow(), lower, carry], PRIMARY)),
        # Hunt finishers release instantly. Drive the stave down through the
        # line on the lance, turn the whole bow over for the wider fan.
        'pierce_finish': [(loose(-6, -21), 40), (follow(13, -32), 82),
                          (follow(4, -26), 68), (follow(-16, -14), 72),
                          (lower, 71), (carry, 55)],
        'multishot_finish': [(loose(4, 82), 40), (follow(12, 89), 70),
                             (follow(-7, 76), 64), (follow(-12, 52), 80),
                             (lower, 70), (carry, 55)],
        'pierce': [(loose(-3, -9), 70), (follow(-5, -12), 105), (draw(-4, -6), 48),
                   (lower, 55), (carry, 55)],
        'multishot': [(loose(1, 62), 60), (follow(-3, 72), 72), (follow(-6, 44), 88),
                      (lower, 76), (carry, 68)],
        'volley': [(loose(51, 8), 90), (follow(56, 9), 110), (follow(39, 12), 92),
                   (follow(14, 15), 75), (lower, 78), (carry, 64)],
    }


def abilities():
    settle = (pose((1, 0, 0), LOW, LOW), 65)
    # Right-hand load, 120ms of aim tracking, then snap through to match
    # FireballCastTimer. The Tithe lattice stays visible on her casting arm.
    fireball = [
        (pose((4, -13, 3), (22, -9, 11, 80), (54, -10, 9, 20), (-12, 9, 9)), 55),
        (pose((-3, -23, 6), (13, -2, 19, 103), (64, 5, 15, 14), (-9, -8, 16)), 65),
        (pose((11, 18, -4), (89, 6, 1, 3), (-8, 0, 15, 32), (0, 75, -4)), 67),
        (pose((5, 15, -3), (80, 5, 4, 24), (-14, 0, 12, 29), (3, 52, 3)), 69),
        (pose((2, 6, -1), READY, LOW, (3, 63, 4)), 64), settle,
    ]
    # Brace behind a vertical shield. Its grip is at the forearm, so keep
    # the face square to the incoming blow through the whole plant.
    shield = [
        (pose((6, -9, 4), READY, (47, -20, 8, 49), shield=(36, -6, -9)), 60),
        (pose((9, -20, 4), (-8, 0, 7, 45), (67, -10, 8, 47), shield=(3, -3, -4)), 90),
        (pose((14, -22, 4), (-12, 0, 12, 40), (74, -12, 10, 34), shield=(0, -5, 0)), 165),
        (pose((9, -16, 3), READY, (60, -8, 12, 38), shield=(8, -7, 0)), 90),
        (pose((4, -7, 1), LOW, READY, shield=(49, -12, 3)), 90), settle,
    ]
    thrust = [
        (pose((5, -12, 4), (16, -3, 13, 85), READY, (-5, 61, 8)), 60),
        (pose((19, 15, -3), (99, 10, 2, 5), (-26, 0, 17, 27), (0, 86, 0)), 95),
        (pose((22, 18, -3), (102, 6, 0, 1), (-32, 0, 20, 13), (0, 89, 0)), 140),
        (pose((11, 8, -2), (54, 7, 4, 36), LOW, (5, 70, 5)), 85),
        (pose((3, 0, 0), LOW, LOW), 70),
    ]
    dash = [
        (pose((15, -13, 4), (-11, 0, 9, 43), (38, -12, 9, 71)), 37),
        (pose((30, -15, 7), (-35, 0, 12, 15), (54, -8, 15, 63)), 69),
        (pose((26, -9, 5), (-36, 0, 9, 13), (32, -8, 12, 76)), 63),
        (pose((12, 8, -4), READY, (-7, 0, 9, 30)), 52), settle,
    ]
    # One arm makes a high perch, the other marks the landing point.
    call = [
        (pose((6, 8, 2), READY, (43, 5, 13, 49), head=(-9, 18, 6)), 68),
        (pose((-6, 13, 3), LOW, (85, 28, 16, 24), head=(-15, 22, 3), mouth=1), 93),
        (pose((-10, 15, 6), LOW, (114, 41, 6, 15), head=(-19, 26, 2), mouth=2), 174),
        (pose((-4, 11, 4), LOW, (88, 39, 13, 13), head=(-13, 21, 1)), 104),
        (pose((2, 4, 0), LOW, READY), 82), settle,
    ]
    strike = [
        (pose((-4, -11, 6), (119, -15, 12, 23), READY, (-14, -8, 13)), 62),
        (pose((5, 11, -2), (93, 14, 3, 4), LOW, (3, 57, 6)), 48),
        (pose((13, 21, -6), (62, 7, 3, 3), (-13, 0, 9, 21), (2, 107, -5)), 137),
        (pose((7, 12, -4), (41, 5, 4, 17), LOW), 71), settle,
    ]
    feed = [
        (pose((6, -5, -2), READY, (40, -26, 10, 70)), 75),
        (pose((14, -19, 3), (4, 0, 8, 41), (47, -11, 3, 15)), 72),
        (pose((17, -8, 6), LOW, (61, 24, 7, 9)), 99),
        (pose((8, 10, 4), LOW, (71, 52, 13, 13)), 110),
        (pose((5, 4, 1), LOW, READY), 85), settle,
    ]
    afterburn = [
        (pose((11, 5, -3), (26, 28, 2, 88), (22, -27, 8, 73), head=(12, -12, 1)), 87),
        (pose((-4, -9, 3), (76, 8, 6, 69), (42, -5, 10, 49), head=(-11, -12, 3)), 90),
        (pose((-12, -14, 8), (139, -2, 7, 22), (-8, 0, 13, 12), (0, -15, 12),
              head=(-17, -9, 4)), 178),
        (pose((-6, -11, 6), (97, -21, 12, 38), LOW, (-14, 4, 18)), 99),
        (pose((0, -5, 2), READY, LOW), 92), settle,
    ]
    # Sweep through the same half-circle as CleaveArcInto. Contact remains
    # at frame three, with the sockets passing through the forward plane.
    cleave = [
        (pose((4, -11, 3), (36, -22, 13, 51), READY, (-43, 41, 18)), 70),
        (pose((-2, -26, 7), (73, -55, 9, 17), READY, (-92, 48, 23)), 110),
        (pose((1, -14, 5), (79, -31, 5, 15), READY, (-60, 68, 11)), 40),
        (pose((6, 12, -4), (86, 13, 1, 2), (-8, 0, 9, 23), (0, 84, -2)), 45),
        (pose((9, 26, -6), (81, 31, 2, 4), (-24, 0, 11, 18), (44, 91, -6)), 60),
        (pose((11, 31, -8), (67, 45, 4, 12), (-32, 0, 16, 13), (83, 106, -8)), 90),
        (pose((7, 17, -4), (39, 19, 3, 21), LOW, (39, 111, -3)), 85),
        (pose((3, 2, 0), LOW, LOW), 70),
    ]
    shout = [
        (pose((13, 4, 3), (21, 14, 3, 73), (28, -11, 3, 69), head=(11, -3, -2)), 110),
        (pose((-7, 1, 1), (12, -7, 41, 68), (14, 12, 49, 51), head=(-8, 0, 0), mouth=1), 90),
        (pose((-14, -5, -4), (18, 0, 63, 51), (13, 0, 58, 60), head=(-16, 6, 3), mouth=2), 145),
        (pose((-12, -2, -2), (25, 0, 61, 43), (16, 0, 55, 57), head=(-13, 3, 2), mouth=2), 115),
        (pose((-5, 3, 1), (14, 0, 39, 34), (11, 0, 33, 39), head=(-6, -2, 0), mouth=1), 120),
        (pose((2, 0, 1), LOW, LOW), 110),
    ]
    # Raise the dead by hauling upwards against an invisible weight.
    summon = [
        (pose((24, -11, 4), (47, 21, 3, 12), (31, -9, 4, 21), head=(10, 7, -4)), 95),
        (pose((11, -7, 1), (52, 16, 5, 51), (43, -13, 5, 49), head=(6, 5, 1)), 110),
        (pose((-6, 6, 0), (93, 1, 6, 41), (77, 9, 8, 53), head=(-7, -3, 1)), 70),
        (pose((-13, 9, -4), (131, -12, 8, 19), (119, 12, 12, 15), head=(-16, -5, 3)), 150),
        (pose((-5, 6, -2), (69, -11, 8, 39), (63, 13, 13, 27)), 110),
        (pose((1, 0, 0), LOW, LOW), 85),
    ]
    wave = [
        (pose((16, -4, 2), (31, 27, 4, 57), (17, -22, 4, 68), head=(9, 3, 0)), 90),
        (pose((11, -6, 3), (67, -11, 5, 24), (63, 17, 7, 36)), 60),
        (pose((8, 3, -1), (79, -53, 7, 12), (76, 52, 3, 19)), 65),
        (pose((5, 7, -3), (79, -69, 4, 4), (74, 65, 5, 4)), 140),
        (pose((5, 3, -2), (49, -42, 9, 18), (43, 41, 8, 25)), 100),
        (pose((1, 0, 0), LOW, LOW), 80),
    ]
    return {'cleave': cleave, 'shout': shout, 'summon': summon, 'wave': wave,
            'cast': fireball, 'thrust': thrust, 'shield': shield, 'dash': dash,
            'call_crows': call, 'crow_strike': strike, 'feed': feed, 'afterburn': afterburn}


def finishers():
    # Keep cleave contact at frame 3 / 220ms and fireball release at 120ms.
    # The legs remain available to the locomotion and contact solvers.
    rest = (pose((1, 0, 0), LOW, LOW), 65)
    return {
        # Coil low, cut upward across the chest and swing the weight back.
        'cleave_finish': [
            (pose((8, -15, 5), (32, -31, 16, 41), READY, (-55, 60, 33)), 69),
            (pose((15, -32, 9), (40, -59, 22, 16), (39, -14, 8, 41), (-100, 91, 61)), 104),
            (pose((8, -22, 5), (63, -49, 11, 12), READY, (-75, 96, 36)), 47),
            (pose((2, 14, -5), (87, 11, 1, 3), (-21, 0, 14, 11), (0, 76, -8)), 50),
            (pose((-9, 31, -8), (108, 40, 4, 15), (-32, 0, 20, 6), (81, 52, -47)), 72),
            (pose((-5, 23, -6), (104, 13, 9, 49), LOW, (52, 27, -31)), 80),
            (pose((5, 11, -2), (54, 2, 7, 39), LOW, (19, 62, -6)), 68), rest],
        # Spear lunge followed by a downward ground strike.
        'thrust_finish': [
            (pose((2, -16, 5), (12, -9, 10, 106), READY, (-7, 61, 0)), 42),
            (pose((19, 14, -4), (99, 10, 1, 2), (-32, 0, 24, 11), (0, 89, 0)), 87),
            (pose((-3, 10, -2), (127, -2, 7, 22), LOW, (-9, 16, 0)), 83),
            (pose((27, 21, -6), (55, 4, 3, 1), (-37, 0, 15, 13), (0, 132, 0)), 123),
            (pose((12, 11, -4), (33, 2, 5, 27), LOW, (0, 103, 1)), 90), rest],
        # Draw two sparks apart, then clap both hands forward.
        'cast_finish': [
            (pose((-6, -6, 4), (56, -32, 22, 56), (45, 37, 19, 62), (-42, 16, 18)), 50),
            (pose((-11, -11, 6), (72, -58, 15, 27), (70, 56, 13, 31), (-66, 27, 31)), 70),
            (pose((14, 5, -2), (93, 13, 2, 4), (91, -9, 4, 5), (0, 74, 3)), 80),
            (pose((8, 7, -3), (82, -1, 5, 16), (77, 3, 8, 24), (-8, 56, 4)), 94),
            (pose((4, 2, -1), READY, READY), 85), rest],
        # Lift the wave, then drive it out from the ground on the second beat.
        'wave_finish': [
            (pose((-4, -5, 2), (98, -19, 14, 21), (94, 24, 12, 25)), 65),
            (pose((-12, 1, -3), (136, -40, 12, 16), (129, 44, 13, 15)), 111),
            (pose((4, 9, -4), (86, -51, 10, 7), (85, 59, 11, 4)), 72),
            (pose((22, 3, -1), (12, -37, 27, 3), (8, 46, 29, 4)), 109),
            (pose((9, 0, 0), LOW, LOW), 80), rest],
        # Crossed talons, then arms open like a pair of wings.
        'crow_strike_finish': [
            (pose((-8, -14, 8), (118, 18, 8, 24), (94, -21, 14, 26), (14, -6, 19)), 60),
            (pose((12, 16, -4), (61, 22, 2, 6), (57, -22, 7, 11), (8, 107, -9)), 52),
            (pose((4, 10, -7), (74, -49, 16, 8), (66, 60, 13, 10), (-45, 86, 21)), 95),
            (pose((-6, 4, -3), (93, -64, 21, 19), (86, 68, 23, 24), (-67, 41, 43)), 98),
            (pose((2, 0, 0), (37, -16, 15, 28), (32, 19, 16, 24)), 91), rest],
    }


def clips():
    frames = {name: list(zip(keys, PRIMARY)) for name, keys in melee().items()}
    frames.update(archery())
    frames.update(abilities())
    frames.update(finishers())
    return [(name, False, keys) for name, keys in frames.items()]
