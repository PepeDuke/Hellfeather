"""Builds the models of the gear Wren wears and holds, which ride the sockets on
her body model (player.py): helmets on `head`, shields on `hand_l`, weapons on
`hand_r`, gloves on `glove_r` and `glove_l`, boots on `boot_r` and `boot_l`. Each is a static .qvox with a `grip` socket, the point and turn the
engine lines up with her socket (Quaxel-Engine Docs/VoxelModels.md).

They are drawn in Wren's rig units and scaled like her, so a helmet built
around player.HEAD sits on her head. Weapons follow Assets/BattleAxe.qvox,
which was made by hand: the haft runs along +Y, the blade lies in the XY plane,
and the grip turns by yaw -90.

    python Tools/Models/gear.py                 build every piece
    python Tools/Models/gear.py MinersHelmet    build some of them
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import act1  # noqa: E402
import player  # noqa: E402
from figure import Rig, capsule, ellipsoid, fit, minus, where  # noqa: E402
from kit import (BLOOD, BRASS, CLOTH_PALE, CLOTH_RED, DYE_YELLOW, EMBER, FACE_DARK, FEATHER_BROWN, FEATHER_PALE, HAIR_DARK, WATER, GLOW, IRON, IVY, LEATHER, RAVEN, SILVER, SPIRIT,  # noqa: E402
                 STONE, WOOD, WOOD_DARK, WOOD_LIT, compact, hash2, pick)
from people import speckled  # noqa: E402


def wren_scale():
    rig = player.wren_full().rig
    fit(rig, player.HEIGHT)
    return rig.scale


def new_rig(grip, yaw=0.0, pitch=0.0, roll=0.0):
    r = Rig(wren_scale())
    r.bone('root', (0, 0, 0))
    r.socket('grip', 'root', grip, yaw=yaw, pitch=pitch, roll=roll)
    return r


def write(name, rig, size=(80, 120, 80)):
    """Renders the rig, cuts it to its voxels on every side and writes it with
    its grip socket."""
    # Lifted so parts below the grip, such as a pommel, are not cut off at
    # the canvas floor; the cut below drops the empty space again.
    pose = {'offset': (0, 45, 0)}
    grid = rig.render(pose, size)
    xs, ys, zs = (np.nonzero((grid >= 0).any(axis=axes))[0] for axes in ((1, 2), (0, 2), (0, 1)))
    lo = np.array([xs.min(), ys.min(), zs.min()])
    grid = grid[xs.min():xs.max() + 1, ys.min():ys.max() + 1, zs.min():zs.max() + 1]
    # The grip's canvas position, as figure.Rig.socket_lines works it out,
    # moved by the cut.
    line = rig.socket_lines(pose, size)[0].split()
    point = np.array([float(v) for v in line[2:5]]) - lo
    angles = ' '.join(line[5:8])
    (grid,), palette = compact([grid])
    path = act1.ASSETS / f'{name}.qvox'
    act1.write(path, palette, grid, [])
    text = path.read_text(encoding='ascii').split('\n')
    at = text.index('# y = 0')
    text.insert(at, f'socket grip {point[0]:.2f} {point[1]:.2f} {point[2]:.2f} {angles}')
    path.write_text('\n'.join(text), encoding='ascii')
    print(f'{name}: {grid.shape[0]} x {grid.shape[1]} x {grid.shape[2]}, grip {point[0]:.1f} {point[1]:.1f} {point[2]:.1f}')


def miners_helmet():
    """A worn leather miner's cap, pushed back, a darker band, a brass oil lamp
    on the front with its flame lit."""
    hx, hy, hz = player.HEAD
    r = new_rig(player.HEAD)
    cap = where(ellipsoid((0, hy + 2.4, hz - 2.4), (5.0, 3.8, 5.2)), lambda x, y, z: y > hy + 2.6)
    r.part('root', cap, speckled(LEATHER[1:3], 405, 1, 2))
    r.part('root', where(ellipsoid((0, hy + 2.4, hz - 2.4), (5.3, 3.9, 5.5)), lambda x, y, z: (y > hy + 2.4) & (y < hy + 3.8)), LEATHER[2])
    r.part('root', capsule((0, hy + 4.4, hz + 2.4), (0, hy + 4.6, hz + 4.2), 1.4), BRASS[1])
    r.part('root', ellipsoid((0, hy + 4.6, hz + 4.4), (1.0, 1.0, 0.6)), GLOW[0])
    return r


def iron_helm():
    """An iron helm: a round skull with a riveted gold band and a nose guard."""
    hx, hy, hz = player.HEAD
    r = new_rig(player.HEAD)
    dome = where(ellipsoid((0, hy + 0.8, hz - 0.4), (5.4, 6.4, 5.6)), lambda x, y, z: y > hy - 0.6)
    face = lambda x, y, z: (z > hz + 1.0) & (y < hy + 2.6) & (np.abs(x) > 0.9)  # noqa: E731
    r.part('root', minus(dome, face), speckled(IRON, 410, 1, 2))
    r.part('root', where(ellipsoid((0, hy + 0.8, hz - 0.4), (5.7, 6.5, 5.9)), lambda x, y, z: (y > hy + 2.8) & (y < hy + 3.9)),
           lambda x, y, z, pose: np.where(hash2(np.floor(np.arctan2(z, x) * 6).astype(int), 0, 411) < 0.2, SILVER[1], BRASS[0]))
    r.part('root', capsule((0, hy + 2.0, hz + 5.2), (0, hy - 2.6, hz + 5.6), 0.8), IRON[1])
    return r


def round_shield():
    """A round wooden shield: planks with a steel rim and a steel boss. Its face
    looks along +Z; the grip is behind its middle, where the forearm goes."""
    r = new_rig((0, 0, -1.6))
    radius = 8.5

    def planks(x, y, z, pose):
        out = pick(WOOD[:3], hash2(np.floor(x / 2.4).astype(int), 0, 412))
        out = np.where(np.abs(((x / 2.4) % 1.0) - 0.5) > 0.42, WOOD_DARK[0], out)
        rim = np.hypot(x, y) > radius - 1.1
        return np.where(rim, IRON[1], out)
    disc = where(ellipsoid((0, 0, 0), (radius, radius, 0.8)), lambda x, y, z: True)
    r.part('root', disc, planks)
    r.part('root', where(ellipsoid((0, 0, 0.4), (2.4, 2.4, 1.8)), lambda x, y, z: z > 0.3), SILVER[1])
    r.part('root', capsule((-2.5, 0, -1.4), (2.5, 0, -1.4), 0.6), LEATHER[2])
    return r


def short_sword():
    """A short steel sword with a gold crossguard and a leather-wrapped grip."""
    r = new_rig((0, 0, 0), yaw=-90)
    r.part('root', capsule((0, -3.5, 0), (0, 3.5, 0), 0.8), LEATHER[2])
    r.part('root', ellipsoid((0, -4.6, 0), (1.2, 1.1, 1.1)), BRASS[0])
    r.part('root', capsule((-4.0, 4.4, 0), (4.0, 4.4, 0), 0.8), BRASS[0])

    def blade(x, y, z):
        half = np.where(y < 26, 1.4, 1.4 * np.clip((31 - y) / 5, 0, 1))
        return (np.abs(x) <= half) & (np.abs(z) < 0.5) & (y > 5) & (y < 31)
    blade.box = (np.array([-1.5, 5, -0.6]), np.array([1.5, 31, 0.6]))
    r.part('root', blade, lambda x, y, z, pose: np.where(np.abs(x) < 0.4, SILVER[0], SILVER[1]))
    return r


def millstone_maul():
    """A maul with a quarter of a millstone for a head, on a long iron-banded haft."""
    r = new_rig((0, 0, 0), yaw=-90)
    r.part('root', capsule((0, -8, 0), (0, 34, 0), 1.0), lambda x, y, z, pose: np.where(np.floor(y) % 9 == 0, IRON[0], WOOD[1]))
    r.part('root', capsule((0, -2.5, 0), (0, 3.5, 0), 1.2), LEATHER[2])
    stone = where(ellipsoid((0, 37, 0), (8.0, 4.6, 4.6)), lambda x, y, z: np.hypot(x, z) > 1.2)
    r.part('root', stone, lambda x, y, z, pose: pick(STONE, hash2(np.floor(x / 2).astype(int), np.floor(y / 2).astype(int), 413)))
    r.part('root', where(ellipsoid((0, 37, 0), (8.3, 1.0, 4.9)), lambda x, y, z: True), IRON[0])
    return r


def chain_coif():
    """A hood of iron rings over the skull and down to the shoulders, open at the
    face, rows of rings catching the light in turn."""
    hx, hy, hz = player.HEAD
    r = new_rig(player.HEAD)
    hood = where(ellipsoid((0, hy + 0.6, hz - 0.6), (5.6, 6.8, 5.8)), lambda x, y, z: y > hy - 5.4)
    face = lambda x, y, z: (z > hz + 0.6) & (y < hy + 2.4) & (y > hy - 4.6) & (np.abs(x) < 3.4)  # noqa: E731

    def rings(x, y, z, pose):
        row = np.floor((y - hy) / 1.0).astype(int)
        lit = (row + np.floor(np.arctan2(z - hz, x) * 4).astype(int)) % 2 == 0
        return np.where(lit, IRON[1], IRON[0])
    r.part('root', minus(hood, face), rings)
    # A leather band where the hood meets the brow.
    r.part('root', where(ellipsoid((0, hy + 0.6, hz - 0.6), (5.9, 6.9, 6.1)), lambda x, y, z: (y > hy + 2.4) & (y < hy + 3.2)), LEATHER[2])
    return r


def great_helm():
    """A flat-topped steel great helm that closes over the whole head, with a
    dark eye slit, a row of breathing holes and a gold cross down the front."""
    hx, hy, hz = player.HEAD
    r = new_rig(player.HEAD)

    def pot(x, y, z):
        return (np.hypot(x / 5.6, (z - hz + 0.4) / 5.8) <= 1.0) & (y > hy - 5.6) & (y < hy + 6.0)
    pot.box = (np.array([-5.7, hy - 5.7, hz - 6.3]), np.array([5.7, hy + 6.1, hz + 5.5]))

    def plates(x, y, z, pose):
        out = np.where(hash2(np.floor(x).astype(int), np.floor(y).astype(int), 414) < 0.5, SILVER[1], IRON[1])
        front = z > hz + 3.0
        slit = front & (np.abs(y - (hy + 1.2)) < 0.6) & (np.abs(x) > 0.7)
        holes = front & (np.abs(y - (hy - 2.2)) < 0.5) & (np.floor(x + 0.5).astype(int) % 2 == 0) & (np.abs(x) > 1.2)
        cross = front & ((np.abs(x) < 0.7) | (np.abs(y - (hy + 1.2)) < 0.4) & ~slit)
        out = np.where(cross, BRASS[0], out)
        return np.where(slit | holes, IRON[0], out)
    r.part('root', pot, plates)
    r.part('root', where(ellipsoid((0, hy + 6.0, hz - 0.4), (5.6, 0.8, 5.8)), lambda x, y, z: True), IRON[1])
    return r


def kite_shield():
    """A tall kite shield painted dark red, rounded at the top and tapering in
    curved sides to a point well below the arm, with a one-voxel steel rim, four
    rivets and a black raven, wings raised, on its upper face. It is only about
    16 voxels wide, so every part is drawn bold and flat. Built and gripped like
    the round shield; the grip sits a third of the way down."""
    r = new_rig((0, 0, -1.6))
    top, shoulder, point, half = 11.0, 5.5, -15.0, 7.2

    def outline(x, y):
        # A half ellipse over the shoulders, then sides that curve in to the point.
        crown = (y > shoulder) & (np.hypot(x / half, (y - shoulder) / (top - shoulder)) <= 1.0)
        taper = half * np.sqrt(np.clip((y - point) / (shoulder - point), 0, 1))
        body = (y <= shoulder) & (y >= point) & (np.abs(x) <= taper)
        return crown | body

    def board(x, y, z):
        return outline(x, y) & (np.abs(z) < 0.8)
    board.box = (np.array([-7.4, point - 0.2, -0.9]), np.array([7.4, top + 0.2, 0.9]))

    def raven(x, y):
        # Wings raised in a broad V from the shoulders of the body, a round
        # head between them, a body and a short fanned tail below.
        ax = np.abs(x)
        wings = (ax >= 1.0) & (ax <= 5.2) & (np.abs(y - (2.0 + ax * 0.8)) <= 1.1)
        head = np.hypot(x, y - 4.6) <= 1.2
        body = (ax <= 1.1) & (y >= -1.0) & (y <= 3.6)
        tail = (y < -0.5) & (y >= -3.2) & (ax <= 0.6 + (-0.5 - y) * 0.5)
        return wings | head | body | tail

    def paint(x, y, z, pose):
        step = 1.0
        inner = outline(x - step, y) & outline(x + step, y) & outline(x, y - step) & outline(x, y + step)
        front = z > 0
        out = np.where(y < -6.0, CLOTH_RED[1], CLOTH_RED[0])
        out = np.where(front & raven(x, y - 2.5), RAVEN[0], out)
        # The raven's eye.
        out = np.where(front & (np.abs(x - 0.4) < 0.5) & (np.abs(y - 7.4) < 0.5), SILVER[0], out)
        out = np.where(~inner, IRON[1], out)
        rivets = ((np.abs(np.abs(x) - 5.0) < 0.5) & (np.abs(y - 5.5) < 0.5)) | ((np.abs(np.abs(x) - 3.0) < 0.5) & (np.abs(y + 8.0) < 0.5))
        out = np.where(front & inner & rivets, SILVER[1], out)
        return np.where(~front & inner, WOOD[1], out)

    r.part('root', board, paint)
    r.part('root', capsule((-2.5, 0, -1.4), (2.5, 0, -1.4), 0.6), LEATHER[2])
    return r


def hand_axe():
    """Wren's woodsman's hand axe: a short ash handle wrapped at the grip and one
    bearded steel blade. Built like the Battle Axe: the haft along +Y, the blade
    in the XY plane toward -X, which hangs back when she carries it."""
    r = new_rig((0, 0, 0), yaw=-90)
    r.part('root', capsule((0, -4.0, 0), (0, 17.0, 0), 0.9), lambda x, y, z, pose: np.where(np.floor(y * 0.7) % 7 == 0, WOOD[2], WOOD[0]))
    r.part('root', capsule((0, -3.0, 0), (0, 2.5, 0), 1.1), LEATHER[2])

    def blade(x, y, z):
        # Narrow at the eye, widening to a curved bit that hangs down in a beard.
        reach = (-x - 0.6) / 7.0
        low = 11.0 - 4.5 * np.clip(reach, 0, None) ** 1.5
        high = 16.5 + 1.5 * reach
        return (x < -0.6) & (x > -7.6) & (y > low) & (y < high) & (np.abs(z) < 0.6 - 0.3 * reach)
    blade.box = (np.array([-7.7, 5.5, -0.7]), np.array([-0.5, 18.2, 0.7]))
    r.part('root', blade, lambda x, y, z, pose: np.where(x < -6.2, SILVER[0], SILVER[1]))
    # The eye of the head around the haft, and a short poll behind it.
    r.part('root', capsule((1.6, 14.2, 0), (-1.0, 14.2, 0), 1.5), IRON[1])
    return r


def falchion():
    """A falchion: a broad single-edged blade that swells toward its clipped
    point, an iron crossguard and a leather grip. Built like the short sword,
    its edge toward -X like the axes' blades."""
    r = new_rig((0, 0, 0), yaw=-90)
    r.part('root', capsule((0, -3.5, 0), (0, 3.5, 0), 0.8), LEATHER[2])
    r.part('root', ellipsoid((0, -4.6, 0), (1.1, 1.0, 1.0)), IRON[1])
    r.part('root', capsule((-3.6, 4.4, 0), (3.6, 4.4, 0), 0.8), IRON[1])

    def blade(x, y, z):
        # The back stays straight; the edge bellies out and sweeps up to the point.
        edge = 1.3 + 1.4 * np.clip((y - 5) / 20, 0, 1)
        edge = np.where(y > 25, edge * np.clip((30 - y) / 5, 0, 1), edge)
        return (x <= 1.1) & (x >= -edge) & (np.abs(z) < 0.5) & (y > 5) & (y < 30)
    blade.box = (np.array([-2.8, 5, -0.6]), np.array([1.2, 30, 0.6]))
    r.part('root', blade, lambda x, y, z, pose: np.where(x < -1.6, SILVER[0], SILVER[1]))
    return r


def flanged_mace():
    """A flanged mace: a steel head of six upright flanges on an iron-banded
    wooden haft."""
    r = new_rig((0, 0, 0), yaw=-90)
    r.part('root', capsule((0, -4.0, 0), (0, 22.0, 0), 0.9), lambda x, y, z, pose: np.where(np.floor(y) % 8 == 0, IRON[0], WOOD[1]))
    r.part('root', capsule((0, -3.0, 0), (0, 2.5, 0), 1.1), LEATHER[2])
    r.part('root', capsule((0, 18.0, 0), (0, 26.0, 0), 1.8), IRON[1])

    def flanges(x, y, z):
        angle = np.arctan2(z, x)
        sector = np.abs(((angle / (np.pi / 3)) % 1.0) - 0.5) > 0.38
        radius = np.hypot(x, z)
        swell = 1.8 + 2.4 * np.sin(np.clip((y - 18.0) / 8.0, 0, 1) * np.pi)
        return sector & (radius < swell) & (y > 18.0) & (y < 26.0)
    flanges.box = (np.array([-4.3, 17.9, -4.3]), np.array([4.3, 26.1, 4.3]))
    r.part('root', flanges, lambda x, y, z, pose: np.where(np.hypot(x, z) > 3.2, SILVER[0], SILVER[1]))
    r.part('root', ellipsoid((0, 27.0, 0), (1.2, 1.4, 1.2)), SILVER[1])
    return r


def war_hammer():
    """A war hammer from the Undercroft: a blocky steel head with a square face
    on each side and a short spike on top, on an iron-banded haft."""
    r = new_rig((0, 0, 0), yaw=-90)
    r.part('root', capsule((0, -4.0, 0), (0, 24.0, 0), 0.9), lambda x, y, z, pose: np.where(np.floor(y) % 7 == 0, IRON[0], WOOD_DARK[0]))
    r.part('root', capsule((0, -3.0, 0), (0, 2.5, 0), 1.1), LEATHER[2])

    def head(x, y, z):
        return (np.abs(x) <= 4.6) & (np.abs(z) <= 2.2) & (y > 20.0) & (y < 26.0)
    head.box = (np.array([-4.7, 19.9, -2.3]), np.array([4.7, 26.1, 2.3]))

    def steel(x, y, z, pose):
        face = np.abs(x) > 3.8
        band = np.abs(y - 23.0) < 0.6
        out = np.where(face, SILVER[0], SILVER[1])
        return np.where(band & ~face, IRON[0], out)
    r.part('root', head, steel)
    r.part('root', capsule((0, 26.0, 0), (0, 29.5, 0), 0.7), SILVER[0])
    return r


def tower_shield():
    """A tall oblong tower shield of iron-bound planks with a steel rim and a
    dark boss. Built and gripped like the round shield."""
    r = new_rig((0, 0, -1.6))
    half_w, low, high = 6.5, -15.0, 10.0

    def board(x, y, z):
        return (np.abs(x) <= half_w) & (y >= low) & (y <= high) & (np.abs(z) < 0.8)
    board.box = (np.array([-half_w - 0.1, low - 0.1, -0.9]), np.array([half_w + 0.1, high + 0.1, 0.9]))

    def planks(x, y, z, pose):
        out = pick(WOOD[:3], hash2(np.floor(x / 2.6).astype(int), 0, 415))
        out = np.where(np.abs(((x / 2.6) % 1.0) - 0.5) > 0.42, WOOD_DARK[0], out)
        bands = (np.abs(y - 6.0) < 0.7) | (np.abs(y + 10.0) < 0.7)
        out = np.where(bands, IRON[0], out)
        rim = (np.abs(x) > half_w - 1.0) | (y < low + 1.0) | (y > high - 1.0)
        return np.where(rim, IRON[1], out)
    r.part('root', board, planks)
    r.part('root', where(ellipsoid((0, -2.0, 0.4), (2.2, 2.2, 1.6)), lambda x, y, z: z > 0.3), IRON[0])
    r.part('root', capsule((-2.5, 0, -1.4), (2.5, 0, -1.4), 0.6), LEATHER[2])
    return r


def visored_helm():
    """A steel helm with a pointed visor drawn forward like a snout, rows of
    breathing slits on it, and a gold rim around the face opening."""
    hx, hy, hz = player.HEAD
    r = new_rig(player.HEAD)
    skull = where(ellipsoid((0, hy + 0.8, hz - 0.6), (5.5, 6.6, 5.7)), lambda x, y, z: y > hy - 5.2)
    r.part('root', skull, lambda x, y, z, pose: np.where(hash2(np.floor(x).astype(int), np.floor(y).astype(int), 416) < 0.5, SILVER[1], IRON[1]))

    def visor(x, y, z):
        # A wedge that narrows to a ridge as it reaches forward.
        reach = np.clip((z - hz) / 4.0, 0, 1)
        return (z > hz) & (z < hz + 4.0 + 1.6) & (np.abs(x) <= 4.6 * (1.0 - reach) + 0.6) & (y > hy - 4.0) & (y < hy + 2.6)
    visor.box = (np.array([-5.3, hy - 4.1, hz]), np.array([5.3, hy + 2.7, hz + 5.7]))

    def slits(x, y, z, pose):
        out = np.where(np.abs(x) < 0.7, SILVER[0], SILVER[1])
        eye = np.abs(y - (hy + 1.2)) < 0.5
        vents = (y < hy - 0.6) & (np.floor(y + 0.5).astype(int) % 2 == 0) & (np.abs(x) > 0.8)
        return np.where(eye | vents, IRON[0], out)
    r.part('root', visor, slits)
    r.part('root', where(ellipsoid((0, hy + 0.8, hz - 0.6), (5.8, 6.8, 6.0)), lambda x, y, z: (y > hy + 2.6) & (y < hy + 3.4)), BRASS[0])
    return r


def swanbone_buckler():
    """Act II's Swanbone Buckler (II-1): a small round buckler of pale boiled
    leather over a frame of swan bones whose wingbone ends show at the rim, a
    black feather tied to the iron boss. Faces +Z like the round shield."""
    r = new_rig((0, 0, -1.4))
    radius = 6.5
    pale = [CLOTH_PALE[0], CLOTH_PALE[1], LEATHER[3]]

    def face(x, y, z, pose):
        out = pick(pale, hash2(np.floor(x).astype(int), np.floor(y).astype(int), 430) * 0.8)
        # Bones run across the face as spokes, pale and knuckled at the rim.
        angle = np.arctan2(y, x)
        spoke = np.abs(np.sin(angle * 3.0)) < 0.16
        return np.where(spoke | (np.hypot(x, y) > radius - 0.9), FEATHER_PALE[2], out)
    disc = where(ellipsoid((0, 0, 0), (radius, radius, 0.7)), lambda x, y, z: True)
    r.part('root', disc, face)
    for k in range(6):
        a = k * np.pi / 3.0
        r.part('root', ellipsoid((np.cos(a) * (radius + 0.6), np.sin(a) * (radius + 0.6), 0), (0.9, 0.9, 0.9)), FEATHER_PALE[0])
    r.part('root', where(ellipsoid((0, 0, 0.3), (1.8, 1.8, 1.4)), lambda x, y, z: z > 0.2), IRON[1])
    r.part('root', capsule((0.6, -0.5, 1.4), (1.6, -5.5, 1.0), 0.45), RAVEN[0])
    r.part('root', capsule((-2.0, 0, -1.2), (2.0, 0, -1.2), 0.55), LEATHER[2])
    return r


def carmines_quill():
    """Carmine's Quill (II-6): the Red Warden's steel pen grown into a dagger, a
    long split nib for a blade, a red-lacquered grip and a capped end. Held
    like the short sword: along +Y, turned by yaw -90."""
    r = new_rig((0, 0, 0), yaw=-90)
    r.part('root', capsule((0, -3.0, 0), (0, 3.0, 0), 0.75), CLOTH_RED[0])
    r.part('root', ellipsoid((0, -3.8, 0), (1.0, 1.0, 1.0)), SILVER[1])
    r.part('root', capsule((-1.6, 3.6, 0), (1.6, 3.6, 0), 0.6), SILVER[1])

    def nib(x, y, z):
        half = 1.3 * np.clip((22 - y) / 18, 0, 1)
        return (np.abs(x) <= half) & (np.abs(z) < 0.45) & (y > 4) & (y < 22)
    nib.box = (np.array([-1.4, 4, -0.5]), np.array([1.4, 22, 0.5]))
    # The slit down the middle of the nib, and the breather hole.
    r.part('root', nib, lambda x, y, z, pose: np.where((np.abs(x) < 0.3) & (y > 9), RAVEN[0], np.where(np.hypot(x, y - 8) < 0.6, RAVEN[0], SILVER[0])))
    return r


def skull(r, cy, bone, eyes):
    """A small skull at height cy on a wand's tip: cranium, cheeks and a jaw,
    two dark sockets looking along +Z. bone is a light and a shaded shade."""
    def paint(x, y, z, pose):
        out = np.where(y > cy + 1.2, bone[0], bone[1])
        socket = (z > 0.9) & (np.abs(np.abs(x) - 0.95) < 0.6) & (np.abs(y - (cy + 0.3)) < 0.6)
        nose = (z > 1.3) & (np.abs(x) < 0.35) & (np.abs(y - (cy - 0.8)) < 0.4)
        teeth = (z > 0.9) & (np.abs(y - (cy - 1.8)) < 0.3) & (np.floor(x * 2 + 0.5).astype(int) % 2 == 0)
        return np.where(socket | nose | teeth, eyes, out)
    head = ellipsoid((0, cy + 0.9, -0.2), (2.3, 2.4, 2.4))
    jaw = ellipsoid((0, cy - 1.4, 0.4), (1.5, 1.1, 1.6))
    r.part('root', head, paint)
    r.part('root', jaw, paint)


def wand_haft(r, top, look):
    """A wand's haft along +Y from below the hand to `top`, painted by `look`."""
    r.part('root', capsule((0, -5.0, 0), (0, top, 0), 0.8), look)
    r.part('root', ellipsoid((0, -5.4, 0), (0.9, 0.9, 0.9)), look)


def spiral(y, x, z, turns=1.6):
    """True along a band that winds once every 1/turns units up a haft."""
    return (np.floor((np.arctan2(z, x) / (2 * np.pi) + y * turns / 6.0) * 2).astype(int) % 2) == 0


def ember_wand():
    """Ember Wand: a twisted wood wand topped with a long, faceted ember
    crystal held in a wooden collar."""
    r = new_rig((0, 0, 0), yaw=-90)
    wand_haft(r, 18.0, lambda x, y, z, pose: np.where(spiral(y, x, z), WOOD_LIT[0], WOOD_LIT[1]))
    r.part('root', capsule((0, 17.0, 0), (0, 19.0, 0), 1.3), WOOD[2])

    def crystal(x, y, z, pose):
        facet = np.floor(np.arctan2(z, x) * 3 / np.pi).astype(int) % 2 == 0
        out = np.where(facet, EMBER[0], EMBER[1])
        return np.where(np.abs(x) + np.abs(z) < 0.7, GLOW[0], out)
    r.part('root', where(ellipsoid((0, 23.0, 0), (1.8, 4.4, 1.8)), lambda x, y, z: y > 19.0), crystal)
    return r


def cinder_wand():
    """Cinder Wand: a charred black haft cracked with glowing seams, topped by a
    red ember bud that throws off small flames."""
    r = new_rig((0, 0, 0), yaw=-90)
    wand_haft(r, 19.0, lambda x, y, z, pose: np.where(spiral(y, x, z, 2.4) & (hash2(np.floor(y).astype(int), 0, 431) < 0.6), EMBER[1], WOOD_DARK[0]))

    def bud(x, y, z, pose):
        out = np.where(np.floor(np.arctan2(z, x) * 4 / np.pi).astype(int) % 2 == 0, BLOOD[0], CLOTH_RED[0])
        return np.where(y > 23.4, EMBER[1], out)
    r.part('root', where(ellipsoid((0, 22.0, 0), (1.9, 3.4, 1.9)), lambda x, y, z: y > 19.0), bud)
    r.part('root', capsule((0, 24.0, 0), (0.3, 26.6, 0), 0.7, 0.3), GLOW[1])
    r.part('root', capsule((1.2, 23.2, 0.4), (1.8, 25.0, 0.4), 0.5, 0.3), GLOW[0])
    r.part('root', capsule((-1.2, 23.0, -0.4), (-1.6, 24.6, -0.4), 0.5, 0.3), GLOW[0])
    return r


def pyre_wand():
    """Pyre Wand: a beaded brass haft carrying a brass cage with a fire burning
    inside it and a flame over its cap."""
    r = new_rig((0, 0, 0), yaw=-90)
    wand_haft(r, 18.0, lambda x, y, z, pose: np.where(np.floor(y * 0.8) % 2 == 0, BRASS[0], BRASS[1]))
    for y in range(-3, 18, 3):
        r.part('root', ellipsoid((0, y, 0), (1.1, 0.7, 1.1)), BRASS[0])
    r.part('root', ellipsoid((0, 22.5, 0), (1.5, 2.2, 1.5)), lambda x, y, z, pose: np.where(np.hypot(x, z) < 0.8, GLOW[0], GLOW[1]))

    def cage(x, y, z):
        shell = ellipsoid((0, 22.5, 0), (2.8, 3.4, 2.8))(x, y, z) & ~ellipsoid((0, 22.5, 0), (2.0, 2.6, 2.0))(x, y, z)
        bars = np.abs(((np.arctan2(z, x) / (np.pi / 3)) % 1.0) - 0.5) > 0.32
        rings = np.abs(y - 22.5) < 0.5
        return shell & (bars | rings)
    cage.box = (np.array([-2.9, 19.0, -2.9]), np.array([2.9, 26.0, 2.9]))
    r.part('root', cage, BRASS[0])
    r.part('root', capsule((0, 25.6, 0), (0, 26.8, 0), 0.8), BRASS[1])
    r.part('root', capsule((0, 27.2, 0), (0, 29.0, 0), 0.7, 0.3), EMBER[0])
    return r


def bone_wand():
    """Bone Wand: a haft of knuckled bone, a dark eye set in a collar under a
    small skull."""
    r = new_rig((0, 0, 0), yaw=-90)
    wand_haft(r, 19.0, lambda x, y, z, pose: np.where(np.floor(y * 0.6) % 3 == 0, FEATHER_PALE[1], FEATHER_PALE[2]))
    r.part('root', capsule((0, 18.0, 0), (0, 19.4, 0), 1.2), RAVEN[1])
    r.part('root', ellipsoid((0, 18.7, 1.2), (0.6, 0.6, 0.4)), EMBER[0])
    skull(r, 22.0, (FEATHER_PALE[2], FEATHER_PALE[0]), RAVEN[0])
    return r


def grave_wand():
    """Grave Wand: a gilded, knuckled haft ending in a pale crystal below the
    hand, and a gilded skull with two iron horns on top."""
    r = new_rig((0, 0, 0), yaw=-90)
    wand_haft(r, 19.0, lambda x, y, z, pose: np.where(np.floor(y * 0.6) % 3 == 0, BRASS[1], DYE_YELLOW[0]))
    r.part('root', capsule((0, -6.0, 0), (0, -9.5, 0), 0.8, 0.2), SPIRIT[1])
    skull(r, 22.0, (DYE_YELLOW[0], BRASS[1]), RAVEN[0])
    r.part('root', capsule((1.6, 24.0, -0.4), (2.8, 26.4, -0.4), 0.7, 0.3), IRON[1])
    r.part('root', capsule((-1.6, 24.0, -0.4), (-2.8, 26.4, -0.4), 0.7, 0.3), IRON[1])
    return r


def hollow_wand():
    """Hollow Wand: a black haft wound with a pale blue spirit thread, and a
    skull of blue spirit fire."""
    r = new_rig((0, 0, 0), yaw=-90)
    wand_haft(r, 19.0, lambda x, y, z, pose: np.where(spiral(y, x, z, 2.0), SPIRIT[2], RAVEN[1]))
    r.part('root', capsule((0, 17.6, 0), (0, 19.2, 0), 1.2), RAVEN[0])
    skull(r, 22.0, (SPIRIT[1], SPIRIT[2]), SPIRIT[0])
    return r


def bow(length, sweep, stave, wrap, tips, recurve=0.0, string=FEATHER_PALE[0]):
    """A strung bow held at its middle: the stave bends in the XY plane, its
    limbs reaching toward +X to the string, which runs straight up X = sweep.
    Held like the weapons, along +Y and turned by yaw -90. length is the half
    length of the stave, recurve flicks its tips back out past the string."""
    r = new_rig((0, 0, 0), yaw=-90)

    def bend(y):
        t = np.clip(np.abs(y) / length, 0, 1)
        flick = recurve * np.clip((t - 0.82) / 0.18, 0, 1) ** 2
        return sweep * t * t - flick

    def limb(x, y, z):
        t = np.clip(np.abs(y) / length, 0, 1)
        thick = 1.0 - 0.45 * t
        return (np.abs(x - bend(y)) <= thick) & (np.abs(z) <= thick * 0.8) & (np.abs(y) <= length)
    limb.box = (np.array([-1.2 - recurve, -length - 0.1, -1.0]), np.array([sweep + 1.2, length + 0.1, 1.0]))
    r.part('root', limb, stave)
    r.part('root', capsule((0, -2.6, 0), (0, 2.6, 0), 1.25), wrap)
    for side in (-1, 1):
        r.part('root', ellipsoid((bend(np.array(side * length * 0.97)), side * length * 0.97, 0), (0.9, 1.1, 0.9)), tips)

    def cord(x, y, z):
        return (np.abs(x - sweep) < 0.5) & (np.abs(z) < 0.5) & (np.abs(y) < length * 0.95)
    cord.box = (np.array([sweep - 0.6, -length, -0.6]), np.array([sweep + 0.6, length, 0.6]))
    r.part('root', cord, string)
    return r


def hunting_bow():
    """Hunting Bow: a short self bow of plain wood, its grip bound in leather."""
    wood = lambda x, y, z, pose: np.where(np.floor(np.abs(y) * 0.5) % 4 == 0, WOOD_LIT[1], WOOD_LIT[0])  # noqa: E731
    return bow(20.0, 6.0, wood, LEATHER[2], IRON[1])


def longbow():
    """Longbow: a tall yew stave as high as Wren, bound with green twine where
    the limbs meet the grip and at the tips."""
    def wood(x, y, z, pose):
        out = np.where(np.floor(np.abs(y) * 0.5) % 5 == 0, WOOD[0], WOOD_LIT[1])
        bands = (np.abs(np.abs(y) - 5.0) < 0.8) | (np.abs(np.abs(y) - 23.0) < 0.6)
        return np.where(bands, IVY[2], out)
    return bow(27.0, 7.0, wood, LEATHER[1], IRON[1])


def ravenbow():
    """Ravenbow: a dark recurved bow, silver-capped at the tips and bound in
    silver where the limbs meet a black grip."""
    def wood(x, y, z, pose):
        out = np.where(np.floor(np.abs(y) * 0.5) % 4 == 0, WOOD_DARK[1], WOOD_DARK[0])
        return np.where(np.abs(np.abs(y) - 4.0) < 0.6, SILVER[1], out)
    return bow(24.0, 6.5, wood, RAVEN[0], SILVER[0], recurve=2.2)


def quiver(body, rim, fletch, point=False):
    """A quiver of arrows worn on her `back` socket (player.py): the grip on
    the tube's face that lies against her, the tube along +Y out in front of it
    toward +Z, which the socket turns to face away behind her, a few arrow
    shafts out of its mouth with their fletching. A pointed quiver tapers to a
    tip at its foot."""
    zc, radius, low, high = 1.2, 2.6, -10.0, 8.0
    r = new_rig((0, 0, zc - radius))

    def tube(x, y, z):
        taper = np.where(point & (y < low + 4.0), np.clip((y - low + 0.6) / 4.6, 0, 1), 1.0)
        return (np.hypot(x, z - zc) <= radius * taper) & (y >= low - (1.2 if point else 0)) & (y <= high)
    tube.box = (np.array([-radius - 0.1, low - 1.3, zc - radius - 0.1]), np.array([radius + 0.1, high + 0.1, zc + radius + 0.1]))
    r.part('root', tube, body)
    r.part('root', ring_shape(zc, radius, high - 0.6), rim)
    for k, (dx, dz) in enumerate(((-1.2, 0.6), (0.4, 1.8), (1.3, 0.4), (-0.3, -0.2))):
        top = high + 5.5 + (k % 2) * 1.2
        r.part('root', capsule((dx, high - 2.0, zc + dz), (dx, top, zc + dz), 0.45), WOOD_LIT[1])
        r.part('root', capsule((dx, top - 2.6, zc + dz), (dx, top - 0.2, zc + dz), 0.9, 0.6), fletch)
    # The strap across the tube where it lies on her back.
    r.part('root', capsule((-2.9, 0, zc - radius + 0.4), (2.9, 0, zc - radius + 0.4), 0.6), LEATHER[2])
    return r


def ring_shape(zc, radius, y):
    def shape(x, yy, z):
        return (np.hypot(x, z - zc) <= radius + 0.5) & (np.abs(yy - y) <= 0.8)
    shape.box = (np.array([-radius - 0.6, y - 0.9, zc - radius - 0.6]), np.array([radius + 0.6, y + 0.9, zc + radius + 0.6]))
    return shape


def hide_quiver():
    """Hide Quiver: a round-footed tube of brown hide studded with pale tufts,
    grey-fletched arrows out of the top."""
    def hide(x, y, z, pose):
        out = pick(LEATHER[:2], hash2(np.floor(x).astype(int), np.floor(y).astype(int), 432))
        studs = (np.floor(y / 3.0).astype(int) + np.floor(np.arctan2(z - 1.2, x) * 3 / np.pi).astype(int)) % 2 == 0
        dot = studs & (np.abs(((y / 3.0) % 1.0) - 0.5) < 0.2)
        return np.where(dot, FEATHER_PALE[2], out)
    return quiver(hide, LEATHER[2], FEATHER_PALE[1])


def fletched_quiver():
    """Fletched Quiver: tooled leather bound with iron bands and silver studs,
    tapering to a point, white-fletched arrows."""
    def tooled(x, y, z, pose):
        out = np.where(np.floor(np.arctan2(z - 1.2, x) * 4 / np.pi).astype(int) % 2 == 0, LEATHER[0], LEATHER[1])
        bands = (np.abs(y - 3.0) < 0.6) | (np.abs(y + 4.0) < 0.6)
        out = np.where(bands, IRON[1], out)
        return np.where(np.abs(np.abs(x) - 1.6) < 0.45, SILVER[1], out)
    return quiver(tooled, IRON[1], FEATHER_PALE[2], point=True)


def raven_quiver():
    """Raven Quiver: black leather set with pale blue diamonds, tapering to a
    point, arrows fletched with dark blue feathers."""
    def black(x, y, z, pose):
        out = np.where(np.floor(y) % 3 == 0, RAVEN[1], RAVEN[0])
        diamond = (np.abs(((y / 4.0) % 1.0) - 0.5) * 4.0 + np.abs(x) * 0.8) < 1.1
        return np.where(diamond & (z > 1.2), SPIRIT[1], out)
    return quiver(black, SILVER[1], SPIRIT[2], point=True)


# Gloves ride glove_r and glove_l, the middle of each hand; boots ride boot_r and
# boot_l, the ground under each ankle (player.py). Each is drawn once around its
# grip, mirror-even in X so the same model fits either side: a glove's cuff
# runs up +Y along the forearm, a boot's toe points to +Z.


def glove(hand, cuff, top=5.2, flare=3.3):
    """A hand mitt over her hand and a cuff that flares up the forearm, wide
    enough to cover the trim on her armoured sleeves."""
    r = new_rig((0, 0, 0))
    r.part('root', capsule((0, 1.6, 0), (0, top, -0.2), 2.9, flare), cuff)
    r.part('root', ellipsoid((0, -0.3, 0.1), (2.5, 2.9, 2.5)), hand)
    return r


def hide_gloves():
    """Brown hide gloves with shaggy fur cuffs."""
    fur = speckled(FEATHER_BROWN + FEATHER_PALE[:1], 431, 1, 1)
    return glove(speckled(LEATHER[:3], 430, 1, 2), fur, top=4.6, flare=3.4)


def chain_gloves():
    """Iron rings over the hand, cuffs of plain leather."""
    def rings(x, y, z, pose):
        lit = (np.floor(y).astype(int) + np.floor(np.arctan2(z, x) * 3).astype(int)) % 2 == 0
        return np.where(lit, IRON[1], IRON[0])
    return glove(rings, LEATHER[2])


def plate(x, y, z, pose, seed):
    return np.where(hash2(np.floor(y / 1.5).astype(int), 0, seed) < 0.5, SILVER[1], IRON[1])


def gauntlets():
    """Steel plate gauntlets, banded over the knuckles, a row of brass rivets
    round the cuff."""
    def steel(x, y, z, pose):
        out = plate(x, y, z, pose, 432)
        rivet = (np.abs(y - 3.6) < 0.5) & (np.floor(np.arctan2(z, x) * 2.5).astype(int) % 2 == 0)
        return np.where(rivet, BRASS[0], out)
    r = glove(steel, steel, flare=3.5)
    return r


def spiked_gauntlets():
    """Dark steel gauntlets with iron spikes standing off the knuckles."""
    dark = speckled(RAVEN[:2] + IRON[:1], 433, 1, 2)
    r = glove(dark, dark, flare=3.5)
    for side in (-1, 1):
        for z in (-1.0, 0.0, 1.0):
            r.part('root', capsule((side * 2.0, -1.4, z), (side * 4.4, -1.6, z), 0.8, 0.3), IRON[1])
    return r


def boot(foot, shaft, top=10.0, width=2.8, cuff=None, sole=FACE_DARK[0]):
    """A foot from heel to toe and a shaft up the shin to `top`, wider than her
    armoured boots so it covers them; a dark sole under it all."""
    r = new_rig((0, 0, 0))
    r.part('root', where(capsule((0, 1.4, 0), (0, top, 0.3), width, width + 0.1), lambda x, y, z: y >= 0.6), shaft)
    r.part('root', where(ellipsoid((0, 1.7, 1.9), (2.8, 1.95, 3.9)), lambda x, y, z: y >= 0), foot)
    r.part('root', where(ellipsoid((0, 1.7, 1.9), (2.85, 1.95, 3.95)), lambda x, y, z: (y >= 0) & (y < 0.7)), sole)
    if cuff is not None:
        r.part('root', capsule((0, top - 1.2, 0.3), (0, top + 0.2, 0.3), width + 0.4), cuff)
    return r


def worn_boots():
    """Scuffed brown leather boots, folded over at the top."""
    leather = speckled(LEATHER[:3], 434, 1, 2)
    return boot(leather, leather, cuff=LEATHER[3])


def jessas_waterwalkers():
    """Tall boots of dark oiled leather with a blue water sheen running down
    them and silver buckles up the shaft."""
    def oiled(x, y, z, pose):
        out = np.where(hash2(np.floor(x).astype(int) * 7 + np.floor(z).astype(int), np.floor(y / 3).astype(int), 435) < 0.6, HAIR_DARK[0], LEATHER[2])
        sheen = hash2(np.floor(x * 0.7).astype(int) + np.floor(z * 0.7).astype(int) * 5, np.floor(y / 5).astype(int), 436) < 0.18
        out = np.where(sheen, WATER[2], out)
        buckle = ((np.abs(y - 6.0) < 0.5) | (np.abs(y - 10.0) < 0.5)) & (z > 1.4)
        return np.where(buckle, SILVER[0], out)
    return boot(oiled, oiled, top=13.0, width=2.85, cuff=HAIR_DARK[2])


def chain_boots():
    """Chain mail laced over brown leather, an iron cap on the toe."""
    def mail(x, y, z, pose):
        lit = (np.floor(y).astype(int) + np.floor(np.arctan2(z, x) * 3).astype(int)) % 2 == 0
        out = np.where(lit, IRON[1], IRON[0])
        out = np.where(z > 3.6, IRON[1], out)
        return np.where((y < 4.0) & (z < 3.6) & (np.abs(x) > 2.3), LEATHER[1], out)
    return boot(mail, mail, cuff=LEATHER[2])


def plate_boots():
    """A steel sabaton banded over the foot and a greave up the shin."""
    def steel(x, y, z, pose):
        out = plate(x, y, z, pose, 437)
        return np.where((np.abs(x) < 0.6) & (z > 2.0), SILVER[2], out)
    return boot(steel, steel, top=14.0, width=3.0, cuff=IRON[1])


GEAR = {
    'MinersHelmet': miners_helmet,
    'IronHelm': iron_helm,
    'RoundShield': round_shield,
    'ShortSword': short_sword,
    'MillstoneMaul': millstone_maul,
    'HandAxe': hand_axe,
    'Falchion': falchion,
    'FlangedMace': flanged_mace,
    'KiteShield': kite_shield,
    'ChainCoif': chain_coif,
    'GreatHelm': great_helm,
    'WarHammer': war_hammer,
    'TowerShield': tower_shield,
    'VisoredHelm': visored_helm,
    'SwanboneBuckler': swanbone_buckler,
    'CarminesQuill': carmines_quill,
    'EmberWand': ember_wand,
    'CinderWand': cinder_wand,
    'PyreWand': pyre_wand,
    'BoneWand': bone_wand,
    'GraveWand': grave_wand,
    'HollowWand': hollow_wand,
    'HuntingBow': hunting_bow,
    'Longbow': longbow,
    'Ravenbow': ravenbow,
    'HideQuiver': hide_quiver,
    'FletchedQuiver': fletched_quiver,
    'RavenQuiver': raven_quiver,
    'Gloves': hide_gloves,
    'ChainGloves': chain_gloves,
    'Gauntlets': gauntlets,
    'SpikedGauntlets': spiked_gauntlets,
    'Boots': worn_boots,
    'JessasWaterwalkers': jessas_waterwalkers,
    'ChainBoots': chain_boots,
    'PlateBoots': plate_boots,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*')
    args = parser.parse_args()
    for name in args.names or GEAR:
        write(name, GEAR[name]())


if __name__ == '__main__':
    main()
