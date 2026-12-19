"""Render Wren from the actual split assets at their authored socket poses.

    python Tools/Models/inspect_wren.py
    python Tools/Models/inspect_wren.py --check
    python Tools/Models/inspect_wren.py --turn 150 --out WrenBack
    python Tools/Models/inspect_wren.py --gait walk --frame 2 --out WrenWalk

Run player.py and gear.py first. This checks links and rest fit independently
of gameplay IK, torso aim and the runtime spring offsets.
"""
import argparse
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from inspect_models import ASSETS, engine_rotation, read_qvox, read_sockets

KITS = [
    ('', '', '', '', '', ''),
    ('LeatherArmor', 'MinersHelmet', 'BattleAxe', 'RoundShield', 'Gloves', 'Boots'),
    ('RingMail', 'ChainCoif', 'Longbow', 'RavenQuiver', 'ChainGloves', 'ChainBoots'),
    ('ScaleMail', 'IronHelm', 'HandAxe', 'KiteShield', 'Gloves', 'JessasWaterwalkers'),
    ('PlateMail', 'VisoredHelm', 'MillstoneMaul', 'TowerShield', 'Gauntlets', 'PlateBoots'),
]


@lru_cache(maxsize=96)
def model(key, clip=None, frame=0):
    path = ASSETS / (key + '.qvox')
    palette, base, clips = read_qvox(path)
    sockets = read_sockets(path, base.shape)[clip][frame]
    grid = dict(clips)[clip][frame] if clip else base
    return grid, palette, sockets


def assemble(kit, gait, frame, action=None):
    suffix, head, weapon, offhand, gloves, boots = kit
    pieces = []

    def add(key, socket=None, clip=None, index=0):
        if not key:
            return
        grid, colors, sockets = model(key, clip, index)
        position, turn = np.zeros(3), np.eye(3)
        if socket:
            target, parent_turn = socket
            grip, grip_turn = sockets['grip']
            turn = parent_turn @ grip_turn.T
            position = target - turn @ grip
        pieces.append((grid, colors, position, turn))
        return {k: (position + turn @ p, turn @ t) for k, (p, t) in sockets.items()}

    lower = add('WarriorLower' + suffix, None, gait, frame)
    upper = add('WarriorUpper' + suffix, lower['waist'], *(action or (gait, frame)))
    for side in ('r', 'l'):
        code = side.upper() + suffix
        for slot, link in [('hip', 'Thigh'), ('knee', 'Shin'), ('ankle', 'Foot')]:
            add('Wren' + link + code, lower[side + '_' + slot])
        add('WrenArm' + code, upper[side + '_shoulder'])
        add('WrenForearm' + code, upper[side + '_elbow'])
        add('WrenHand' + code, upper['glove_' + side])
        if suffix:
            add('WarriorTail' + code, lower['coat_' + side])
            add(gloves, upper['glove_' + side])
            add(boots, lower['boot_' + side])
    if suffix:
        add(head, upper['head'])
        add(weapon, upper['hand_r'])
        add(offhand, upper['back' if offhand.endswith('Quiver') else 'hand_l'])
    else:
        add('WrenWrap', upper['wrap'])
    return pieces


def check():
    """Catch missing links, lost event tracks and stale variants after export."""
    from itertools import product

    import gear
    import player

    def track(key, clips, calls, required):
        expected = []
        for clip, loop, frames in clips:
            expected.append(f"clip {clip} {'loop' if loop else 'once'}")
            for index, (_, ms) in enumerate(frames):
                expected.append(f'frame {ms}')
                expected.extend('call ' + call for call in calls.get(clip, {}).get(index, []))
        data = (ASSETS / (key + '.qvox')).read_text(encoding='ascii').splitlines()
        if [line for line in data if line.startswith(('clip ', 'frame ', 'call '))] != expected:
            raise ValueError(f'{key}: clip timings or event track differ from player.py')
        samples = []
        for line in data:
            if line.startswith('frame '):
                samples.append({})
            elif line.startswith('socket '):
                _, slot, *values = line.split()
                if slot in samples[-1] or len(values) != 6 or not np.isfinite(np.array(values, float)).all():
                    raise ValueError(f'{key}: invalid or duplicate socket {slot}')
                samples[-1][slot] = values
        for i, sample in enumerate(samples):
            if required - sample.keys():
                raise ValueError(f'{key} frame {i}: missing {required - sample.keys()}')
        return samples

    upper = {'grip', 'wrap', 'mark', 'head', 'back'}
    lower = {'waist'}
    links = {'WrenWrap'}
    for side in ('r', 'l'):
        upper.update(('hand_' + side, 'glove_' + side, side + '_shoulder', side + '_elbow'))
        lower.update(('boot_' + side, 'coat_' + side, side + '_hip', side + '_knee', side + '_ankle'))
    lo, hi = player.lower_clips(), player.upper_clips()
    foot, swing = player.lower_calls(lo), player.upper_calls(hi)
    for name in player.GAITS:
        if foot[name] != {2: ['footstep'], 6: ['footstep']}:
            raise ValueError(f'{name}: gaits need the same two contact phases')
    for name in player.wren_actions.SWINGS:
        if swing[name] != {0: ['swing_start'], 2: ['swing_whoosh']}:
            raise ValueError(f'{name}: missing anticipation or whoosh cue')
    reference_lo = reference_hi = None
    for suffix, _ in player.OUTFITS:
        sample = track('WarriorLower' + suffix, lo, foot, lower)
        if reference_lo and sample != reference_lo:
            raise ValueError(f'{suffix}: mismatched lower attachment transforms')
        reference_lo = sample
        for mark in ('', 'Unmarked'):
            sample = track('WarriorUpper' + suffix + mark, hi, swing, upper)
            if reference_hi and sample != reference_hi:
                raise ValueError(f'{suffix}: mismatched upper attachment transforms')
            reference_hi = sample
        for side in ('R', 'L'):
            links.update('Wren' + link + side + suffix for link in ('Arm', 'Forearm', 'Hand', 'Thigh', 'Shin', 'Foot'))
            if suffix:
                links.add('WarriorTail' + side + suffix)
        arm = 'WrenForearmR' + suffix
        links.add(arm + 'Unmarked')
        if (ASSETS / (arm + '.qvox')).read_bytes() == (ASSETS / (arm + 'Unmarked.qvox')).read_bytes():
            raise ValueError(f'{arm}: missing Tithe-mark variation')
    equipment = set(gear.GEAR)
    # Look straight out through the raised visor in the head socket's
    # coordinates. Keep the brow, eyes and mouth clear between the guards.
    shell, _, sockets = model('VisoredHelm')
    grip, turn = sockets['grip']
    centers = np.argwhere(shell >= 0) + 0.5 - np.array(shell.shape) / 2
    x, y, z = ((centers - grip) @ turn).T
    if np.any((np.abs(x) < 4) & (y > -4) & (y < 2.5) & (z > 0)):
        raise ValueError('VisoredHelm: metal covers the open face')
    for bow in ('HuntingBow', 'Longbow', 'Ravenbow'):
        equipment.update(bow + stage for stage in ('Nock', 'Pull', 'Draw'))
    # A thin blade edge or arrow shaft can disappear between sample centers.
    # Require a connected volume, allowing diagonal contact for bowstrings.
    neighbors = list(product((-1, 0, 1), repeat=3))
    for key in sorted(links | equipment):
        grid, _, sockets = model(key)
        if 'grip' not in sockets or not (grid >= 0).any():
            raise ValueError(f'{key}: empty or missing its grip')
        cells = set(map(tuple, np.argwhere(grid >= 0).tolist()))
        stack = [cells.pop()]
        while stack:
            x, y, z = stack.pop()
            for dx, dy, dz in neighbors:
                point = x + dx, y + dy, z + dz
                if point in cells:
                    cells.remove(point)
                    stack.append(point)
        if cells:
            raise ValueError(f'{key}: disconnected voxels detected')
    print(f'{len(player.OUTFITS)} outfits, {len(reference_lo)} lower and {len(reference_hi)} upper frames per outfit, '
          f'{len(links)} linked parts and {len(equipment)} equipment models checked')


def exposed_faces(pieces, camera):
    """Project rigid parts without resampling into a new grid."""
    faces = []
    for grid, palette, origin, turn in pieces:
        solid = grid >= 0
        padded = np.pad(solid, 1)
        basis = camera @ turn
        for axis in range(3):
            sign = 1 if basis[2, axis] > 0 else -1
            near = np.roll(padded, -sign, axis=axis)[1:-1, 1:-1, 1:-1]
            cells = np.argwhere(solid & ~near)
            if not len(cells):
                continue
            centers = (cells + 0.5 - np.array(grid.shape) / 2) @ basis.T + camera @ origin
            normal = sign * basis[:, axis]
            a, b = np.delete(basis, axis, axis=1).T
            corners = np.array([a + b, a - b, -a - b, b - a]) * 0.5
            projected = centers + normal * 0.5
            polygon = projected[:, None, :2] + corners[None, :, :2]
            # Warm key at camera left and a cooler fill from the other side.
            primary = max(0, normal @ [-0.52, 0.67, 0.54])
            edge = max(0, normal @ [0.85, 0.44, -0.24])
            light = np.array([0.60, 0.64, 0.72]) + primary * np.array([0.76, 0.70, 0.61]) + edge * 0.4
            colors = palette[grid[tuple(cells.T)]] * light
            faces.extend(zip(projected[:, 2], polygon, np.clip(colors, 0, 255).astype(int)))
    return sorted(faces, key=lambda face: face[0])


def font(name, size):
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default(size=size)


def sheet(gait, frame, turn, target):
    width, height = 1910, 898
    # Draw oversized for antialiasing of the cube edges.
    ss = 2
    y, x = np.indices((height, width))
    wash = np.exp(-((y - height * 0.53) / 506)**2 - ((x - width / 2) / 1030)**2)
    base = np.array([14, 17, 22]) + wash[:, :, None] * np.array([28, 33, 39])
    image = Image.fromarray(base.astype('uint8')).resize((width * ss, height * ss))
    draw = ImageDraw.Draw(image)
    gold = (211, 166, 103)
    draw.text((width, 128), 'Wren Carrow', fill=(244, 224, 192), font=font('constan.ttf', 108), anchor='mm')
    draw.line((120, 139, 1280, 139), fill=(109, 84, 56), width=2)
    draw.line((2 * width - 1280, 139, 2 * width - 120, 139), fill=(109, 84, 56), width=2)
    camera = engine_rotation(0, 12, 0) @ engine_rotation(turn, 0, 0)
    labels = ['Base attire', 'Leather armor', 'Ring mail', 'Scale mail', 'Plate mail']
    for i, kit in enumerate(KITS):
        faces = exposed_faces(assemble(kit, gait, frame), camera)
        middle = int((i + 0.5) * width / len(KITS)) * ss
        floor = 800 * ss
        points = np.concatenate([p for _, p, _ in faces])
        origin = np.array([(points[:, 0].max() + points[:, 0].min()) * 0.39, points[:, 1].min()])
        scale = min(8.06, (width / len(KITS) - 25) / np.ptp(points[:, 0])) * ss
        feet = middle - int(origin[0] * scale)
        draw.ellipse((feet - 197, floor - 53, feet + 197, floor + 15), fill=(18, 19, 23))
        for _, poly, color in faces:
            pts = (poly - origin) * [scale, -scale] + [middle, floor]
            draw.polygon([tuple(pt) for pt in pts], fill=tuple(color))
        draw.text((feet, 850 * ss), labels[i], fill=gold, font=font('constan.ttf', 58), anchor='mm')
    image.resize((width, height), Image.Resampling.LANCZOS).save(target)
    print(target)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--gait', default='idle')
    parser.add_argument('--frame', type=int, default=0)
    parser.add_argument('--turn', type=float, default=-23)
    parser.add_argument('--out', default='Wren')
    args = parser.parse_args()
    if args.check:
        check()
    else:
        sheet(args.gait, args.frame, args.turn, ASSETS.parent / 'Tools/Models/Preview' / (args.out + '.png'))
