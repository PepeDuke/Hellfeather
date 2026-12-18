"""Build Goodwife Mardra's effects from Hellfeather's own sounds and synthesis.

Run python Tools/Sounds/mardra.py with numpy and scipy. Mono, 44.1 kHz PCM.
Dry mixes: the game adds the Undercroft reflections and positions each voice.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal

from swing import RATE, read, ring, swish, thump, write

ROOT = Path(__file__).resolve().parents[2] / "Assets/Sounds"
OUT = ROOT / "Enemies"


def times(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def band(x, lo, hi):
    return signal.sosfilt(signal.butter(3, (lo, hi), 'bandpass', fs=RATE, output='sos'), x)


def fade(x, attack, release):
    t = np.arange(len(x)) / RATE
    return x * np.minimum(1, t / attack) * np.minimum(1, t[::-1] / release)


@lru_cache(None)
def source(path):
    return read(ROOT / (path + '.wav'))


def sample(path, speed, seconds, start=0, end_speed=None, reverse=False):
    """Variable-speed playback, e.g. a cry falling in register as she collapses."""
    x = source(path)
    rates = np.linspace(speed, speed if end_speed is None else end_speed, round(seconds * RATE))
    if rates.max() > 1:
        x = signal.sosfilt(signal.butter(5, 0.94 / rates.max(), output='sos'), x)
    pos = start * RATE + rates.cumsum() - speed
    y = np.interp(pos, np.arange(len(x)), x, right=0)
    return y[::-1] if reverse else y


class Cue:
    def __init__(self, seconds, seed):
        self.mix = np.zeros(round(seconds * RATE))
        self.rng = np.random.default_rng(seed)

    def put(self, at, x, peak, attack=.002, release=.025):
        idx = round(at * RATE)
        dest = self.mix[idx:idx + len(x)]
        x = fade(x[:len(dest)], attack, release)
        dest += peak * x / max(1e-8, abs(x).max())

    def air(self, at, duration, freq, level, attack, decay):
        """Feather vanes displacing air, with a bright edge above the body."""
        t = times(duration)
        noise = self.rng.standard_normal(len(t))
        body = band(noise, freq * .45, freq * 1.7)
        edge = band(noise, freq * 2.7, freq * 4.0)
        env = np.minimum(1, t / attack)**2 * np.exp(-np.maximum(t - attack, 0) / decay)
        self.put(at, env * (body + .19 * edge), level)

    def bell(self, at, freq, level, decay, reverse=False):
        tone = ring(self.rng, 3.5 * decay, freq, decay)
        self.put(at, tone[::-1] if reverse else tone, level)

    def splinters(self, at, span, count, level, reverse=False):
        """Each fragment has a brittle attack and its own short, inharmonic ring."""
        for i in range(count):
            frac = (i / count)**2
            start = at + span * (1 - frac if reverse else frac)
            hz = self.rng.uniform(1710, 4830)
            gain = level * self.rng.uniform(.25, 1) * (1 - .75 * frac)
            self.bell(start, hz, gain * .46, self.rng.uniform(.009, .041))
            self.air(start, .057, hz * .82, gain * 2.4, .001, .008)

    def mass(self, at, level):
        self.put(at, thump(self.rng, .6, 185, 49, .113), level)
        self.put(at, sample('Cutscene/gore_thud', .76, .64), level * .78)
        self.air(at, .48, 172, level, .008, .14)

    def voice(self, at, duration, level, pitch, fall, variant):
        """Two throats. A breaking raven call rides the irregular lower growl."""
        t = times(duration)
        u = t / duration
        flutter = np.sin(2 * np.pi * (36 * t - 8 * t * u))
        beak = sample('Enemies/rook_death_' + str(variant), pitch, duration,
                      end_speed=pitch * fall)
        rasp = sample('crow_hurt', pitch * .56, duration, start=.061,
                      end_speed=pitch * fall * .67)
        cry = (.86 * beak + rasp * 2.3) * (.8 + .2 * flutter)
        self.put(at, cry, level, .024, duration * .36)
        throat = sample('Enemies/human_death_' + str(variant), .63, duration, end_speed=.37)
        self.put(at, throat * (1 + .35 * flutter), level * .7, .01, duration * .25)

    def wail(self, at, duration, level, pitch, fall):
        """A third, almost human voice underneath. Breath, glottal pulses and
        two vowel resonances sliding from an open mouth towards a closed beak."""
        t = times(duration)
        u = t / duration
        drift = np.interp(u, np.linspace(0, 1, 21), self.rng.normal(0, .018, 21))
        vibrato = .024 * np.sin(2 * np.pi * 6.7 * t)
        hz = pitch * (1 + drift + vibrato) * (1 + (fall - 1) * u**1.5)
        phase = np.cumsum(hz) / RATE
        breath = self.rng.standard_normal(len(t))
        glottis = signal.sawtooth(2 * np.pi * phase, .89) + .21 * breath
        opened = band(glottis, 630, 915) + .85 * band(glottis, 1110, 1330)
        closed = band(glottis, 375, 586) + .65 * band(glottis, 820, 1010)
        song = (1 - u) * opened + u * closed + .18 * band(glottis, 1500, 3020)
        self.put(at, song, level, .09, duration * .44)

    def save(self, stem):
        self.write_to(OUT / ('mardra_' + stem + '.wav'))

    def write_to(self, path):
        # Keep low-end headroom for percussion and leave space above the mix
        # for the weapon edge. Softly catch the loudest overlapping transients.
        x = band(self.mix, 39, 10500)
        x = np.tanh(x / np.quantile(abs(x), .9995) * .93)
        write(path, fade(x, .001, .046))


def sweep():
    # .85 seconds to contact: the fan opens in staggered ratchets, holds,
    # then sucks in sharply before the strike.
    c = Cue(.85, 9001)
    c.air(0, .54, 220, .8, .075, .14)
    c.put(.015, sample('Cutscene/flock_rush', .49, .5, start=.085), .47)
    for i in range(6):
        at = .065 + .039 * i
        c.put(at, sample('Enemies/honey_death_2', .71 + i * .12, .09, start=.08), .31)
        c.air(at, .13, 790 + 171 * i, .24, .009, .032)
    c.air(.29, .56, 320, .82, .502, .03)
    c.air(.52, .33, 1550, .47, .283, .04)
    c.put(.4, sample('crow_strike', 1, .41, start=.06, reverse=True), .49)
    c.put(.32, swish(c.rng, .53, .9, 170, 1340, 481, 1.8, .075), .6)
    c.save('windup')

    c = Cue(1.02, 9002)
    c.mass(.03, .62)
    c.put(0, swish(c.rng, .51, .103, 910, 1480, 123, 1.2, .14), 1.28)
    c.air(.006, .56, 410, .94, .091, .164)
    c.air(.008, .39, 2290, .76, .024, .061)
    c.put(.017, sample('Swing/Sword/hit_3', .63, .51), .42)
    c.put(.011, sample('crows_feed', .96, .91, start=.211), .89)
    for i in range(5):
        c.air(.07 + .036 * i, .34, 1780 - 280 * i, .54 - .045 * i, .015, .068)
    c.splinters(.13, .42, 14, .16)
    c.save('sweep')


def ring_pull():
    # A beating metal bell. Its rising second pulse is cut off on a stagger.
    c = Cue(1.6, 9003)
    for at, hz, gain in [(0, 369, .43), (.013, 373, .31), (.37, 739, .29)]:
        c.bell(at, hz, gain, .39)
    c.put(0, sample('Swing/Sword/hit_1', .75, .4), .65)
    c.air(0, .5, 160, .72, .014, .135)
    c.splinters(.13, 1.31, 25, .13, reverse=True)
    c.put(.3, sample('summon_crows', .63, 1.22, start=.15, reverse=True), .43)
    c.air(.5, 1.1, 150, .88, 1.01, .06)
    c.bell(.73, 554, .29, .23, reverse=True)
    c.put(.098, sample('shield_wall', .76, 1.4, reverse=True), .62)
    c.save('chime')

    c = Cue(.72, 9004)
    c.air(0, .56, 1250, .71, .027, .08)
    c.air(.031, .45, 490, .83, .052, .08)
    c.mass(.068, .72)
    c.put(0, sample('Enemies/honey_death_1', .78, .68, start=.033), .62)
    c.splinters(.044, .38, 13, .23)
    c.save('pull')

    c = Cue(1.12, 9005)
    c.put(0, sample('Swing/Sword/hit_2', 1.25, .29), .85)
    c.put(.023, sample('Enemies/honey_death_4', 1.05, .6), .64)
    c.bell(.006, 1108, .31, .196)
    c.voice(.05, .48, .67, .69, .56, 4)
    c.splinters(.03, .86, 38, .4)
    c.bell(.037, 740, .21, .22)
    c.save('break')


def brood():
    # Her two syllables are answered by scattered, higher calls. Wingbeats
    # stagger between the voices so the flock can be heard moving as it dives.
    c = Cue(1, 9006)
    c.voice(.008, .33, .85, .45, .83, 1)
    c.voice(.292, .69, .97, .44, 1.38, 3)
    c.put(.23, sample('summon_crows', .83, .76, reverse=True), .5)
    c.air(.44, .54, 184, .65, .428, .06)
    c.wail(.297, .679, .34, 385, 1.27)
    c.put(.381, sample('crow_attack', .67, .6), .46, .09, .11)
    c.save('call')

    c = Cue(1.83, 9007)
    c.put(0, band(sample('Cutscene/flock_rush', .81, 1.49), 90, 7000), .56)
    c.put(.053, sample('summon_crows', .67, 1.69), .53)
    for i, at in enumerate((.018, .15, .329, .42, .65, .96, 1.12)):
        speed = c.rng.uniform(.72, 1.14)
        c.put(at, sample('Enemies/rook_attack_' + str(i % 4 + 1), speed, .5, end_speed=speed * .84),
              .43 - .044 * i, attack=.011, release=.098)
        for j in range(3):
            off = at + j * c.rng.uniform(.093, .156)
            c.air(off, .24, c.rng.uniform(153, 680), .51 - i * .032, .046, .032)
    c.put(.052, sample('crow_hurt', 1.04, .79), .78)
    c.put(.59, sample('crow_attack', .96, .64), .65)
    c.put(1.15, sample('Enemies/rook_attack_4', 1.06, .46), .32)
    c.save('flock')


def moult():
    # Reverse the shattering sounds into a breath, then leave a tiny vacuum
    # before the ice breaks radially across the stone.
    c = Cue(1.2, 9008)
    c.put(0, sample('fireball_impact', .86, 1.11, reverse=True), .8)
    c.put(.06, sample('crow_hurt', .52, 1, reverse=True), .46)
    c.wail(.04, 1.06, .39, 222, 1.91)
    c.wail(.195, .93, .26, 283, 2.18)
    c.voice(.024, .97, .43, .22, 2.18, 2)
    c.splinters(.11, .926, 54, .23, reverse=True)
    c.air(0, 1.12, 650, .64, .985, .046)
    c.save('rime')

    c = Cue(2.06, 9009)
    c.mass(.012, .98)
    c.put(.028, sample('fireball_impact', .87, 1.66), .91)
    c.put(0, sample('Enemies/honey_death_3', .74, .96), .77)
    c.voice(.072, 1.39, .87, .43, .64, 3)
    c.splinters(.007, 1.72, 85, .39)
    c.air(0, 1.43, 480, .84, .071, .34)
    c.air(.193, 1.41, 1780, .58, .12, .25)
    c.bell(.41, 370, .21, .46)
    c.wail(.016, 1.15, .30, 421, .52)
    c.put(.117, sample('Enemies/honey_death_2', .52, 1.63), .48)
    c.bell(.104, 739, .17, .29)
    c.save('moult')


def cries():
    for v in range(1, 5):
        c = Cue(.49, 9010 + v)
        c.voice(0, .44, .97, .47 + .033 * v, .53, v)
        c.air(0, .38, 236, .48, .04, .081)
        c.save('attack_' + str(v))

        c = Cue(2.34, 9020 + v)
        c.voice(.008, 1.54, .82, .42 + .026 * v, .37, v)
        c.put(.089, sample('summon_crows', .66, 1.9, end_speed=.21), .52)
        c.bell(.056, 369, .23, .42)
        c.bell(.081, 373, .25, .26)
        c.splinters(.19, 1.47, 42, .25)
        c.mass(.74, .79)
        c.put(.68, sample('fireball_impact', .86, 1.6), .46)
        c.wail(0, 1.37, .49, 394 + v * 16, .54)
        c.wail(.136, 1.39, .21, 308 + v * 5, .43)
        c.bell(.739, 185, .3, .46)
        c.bell(.791, 373, .13, .39)
        c.save('death_' + str(v))


def rubble(c, start, span, count, level):
    """Chips keep the same resonances on each bounce but lose energy and height."""
    for _ in range(count):
        u = c.rng.random()**1.6
        at = start + span * u
        hz = c.rng.uniform(530, 2600)
        gain = level * (1 - .68 * u) * c.rng.uniform(.25, 1)
        gap = c.rng.uniform(.06, .165)
        t = times(.069)
        stone = band(c.rng.standard_normal(len(t)), hz * .65, hz * 2.8)
        stone += .7 * np.sin(2 * np.pi * hz * t) + .43 * np.sin(2 * np.pi * hz * 1.77 * t)
        stone *= np.exp(-t / c.rng.uniform(.003, .011))
        for _ in range(3):
            if at + .015 >= len(c.mix) / RATE:
                break
            c.put(at, stone, gain, attack=.0004)
            at += gap
            gap *= .52
            gain *= .42


def vault():
    # Mortar gives way in a chain of accelerating cracks over a rising grind.
    c = Cue(1.15, 9031)
    c.air(.02, 1.04, 90, .53, .93, .12)
    # Stick-slip motion as the joint opens. The two sides of the arch grind
    # against each other, punctuated by the mortar snapping apart.
    t = times(.98)
    friction = np.cumsum(32 + 50 * t + 12 * np.sin(21 * t)) / RATE
    scrape = band(c.rng.standard_normal(len(t)), 224, 1320)
    scrape *= (.11 + (friction % 1)**3) * np.sin(np.pi * t)**.6
    c.put(.093, scrape, .49)
    rubble(c, .063, .565, 31, .19)
    for i, at in enumerate((0, .274, .52, .698, .807, .957)):
        speed = .84 - i * .095
        c.put(at, sample('Enemies/honey_death_' + str(i % 4 + 1), speed, .229, .072), .78)
        c.put(at, sample('Footsteps/stone_2', speed, .179), .34)
        c.air(at, .135, 540, .57, .003, .026)
        rubble(c, at, .135, 7, .23)
    c.write_to(ROOT / 'vault_crack.wav')

    # The keystone hits first. Slower, low-pitched slabs split on landing,
    # then a diminishing scatter of sharp chips over the settling dust.
    c = Cue(1.92, 9032)
    c.air(0, 1.87, 94, 1.06, .074, .57)
    c.air(.11, 1.63, 795, .53, .212, .46)
    c.put(.078, sample('Enemies/honey_death_2', .43, 1.51), .75)
    c.put(.326, sample('Enemies/honey_death_3', .81, .89, .14), .49)
    rubble(c, .94, .812, 21, .22)
    for i, at in enumerate((0, .045, .184, .31, .54, .785, 1.18)):
        level = 1 - i * .105
        speed = c.rng.uniform(.37, .88)
        c.put(at, sample('Swing/Blunt/hit_' + str(i % 4 + 1), speed, .57), level)
        c.put(at, sample('Footsteps/dirt_3', speed, .41), level * .95)
        c.air(at, .41, 218, level * .81, .008, .091)
        rubble(c, at, .62, 21, level * .75)
    c.write_to(ROOT / 'vault_fall.wav')


if __name__ == '__main__':
    sweep()
    ring_pull()
    brood()
    moult()
    cries()
    vault()
