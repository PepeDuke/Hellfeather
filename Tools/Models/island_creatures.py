"""The five smaller island creatures. Build like enemies.py with --preview.
The three frames before a bite take 270 ms, as in HellfeatherSim.WindUp.
"""
import argparse
from math import cos, sin, tau

from figure import build_variants, capsule, ellipsoid
from island_wear import SeasonedRig, mottled
from kit import color, glow_color


ink, soot, coal, ash, flint = color('slag shell', (26, 24, 23), (48, 45, 43), (70, 67, 63), (93, 89, 84), (137, 129, 117))
rust, bronze, brass, gold, gleam = color('battered brass', (84, 55, 37), (126, 87, 52), (168, 127, 70), (204, 167, 95), (242, 218, 160))
pine, patina, sage, lichen = color('patina', (43, 62, 58), (63, 88, 79), (95, 116, 100), (155, 168, 139))
bark, earth, buff, horn, bone = color('weathered horn', (77, 61, 46), (115, 92, 67), (153, 127, 92), (184, 162, 126), (217, 201, 168))
oxblood, brick, clay, rose, scar = color('dried rose', (83, 39, 33), (121, 57, 44), (155, 82, 57), (166, 100, 84), (198, 140, 101))
moss, olive, reed, straw = color('reed skin', (60, 68, 45), (88, 96, 59), (122, 129, 81), (166, 159, 102))
cinder, ember, fire = color('island eyes', (127, 54, 29), (182, 75, 35), (238, 141, 57))
light, pearl = glow_color('island eyes glow', (255, 228, 143), (223, 239, 207))


def jointed_legs(rig, sides, radius, shell, tip, joint):
    """Tripod gait. Each leg starts inside the thorax and ends on the floor."""
    for side in (-1, 1):
        for i, z in enumerate(sides):
            hip = (side * 5, 8, z)
            knee = (side * radius, 10, z * 1.5)
            foot = (side * (radius + 2), 0.6, z * 2)
            bone_name = 'left' if (i + side // 2) % 2 else 'right'
            rig.part(bone_name, capsule(hip, knee, 1.8, 1.4), shell)
            rig.part(bone_name, capsule(knee, foot, 1.7, 0.9), tip)
            rig.part(bone_name, ellipsoid(knee, (1.9, 2, 1.9)), joint)
            if (i, side) == (1, -1):
                rig.chip(bone_name, (knee[0]-1.25, 11, knee[2]), (1.3, 1.1, 1.4), ink, buff)


def scarab(r):
    """Oxidized wing cases. A beaten collar and cracked noon disc."""
    metal = mottled([bronze, brass, brass, gold], 21, 3)
    jointed_legs(r, (-6, 0, 6), 13, metal, mottled([bark, rust], 22, 3), bronze)
    r.part('root', ellipsoid((0, 10, -2), (10, 7, 12)), mottled([pine, soot], 24))
    r.part('root', ellipsoid((0, 13, 5), (10, 6, 5)), metal)
    r.gouge('root', [(-9, 15, 5), (-6, 17.4, 6), (-4, 18.4, 5), (-2, 18.4, 7)], 0.9, rust, gleam)
    r.part('head', ellipsoid((0, 11, 9), (7.5, 5.5, 5)), mottled([pine, patina, patina, sage], 29, 3))
    r.part('head', capsule((0, 13, 12), (0, 20, 13), 1.5), bronze)
    r.part('head', ellipsoid((0, 21, 13), (4.8, 4.8, 1.3)), metal)
    r.part('head', ellipsoid((0, 21, 13), (3.4, 3.4, 1.8)), mottled([gold, gold, gleam], 32, 2))
    r.part('head', ellipsoid((0, 21, 14), (1.8, 1.8, 1)), bronze)
    r.chip('head', (4.2, 23, 13), (1.8, 1.8, 2.2), rust, gleam)
    r.gouge('head', [(3.3, 22.8, 13), (1.8, 22, 14), (2, 20.8, 14), (0, 19.8, 14.5)], 0.65, rust, brass)
    for s in (-1, 1):
        wing = 'wing' + str(s)
        r.part(wing, ellipsoid((4.8*s, 13, -4), (5, 6, 10)), metal)
        r.part(wing, ellipsoid((4.8*s, 14, -4), (4.2, 5.8, 9)), mottled([pine, patina, patina, sage], 41+s, 3))
        for z in (-8, -3, 2):
            r.part(wing, capsule((s*2, 18.5, z-2), (s*8.6, 16, z+1), 0.95), metal)
            r.part(wing, ellipsoid((s*8.6, 16.4, z+1), (1, 1, 1)), gold)
        r.part('head', ellipsoid((s*4.8, 12, 12), (2, 1.9, 1.9)), ink)
        r.part('head', ellipsoid((s*5, 12.5, 13), (1.2, 1.1, 1.2)), light)
        r.part('head', capsule((s*5, 10, 12), (s*3, 8, 17), 1.7, 0.6), metal)
    r.gouge('wing-1', [(-2, 18.5, 2), (-4, 19, -1), (-4, 19.5, -4), (-7, 18.8, -6), (-8, 16, -10)], 1.05, ink, brass)
    r.chip('wing-1', (-8.4, 16, -10), (2.6, 2.8, 2.7), rust, gold)
    r.chip('wing1', (6, 19.5, -3), (2.1, 1.75, 1.9), pine, bronze)
    # Two bronze stitches hold the broken wing case together.
    for z, x in [(-2, -4), (-5, -5.3)]:
        r.part('wing-1', capsule((x-1.6, 19, z+0.6), (x+1.6, 19.25, z-0.6), 0.75), gold)


def slag_tick(r):
    """Charred plates break around a kiln-hot thorax. Hot horns over the jaw."""
    plate = mottled([soot, coal, coal, ash], 81, 3)
    jointed_legs(r, (-6, -2, 2, 6), 12, plate, mottled([soot, rust, cinder], 71, 3), coal)
    r.part('root', ellipsoid((0, 11, -2), (10, 9, 11)), mottled([rust, oxblood, cinder, ember], 72, 3))
    r.part('head', ellipsoid((0, 10, 8), (9, 6, 6)), plate)
    for s in (-1, 1):
        for i, z in enumerate((-8, -2, 4)):
            cap = (s * 5, 14, z)
            r.part('root', ellipsoid(cap, (6, 6, 3)), mottled([coal, ash, ash, flint], 84+i, 3))
            r.part('root', capsule(cap, (s*(7+i), 26-i*2, z-3), 3.8, 0.8), plate)
            r.part('root', capsule((s*3, 17, z), (s*2, 21-i, z-1), 1.5, 1), mottled([cinder, ember, ember, fire], 88, 2))
        r.part('head', capsule((s*6, 11, 12), (s*2, 10, 14), 1.6), cinder)
        r.part('head', ellipsoid((s*4, 11, 13.6), (1.4, 1.4, 1.4)), light)
        r.part('head', capsule((s*6, 8, 11), (s*4, 14, 17), 2.4, 0.7), mottled([rust, bronze, clay, buff], 86, 2))
        r.part('head', capsule((s*7, 11, 10), (s*12, 19, 9), 2.4, 0.7), plate)
    r.gouge('root', [(-10, 16, -9), (-7, 19, -7), (-6, 19.6, -4), (-7, 19, -2), (-4, 19.3, 2)], 1.1, ember, soot)
    r.gouge('root', [(10, 13, -4), (9, 17, -2), (6.6, 20, -3), (6, 21.3, -5)], 1.0, cinder, flint)
    r.chip('root', (8, 23.8, -5), (2.3, 3, 2.4), coal, flint)
    r.chip('head', (-12, 19, 9), (2.8, 2.9, 2.3), rust, flint)
    r.gouge('head', [(-6, 14, 10), (-3.4, 15, 10), (-1, 15.5, 8), (1, 16, 8)], 0.9, ember, soot)


def skipper(r):
    """Bullfrog with a throat sac, paddle toes and a rose lily on its back."""
    hide = mottled([moss, olive, reed, reed, straw], 57, 4)
    r.part('root', ellipsoid((0, 9, -3), (10, 7, 11)), mottled([moss, olive, olive, reed], 54))
    r.part('head', ellipsoid((0, 12, 6), (11, 6, 8)), hide)
    r.part('head', ellipsoid((0, 9.3, 8), (10, 3.3, 7)), ink)
    r.part('head', ellipsoid((0, 7, 8), (10, 4, 7)), mottled([buff, straw, horn, bone], 58, 4))
    for s in (-1, 1):
        leg = 'left' if s > 0 else 'right'
        r.part(leg, ellipsoid((s*10, 6, -6), (5.5, 6, 8)), mottled([pine, moss, olive, reed], 59+s))
        for x, y, z in [(12, 11, -7), (14, 9, -6), (13, 9, -10), (11, 11, -4)]:
            r.part(leg, ellipsoid((s*x, y, z), (1.1, 1, 1.2)), reed if z % 2 else olive)
        r.part(leg, capsule((s*8, 10, 5), (s*11, 2, 9), 2.4, 1.5), hide)
        for t in range(3):
            r.part(leg, capsule((s*11, 2, 9), (s*(8+3*t), 1, 13), 1.2, 0.95), buff)
        eye = (s*7, 16, 8)
        r.part('head', ellipsoid(eye, (4.6, 5, 4.6)), hide)
        r.part('head', ellipsoid((s*7, 17, 10), (3.4, 3.7, 3.9)), mottled([bronze, brass, gold, gleam], 63+s, 2))
        r.part('head', ellipsoid((s*7, 17, 12.7), (2.9, 1.3, 1.6)), ink)
        r.part('head', ellipsoid((s*7-1, 17.6, 13.5), (1, 0.9, 0.8)), light)
        r.part('head', ellipsoid((s*2.7, 14, 13.5), (1.1, 0.75, 0.7)), moss)
    # A healed slash crosses the brow, missing the golden iris.
    r.gouge('head', [(-10.5, 18, 8), (-8, 20.6, 8.5), (-5.5, 19.8, 8), (-3, 17.2, 9), (0, 16, 11)], 0.83, bark, scar)
    r.gouge('right', [(-11, 12, -9), (-13, 10.2, -7), (-14, 10, -5), (-15, 8, -4)], 0.93, oxblood, buff)
    for i in range(7):
        a = i*tau/7
        petal = [brick, clay, rose, scar] if i%2 else [oxblood, brick, brick, rose]
        r.part('root', capsule((0, 15, -6), (8*cos(a), 19+i%2*2, 8*sin(a)-6), 3.4, 1.3), mottled(petal, 50+i, 3))
    r.part('root', ellipsoid((0, 19, -6), (4, 3.2, 4)), mottled([earth, brass, straw, gold], 61, 2))
    r.chip('root', (-6.5, 21, -2.4), (2.2, 2.6, 2), oxblood, rose)
    r.gouge('root', [(8, 19, -5), (6.2, 19, -6), (4.7, 18.5, -5.8)], 0.8, oxblood, scar)


def hermit(r):
    """A little dock scavenger wearing a broken striped amphora."""
    shell = mottled([oxblood, brick, brick, clay], 38, 3)
    glaze = mottled([earth, buff, horn, bone], 39, 3)
    jointed_legs(r, (-5, 0, 5), 14, shell, buff, clay)
    r.part('root', ellipsoid((0, 9, 1), (10, 6, 10)), shell)
    r.part('root', ellipsoid((0, 16, -4), (11, 11, 10)), mottled([rust, bronze, clay, earth, buff], 37, 4))
    for y, rad in [(14, 11), (17, 11), (22, 9)]:
        r.part('root', ellipsoid((0, y, -4), (rad+0.5, 1, rad)), patina if y == 17 else glaze)
    r.part('root', ellipsoid((0, 26, -4), (6.2, 2.2, 6.2)), bronze)
    r.part('root', ellipsoid((0, 28, -4), (7.5, 1.7, 7.5)), glaze)
    r.part('root', ellipsoid((0, 29, -4), (5.7, 1.3, 5.7)), ink)
    r.chip('root', (-4.2, 29, -0.5), (3.8, 3.9, 4), bark, bone)
    r.chip('root', (6, 28.5, -7), (2.5, 1.9, 2.2), earth, bone)
    r.gouge('root', [(-4, 26, 0), (-6.5, 23, 0), (-7.4, 21, 2.2), (-10, 18, 0),
                      (-10.7, 15, -1.6), (-9, 12, 0)], 0.9, ink, horn)
    r.gouge('root', [(2, 25, -9.4), (5, 23, -10.2), (7.5, 22, -9), (9, 18, -10.2)], 1, bark, bone)
    # Salvaged metal staples bridge the cracked earthenware.
    for x, y, z in [(-7, 22, 1.2), (-9.8, 18, 0.2), (-10.2, 14, -1)]:
        r.part('root', capsule((x-0.7, y, z-1.6), (x+0.6, y, z+1.6), 0.8), patina)
        for end in (-1, 1):
            r.part('root', ellipsoid((x+0.7*end, y, z+1.6*end), (1.1, 1, 1)), brass)
    for s in (-1, 1):
        r.part('head', capsule((s*4, 9, 8), (s*5, 18, 11), 1.7), shell)
        r.part('head', ellipsoid((s*5, 18, 11), (2.8, 3, 2.8)), ink)
        r.part('head', ellipsoid((s*5, 19, 13), (1.35, 1.3, 1.4)), pearl)
        r.part('head', capsule((s*7, 8, 5), (s*11, 9, 12), 2.8), rust)
        r.part('head', ellipsoid((s*11, 9, 12), (4, 4, 4)), shell)
        for y in (6, 12):
            r.part('head', capsule((s*11, 9, 13), (s*10, y, 18), 2.9, 0.8), mottled([brick, clay, clay, scar], 36, 3))
    r.chip('head', (-10, 12, 18), (2.2, 2.6, 2.4), oxblood, horn)
    r.gouge('head', [(14, 11.5, 12), (12, 13, 13), (10.5, 11.8, 15)], 0.83, oxblood, scar)


def moth(r):
    """Lantern mimic. Eye spots and long trailing tails read from above."""
    fur = mottled([earth, buff, horn, bone], 143, 3)
    scale = mottled([pine, patina, sage, lichen], 147, 3)
    r.part('root', ellipsoid((0, 20, -3), (4.8, 4.8, 12)), mottled([soot, bark, earth], 149))
    for z in (-12, -9, -6):
        r.part('root', ellipsoid((0, 20, z), (4.6, 4.6, 1.2)), scale)
    r.part('head', ellipsoid((0, 21, 7), (6.6, 6, 6)), fur)
    for s in (-1, 1):
        wing = 'wing' + str(s)
        r.part(wing, capsule((s*3, 21, -1), (s*19, 20, -9), 4, 6), scale)
        r.part(wing, capsule((s*19, 20, -9), (s*17, 15, -22), 3.2, 0.6), mottled([sage, lichen, bone], 159, 2))
        r.part(wing, ellipsoid((s*15, 22, 4), (13.5, 2.5, 8.5)), mottled([soot, bark, earth], 142+s))
        r.part(wing, capsule((s*4, 22, 4), (s*28, 24, 12), 3.5, 1.4), fur)
        r.part(wing, ellipsoid((s*15, 23, 3), (11, 2, 6)), scale)
        for x, z in [(25, 0), (12, -3), (19, -13)]:
            r.part(wing, capsule((s*8, 24, 3), (s*x, 23.8, z), 0.9, 0.55), lichen)
        for rad, y, shade in ((4.8, 24, ink), (3.4, 25, brass), (2.4, 25.5, bark), (1.3, 26, bone)):
            r.part(wing, ellipsoid((s*19, y, 4), (rad, 1, rad)), shade)
        r.part('head', ellipsoid((s*4, 22, 11), (2.8, 3.4, 2.8)), ink)
        r.part('head', ellipsoid((s*4, 22, 13), (1.4, 1.6, 1.6)), pearl)
        r.part('head', capsule((s*2, 23, 9), (s*9, 31, 14), 1.3, 0.75), brass)
    # Uneven bites through both membranes. The outer veins survive as
    # splinters and the two tails stay attached throughout the wing beat.
    r.chip('wing-1', (-26, 22, 1), (3.6, 4, 3.7), soot, buff)
    r.gouge('wing-1', [(-24, 21.8, 1), (-21, 23.5, -0.5), (-18, 24, 0.3),
                       (-16, 24.7, 2.1)], 1.45, bark, horn)
    r.chip('wing-1', (-16.5, 24.5, 5), (1.6, 4, 1.5), soot, horn)
    r.chip('wing1', (25, 23, 8.2), (3.3, 4.2, 2.7), bark, buff)
    r.chip('wing1', (13, 22, -11), (3, 5, 3.7), soot, lichen)
    r.gouge('wing1', [(24, 22, -10), (20, 23.7, -9.4), (18, 24, -6.5),
                      (14, 24, -6)], 1.55, pine, lichen)
    r.chip('head', (9, 31, 14), (2.2, 2.4, 2.5), bark, buff)
    r.gouge('head', [(-6, 23, 7), (-5, 25, 9), (-3, 25.3, 10.4)], 0.72, earth, bone)


def creature(name, make, preview):
    flying = make is moth
    r = SeasonedRig()
    r.bone('root', (0, 20 if flying else 10, 0))
    r.bone('head', (0, 20 if flying else 11, 5), 'root')
    for s, leg in ((1, 'left'), (-1, 'right')):
        r.bone(leg, (0, 8, 0), 'root')
        r.bone('wing' + str(s), (3*s, 21 if flying else 13, 2), 'root')
    make(r)

    def pose(stride=0, lift=0, pitch=0, head=0, advance=0, wings=0, fall=0):
        return dict(offset=(0, lift, advance), root=(pitch, 0, fall), head=(head, 0, 0),
                    left=(stride, 0, 0), right=(-stride, 0, 0),
                    **{'wing1': (0, 0, wings), 'wing-1': (0, 0, -wings)})

    def cycle(i, moving):
        step, bob = sin(i*tau/8), cos(i*tau/8)
        hop = 5 if make is skipper else 1
        altitude = 2*step if flying else hop*abs(step) if moving else 0
        wing = 32*bob if flying else (11 if moving else 4)*(1+bob)
        return pose(step*23 if moving else 0, altitude, bob*3, -step*6, wings=wing), (65 if moving else 98 if flying else 145)

    drop = 16 if flying else 7
    clips = [
        ('idle', True, [cycle(i, False) for i in range(8)]),
        ('walk', True, [cycle(i, True) for i in range(8)]),
        ('attack', False, [(pose(0, 1, -6, -8, -1, 14), 90), (pose(0, 1, -12, -16, -3, 27), 90),
                           (pose(0, 2, -17, -19, -4, 38), 90), (pose(0, 1, 12, 12, 8, -6), 78),
                           (pose(0, 0, 8, 5, 4, 4), 108), (pose(), 130)]),
        ('hit', False, [(pose(0, 1, -14, -10, -3, 17), 105), (pose(), 95)]),
        ('death', False, [(pose(0, 2, -17, -4, -2, 31), 110), (pose(15, 0, -7, 0, -4, 27, 24), 130),
                          (pose(20, -drop*0.5, 3, 10, -5, 9, 56), 130), (pose(18, -drop, 3, 9, -5, 0, 81), 450)])]
    build_variants({name: r}, clips, (84, 62, 80), preview,
                   calls={'attack': {2: ['attack']}, 'death': {0: ['death']}})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true')
    parser.add_argument('names', nargs='*')
    args = parser.parse_args()
    species = {'SunScarab': scarab, 'SlagTick': slag_tick, 'ReedSkipper': skipper,
               'PotHermit': hermit, 'PineMoth': moth}
    for kind in args.names or species:
        creature(kind, species[kind], args.preview)
