"""Rebuild the island guardians' dry mono cues. Run python Tools/Sounds/island.py."""
import numpy as np

from mardra import Cue, OUT, RATE, band, rubble, sample, swish, thump, times


def sun():
    # Three nested rings climbing into alignment. A bowed glass edge follows
    # the beam, with pairs of detuned partials beating against one another.
    c = Cue(.90, 412)
    for i, hz in enumerate((293, 440, 587)):
        at = .14 * i
        c.bell(at, hz, .44, .23)
        c.bell(at + .05, hz * 2.01, .25, .16)
        c.air(at, .32, 880, .28, .12, .09)
    c.bell(.10, 879, .58, .22, reverse=True)
    c.air(.33, .55, 246, .78, .5, .04)
    c.write_to(OUT / 'solwarden_align.wav')
    c = Cue(.81, 413)
    t = times(.74)
    glide = np.cumsum(597 + 489 * np.exp(-14*t) - 330*t) * (2*np.pi / RATE)
    c.put(0, (np.sin(glide) + .4*np.sin(glide*1.013)) * np.exp(-3.5*t), .47)
    c.put(0, swish(c.rng, .62, .08, 300, 2040, 330, 1.8, .14), .81)
    c.air(.03, .57, 300, .88, .028, .17)
    c.bell(.06, 1460, .28, .17)
    c.write_to(OUT / 'solwarden_ray.wav')


def kiln():
    # Two pulls of a bellows, a heavy belch and a spatter of coals.
    c = Cue(.86, 414)
    for at, duration in ((0, .29), (.29, .55)):
        c.air(at, duration, 128, .89, duration*.79, .062)
        c.air(at, duration, 860, .43, duration*.77, .05)
        c.put(at, sample('fireball_impact', .8, duration, reverse=True), .66)
        rubble(c, at, duration*.77, 14, .14)
    c.write_to(OUT / 'kilnmaw_bellows.wav')
    c = Cue(.85, 415)
    c.mass(.01, 1)
    c.air(0, .8, 177, .98, .064, .22)
    c.put(.017, sample('fireball_impact', 1.17, .81), .75)
    c.air(.07, .7, 1363, .56, .046, .24)
    rubble(c, .12, .62, 33, .23)
    c.write_to(OUT / 'kilnmaw_vent.wav')


def marsh():
    # Liquid resonances growing faster as sap rises through the stalk.
    c = Cue(.89, 416)
    c.air(0, .84, 331, .63, .73, .072)
    for i in range(12):
        u = i/12
        t = times(.097)
        phase = np.cumsum((106 + 206*u)*(1 + 16*t)) * (2*np.pi/RATE)
        c.put(.8*(1-(1-u)**1.45), np.sin(phase)*np.exp(-46*t), .34 + .4*u)
    c.put(.05, sample('Enemies/honey_death_2', .67, .78, reverse=True), .41)
    c.write_to(OUT / 'mirebloom_sap.wav')
    c = Cue(.55, 417)
    c.put(0, swish(c.rng, .27, .09, 309, 1180, 100, 1.4, .061), 1.05)
    c.put(.022, sample('Cutscene/gore_thud', 1.43, .36), .68)
    c.put(.044, thump(c.rng, .35, 327, 83, .052), .49)
    c.air(.035, .46, 1870, .55, .013, .113)
    rubble(c, .071, .35, 29, .28)
    c.write_to(OUT / 'mirebloom_snap.wav')


def quay():
    # An accelerating pawl, then the chain snapping taut under a bronze bell.
    c = Cue(.87, 418)
    for i, at in enumerate((0, .21, .37, .49, .59, .68, .75)):
        c.bell(at, 286 + 37*i, .53, .048)
        c.bell(at + .015, 1742 - i*61, .32, .03)
        c.put(at, sample('Swing/Blunt/hit_1', 1.14, .13), .51)
    c.air(.023, .84, 270, .85, .72, .07)
    c.write_to(OUT / 'brassclaw_winch.wav')
    c = Cue(.97, 419)
    c.mass(.03, .9)
    c.put(.015, sample('Swing/Sword/hit_3', .54, .71), .63)
    c.bell(.003, 214, .77, .26)
    c.bell(.008, 630, .44, .18)
    c.splinters(.08, .39, 21, .15)
    c.air(.046, .83, 171, .96, .08, .31)
    c.write_to(OUT / 'brassclaw_lock.wav')


def grove():
    # A quavering bugle over a breathy grunt. The charge breaks into hooves.
    c = Cue(.91, 420)
    t = times(.89)
    hz = np.interp(t, [0, .13, .43, .59, .89], [180, 277, 541, 551, 165])
    phase = np.cumsum(hz * (1 + .029*np.sin(t*56))) * (2*np.pi/RATE)
    tone = np.sin(phase) + .37*np.sin(phase*2) + .22*np.sin(phase*3)
    c.put(0, tone, .47, .28, .31)
    breath = band(c.rng.standard_normal(len(t)), 150, 920)
    c.put(.005, breath * (.79 + .21*np.sin(t*201)), .91, .054, .39)
    c.air(.56, .34, 123, .64, .1, .14)
    c.write_to(OUT / 'thornhart_bugle.wav')
    c = Cue(.78, 421)
    for i, at in enumerate((0, .064, .24, .33, .49)):
        speed = .68 + .11*(i % 3)
        c.put(at, sample('Footsteps/dirt_3', speed, .31), .82 - i*.092)
        c.put(at, thump(c.rng, .27, 159, 55, .056), .78 - i*.098)
        rubble(c, at, .11, 6, .18)
    c.air(.034, .65, 487, .78, .19, .22)
    c.write_to(OUT / 'thornhart_hooves.wav')


if __name__ == '__main__':
    sun()
    kiln()
    marsh()
    quay()
    grove()
