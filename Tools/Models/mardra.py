"""Mardra Hobb. Build with python Tools/Models/enemies.py Mardra --preview.

The wing bones carry the secondaries and a separate wrist fans the primaries.
All timings are authored at playback speed 1, including the long first swing.
"""
import math

import numpy as np

from figure import capsule, column, ellipsoid, where
from kit import EYE_PALE, color, hash2, pick
from people import Body, flat, speckled


PLUME = color('millpond', (17, 15, 28), (32, 29, 48), (48, 47, 69), (74, 80, 107), (113, 141, 169))
RIME = color('rime', (47, 103, 138), (74, 171, 209), (141, 226, 242), (233, 255, 255))
BONE = color('bleached', (118, 100, 91), (173, 151, 129), (220, 207, 176), (255, 240, 218))
WOOL = color('widow', (55, 22, 38), (88, 30, 45), (122, 42, 51), (169, 57, 48))
IRON = color('tithe', (68, 66, 77), (131, 146, 160), (213, 227, 233))
GILT = color('gilt', (152, 94, 40), (230, 173, 91))


def quill(r, bone, a, end, width, index, frost=False):
    """Cambered blade with a dark trailing edge, chipped barbs and a pale shaft."""
    x0, y0, z0 = a
    dx, dy, dz = np.subtract(end, a)
    length = math.hypot(dx, dy)

    def coordinates(x, y):
        t = ((x-x0)*dx + (y-y0)*dy) / length**2
        cross = ((y-y0)*dx - (x-x0)*dy) / length * np.sign(x0)
        return t, cross - width * 2.8 * t * (1-t)

    def blade(x, y, z):
        t, v = coordinates(x, y)
        taper = width * np.minimum(1, 0.6 + t * 1.6) * (1 - np.clip((t-0.58)*1.95, 0, 0.9))
        nicks = (t > 0.48) & (v < -0.75) & ((t * length - v + index) % 8 < 1.2)
        return ((t > -0.03) & (t < 1) & (np.abs(v) < taper) & ~nicks &
                (np.abs(z - z0 - dz*t + v*0.23) < 1.55 - 0.58*t))

    def ink(x, y, z, pose):
        t, v = coordinates(x, y)
        tone = np.where(v < -width*0.52, PLUME[0], PLUME[1+index % 2])
        tone = np.where((v > width*0.72) | (np.abs(v) < 0.48), PLUME[3], tone)
        if frost:
            ice = t + 0.04*np.sin(2*v + index) + pose.get('ice', 0)*0.28
            tone = np.where(ice > 0.76, RIME[0], tone)
            tone = np.where(ice > 0.86, RIME[1], tone)
            tone = np.where(ice > 0.95, RIME[2], tone)
            tone = np.where(ice > 1.10, RIME[3], tone)
        return tone
    border = np.array([2*width, 2*width, 4])
    blade.box = np.minimum(a, end) - border, np.maximum(a, end) + border
    r.part(bone, blade, ink)


def wings(r, s, side):
    arm, hand = side+'_wing', side+'_fan'
    start, wrist = (s*6, 53, -5), (s*24, 62, -8)
    r.bone(arm, start, 'chest')
    r.bone(hand, wrist, arm)
    r.part(arm, capsule(start, wrist, 5, 3.8), PLUME[1])
    for i in range(6):
        quill(r, arm, (s*(7+i*3), 54+i*1.6, -6-i*0.4),
              (s*(9+i*4.2), 34+i*1.5, -12-i*0.4), 3.4, i, i%2 == 0)
    # Layered fingers of uneven length, like the broken teeth of a mill wheel.
    for i, (x, y) in enumerate([(32, 36), (40, 35), (43, 42), (50, 44), (55, 50), (54, 57), (61, 64)]):
        quill(r, hand, (s*23, 58+0.8*i, -9+0.55*i), (s*x, y, -13+i*0.55), 3.7, i, True)
    for i in range(5):
        quill(r, hand, (s*23, 61, -5.8), (s*(28+i*4), 48+i*4, -7+i*0.45), 3.1, i+1)
        quill(r, arm, (s*(6+i*3), 54+i*1.6, -3.2-i*0.4), (s*(11+i*3.4), 43+i*2.7, -6), 3.4, i)
    r.part(arm, capsule(start, wrist, 3.7, 2.9), PLUME[2])
    for i in range(3):
        quill(r, arm, (s*(11+5*i), 55+i*2.5, -5), (s*(18+5*i), 65+i*3, -9), 2.3, i, True)


def grey_ring(r):
    # Held vertically, facing slightly upwards so it reads from the game camera.
    r.bone('ring', (-16, 33, 12), 'r_elbow')

    def hoop(x, y, z):
        return (np.hypot(x+16, y-32) - 6.1)**2 + (z-13)**2 < 1.58**2

    def silver(x, y, z, pose):
        notch = np.cos(12*np.arctan2(y-32, x+16))
        rim = np.hypot(x+16, y-32)
        metal = np.where(notch > 0.45, IRON[0], np.where(rim > 6, IRON[2], IRON[1]))
        flare = pose.get('ringlight', 0)
        return np.where((rim < 5.65+0.45*flare) | (notch > 0.85), RIME[1+flare], metal)
    hoop.box = np.array([-24, 24, 11]), np.array([-8, 40, 15])
    live = lambda p: not p.get('shattered')
    r.part('ring', hoop, silver, live)
    for s in (-1, 1):
        for v in (-1, 1):
            r.part('ring', capsule((-16+4*s, 32+4*v, 13), (-16+5.4*s, 32+5.4*v, 13), 1.75, 0.85),
                   lambda x,y,z,p: RIME[1+p.get('ringlight', 0)], live)
    r.part('ring', ellipsoid((-16,32,13),(1.65,2.7,1.4)), EYE_PALE[0],
           lambda p: p.get('ringlight') == 2 and live(p))


def mardra():
    b = Body(shoulder=10, waist=7.8, depth=6.2, bust=1.1)
    r = b.rig
    dress = speckled(WOOL[0:3], 310, 3, 10)
    scales = speckled(IRON[:2], 311, 3, 1.5)
    for s, side in ((-1, 'r'), (1, 'l')):
        wings(r, s, side)
        hip, hock = side+'_hip', side+'_knee'
        knee = (s*5.7, 13, -3)
        r.bone(hip, (s*4, 30, 0), 'root')
        r.bone(hock, knee, hip)
        r.part(hip, capsule((s*4, 30, 0), knee, 3.4, 2.3), PLUME[2])
        r.part(hock, capsule(knee, (s*6.2, 2, 1), 2.3, 1.7), scales)
        for dx in (-4, 0, 4):
            r.part(hock, capsule((s*6.2, 2.2, 1), (s*6.2+dx, 0.9, 10-abs(dx)*0.6), 1.6, 0.65), BONE[1])
    # A wine-red working dress, torn unevenly around the legs, and a stained
    # apron bearing the same broken circle as the hand.
    _, rx, rz = b.skirt(dress, hem=13, flare=6, wave=0)
    r.parts.pop()
    def hem(x,y,z):
        lane = np.floor(np.arctan2(x,z)*8)
        return y > 13 + hash2(lane,0,320)*6 + 0.25*z
    b.part('root', where(column(13, 39, rx, rz, flat(0.3)), hem), dress)
    b.torso(dress)
    def apron(x,y,z,p):
        stain = hash2(np.floor(x/1.8), np.floor(y/3.5), 315)
        cloth = np.where(stain < 0.55, BONE[1], BONE[2])
        border = (np.abs(x) > 5.6) | (np.abs(np.hypot(x, y-30)-3.4) < 0.85) | ((np.abs(x)<0.85)&(y<28))
        return np.where(border | (y < 20 + 5*stain), WOOL[1], cloth)
    b.apron(apron, hem=15, low_half=6.6, bib_half=4.5, straps=WOOL[0], flare=6, grow=1.6)
    b.belt(PLUME[0], y=37, buckle=GILT[1], height=3.3)
    for s in (-1, 1):
        side = b.arm(s, (s*10, 52, 0), (s*14, 43, 2), (s*16, 35, 9), dress, scales,
                     BONE[1], r=3.1, cuff=GILT[0])
        for i in range(3):
            b.part(side+'_elbow', capsule((s*(14+i*1.5), 33, 10), (s*(14+i*1.5), 28+i%2, 12), 1.05, 0.45), PLUME[0])
        for i in range(4):
            quill(r, 'chest', (s*(3+2*i), 55, 5), (s*(5+4*i), 45+3*i, 8-i*1.6), 3, i, i==3)
    grey_ring(r)
    # The articulated throat and skull. The lower bill opens on the howl.
    r.bones['head'] = (np.array((0, 56, 1)), 'chest')
    r.bone('skull', (0, 64, 5), 'head')
    r.bone('jaw', (0, 65, 9), 'skull')
    b.part('head', capsule((0,53,0), (0,66,5), 4.7, 3.3), scales)
    b.part('skull', ellipsoid((0,68,5.5), (6.1,6.6,6.1)), speckled(BONE[1:3], 316, 3, 6))
    b.part('skull', ellipsoid((0,70,2), (7.4,6.2,6.4)), speckled(PLUME[1:4], 317))
    for s in (-1, 1):
        for i in range(3):
            quill(r, 'skull', (s*4, 68+i*2, 4), (s*(14-i*3), 73+i*4.4, -5), 2.6, i, i == 2)
        b.part('skull', capsule((s*5, 69, 7), (s*2, 68, 11), 2.6, 2.3), PLUME[0])
        b.part('skull', capsule((s*5, 69.5, 9), (s*2, 68, 12), 1.45, 1.25), EYE_PALE[0])
        b.part('skull', capsule((s*5, 72, 9), (s, 70, 11), 1.65, 1.3), BONE[2])
        b.part('skull', capsule((s*5, 66, 8), (s*4, 61, 7), 1.6, 0.5), BONE[2])
    b.part('skull', capsule((0,72,10),(0,78,6),1.6,0.65), GILT[1])
    b.part('skull', capsule((0,67,10),(0,66,16),2.7,1.6), PLUME[2])
    b.part('skull', capsule((0,67,15),(0,63,18),1.6,0.65), PLUME[1])
    b.part('jaw', capsule((0,64,9),(0,63,15),1.85,0.85), PLUME[0])
    r.scale = 0.88
    return r, clips()


def pose(chest=(7, 0, 0), wings=(12, -62, 18), right=None, neck=(5, 0, 0),
         skull=(-3, 0, 0), jaw=0, reach=6, lift=0, ward=0, ice=0, light=0, **extra):
    """Wing tuples give shoulder elevation, wrist curl and backsweep.
    Counter-rotate the ring as her arm lifts, keeping its face in view."""
    p = {'chest': chest, 'head': neck, 'skull': skull, 'jaw': (jaw, 0, 0),
         'r_shoulder': (-reach, 0, -lift), 'r_elbow': (-reach*0.44, 0, 0),
         'l_shoulder': (-ward, 0, 8), 'ring': (reach*1.44-20, 0, lift),
         'ice': ice, 'ringlight': light, **extra}
    for side, s, (rise, curl, sweep) in (('l', 1, wings), ('r', -1, right or wings)):
        p[side+'_wing'] = (0, sweep*s, rise*s)
        p[side+'_fan'] = (0, sweep*s*0.23, curl*s)
    return p


def motion(keys):
    """Interpolate key angles with variable spacings. Durations refer to
    individual samples, so a held threat costs just one voxel frame."""
    frames = []
    for i, (p, *durations) in enumerate(keys):
        for j, ms in enumerate(durations):
            if j == 0:
                frames.append((p, ms))
                continue
            q = keys[i+1][0]
            t = j / len(durations)
            sample = {}
            for k in p.keys() | q.keys():
                a, b = p.get(k, (0, 0, 0)), q.get(k, (0, 0, 0))
                if isinstance(a, tuple):
                    sample[k] = tuple(x + t*(y-x) for x, y in zip(a, b))
                else:
                    sample[k] = a
            frames.append((sample, ms))
    return frames


def clips():
    idle = motion([
        (pose(), 290, 200),
        (pose((3, -3, 1), (16,-59,18), skull=(-7,17,7), lift=4, light=1), 230, 150),
        (pose((4,-3,1), (15,-55,19), skull=(-2,-11,-5), jaw=6, light=1), 320, 220),
        (pose((9,1,0), (11,-67,22), skull=(2,-6,0), reach=4), 240, 230),
        (pose(), 110),
    ])
    walk = []
    for i in range(8):
        phase = i*math.pi/4
        step, knee, bob = math.cos(phase), math.sin(phase), math.cos(phase*2)
        p = pose((11+2*bob, -7*step, 3*knee), (12-bob*2, -69+step*4, 25),
                 right=(12-2*bob,-69-step*4,25), neck=(6-4*bob, 4*step, 0),
                 skull=(-8,0,0), reach=8-10*step, ward=12*step,
                 offset=(1.1*knee, -0.75-0.8*bob, 0))
        for s, side in ((1,'r'),(-1,'l')):
            bend = max(0, knee*s)
            p[side+'_hip'] = (-15*s*step-19*bend, 0, 0)
            p[side+'_knee'] = (42*bend, 0, 0)
        walk.append((p, 94))

    # Set the right foot. Turn the hips away, lift the wrist and hold the
    # primary feathers still for one beat before scything across the front.
    attack = motion([
        (pose((10,-4,0), (9,-60,18), right=(11,-54,19)), 80, 90),
        (pose((16,-26,6), (0,-48,23), right=(20,-38,0), neck=(7,20,-7),
              lift=15, ward=14, ice=0.25), 110, 110),
        (pose((3,-46,9), (-6,-53,8), right=(29,-9,-18), neck=(8,33,-7),
              reach=18, lift=34, ward=32, ice=0.7, light=1), 130),
        (pose((-5,-53,12), (-7,-59,12), right=(34,-3,-18), neck=(10,40,-9),
              skull=(4,9,0), reach=23, lift=44, ward=43, ice=1, light=2), 150),
        (pose((0,-43,7), (-6,-60,20), right=(28,0,-28), neck=(10,31,-7),
              jaw=16, reach=22, lift=46, ward=38, ice=1, light=2), 80),
        (pose((11,-26,3), (-3,-61,34), right=(15,2,-30), neck=(9,24,-3),
              jaw=21, reach=29, lift=46, ward=16, ice=1, light=2), 50),
        (pose((21,-4,0), (6,-66,46), right=(4,5,-45), jaw=29, reach=32,
              lift=37, ward=-12, ice=1, light=2, offset=(0,-1,2)), 50),
        # StrikeFrame = 9, 850 ms. Drive the head and shoulder past the toes.
        (pose((25,29,-4), (13,-65,38), right=(-6,1,-57), neck=(2,-21,0),
              jaw=36, reach=38, lift=24, ward=-20, ice=1, light=2, offset=(0,-2,4)), 48),
        (pose((23,58,-10), (16,-52,30), right=(-14,1,-64), neck=(3,-28,3),
              jaw=20, reach=48, lift=5, ward=-26, ice=1, light=1, offset=(1,-2,3)), 55),
        (pose((22,69,-12), (14,-45,10), right=(-19,-9,-67), neck=(4,-33,6),
              reach=51, ward=-23, ice=0.75, offset=(2,-2,1)), 90, 67),
        (pose((18,35,-7), (6,-56,8), right=(-9,-38,-26), neck=(3,-29,6),
              reach=23, ward=-10, ice=0.35), 90, 100),
        (pose((10,5,0), (10,-67,15), right=(7,-68,12)), 100),
    ])
    ringpull = motion([
        (pose((10,1,0), (8,-60,22)), 120, 115),
        (pose((14,9,1), (4,-58,22), reach=19, lift=8, light=1), 120, 120),
        (pose((6,16,-3), (10,-70,30), reach=40, lift=13, ward=-18,
              neck=(7,-13,4), light=1), 170, 155),
        (pose((-4,19,-7), (17,-72,35), reach=65, lift=12, ward=-23,
              neck=(10,-14,2), light=2, ice=0.45), 225),
        (pose((-6,20,-7), (20,-68,38), reach=68, lift=15, ward=-26,
              neck=(12,-14,3), light=1, ice=0.6), 185),
        (pose((-5,23,-7), (22,-62,40), reach=74, lift=15, ward=-32,
              neck=(12,-14,3), light=2, ice=0.92), 270),
        (pose((7,25,-7), (20,-60,38), reach=64, lift=14, ward=-34,
              neck=(12,-14,3), light=2, ice=1), 120),
        (pose((-14,-8,3), (8,-60,18), reach=40, lift=29, ward=15,
              jaw=25, light=2, ice=1), 90),
        (pose((-5,-18,4), (15,-61,6), reach=20, lift=12, light=1), 110, 95),
        (pose(), 105),
    ])
    broodcall = motion([
        (pose((8,0,0), (9,-63,22)), 115, 110),
        (pose((21,0,0), (2,-69,28), neck=(20,0,0), reach=14, ward=20), 140, 135),
        (pose((24,0,0), (-7,-63,22), neck=(22,0,0), reach=28, ward=36, light=1), 140),
        (pose((12,0,0), (4,-44,16), skull=(-17,0,0), jaw=10, lift=16, light=1), 100, 90),
        (pose((-8,0,0), (23,-6,7), neck=(-9,0,0), jaw=24, lift=34, light=2, ice=0.6), 90, 80),
        (pose((-15,0,0), (33,6,0), neck=(-20,0,0), skull=(-12,0,0),
              jaw=42, lift=50, ward=-18, light=2, ice=1), 125),
        (pose((-11,0,0), (28,9,-4), neck=(-18,5,0), jaw=36, lift=48, ice=1), 190, 135),
        (pose((2,0,0), (9,-21,0), neck=(-4,0,0), jaw=21, lift=23, ice=0.4), 150, 125),
        (pose(), 125),
    ])
    moult = motion([
        (pose((10,0,0), (7,-59,12), light=1), 130, 120),
        (pose((19,0,0), (-4,-74,-22), neck=(16,0,0), reach=24, ward=24, ice=0.2), 140, 120),
        (pose((28,0,0), (-9,-87,-51), neck=(18,0,0), reach=38, ward=38, light=2, ice=0.5), 170),
        (pose((31,0,0), (-7,-95,-55), neck=(21,0,0), reach=41, ward=41, light=1, ice=0.8), 210),
        (pose((33,0,0), (-2,-97,-58), neck=(18,0,0), reach=37, ward=37, light=2, ice=1), 155),
        (pose((19,0,0), (7,-64,-45), neck=(5,0,0), jaw=14, lift=18, light=2, ice=1), 90),
        (pose((4,0,0), (15,-43,-15), neck=(-2,0,0), jaw=24, lift=37, light=2, ice=1), 65),
        (pose((-10,0,0), (12,3,4), neck=(-10,0,0), jaw=39, lift=62, light=2, ice=1,
              offset=(0,4,0)), 105),
        (pose((-7,0,0), (-9,13,10), neck=(-9,0,0), jaw=36, lift=44, light=2, ice=1,
              offset=(0,5,0)), 95, 90),
        (pose((15,0,0), (-14,-2,15), neck=(13,0,0), jaw=20, ice=0.65,
              offset=(0,-3,0)), 130, 110, 100),
        (pose(), 120),
    ])
    hit = [(pose((-9,0,-7), (18,-53,25), skull=(-12,2,-9)), 100),
           (pose((0,0,-4), (14,-50,20)), 120)]
    slump = pose((32,6,-6), (-13,-47,26), neck=(21,3,5), skull=(9,0,0), reach=-7, ward=-9)
    stagger = motion([
        (pose((-15,-12,6), (6,-44,20), reach=33, jaw=16), 110, 100),
        (slump, 380),
        (pose((28,3,-4), (-11,-50,24), neck=(17,0,6), reach=-3), 500),
        (slump, 500),
        (pose((26,3,-4), (-8,-51,22), neck=(13,0,5), reach=-5), 390, 240),
        (pose(), 280)
    ])
    death = motion([
        (pose((-10,-8,-4), (15,-43,12), skull=(-16,0,0), jaw=27, light=2), 120, 110),
        (pose((-17,4,-4), (18,-24,-8), jaw=36, reach=56, ice=1, light=2), 155),
        (pose((2,7,-4), (1,-13,5), jaw=22, reach=26, shattered=True), 120),
        (pose((29,6,-4), (-12,-15,12), neck=(16,0,0), offset=(0,-11,0),
              l_knee=(86,0,0), r_knee=(86,0,0), shattered=True), 130, 120),
        (pose((72,0,0), (-6,-21,2), neck=(13,0,0), offset=(0,-23,0),
              l_knee=(91,0,0), r_knee=(91,0,0), shattered=True), 105),
        (pose((89,0,0), (-10,-28,0), neck=(1,0,0), offset=(0,-30,0),
              l_knee=(95,0,0), r_knee=(95,0,0), shattered=True), 500),
    ])
    return [('idle', True, idle), ('walk', True, walk), ('attack', False, attack),
            ('hit', False, hit), ('death', False, death), ('ringpull', False, ringpull),
            ('broodcall', False, broodcall), ('moult', False, moult), ('stagger', False, stagger)]
