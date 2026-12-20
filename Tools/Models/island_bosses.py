"""Original island guardians, authored facing +Z with figure.py's jointed rigs.

    python Tools/Models/island_bosses.py [Solwarden Kilnmaw Mirebloom Brassclaw Thornhart]

StrikeFrame 3 lands after 270 ms of wind-up. The Height in EnemyData is the
trimmed box height (second dimension printed by build_variants).
"""
import argparse
from math import cos, sin, tau

import numpy as np

from figure import build_variants, capsule, ellipsoid, where
from island_wear import SeasonedRig, mottled
from kit import color, glow_color


def palette(name, shades, glow=False):
    return color(name, *(tuple(bytes.fromhex(value)) for value in shades.split()), glow=glow)


METAL = palette("sundial", "272221 47372e 785d43 a08460 c6aa7c e0c896 f7e9c2")
BRONZE = palette("verdigris", "161d21 293234 43514d 62756b 909f8e c2c7af")
LIGHT = palette("sunlight", "874221 c77837 f3b857 ffdc8f fff5d3")
LIGHT_GLOW = palette("sunlight glow", "f3b857 ffdc8f fff5d3", glow=True)
BASALT = palette("slag", "161617 2d2b2c 4d4947 686462 92867a baa997")
HEAT = palette("furnace", "482222 733026 9b4230 cd602e ee9943 ffda89")
HEAT_GLOW = palette("furnace glow", "ffda89", glow=True)
IVORY = palette("carved horn", "504239 846e5c b8a386 d9cbaa f1ead5")
LEAF = palette("fen leaves", "1d2321 364032 52614a 77825e a5a775 d9d399")
BLOOM = palette("lotus", "22181b 49292e 783c41 995458 b9756d d8a397 e5ceb8")
TAR = palette("wreck", "16191b 2d3336 4c5758 708081 9da8a8 c5cbc1")
RUST = palette("red shell", "381e1d 643a30 87513c ac6b4d c98e67 e6ae81")
BARK = palette("ancient yew", "221d1c 372e27 514338 705844 907456 b79f79")
SPIRIT = palette("ghostlight", "263f3e 3d625a 6b9b83 b4d5b9 e5f4d9")
SPIRIT_GLOW = palette("ghostlight glow", "b4d5b9 e5f4d9", glow=True)


class Guardian(SeasonedRig):
    def orb(self, bone, at, radius, paint):
        self.part(bone, ellipsoid(at, (radius,) * 3 if np.isscalar(radius) else radius), paint)

    def bar(self, bone, a, b, r, paint, tip=None):
        self.part(bone, capsule(a, b, r, tip), paint)

    def arc(self, bone, points, radii, paints):
        for i, (a, b) in enumerate(zip(points, points[1:])):
            self.bar(bone, a, b, radii[i], paints[i], radii[i+1])

    def ring(self, bone, at, radius, tube, paint, horizontal=False):
        def shape(x, y, z):
            x, y, z = x-at[0], y-at[1], z-at[2]
            if horizontal:
                y, z = z, y
            return (np.hypot(x, y) - radius)**2 + z*z <= tube*tube
        extent = radius + tube
        margin = np.array((extent, tube, extent) if horizontal else (extent, extent, tube))
        shape.box = np.array(at) - margin, np.array(at) + margin
        self.part(bone, shape, paint)


def motion(pose):
    def cycle(walk):
        return [(pose(tau*i/6, walk), 105 if walk else 220) for i in range(6)]

    return [
        ("idle", True, cycle(False)), ("walk", True, cycle(True)),
        ("attack", False, [(pose(wind=0.28), 95), (pose(wind=0.74), 95),
                           (pose(wind=1), 80), (pose(strike=1), 70),
                           (pose(strike=0.90), 85), (pose(strike=0.45), 150), (pose(), 225)]),
        ("hit", False, [(pose(hit=1), 80), (pose(hit=0.35), 120)]),
        ("death", False, [(pose(hit=1), 95), (pose(fall=0.22), 110), (pose(fall=0.58), 110),
                          (pose(fall=0.92), 120), (pose(fall=1), 565)])]


def solwarden():
    """A battered astrolabe. The old brass is patched with much younger iron."""
    r = Guardian(0.84)
    gilt = mottled([METAL[2], METAL[3], METAL[4], METAL[5]], 22, 3.2)
    brass = mottled([BRONZE[2], METAL[2], METAL[3], METAL[4]], 31, 4)
    oxide = mottled([BRONZE[1], BRONZE[2], BRONZE[3], METAL[2]], 64, 3)
    iron = mottled(TAR[1:5], 45, 2.5)
    cloth = mottled([BLOOM[0], BLOOM[1], BLOOM[2], RUST[2]], 16, 3)
    r.bone("torso", (0, 20, 0))
    r.bone("dial", (0, 45, -8), "torso")
    r.bone("moon", (0, 45, -8), "torso")
    r.bone("eye", (0, 43, 3), "torso")
    r.ring("dial", (0, 45, -8), 25, 2.65, brass)
    r.ring("dial", (0, 45, -6.6), 25.7, 1, METAL[4])
    r.ring("dial", (0, 45, -6), 23.8, 0.94, oxide)
    r.ring("moon", (0, 45, -8), 20.5, 1.15, BRONZE[3])
    for i in range(12):
        angle = tau*i/12
        def radial(length, z=-8):
            return length*cos(angle), 45+length*sin(angle), z
        # Two snapped teeth, one missing completely. Stubs retain the broken core.
        tip = {1: 27, 2: 37, 4: 29, 8: 31}.get(i, 36 if i % 2 == 0 else 31)
        if i != 5:
            r.bar("dial", radial(25), radial(tip), 3.2, gilt, 1.7 if i in (1, 4, 8) else 0.7)
            r.bar("dial", radial(25, -5.8), radial(tip-1, -6.6), 1.3, METAL[5], 0.6)
        r.orb("dial", radial(24, -6), 1.95, TAR[1])
        r.orb("dial", radial(24, -4.8), 1.3, METAL[4] if i != 5 else TAR[2])
        r.orb("moon", radial(20.5), 1.75, METAL[4])
    r.chip("dial", (-22, 57, -6.6), (3.4, 4.1, 4.3), METAL[0], METAL[5])
    # A bent iron splice holds the broken west arc together.
    r.arc("dial", [(-18, 63, -6), (-23, 58, -4.7), (-25, 51, -5)],
          [1.8, 2.1, 1.7], [iron, iron])
    for x, y in ((-18, 63), (-25, 51)):
        r.orb("dial", (x, y, -3.8), 1.4, TAR[5])
    r.bar("torso", (0, 20, 0), (0, 42, 0), 9, oxide, 13)
    for h, width in ((18, 12), (24, 10), (28, 12)):
        r.orb("torso", (0, h, 0), (width, 3, 9.5), brass)
        r.orb("torso", (0, h+1, 0), (width+0.3, 1, 10), METAL[4])
    # Sun-cloth under the belt, torn away on the right.
    for n, drop in enumerate((6, 9, 12, 10, 4, 7)):
        x = n*1.65-4
        r.bar("torso", (x, 20, 10), (x-1, 20-drop, 12), 1.6, cloth, 1)
        r.orb("torso", (x, 17, 12), 0.88, METAL[3])
    r.orb("torso", (0, 21, 10), (4.5, 5, 2), BRONZE[2])
    r.orb("torso", (0, 21, 12), (2, 3, 1.5), BRONZE[5])
    r.orb("eye", (0, 43, 3), (15, 15, 13), brass)
    # Soot between the fins of the lens housing. Even the back is armoured.
    r.ring("eye", (0, 43, -7.6), 9, 1.65, oxide)
    r.orb("eye", (0, 43, -9), (7.5, 7.5, 2.4), BRONZE[0])
    for y in (-5, -2, 1, 4):
        half = 6.7 - abs(y)*0.45
        r.bar("eye", (-half, 43+y, -11.2), (half, 43+y, -11.2), 1.02, brass)
    r.gouge("eye", [(3, 54, -5), (5, 50, -9), (4, 46, -11)], 1.3, METAL[0], METAL[4])
    r.ring("eye", (0, 43, 12), 12, 2.65, gilt)
    r.ring("eye", (0, 43, 13), 13.7, 0.9, METAL[5])
    for i in range(12):
        a = (i+0.5)*tau/12
        stud = (12*cos(a), 43+12*sin(a), 14.2)
        r.orb("eye", stud, 1.2, TAR[2] if i != 4 else METAL[1])
    r.orb("eye", (0, 43, 13), (11.7, 11.7, 5), BRONZE[0])
    r.ring("eye", (0, 43, 16), 9.7, 1.2, BRONZE[3])
    r.orb("eye", (0, 43, 18), (9, 5.6, 3.2), LIGHT[0])
    r.orb("eye", (0, 43, 19.5), (7.5, 4.1, 3), LIGHT_GLOW[0])
    r.orb("eye", (0, 43, 21), (2.6, 5.3, 2.1), BRONZE[0])
    r.orb("eye", (1.5, 45, 22.8), (1.6, 1.8, 1), LIGHT_GLOW[2])
    for s in (-1, 1):
        r.bar("eye", (0, 48, 18), (s*11, 51, 15), 2.45, gilt, 1.1)
        arm, leg = f"arm{s}", f"leg{s}"
        r.bone(leg, (s*7, 19, 0))
        r.bar(leg, (s*7, 18, 0), (s*9, 4, 1), 4, BRONZE[1], 3.6)
        r.orb(leg, (s*9, 8, 2), (5, 6, 5), oxide)
        r.orb(leg, (s*9, 10, 4), (5.4, 4, 4), brass if s < 0 else iron)
        r.orb(leg, (s*9, 11, 7), (2, 2.5, 1.6), TAR[4])
        r.orb(leg, (s*9, 3, 3), (6.2, 3.6, 8), BRONZE[1])
        r.bar(leg, (s*9, 4, 1), (s*9, 3, 10), 4.2, brass, 2.4)
        r.bone(arm, (s*15, 38, 0), "torso")
        r.bar(arm, (s*15, 38, 0), (s*21, 19, 6), 4, BRONZE[1], 5)
        for k in range(3):
            plate = (gilt, brass, oxide)[k] if s < 0 else (iron, oxide, brass)[k]
            r.orb(arm, (s*(18+k), 40-k*3, 0), (8-k, 4, 8), plate)
            r.orb(arm, (s*(18+k), 39-k*3, 0), (8.35-k, 1.15, 8.3), METAL[4-k])
        r.orb(arm, (s*20, 39, 6), (3, 3.5, 2), BRONZE[1])
        r.orb(arm, (s*20, 39, 7.5), (2, 2.5, 2), TAR[4])
        r.orb(arm, (s*21, 20, 7), (7, 8, 7), brass)
        for h in (15, 24):
            r.ring(arm, (s*21, h, 7), 6.1, 1.3, gilt, True)
        for n in (-1, 0, 1):
            end = 12.5 if s == -1 and n == -1 else 9
            r.bar(arm, (s*21+n*3.4, 15, 8), (s*21+n*3.4, end, 12-abs(n)), 2, BRONZE[2], 1.6)
            r.orb(arm, (s*21+n*3.4, 13, 11), 1.8, METAL[4])

    # A glancing axe blow cleaved the bezel. The outer corner is pinned
    # back together, but a hairline crack still runs across the glass.
    r.gouge("eye", [(-10, 54, 7), (-7, 54, 13), (-6, 51, 16), (-4, 48, 19)],
            1.35, TAR[0], METAL[6])
    r.gouge("eye", [(10, 33, 12), (7, 35, 15), (5, 40, 19)], 1, METAL[0], METAL[5])
    r.bar("eye", (-6, 46, 21), (-4, 44, 22.2), 0.82, LIGHT[0])
    r.arc("eye", [(-11, 49, 14), (-9, 52, 16), (-4, 55, 14)],
          [1.25, 1.5, 1.25], [iron, iron])
    for x, y in ((-11, 49), (-4, 55)):
        r.orb("eye", (x, y, 15.4), 1.24, IVORY[3])
    r.chip("eye", (10.4, 51, 11), (2.65, 2.85, 3.2), METAL[0], METAL[5])
    r.gouge("arm-1", [(-24, 43, -4), (-22, 43, 3), (-23, 40, 6), (-20, 35, 8)],
            1.35, BRONZE[0], METAL[6])
    r.chip("arm-1", (-26.5, 21, 10), (3, 3, 2.5), BRONZE[1], METAL[5])
    r.gouge("arm1", [(17, 24, 12), (22, 21, 13), (26, 17, 11)], 1.12, METAL[0], METAL[5])
    # Freshly hammered straps across the replacement shoulder.
    for x in (15, 22):
        r.arc("arm1", [(x, 38, -7), (x, 43, -4), (x, 44, 1), (x, 41, 7)],
              [1.4, 1.4, 1.4, 1.25], [METAL[2], METAL[3], METAL[3]])
        r.orb("arm1", (x, 45, 1), 1.15, METAL[5])

    def pose(t=0, walk=False, wind=0, strike=0, hit=0, fall=0):
        gait = sin(t)*walk
        beat = sin(t)*1.8
        p = dict(offset=(0, 0.6*beat-14*fall, 2*strike), torso=(10*strike-9*wind-9*hit+73*fall, 6*gait, 6*hit),
                 eye=(-7+3*sin(t)-10*wind+8*strike, 10*sin(t)-8*gait, -9*fall),
                 # A damaged dial no longer has six identical sectors.
                 # Rock it on the escapement so the splice never jumps.
                 dial=(0, 0, 14*sin(t)+wind*18+strike*42+fall*65),
                 moon=(52+8*sin(t)+21*wind, 0, -t*30/tau))
        for s in (-1, 1):
            p[f"leg{s}"] = (s*gait*20 + 48*fall, 0, -8*s*fall)
            p[f"arm{s}"] = (-6+13*s*gait-1.6*beat+26*wind-91*strike+17*hit+70*fall, -s*6, s*(7+24*wind-10*strike))
        return p
    return r, motion(pose)


def kilnmaw():
    """An old slag drake, its fractured back still carrying a broken sword."""
    r = Guardian(0.82)
    scale = mottled(BASALT[1:4], 87)
    ridge = mottled(BASALT[2:5], 191, 3)
    horn = mottled(IVORY[0:3], 35)
    soot = mottled(BASALT[0:3], 6)
    r.bone("back", (0, 15, -12))
    r.bone("neck", (0, 19, 13), "back")
    r.bone("lower", (0, 15, 21), "neck")
    r.bone("tail", (0, 15, -15), "back")
    r.bone("whip", (0, 10, -31), "tail")

    # The tail's overlapping scutes have worn down against the ground.
    r.bar("tail", (0, 15, -13), (0, 10, -32), 9, scale, 4)
    r.bar("whip", (0, 10, -31), (0, 5, -50), 4.5, soot, 0.9)
    for k, length in enumerate((5, 6, 2, 4, 3, 1, 2)):
        z, h = -18-4*k, 22-2*k
        bone = "tail" if k < 4 else "whip"
        r.bar(bone, (0, h-2, z), (-1, h+length, z-4), 3-k*0.25, ridge, 0.7)
        for s in (-1, 1):
            x = s*(6.5-0.7*k)
            r.bar(bone, (x*0.57, h-3, z), (x, h-4, z-5), 2.8-0.23*k, scale, 0.65)
    r.gouge("tail", [(-5, 17, -23), (-2, 18, -25), (2, 17, -25), (5, 14, -27)],
             1.1, BASALT[0], BASALT[4])
    r.orb("back", (0, 17, -1), (14, 11, 23), soot)
    r.orb("back", (0, 19, 0), (14.2, 10, 18), HEAT[1])
    for k, height in enumerate((4, 7, 3, 8, 10), -2):
        z, rise = k*5.6, 29-0.5*k*k
        for s in (-1, 1):
            x = s*(14 - 0.84*k*k)
            r.arc("back", [(s*2, rise, z), (0.76*x, rise-3, z), (x, 19, z+1), (x*0.85, 13, z+3)],
                  [3.4, 3.2, 2.4, 1.3], [scale, ridge, soot])
            # Only the open seams between the clinker plates are still incandescent.
            if (s, k) in ((1, -2), (-1, 2)):
                continue
            r.arc("back", [(s*5, rise+1.6, z-2.7), (0.8*x, rise-1.6, z-2.7), (x+s, 19, z-1.6)],
                  [1.32, 1.23, 0.6], [HEAT[4 if k == 0 else 3], HEAT[2]])
        r.bar("back", (0, rise-1, z), ((-1)**k, rise+height, z-5), 4, ridge, 0.85)
    r.gouge("back", [(-14, 21, 5), (-9, 29, 1), (-5, 31, 0), (1, 32, -4), (7, 29, -8)],
             1.7, BASALT[0], BASALT[4])
    r.chip("back", (11, 27, -3), (4.1, 4.5, 4), BASALT[0], BASALT[4])
    # Steel blade with two corroded edges, bent crossguard, leather and a sheared grip.
    for z in (-5.8, -3.2):
        r.bar("back", (9, 21, z), (16, 32, z-2), 1.65, TAR[4])
    r.bar("back", (9, 21, -4.5), (16, 32, -6.5), 1.9, TAR[2])
    r.arc("back", [(15, 29, -14), (16, 32, -11), (16, 32, -1), (15, 30, 2)],
          [0.8, 1.65, 1.8, 0.8], [METAL[2], METAL[3], METAL[2]])
    r.bar("back", (16, 32, -6), (20, 38, -7), 1.86, BARK[1], 1.4)
    r.orb("back", (17, 33.5, -6), 2.1, METAL[3])
    r.bar("back", (20, 37, -7), (21, 39, -8), 1.45, BARK[4], 0.5)

    for s in (-1, 1):
        for f in (-1, 1):
            hip = (s*10, 16, f*13)
            knee = (s*21, 10, f*11-3)
            foot = (s*20, 3, 14*f+2)
            leg = f"leg{s}_{f}"
            r.bone(leg, hip)
            r.bar(leg, hip, knee, 7, scale, 5)
            r.bar(leg, knee, foot, 5, soot, 4)
            r.orb(leg, foot, (5, 3.6, 6), soot)
            for i in range(3):
                if (s, f, i) == (-1, -1, 1):
                    continue
                r.bar(leg, (s*(16+i*3), 15-i, f*11), (s*(19+i*3), 21-i*2, f*11-7),
                      4.8-i*0.65, ridge if i == 1 else scale, 0.6)
            for claw in (-1, 0, 1):
                tx = foot[0]+claw*3
                broken = (s, f, claw) in ((1, 1, 0), (-1, -1, 1))
                reach = 4 if broken else 9-abs(claw)*2
                r.bar(leg, (tx, 3, foot[2]+2), (tx+claw*1.6, 1, foot[2]+reach),
                      2.3, horn, 0.6 if not broken else 1.8)
    r.gouge("leg1_1", [(18, 19, 9), (22, 17, 10), (22, 13, 14), (24, 8, 16)],
             1.4, BASALT[0], IVORY[1])
    r.chip("leg-1_-1", (-21, 14, -11), (2.5, 2.8, 3.25), BASALT[0], BASALT[4])

    # Flatten the snout and build a shallow overbite with irregular interlocking teeth.
    r.orb("neck", (0, 20, 23), (13, 9.5, 14), scale)
    r.orb("neck", (0, 18, 33), (11.5, 5.5, 8), scale)
    r.orb("neck", (0, 14, 30), (11, 2.4, 11), HEAT[1])
    r.orb("lower", (0, 12, 31), (11.5, 4, 11), soot)
    r.orb("lower", (0, 14, 31), (10.4, 2.6, 10), HEAT[3])
    for s in (-1, 1):
        for i, length in enumerate((2.8, 5.9, 3.3, 3.6)):
            x, z = (2.5+i*2.35)*s, 39-0.44*i*i
            if (s, i) != (-1, 1):
                r.bar("neck", (x, 16, z), (x, 16-length, z+1), 1.7, IVORY[2], 0.48)
            if (s, i) != (1, 2):
                r.bar("lower", (x-s, 13, z), (x-s, 16, z+1), 1.4, IVORY[1], 0.5)
        r.bar("neck", (s*3, 26, 22), (s*5, 21.3, 37), 3.8, ridge, 2.65)
        r.orb("neck", (s*5, 22.8, 38), (1.3, 1.45, 2), BASALT[0])
        r.orb("neck", (s*10, 23, 30), (3.4, 3.4, 4.5), BASALT[0])
        r.orb("neck", (s*11.2, 23.5, 31.7), (2, 2.1, 3), HEAT_GLOW[0] if s == 1 else TAR[3])
        r.bar("neck", (s*8, 25.2, 34), (s*13, 27, 24), 2.1, ridge, 3.7)
        r.bar("neck", (s*10, 21, 22), (s*19, 22, 17), 3.8, scale, 0.8)
        r.bar("neck", (s*11, 18, 25), (s*17, 16, 19), 3.1, scale, 0.8)
        r.bar("neck", (s*9, 25, 22), (s*15, 32, 19), 4.7, horn, 3.4)
    r.arc("neck", [(15, 32, 19), (19, 36, 11), (19, 42, 7)],
          [3.4, 2.2, 0.45], [horn, IVORY[2]])
    r.bar("neck", (15.6, 32.6, 17), (16.15, 33.2, 16), 3.65, METAL[3])
    r.chip("neck", (18, 36, 14), (2.9, 1.6, 2), BASALT[1], IVORY[3])
    # A missing horn and a blinded eye lie on the same healed diagonal strike.
    r.bar("neck", (-15, 32, 19), (-17, 34, 15), 3.35, IVORY[2], 2.8)
    r.chip("neck", (-17, 36, 15), (3, 3, 4), IVORY[0], IVORY[3])
    r.gouge("neck", [(-13, 31, 21), (-10, 28, 27), (-11, 25, 32), (-8, 22, 35), (-4, 21, 39)],
             1.38, BASALT[0], IVORY[2])
    r.gouge("neck", [(-2, 29, 19), (0, 30, 22), (2, 28, 26)], 1.23, BASALT[0], BASALT[5])
    r.chip("lower", (6, 12, 40), (3, 2, 4), BASALT[0], BASALT[4])

    def pose(t=0, walk=False, wind=0, strike=0, hit=0, fall=0):
        sway = sin(t)
        p = dict(offset=(0, -9*fall+1.8*wind, 6*strike-3*wind),
                 back=(-2*sway-12*wind+6*strike-6*hit, 4*sway*walk, 12*hit+39*fall),
                 neck=(-4+3*sway-14*wind-5*strike+19*fall, -8*sway, -6*hit),
                 lower=(9+5*sway+27*wind-11*strike+16*fall, 0, 0),
                 tail=(0, 24*sway+19*wind, 0), whip=(4, 26*sin(t-1.0)-25*strike, 0))
        for s in (-1, 1):
            for f in (-1, 1):
                p[f"leg{s}_{f}"] = (s*f*sway*23*walk-20*strike*f, s*f*8, s*(25*fall+6*wind))
        return p
    return r, motion(pose)


def petal(r, bone, joint, angle, length, width, lift, shades):
    """Split blades with sunken veins, dry borders and a raised midrib."""
    a, b = cos(angle), sin(angle)
    seed = int(angle*31) + int(length)
    turn = -1 if seed % 2 else 1
    tear = .32 + .04*(seed % 7)
    frost = mottled(shades[1:5], seed, 3.8)

    def coordinates(x, y, z):
        x, y, z = x-joint[0], y-joint[1], z-joint[2]
        t = (a*x + b*z) / length
        v = (b*x - a*z) / width
        curl = .73*v*np.sin(t*8 + seed) + .47*np.sin(t*16 + seed)
        cup = 1.6 if bone == "lid" else 2.4
        return t, v, y - lift*t*t - cup*v*v - 1.7*np.sin(t*3) - curl

    def margin(t, v):
        flank = v*turn
        edge = 1.35*np.sin(np.pi*t)**2 + .14 - np.abs(v)
        edge += .075*np.sin(41*t + 2*v + seed)
        # A long slash into one flank and a smaller cut on the far edge.
        score = 10*np.abs(t - tear - .11*flank) - .59*flank + .08
        bite = 10*np.abs(t - .67 + .07*flank) + .42*flank + .09
        return np.minimum(edge, np.minimum(score, bite))

    def shape(x, y, z):
        t, v, h = coordinates(x, y, z)
        thick = 1.63 - .63*t + .8*(np.abs(v) < .14)
        return (t > 0) & (t < 1) & (margin(t, v) > 0) & (np.abs(h) < thick)

    def shade(x, y, z, pose):
        t, v, h = coordinates(x, y, z)
        vein = np.abs(np.sin(18*t - 3.3*np.abs(v))) < .25
        blade = np.where((h < -.47) | vein, shades[1], frost(x, y, z, pose))
        blade = np.where(np.abs(v) < .14, shades[4], blade)
        dry = np.where(np.cos(t*27 + seed) > -.2, BARK[3], BARK[1])
        return np.where((margin(t, v) < .19) | (t > .82), dry, blade)

    far = np.array(joint) + (a*length, lift, b*length)
    reach = np.array((abs(b)*width*1.65+1, 11, abs(a)*width*1.65+1))
    shape.box = np.minimum(joint, far)-reach, np.maximum(joint, far)+reach
    r.part(bone, shape, shade)


def mirebloom():
    """A toothed pitcher with a cupped double corolla and two hooked vines."""
    r = Guardian(0.82)
    r.bone("bulb", (0, 7, 0))
    r.bone("stem", (0, 11, 0), "bulb")
    r.bone("cup", (0, 31, 1), "stem")
    r.bone("lid", (0, 44, -7), "cup")
    husk = mottled([BARK[1], LEAF[1], LEAF[2], LEAF[3], BARK[4]], 32)
    stalk = mottled(LEAF[:5], 13, 5)
    scar = mottled([BLOOM[0], BLOOM[1], BLOOM[2], BARK[3]], 53, 2.7)
    r.orb("bulb", (0, 7, 0), (15, 8, 15), husk)
    r.arc("stem", [(0, 10, 0), (0, 21, -6), (0, 30, -3), (0, 36, 4)],
          [9, 6, 8, 10], [husk, stalk, stalk])
    # Hardened fibres twist over the old stalk and peel away from a split.
    for k in range(7):
        a = tau*k/7
        line = [(radius*cos(a+phase), y, z+radius*sin(a+phase))
                for radius, phase, y, z in ((12, 0, 5, 0), (8, .4, 13, -2),
                                           (6, .86, 21, -6), (9, 1.3, 32, -2))]
        r.arc("stem", line, [1.9, 1.7, 1.3, .7], [BARK[2], husk, LEAF[4]])
    r.gouge("stem", [(-5, 11, 6), (-2, 15, 4), (1, 17, 2), (5, 21, -1)], 1.3, BLOOM[0], IVORY[1])
    for i in range(8):
        angle = tau*i/8
        a, b = cos(angle), sin(angle)
        bone = f"root{i}"
        r.bone(bone, (a*8, 8, b*8), "bulb")
        r.arc(bone, [(a*8, 8, b*8), (a*16, 6, b*16), (a*21, 2, b*21), (a*27, 1, b*27)],
              [4.1, 3.2, 2.1, 0.5], [husk, BARK[2], BARK[3]])
        if i not in (2, 5):
            r.arc(bone, [(a*16, 6, b*16), (20*a-4*b, 3, 20*b+4*a), (24*a-7*b, 1.5, 24*b+7*a)],
                  [2, 1.3, .72], [husk, IVORY[1]])
        petal(r, bone, (0, 3, 0), angle, 28, 4.2, 6 + 4*(i % 2), LEAF)
        petal(r, "cup", (0, 24, 0), angle, 30, 5.6, 16 - b*10, BLOOM)
        petal(r, "cup", (0, 23, 0), angle+0.38, 24, 4.5, 6 - b*6, LEAF)
    for s in (-1, 1):
        bone = f"vine{s}"
        r.bone(bone, (s*10, 16, -3), "stem")
        r.arc(bone, [(s*2, 14, -2), (s*21, 16, -5), (s*36, 26, -8), (s*39, 39, 1),
                     (s*37, 45, 10), (s*33, 42, 16)],
              [5, 4.5, 3.4, 2.75, 2.3, 1.45], [husk, stalk, husk, stalk, LEAF[3]])
        r.arc(bone, [(s*12, 16, 0), (s*23, 16, -1), (s*34, 24, -4),
                     (s*37, 36, 2), (s*35, 44, 11)],
              [1.6, 1.45, 1.2, 1.1, .6], [BARK[3], LEAF[3], LEAF[4], LEAF[3]])
        for i in range(3):
            reach = 39 if s < 0 and i == 1 else 42+i
            r.bar(bone, (s*(36+i), 27+i*5, -8+i*4), (s*reach, 30+i*5, -8+i*4), 2, IVORY[2], 0.55)
        bud = (s*33, 41, 16)
        r.orb(bone, bud, (3.7, 4.1, 3.4), scar)
        if s < 0:
            # The amputated hook has grown a hard collar and trailing fibres.
            r.chip(bone, (-33, 38, 19), (3.9, 3.5, 3.6), BLOOM[0], BARK[4])
            for dx, reach in ((-2, 6), (0, 9), (2, 4)):
                r.bar(bone, (-33+dx, 41, 16), (-32+dx, 40-reach, 18), 1.21, BARK[3], .85)
        else:
            r.arc(bone, [bud, (34, 37, 19), (32, 33, 20), (29, 34, 21)],
                  [2.4, 2, 1.2, .4], [BARK[3], IVORY[2], IVORY[3]])
            r.bar(bone, (32, 40, 16), (29, 37, 20), 1.6, IVORY[2], .47)
        r.gouge(bone, [(s*24, 21, -4), (s*26, 19, -2), (s*29, 19, -3)], 1.16, BLOOM[0], BARK[4])
    for bone, side in (("cup", -1), ("lid", 1)):
        fruit = ellipsoid((0, 44, 5), (16, 14 if side < 0 else 17, 16))
        r.part(bone, where(fruit, lambda x, y, z, s=side: (y-44)*s >= 0),
               mottled(BLOOM[:5], 22, 4.8) if side > 0 else stalk)
        for i in range(9):
            a = tau*(i+.22)/9
            pts = [(width*cos(a), 44+side*h, 5+width*sin(a))
                   for h, width in ((0, 15.7), (6, 14.8), (11, 10 if side < 0 else 12), (14, 4))]
            r.arc(bone, pts, [1.4, 1.25, 1.2, .62], [scar, BLOOM[3] if side > 0 else husk, BARK[3]])
        r.orb(bone, (0, 44, 5), (16.5, 1.6, 17), BLOOM[0])
        r.ring(bone, (0, 44, 5), 15.9, 2.6, mottled(BLOOM[1:6], 77, 3), True)
        r.ring(bone, (0, 44, 5), 13.9, 1.6, scar, True)
        for k in range(13):
            a = tau*(k + (0.5 if side > 0 else 0))/13
            reach = (4.8, 7.5, 6.4, 8.6, 4, 7, 5.2)[(k+side) % 7]
            broken = k in ((1, 5, 10) if side > 0 else (3, 8))
            root = (14*cos(a), 44, 5+14*sin(a))
            tip = (10.8*cos(a+.07*side), 44-side*reach, 5+10.8*sin(a+.07*side))
            elbow = (14*cos(a), 44-side*2.9, 5+14*sin(a))
            r.bar(bone, root, elbow, 2.18, IVORY[1] if broken else IVORY[2], 1.62)
            if not broken:
                r.bar(bone, elbow, tip, 1.67, IVORY[3], .45)
    r.gouge("cup", [(6, 45, 21), (9, 41, 18), (10, 38, 15.6), (13, 36, 11)], 1.67, BLOOM[0], BLOOM[4])
    r.chip("cup", (-12, 44, 17), (4.6, 2.7, 3.7), BLOOM[0], IVORY[1])
    r.orb("cup", (0, 45, 4), (7.5, 2.6, 9.5), scar)
    r.bar("cup", (-2, 47, 1), (1, 47, 10), 1.3, BLOOM[3], .72)
    # Long strings of resin on the damaged lower lip.
    for x, z, length in ((-11, 17, 5), (-8, 19, 9), (5, 20, 6)):
        r.bar("cup", (x, 43, z), (x+.8, 43-length, z), 1.16, LEAF[3], .65)
        r.orb("cup", (x+.8, 43-length, z), (1, 1.5, 1), LEAF[4])
    for s in (-1, 1):
        r.orb("lid", (s*8.4, 50, 16), (4.4, 5.1, 3.6), BLOOM[0])
        r.orb("lid", (s*9, 51, 17.8), (3.2, 4.2, 2.6), LIGHT_GLOW[1] if s > 0 else IVORY[1])
        if s > 0:
            r.orb("lid", (s*9, 51, 19.9), (0.95, 3.2, 1.5), BLOOM[0])
        r.bar("lid", (s*4, 52, 19), (s*13, 55, 13), 1.82, scar, 2.7)
        for k in range(3):
            r.orb("lid", (s*(4+k*3), 59-k*2, 9), (2, 2.55, 2.1), scar)
    r.gouge("lid", [(-3, 60, 11), (-5, 56, 16), (-9, 52, 19), (-10, 48, 18), (-14, 44, 14)],
            1.64, BLOOM[0], BLOOM[4])
    r.chip("lid", (12, 44, 17), (4, 3, 3.8), BLOOM[0], IVORY[1])
    for k in range(6):
        a = tau*k/6
        petal(r, "lid", (0, 59, 4), a, 11, 3.3, 5.5, BLOOM)
    r.orb("lid", (0, 62, 4), (5, 4, 5), BLOOM[2])
    for k in range(5):
        a = tau*k/5
        r.bar("lid", (2*cos(a), 64, 4+2*sin(a)), (4*cos(a), 68, 4+4*sin(a)), 0.9, IVORY[1])
        r.orb("lid", (4*cos(a), 68, 4+4*sin(a)), 1.5, LIGHT[2] if k in (0, 3) else IVORY[2])

    def pose(t=0, walk=False, wind=0, strike=0, hit=0, fall=0):
        p = dict(offset=(0, 0.8*abs(sin(t))*walk-4*fall, strike*3),
                 bulb=(0, walk*9*sin(t), 0), stem=(5+3*sin(t)-10*wind+30*strike-11*hit+48*fall, 0, 7*sin(t)+14*hit),
                 cup=(5*cos(t)+7*wind+9*strike+20*fall, 8*cos(t), 0),
                 lid=(-32-5*sin(t)-36*wind+32*strike-14*hit+28*fall, 0, 0))
        for s in (-1, 1):
            p[f"vine{s}"] = (s*13*sin(t)+19*strike-21*wind, -s*18*strike, s*(4*cos(t)+5*wind-48*fall))
        for i in range(8):
            phi = t+i*tau/8
            p[f"root{i}"] = (walk*14*sin(phi), 3*sin(phi), 3*cos(phi))
        return p
    return r, motion(pose)


def brassclaw():
    """A shipbreaker, dragging a salt-scoured anchor and wearing a wreck for armour."""
    r = Guardian(0.82)
    shell = mottled(RUST[1:4], 13, 5)
    chitin = mottled(RUST[2:5], 71, 3)
    iron = mottled(TAR[1:4], 14, 5)
    oxide = mottled([TAR[1], IVORY[0], BRONZE[2], TAR[3]], 23)
    brass = mottled(METAL[1:5], 8)
    wood = mottled(BARK[1:4], 42, 3)

    def barnacles(bone, knots):
        for x, y, z, size in knots:
            r.orb(bone, (x, y, z), (size, size*0.94, size), IVORY[2])
            r.orb(bone, (x, y+size*0.73, z+0.38*size), (size*0.56, size*0.47, size*0.63), TAR[1])

    # The shell's jagged flange pokes through a flattened section of gun deck.
    r.bone("hull", (0, 17, 0))
    r.orb("hull", (0, 18, 0), (22, 10, 16), shell)
    r.orb("hull", (0, 20, -1), (23, 9.5, 16), chitin)
    for s in (-1, 1):
        for k in range(4):
            z = -9+k*5
            edge = 23.8 if (s, k) in ((1, 2), (-1, 0)) else 26.4
            r.bar("hull", (s*17, 22, z), (s*edge, 25, z-4), 4.4, shell, 0.6)
            r.bar("hull", (s*18, 24, z), (s*(edge-1), 25.7, z-4), 1.8, chitin, 0.5)
    r.orb("hull", (0, 24, -2), (21, 6, 14), brass)
    r.orb("hull", (0, 26, -2), (19, 7, 13), iron)
    r.orb("hull", (0, 30, -3), (16, 3.5, 10), wood)
    for k, length in enumerate((7, 11, 12, 4, 17, 9, 14, 12, 10)):
        x = (k-4)*3.3
        z = -11+abs(x)*0.32
        r.bar("hull", (x, 32, z), (x, 32+k%3-1, z+length), 1.72, wood)
    # A bent railing and sprung boards around a shell hole.
    r.arc("hull", [(-16, 28, -6), (-16, 35, -7), (-14, 36, 1), (-11, 34, 6), (-10, 29, 6)],
          [1.32, 1.1, 1.15, 1.2, 1], [oxide, iron, oxide, iron])
    r.chip("hull", (8, 33.6, 2), (5.8, 7.8, 4.3), TAR[0], BARK[4])
    r.bar("hull", (12, 31, 4), (10, 38, 1), 1.86, wood, 0.55)
    r.bar("hull", (6, 31, -3), (7, 35, -1), 1.9, BARK[4], 0.5)
    r.gouge("hull", [(-22, 23, -4), (-18, 27, -2), (-16, 30, 2), (-9, 33, 5)],
             1.52, TAR[0], IVORY[1])
    for x in (-12, 0, 12):
        at = (x, 25.8, -14.5+abs(x)*0.225)
        r.orb("hull", at, 3, TAR[0])
        r.ring("hull", (x, at[1], at[2]-1.5), 3.1, 1.2, brass)
        if x == 0:
            r.orb("hull", (x, at[1], at[2]-2.45), 1.65, SPIRIT[1])
    r.chip("hull", (-13.6, 27, -14), (3.4, 2.5, 4.3), TAR[0], METAL[3])
    r.bar("hull", (9, 28, -14), (15, 22, -13), 1.25, wood)
    # One listing smokestack. Its twin has been sheared off at the deck.
    r.bar("hull", (-8, 29, -5), (-5, 41, -6), 3.5, oxide, 3)
    r.ring("hull", (-5, 41, -6), 3.35, 1.25, brass, True)
    r.chip("hull", (-5, 42, -6), (2.54, 6, 2.54), TAR[0], TAR[2])
    r.chip("hull", (-8, 42, -4.5), (1.8, 3, 2), TAR[1], TAR[4])
    r.bar("hull", (-3, 40, -8), (-1, 44, -8), 1.8, oxide, 0.9)
    r.bar("hull", (4, 29, -5), (8, 37, -10), 3.65, iron, 3)
    r.chip("hull", (7, 39, -9), (3.6, 5, 3.9), TAR[0], TAR[4])
    barnacles("hull", [(-12, 33, -8, 2.4), (-9, 34, -9, 1.8), (-9, 36, -5, 1.6),
                        (-6, 35, -2, 2), (16, 29, -7, 2.3), (13, 31, -8, 1.6)])
    for s in (-1, 1):
        for j in range(3):
            z, d = (j-1)*9, (j-1)*18
            key = f"leg{s}_{j}"
            r.bone(key, (s*15, 16, z), "hull")
            knee = (s*26, 22, d)
            shin = (s*34, 13, d*1.25)
            foot = (s*37, 1, d*1.3)
            r.bar(key, (s*15, 15, z), knee, 3.7, shell, 3.35)
            if (s, j) == (-1, 1):
                # A salvaged iron spar splints the broken middle leg.
                r.arc(key, [knee, shin, foot], [3.6, 3, 1.6], [iron, wood])
                r.bar(key, (-35, 15, 1), (-39, 3, 1), 1.6, iron, 0.8)
                for x, y in ((-34, 13), (-36, 6)):
                    r.ring(key, (x, y, 0), 2.85, 1.27, brass, True)
            else:
                r.arc(key, [knee, shin, foot], [3.35, 2.6, 0.9], [chitin, iron])
                r.bar(key, (s*29, 19, d*1.11), (s*34, 21, d*1.16-2), 2.55, shell, 0.5)
            r.orb(key, knee, 3.8, chitin)
            r.orb(key, shin, 2.75, brass)
        eye = f"eye{s}"
        r.bone(eye, (s*8, 22, 10), "hull")
        r.bar(eye, (s*7, 20, 10), (s*9, 31, 14), 3.7, shell, 2.75)
        r.orb(eye, (s*9, 30, 14), (5.4, 4.75, 4.9), brass)
        r.orb(eye, (s*9, 30, 16), (4.1, 3.65, 4), TAR[0])
        r.orb(eye, (s*9, 30, 18.5), (3, 2.72, 2.84), SPIRIT_GLOW[0])
        r.orb(eye, (s*9, 30, 20.5), (1.16, 2.18, 1.4), TAR[0])
        r.bar(eye, (s*5.5, 32, 18), (s*13, 34, 16), 1.95, iron, 2.55)
        r.arc("hull", [(s*9, 18, 12), (s*7, 15, 17), (s*2, 16, 20)],
              [3.7, 2.8, 0.85], [chitin, IVORY[1]])
        r.arc("hull", [(s*5, 20, 14), (s*4, 21, 18), (s*10, 18, 23)],
              [2, 1.7, 0.65], [shell, IVORY[1]])
    r.chip("eye-1", (-11, 34.5, 17), (2, 3.1, 2.6), TAR[0], TAR[4])

    r.bone("bow", (14, 16, 7), "hull")
    r.arc("bow", [(14, 16, 7), (26, 14, 17), (25, 24, 25)], [5, 5.2, 6.5], [shell, iron])
    r.orb("bow", (26, 14, 17), 6.5, brass)
    r.orb("bow", (25, 25, 27), (11.8, 11, 9.5), shell)
    r.orb("bow", (27, 26, 27), (10.7, 10, 9.2), chitin)
    for k in range(3):
        r.bar("bow", (30+2*k, 29, 23+3*k), (34+2*k, 34, 19+3*k), 3.74, shell, 0.6)
    r.gouge("bow", [(17, 30, 29), (20, 34, 26), (24, 35, 28), (30, 34, 24), (35, 30, 23)],
             1.8, RUST[0], IVORY[2])
    r.chip("bow", (35, 24, 32), (3, 5, 4), RUST[0], IVORY[1])
    # Hammered stays bridge the split in the crusher claw. Brass rivets mark old repairs.
    for x, y, z in ((23, 35, 27), (29, 34, 25)):
        r.bar("bow", (x-1, y-1, z-4), (x+1, y+1, z+4), 1.8, iron)
        for side in (-1, 1):
            r.orb("bow", (x+side, y+1+side, z+side*3.4), 1.26, METAL[4])
    barnacles("bow", [(34, 29, 31, 1.85), (31, 31, 32, 2.2), (34, 31, 29, 1.35)])
    for s in (-1, 1):
        jaw = f"jaw{s}"
        r.bone(jaw, (25, 25, 28), "bow")
        r.arc(jaw, [(25+5*s, 25, 28), (25+9*s, 25, 39), (25+6*s, 25, 46), (25+s, 25, 49)],
              [6, 4.7, 3, 0.7], [shell, chitin, IVORY[1]])
        for i in range(2):
            r.bar(jaw, (25+7*s, 25, 37+i*5), (25+2*s, 25, 38+i*5), 2.6, IVORY[2], 0.7)
    r.gouge("jaw-1", [(13, 25, 36), (15, 29, 39), (18, 28, 40)], 1.45, RUST[0], IVORY[2])
    r.chip("jaw1", (36.2, 25, 40), (2.7, 3, 3.9), RUST[0], RUST[4])

    r.bone("anchor", (-15, 16, 9), "hull")
    r.bar("anchor", (-15, 15, 9), (-26, 19, 24), 4, shell, 5)
    r.orb("anchor", (-26, 19, 25), (6.6, 5.6, 6), chitin)
    r.bar("anchor", (-26, 8, 30), (-26, 32, 30), 2.25, oxide)
    r.bar("anchor", (-26, 8, 31.7), (-26, 32, 31.7), 1.07, TAR[3])
    r.bar("anchor", (-34, 27, 30), (-18, 27, 30), 1.95, wood)
    r.ring("anchor", (-26, 35, 30), 3.5, 1.5, mottled(TAR[2:5], 63))
    for s in (-1, 1):
        r.arc("anchor", [(-26, 7, 30), (-26+s*8, 10, 30), (-26+s*12, 16, 30)],
              [2.4, 2.25, 0.65], [iron, oxide])
        r.bar("anchor", (-26, 8, 31.7), (-26+s*8, 11, 31.7), 1.09, TAR[3])
        r.bar("anchor", (-26+s*10, 13, 30), (-26+s*12, 18, 30), 3.3, oxide, 0.32)
        r.bar("anchor", (-26+s*10, 13, 32), (-26+s*12, 18, 30), 1.6, TAR[4], 0.32)
        r.bar("anchor", (-26+s*6, 20, 25), (-26+s*3, 20, 31), 2.6, shell, 1.65)
    r.chip("anchor", (-15, 16, 30), (2.9, 3.6, 3), TAR[1], TAR[4])
    for j in range(4):
        r.ring("anchor", (-29-j*2, 36-j*3.75, 30), 2.5, 1.12, iron, j%2 != 0)
    barnacles("anchor", [(-34, 12, 31, 1.87), (-31, 11, 31, 1.48), (-29, 26, 31, 1.5),
                          (-26, 30, 31, 1.95), (-23, 27, 30, 1.55)])

    def pose(t=0, walk=False, wind=0, strike=0, hit=0, fall=0):
        p = dict(offset=(0, 0.85*abs(sin(t))-10*fall, -3*wind+6*strike-3*hit),
                 hull=(2*sin(t)-10*hit+4*strike, -18*wind+20*strike, 2*cos(t)-7*hit+12*fall),
                 anchor=(4*sin(t)-14*wind+5*strike-27*fall, 12*wind-5*strike, 8*cos(t)-9),
                 bow=(-22+3*cos(t)-27*wind+28*strike+26*fall, 5+12*wind-48*strike, 12*wind-8*fall))
        for s in (-1, 1):
            p[f"jaw{s}"] = (0, s*(14+5*cos(t)+24*wind-19*strike), 0)
            p[f"eye{s}"] = (4*sin(t)+34*fall, 0, s*(6*sin(t)-20*hit))
            for j in range(3):
                step = s*(-1)**j
                p[f"leg{s}_{j}"] = (0, step*walk*16*cos(t), s*(walk*10*max(0,step*sin(t))+12*fall))
        return p
    return r, motion(pose)


def thornhart():
    """A stag carved from an ancient yew, carrying two lights for the lost."""
    r = Guardian(0.78)
    r.bone("back", (0, 29, 0))
    bark = mottled(BARK[:5], 13, 6)
    hide = mottled(BARK[1:5], 23, 3.8)
    velvet = mottled([BARK[1], BARK[2], IVORY[1], IVORY[2], IVORY[3]], 64)
    horn = mottled(IVORY[1:5], 42, 3.2)
    old_brass = mottled(METAL[1:5], 59, 2.8)
    moss = mottled([BARK[1], LEAF[1], LEAF[2], LEAF[3]], 75, 4)
    r.orb("back", (0, 30, -2), (10.4, 10.1, 23), bark)
    r.orb("back", (0, 31, 10), (12, 14, 14), bark)
    r.orb("back", (0, 29, -17), (10, 11, 12), bark)
    r.bone("tail", (0, 34, -22), "back")
    r.arc("tail", [(0, 34, -22), (0, 37, -30), (0, 44, -33)],
          [3.8, 3.6, 0.6], [hide, IVORY[2]])
    r.bar("tail", (1, 35, -28), (-1, 40, -35), 2.4, IVORY[1], .45)
    for i in range(6):
        z = -21+i*6
        height = (42, 45, 43, 40, 47, 49)[i]
        r.bar("back", (0, 37, z), (2*sin(i*3), height, z-6), 3.7, moss, 0.57)
    for s in (-1, 1):
        # Splintered ribs beneath the moss. The longer flank is covered
        # in old blade strikes and one broken broadhead, fletching lost.
        for i in range(4):
            z = -13+i*5
            r.arc("back", [(s*2, 39, z), (s*9, 36, z+2), (s*11, 30, z+4)],
                  [2.4, 1.9, 1.1], [moss, hide])
            r.bar("back", (s*5, 39, z-1), (s*10, 32, z+2), 1.05, BARK[4], .58)
        r.arc("back", [(s*8, 36, -22), (s*11, 31, -15), (s*10, 28, -8)],
              [2, 1.4, .65], [hide, BARK[1]])
        r.bar("back", (s*9, 37, 16), (s*12, 27, 11), 3.7, hide, 2.1)
        r.bar("back", (s*11, 36, 16), (s*13, 30, 13), 1.3, BARK[4], .68)
        if s < 0:
            for dx in (0, 4):
                r.gouge("back", [(-5, 39, -11+dx), (-9, 36, -9+dx), (-10, 31, -6+dx),
                                 (-9, 26, -6+dx)], 1.02, BLOOM[0], BARK[4])
            r.bar("back", (-7, 33, -14), (-19, 41, -21), 1.13, IVORY[1], .91)
            r.orb("back", (-18, 40, -20.5), 1.36, TAR[2])
            r.bar("back", (-18, 40, -21), (-21, 43, -21), .93, IVORY[2], .32)
        else:
            r.chip("back", (10, 34, 15), (3.3, 5.3, 3), BLOOM[0], IVORY[1])
            for i in range(3):
                y = 31+i*2.6
                r.bar("back", (11, y, 11), (10.4, y+1, 18), 1, METAL[3], .94)
                r.orb("back", (11, y, 11), 1.17, METAL[4])
        for j in (-1, 1):
            z = 14*j
            leg = f"leg{s}_{j}"
            r.bone(leg, (s*6, 29, z), "back")
            r.orb(leg, (s*6, 26, z), (5, 9.5, 6), hide)
            r.arc(leg, [(s*6, 28, z), (s*8, 18, z-1), (s*8, 12, z-4),
                        (s*9, 4, z+1), (s*9, 1.25, z+4)],
                  [5, 3.4, 2.8, 2.3, 1.35], [bark, hide, BARK[1], BARK[0]])
            r.bar(leg, (s*9, 21, z), (s*10, 12, z-4), 1.45, BARK[4], .59)
            r.orb(leg, (s*9, 5.25, z+0.5), (3, 1.2, 3), BARK[3])
            for toe in (-1, 1):
                r.bar(leg, (s*9+toe, 3, z+2), (s*9+toe*1.94, 1.3, z+6),
                      2.36, mottled(BASALT[:3], 101), 1.46)
            if s > 0 and j > 0:
                # Two lengths of salvaged timber lash the shattered foreleg.
                for dx in (-3, 3):
                    r.bar(leg, (8+dx, 20, z-2), (9+dx, 6, z), 1.28, velvet, 1.12)
                for y, dz in ((17, -2), (14.5, -2.6), (9, -1.6), (7.5, -.8)):
                    r.ring(leg, (8.5, y, z+dz), 3.65, 1.04, IVORY[1] if y!=9 else IVORY[2], True)
                r.bar(leg, (12, 15, z-2), (13, 11, z-3), 1.14, BARK[4], .6)
    r.bone("neck", (0, 33, 10), "back")
    r.bar("neck", (0, 34, 10), (0, 51, 22), 10, bark, 7.6)
    for s in (-1, 1):
        for i in range(5):
            z, y = 17+i*1.6, 34+i*3.1
            tuft = (s*(11-i), y-5+i%2, z-11)
            r.bar("neck", (s*7, y, z-2), tuft, 4, moss, .63)
            r.bar("neck", (s*7, y, z+1), (s*(8-i*.8), y-9+sin(i*4+s)*2.1, z+3), 3.2, hide, .58)
            r.bar("neck", (s*8, y+1, z), (s*(10-i*.7), y-8, z+1), 1.33, BARK[4], .48)
        r.arc("neck", [(s*6, 46, 18), (s*9.5, 40, 22), (s*4, 38, 27), (0, 37, 27)],
              [1.6, 1.3, 1.23, .95], [IVORY[0], old_brass, METAL[3]])
    r.bar("neck", (0, 44, 25), (0, 22, 23), 5, bark, .75)
    r.orb("neck", (0, 36, 27), (4.8, 6.5, 2), old_brass)
    r.orb("neck", (0, 36, 28), (3, 4.5, 2), TAR[1])
    r.orb("neck", (0, 36, 29), (1.7, 3, 1.36), LIGHT[2])
    r.gouge("neck", [(-4, 40, 27), (-1, 38, 29), (2, 37, 30), (4, 34, 28)], .8, TAR[0], METAL[4])
    r.bone("mask", (0, 52, 22), "neck")
    r.orb("mask", (0, 54, 25), (9, 9.5, 10), BARK[1])
    r.orb("mask", (0, 55, 27), (8.5, 8.5, 10), horn)
    r.bar("mask", (0, 56, 32), (0, 48, 41), 5, horn, 3.6)
    r.orb("mask", (0, 48, 41), (4, 2.65, 3.1), BARK[0])
    r.bar("mask", (0, 63, 30), (0, 55, 37), 2.3, IVORY[2], .45)
    for s in (-1, 1):
        r.bar("mask", (s*5, 55, 24), (s*18, 58, 20), 4.5, BARK[3], 1)
        r.bar("mask", (s*8, 55, 26), (s*16, 58, 22), 2.56, BLOOM[1], .65)
        r.orb("mask", (s*2.45, 48.8, 43), (1, 1.3, 1.2), IVORY[0])
        r.orb("mask", (s*5.7, 54, 33), (3.9, 4, 3.6), BARK[0])
        if s < 0:
            r.orb("mask", (-6.2, 54, 34.8), (2.85, 2.62, 2.2), SPIRIT[1])
            r.orb("mask", (-6.25, 54, 36), (1.7, 2.23, 1.5), SPIRIT_GLOW[1])
        r.bar("mask", (s*3, 56, 36), (s*10, 60, 30), 1.8, horn, 1.25)
        r.bar("mask", (s*7, 50, 33), (s*3, 47, 40), 2.25, IVORY[1], 1.12)
        r.bar("mask", (s*5, 49, 37), (s*3, 47, 41), .97, BARK[0], .72)
        r.arc("mask", [(s*5, 59, 24), (s*12, 68, 23), (s*24, 72, 19), (s*34, 82, 11), (s*36, 90, 6)],
              [3.65, 3.25, 2.54, 1.95, 0.95], [bark, velvet, velvet, horn])
        r.bar("mask", (s*6, 62, 27), (s*13, 68, 26), 1.4, IVORY[2], .53)
        r.arc("mask", [(s*14, 69, 24), (s*9, 68, 32), (s*8, 72, 36)],
              [2.09, 1.28, .53], [velvet, IVORY[3]])
        for i in range(3):
            x = 12+i*7
            y = 68+i*3
            z = 23-i*2.35
            if (s, i) in ((1, 0), (-1, 1)):
                # Snapped tines, torn right down into the pith.
                r.bar("mask", (s*x, y, z), (s*(x-1), y+6, z+2), 2.6, velvet, 1.97)
                for dx in (-1, 1):
                    r.bar("mask", (s*(x-1)+dx, y+5, z+2),
                          (s*(x-1)+dx*1.6, y+8+s*dx*1.75, z+3), 1.18, IVORY[2], .43)
            else:
                r.arc("mask", [(s*x, y, z), (s*(x-1), y+9, z+3), (s*(x+4), y+18, z+6)],
                      [2.4, 1.95, .96], [velvet, horn])
                r.bar("mask", (s*x, y+10, z+3), (s*(x-4), y+14, z+3), 1.35, IVORY[2], .86)
            r.bar("mask", (s*x, y, z), (s*(x+6), y+5, z-8), 3, moss, .5)
        if s < 0:
            for dx, y, z in ((13, 68, 23), (15, 69, 22), (17, 69.5, 21)):
                r.bar("mask", (-dx, y-3, z), (-dx+1, y+3, z), 1.84, old_brass)
                r.orb("mask", (-dx, y, z+3), 1.29, METAL[4])
            for dx, drop in ((12, 8), (14, 11), (16, 5)):
                r.arc("mask", [(-dx, 68, 22), (-dx-1, 64, 21), (-dx+1, 68-drop, 20)],
                      [1.53, 1.29, .45], [moss, LEAF[2]])
        lamp = f"lamp{s}"
        r.bone(lamp, (s*26, 74, 18), "mask")
        r.bar(lamp, (s*26, 74, 18), (s*26, 64, 18), .94, METAL[2])
        for y in (67, 71):
            r.ring(lamp, (s*26, y, 18), 1.51, .79, METAL[3])
        r.orb(lamp, (s*26, 60, 18), (3.35, 5, 3.35), LIGHT[1])
        r.orb(lamp, (s*26, 60, 18), (3.4, 3.4, 3.45), LIGHT_GLOW[1])
        for k in (-1, 1):
            r.orb(lamp, (s*26, 60+k*4, 18), (4.4, 1.5, 4.4), old_brass)
            r.bar(lamp, (s*26+k*3, 56, 19.8), (s*26+k*3, 64, 19.8), 1.01, TAR[1])
        r.bar(lamp, (s*26, 55, 18), (s*26, 51, 18), 1.6, METAL[3], .6)
        if s > 0:
            r.chip(lamp, (28, 61, 20), (2.43, 2.83, 2.5), TAR[0], METAL[4])
        else:
            r.bar(lamp, (-29, 57, 20), (-23, 63, 21), .73, METAL[1])
    r.gouge("mask", [(1, 63, 30), (3, 59, 35), (5, 54, 36), (8, 51, 34), (9, 48, 31)],
            1.4, BARK[0], IVORY[3])
    r.gouge("mask", [(-2, 56, 36), (-1, 53, 40), (-2, 50, 42)], .78, IVORY[0], IVORY[4])
    r.chip("mask", (14, 60, 22), (2.15, 2.75, 3.5), BLOOM[0], IVORY[1])
    r.bar("mask", (7, 54, 35), (4, 52, 36), .89, METAL[3], .67)

    def pose(t=0, walk=False, wind=0, strike=0, hit=0, fall=0):
        p = dict(offset=(0, walk*1.25*abs(sin(t))-17*fall, -3*wind+7*strike-4*hit),
                 back=(-16*wind+7*strike-6*hit+8*fall, 0, 20*fall),
                 neck=(3*sin(t)-2*wind+35*strike-5*hit+45*fall, 3*sin(t), 0),
                 mask=(4*cos(t)+12*wind+11*strike+20*fall, 9*cos(t)-14*wind, 6*hit+20*fall),
                 tail=(14*cos(t), 14*sin(t), 0))
        for s in (-1, 1):
            p[f"lamp{s}"] = (7*sin(t)-16*wind-54*strike-33*fall, 0, s*8*cos(t))
            for j in (-1, 1):
                p[f"leg{s}_{j}"] = (walk*s*j*23*cos(t)-j*(15*wind+9*strike-44*fall), 0, s*14*fall)
        return p
    return r, motion(pose)


GUARDIANS = {
    "Thornhart": (thornhart, (128, 106, 164)),
    "Brassclaw": (brassclaw, (120, 88, 146)),
    "Mirebloom": (mirebloom, (128, 90, 138)),
    "Kilnmaw": (kilnmaw, (80, 78, 108)),
    "Solwarden": (solwarden, (90, 90, 132)),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    for name in args.names or GUARDIANS:
        build, size = GUARDIANS[name]
        rig, clips = build()
        calls = {"attack": {2: ["attack"]}, "death": {0: ["death"]}}
        build_variants({name: rig}, clips, size, args.preview, calls)


if __name__ == "__main__":
    main()
