"""Generate Wren's attacks (mono PCM, deterministic 44.1 kHz).
Run python Tools/Sounds/combat.py. Reuses Hellfeather's own sound library.
"""
import numpy as np

from mardra import Cue, ROOT, sample
from swing import RATE, slice_burst, swish, thump, write


def bake(filename, cue):
    path = ROOT / (filename + '.wav')
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, cue.mix)


def swings():
    for v in range(1, 5):
        for axe in (True, False):
            folder = 'Swing/Axe/' if axe else 'Swing/Fist/'
            speed = 1 + .044 * (v - 2)
            for i, (part, freq, duration) in enumerate((
                    ('start', 365, .16), ('whoosh', 1060, .22), ('end', 486, .17))):
                c = Cue(duration, 844 + v * 3 + i)
                hz = freq * speed
                if axe:
                    c.put(0, swish(c.rng, duration, .24, hz / 3, hz, hz / 4, 1.6, .045), .86)
                    c.bell(.029, 557 * speed, .19, .035)
                else:
                    c.air(0, duration, hz * .67, .78, .019, .032)
                bake(f'{folder}{part}_{v}', c)
            c = Cue(.34 if axe else .19, 1220 + v)
            c.put(0, thump(c.rng, .31, 190 * speed, 81 if axe else 94, .055), .87)
            if axe:
                c.put(.004, slice_burst(c.rng, .11), .75)
                c.put(.015, sample(f'Swing/Blunt/hit_{v}', 1.19, .29), .66)
                c.bell(.018, 716 * speed, .25, .048)
            else:
                c.air(.003, .13, 726, .8, .002, .02)
            bake(f'{folder}hit_{v}', c)


def accent(c, kind, at):
    if kind == 'fire':
        c.air(at, .32, 487, .72, .023, .074)
        c.splinters(at + .01, .19, 12, .09)
    if kind == 'frost':
        c.bell(at, 1786, .25, .073)
        c.bell(at + .023, 2646, .16, .046)
        c.splinters(at + .013, .12, 9, .18)
    if kind == 'barbed':
        c.put(at, slice_burst(c.rng, .16), .69)
        c.bell(at, 786, .31, .038)
        c.air(at + .022, .094, 1024, .44, .005, .019)
    if kind == 'bone':
        for i, hz in enumerate((537, 401, 638)):
            c.bell(at + i * .028, hz, .25, .021)
        c.air(at + .011, .21, 222, .53, .036, .047)


def missiles():
    # Short wooden contact followed by a dry, damped shaft vibration.
    # No high sustained whistle, even on a whole volley.
    for i, kind in enumerate(('', 'fire', 'frost', 'barbed', 'bone')):
        c = Cue(.31 if i else .18, 970 + i)
        c.put(0, thump(c.rng, .145, 215, 83, .029), .92, .0005)
        c.air(0, .096, 915, .63, .002, .014)
        c.bell(.006, 376, .17, .022)
        c.air(.018, .117, 266, .66, .004, .026)
        accent(c, kind, .012)
        bake((kind + '_' if kind else '') + 'arrow_hit', c)
        if i:
            c = Cue(.36, 1040 + i)
            c.put(0, sample('bow_shot', 1.08, .35), .94)
            accent(c, kind, .018)
            bake(kind + '_arrow_loose', c)


def ice(name, speed, seconds, decay):
    """A generated take of cracking ice, from its first transient, dying off fast."""
    x = sample('../../Tools/Sounds/IceSources/' + name, speed, seconds + .1)
    start = np.argmax(abs(x) > .1 * abs(x).max())
    x = x[start:start + round(seconds * RATE)]
    return x * np.exp(-np.arange(len(x)) / RATE / decay)


def ice_wand():
    # The bone wands' Bone Shard. The fire wands' two sounds are finished
    # takes in Assets/Sounds, not baked here.
    # Cast: a glassy crack on the first sample, then a thin cold rush.
    c = Cue(.42, 1113)
    c.put(0, ice('cast_1', .72, .36, .1), 1, .0004, .06)
    c.put(.012, ice('cast_2', .6, .34, .07), .5, .0004, .06)
    c.put(0, swish(c.rng, .24, .035, 1500, 4200, 1300, 1.6, .045), .34, .001, .05)
    c.bell(.004, 2646, .13, .04)
    bake('bone_wand', c)
    # Hit: the shard bursts, a small knock gives it weight, chips scatter.
    c = Cue(.46, 1144)
    c.put(0, ice('hit_1', .74, .4, .16), 1, .0003, .06)
    c.put(.02, ice('hit_2', .62, .4, .12), .5, .0003, .06)
    c.put(0, thump(c.rng, .12, 420, 150, .022), .3, .0005)
    c.splinters(.03, .22, 14, .22)
    bake('bone_wand_hit', c)


def finishers():
    # Synchronize transients with the authored contacts and follow-through.
    c = Cue(.54, 3002)
    c.put(0, swish(c.rng, .42, .07, 270, 1020, 125, 1.8, .09), 1)
    c.put(.04, sample('Swing/Sword/hit_3', .86, .42), .72)
    c.bell(.046, 505, .27, .112)
    bake('finish_cleave', c)
    c = Cue(.59, 3003)
    c.put(0, sample('Swing/Sword/whoosh_1', 1.33, .24), .9)
    c.mass(.211, .94)
    c.splinters(.217, .21, 18, .16)
    bake('finish_thrust', c)
    c = Cue(.58, 3004)
    c.put(0, sample('crow_attack', .78, .56), .79)
    c.put(.091, sample('crow_attack', 1.24, .38), .56)
    c.air(.016, .39, 316, .92, .062, .08)
    bake('finish_crow', c)
    c = Cue(.62, 3005)
    c.bell(0, 596, .27, .042, True)
    for at, hz in ((.119, 340), (.169, 707), (.212, 532)):
        c.air(at, .35, hz, .73, .009, .083)
    c.splinters(.15, .31, 21, .135)
    bake('finish_cast', c)
    c = Cue(.79, 3006)
    for at, hz in ((0, 180), (.24, 246)):
        c.air(at, .52, hz, .95, .021, .13)
        c.air(at, .44, hz * 4, .56, .055, .097)
        c.put(at, thump(c.rng, .41, 183, 47, .112), .69)
    bake('finish_wave', c)
    c = Cue(.5, 3007)
    c.put(0, sample('bow_shot', .8, .45), .79)
    c.put(.008, swish(c.rng, .38, .11, 360, 1850, 219, 4, .06), .98)
    c.bell(.021, 836, .23, .082)
    bake('finish_pierce', c)
    c = Cue(.51, 3008)
    for i in range(4):
        c.put(i * .028, sample('bow_shot', 1.24 - i * .08, .39), .7)
        c.air(i * .028, .26, 800 + i * 172, .49, .018, .05)
    bake('finish_fan', c)


def waypoint():
    # A rush of flame opens into an ascending brass triad.
    c = Cue(1.37, 3114)
    c.put(0, swish(c.rng, .59, .25, 176, 738, 296, 1.7, .125), .81)
    c.air(.067, .85, 291, .64, .094, .225)
    c.splinters(.12, .4, 17, .08)
    for at, hz in ((.108, 293.66), (.194, 440), (.295, 587.33), (.413, 739.99)):
        c.bell(at, hz, .29, .272)
    bake('waypoint_lit', c)


if __name__ == '__main__':
    swings()
    missiles()
    ice_wand()
    finishers()
    waypoint()
