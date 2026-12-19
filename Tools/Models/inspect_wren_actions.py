"""Inspect action frames with the split rig, real grips and an independent stride.

    python Tools/Models/inspect_wren_actions.py
"""
import numpy as np
from PIL import Image, ImageDraw

from inspect_wren import ASSETS, assemble, engine_rotation, exposed_faces, font

# Label, upper key, lower key, angle and exact item models. Attack frame 2 is
# the last windup, frame 3 the instant the sim resolves the blow or arrow.
POSES = [
    ('Woodsman’s axe', ('attack', 2), ('idle', 0), 48,
     ('LeatherArmor', '', 'HandAxe', '', 'Gloves', 'Boots')),
    ('Bow draw', ('shoot', 2), ('idle', 0), 63,
     ('RingMail', '', 'RavenbowDraw', 'RavenQuiver', 'ChainGloves', 'ChainBoots')),
    ('Shield Wall', ('shield', 2), ('brace', 2), 34,
     ('PlateMail', 'VisoredHelm', 'WarHammer', 'TowerShield', 'Gauntlets', 'PlateBoots')),
    ('Fireball', ('cast', 2), ('walk', 5), 56,
     ('ScaleMail', '', 'PyreWand', '', 'Gloves', 'JessasWaterwalkers')),
    ('Cleave', ('cleave', 2), ('walk', 2), -4,
     ('LeatherArmor', 'MinersHelmet', 'BattleAxe', '', 'Gloves', 'Boots')),
    ('Volley', ('volley', 0), ('idle', 0), 72,
     ('RingMail', '', 'Longbow', 'FletchedQuiver', 'ChainGloves', 'ChainBoots')),
    ('Thrust', ('thrust', 2), ('run', 6), 71,
     ('ScaleMail', 'IronHelm', 'Falchion', '', 'ChainGloves', 'ChainBoots')),
    ('Summon Crows', ('call_crows', 2), ('idle', 0), 13,
     ('LeatherArmor', '', 'BoneWand', '', 'Gloves', 'Boots')),
]


def sheet():
    scale = 2
    width, height = 1840, 1128
    y, x = np.indices((height, width))
    wash = np.exp(-((y - height * .48) / 730)**2 - ((x - width / 2) / 1190)**2)
    base = np.array([14, 17, 22]) + wash[:, :, None] * np.array([28, 33, 39])
    image = Image.fromarray(base.astype('uint8')).resize((width * scale, height * scale))
    draw = ImageDraw.Draw(image)
    draw.text((width, 109), 'Wren Carrow', fill=(244, 224, 192), font=font('constan.ttf', 98), anchor='mm')
    for start, end in [(92, 1360), (2320, 3588)]:
        draw.line((start, 112, end, 112), fill=(109, 84, 56), width=2)
    for i, (title, action, gait, turn, kit) in enumerate(POSES):
        camera = engine_rotation(0, 12, 0) @ engine_rotation(turn, 0, 0)
        faces = exposed_faces(assemble(kit, *gait, action=action), camera)
        middle = int((i % 4 + .5) * width / 4) * scale
        floor = (518 + i // 4 * 500) * scale
        points = np.concatenate([p for _, p, _ in faces])
        origin = np.array([(points[:, 0].max() + points[:, 0].min()) / 2, points[:, 1].min()])
        size = min(4.4, 390 / np.ptp(points[:, 0]), 405 / np.ptp(points[:, 1])) * scale
        ground = points[points[:, 1] < origin[1] + 4]
        foot = middle + (np.mean(ground[:, 0]) - origin[0]) * size
        draw.ellipse((foot - 125, floor - 32, foot + 125, floor + 12), fill=(16, 18, 22))
        for _, poly, color in faces:
            pts = (poly - origin) * [size, -size] + [middle, floor]
            draw.polygon([tuple(pt) for pt in pts], fill=tuple(color))
        draw.text((middle, floor + 81), title, fill=(211, 166, 103), font=font('constan.ttf', 54), anchor='mm')
    target = ASSETS.parent / 'Tools/Models/Preview/WrenActions.png'
    image.resize((width, height), Image.Resampling.LANCZOS).save(target)
    print(target)


if __name__ == '__main__':
    sheet()
