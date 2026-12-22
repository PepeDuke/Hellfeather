"""Composes the four class emblems of the character creation menu from the item
reference images in Assets/ItemArt and writes Source/UI/Panels/OriginPictures.dk.

Like convert.py it only cuts out, scales down and picks colors: the pictures are
generated art, and the one-pixel border around them comes from the UI shader.

    python Tools/ItemArt/origins.py              write OriginPictures.dk
    python Tools/ItemArt/origins.py --preview p  also save a preview PNG
"""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageFilter

from convert import ROOT, cut_out

SIZE = 38       # HellfeatherOriginArt.Size: width and height, the clear one-pixel edge included
UP = 8          # sources are enlarged this much, so turning them stays crisp
COLORS = 60     # shared by the four emblems
CODES = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'


def trimmed(image):
    return image.crop(image.getchannel('A').getbbox())


def part(name, box=None, keep=None, shadows=True):
    """An item's picture without its background, cropped to box first."""
    image = Image.open(ROOT / f'Assets/ItemArt/{name}.png').convert('RGB')
    mask = cut_out(image, shadows)
    out = image.convert('RGBA')
    pixels = out.load()
    for y in range(image.height):
        for x in range(image.width):
            inside = box is None or (box[0] <= x < box[2] and box[1] <= y < box[3])
            if not inside or not mask[y][x] or (keep and not keep(pixels[x, y])):
                pixels[x, y] = (0, 0, 0, 0)
    return trimmed(largest(out))


def largest(image):
    """Only the biggest connected piece, so no speck of a neighbor stays."""
    pixels = image.load()
    left = {(x, y) for y in range(image.height) for x in range(image.width) if pixels[x, y][3]}
    best = set()
    while left:
        piece = {left.pop()}
        queue = list(piece)
        while queue:
            x, y = queue.pop()
            for n in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if n in left:
                    left.remove(n)
                    piece.add(n)
                    queue.append(n)
        if len(piece) > len(best):
            best = piece
    for y in range(image.height):
        for x in range(image.width):
            if (x, y) not in best:
                pixels[x, y] = (0, 0, 0, 0)
    return image


def place(canvas, image, height, center, turn=0, flip=False):
    """Lays a part on the canvas: its height and center are in emblem pixels, its turn in degrees."""
    if flip:
        image = image.transpose(Image.FLIP_LEFT_RIGHT)
    scale = height * UP / image.height
    image = image.resize((max(1, round(image.width * scale)), round(height * UP)), Image.NEAREST)
    if turn:
        image = image.rotate(turn, resample=Image.NEAREST, expand=True)
    at = (round(center[0] * UP - image.width / 2), round(center[1] * UP - image.height / 2))
    # A dark line where it lies over an earlier part keeps the two apart.
    alpha = Image.new('L', canvas.size)
    alpha.paste(image.getchannel('A'), at)
    rim = ImageChops.darker(alpha.filter(ImageFilter.MaxFilter(2 * UP + 1)), canvas.getchannel('A'))
    canvas.paste((26, 18, 16, 255), (0, 0), rim)
    canvas.alpha_composite(image, at)


def shrink(canvas, bright=1.0, contrast=1.0):
    """One averaged color per emblem pixel; a pixel less than half covered stays clear."""
    out = Image.new('RGBA', (SIZE, SIZE))
    source = canvas.load()
    for y in range(1, SIZE - 1):
        for x in range(1, SIZE - 1):
            cell = [source[x * UP + i, y * UP + j] for j in range(UP) for i in range(UP)]
            solid = [c for c in cell if c[3]]
            if len(solid) * 2 >= len(cell):
                out.putpixel((x, y), tuple(round(sum(c[i] for c in solid) / len(solid)) for i in range(3)) + (255,))
    alpha = out.getchannel('A')
    rgb = ImageEnhance.Contrast(ImageEnhance.Brightness(out.convert('RGB')).enhance(bright)).enhance(contrast)
    rgb = ImageEnhance.Color(rgb).enhance(1.12)
    rgb.putalpha(alpha)
    return rgb


def tone(image, ramp, gamma=1.0):
    """Recolors a part from its darkest to its brightest pixel along the ramp."""
    pixels = image.load()
    light = sorted(sum(p[:3]) for p in image.getdata() if p[3])
    low, high = light[len(light) // 50], light[-len(light) // 40]
    for y in range(image.height):
        for x in range(image.width):
            if pixels[x, y][3]:
                t = min(1, max(0, (sum(pixels[x, y][:3]) - low) / (high - low))) ** gamma * (len(ramp) - 1)
                i = min(int(t), len(ramp) - 2)
                pixels[x, y] = tuple(round(a + (b - a) * (t - i)) for a, b in zip(ramp[i], ramp[i + 1])) + (255,)
    return image


def blank():
    return Image.new('RGBA', (SIZE * UP, SIZE * UP))


def miner():
    c = blank()
    axe = part('HandAxe', shadows=False)
    place(c, axe, 38, (17, 18), turn=-42, flip=True)
    place(c, axe, 38, (21, 18), turn=42)
    place(c, part('MinersHelmet'), 19.5, (19, 24))
    return shrink(c, 1.3, 1.1)


def scholar():
    c = blank()
    place(c, part('Scroll', shadows=False), 27, (19, 21.5), flip=True)
    place(c, part('EmberWand', shadows=False), 46, (19, 18.5), turn=-42)
    return shrink(c, 1.12, 1.1)


def raven_keeper():
    raven = part('RavenPortal', (46, 50, 95, 110), keep=lambda p: p[2] > p[0] + 6 or max(p[:3]) < 34 or (p[0] < 120 and p[2] >= p[0] and p[1] > 40) or min(p[:3]) > 190, shadows=False)
    beak = [(x, y, sum(raven.getpixel((x, y))[:3]) // 3 if raven.getpixel((x, y))[3] else 160)
            for y in range(6) for x in range(8) if raven.getpixel((x, y))[3] or (x, y) in ((1, 4), (2, 3), (7, 4))]
    raven = tone(raven, [(24, 26, 38), (40, 46, 68), (58, 72, 108), (84, 108, 154), (124, 150, 192)], 1.75)
    for x, y, light in beak:
        raven.putpixel((x, y), ((160, 158, 158) if light > 95 else (104, 104, 114) if light > 48 else (62, 64, 76)) + (255,))
    # The eye is as white as the picture's background and was cut out with it.
    for at, color in {(10, 3): (255, 206, 84), (10, 4): (255, 150, 40), (11, 4): (214, 96, 26)}.items():
        raven.putpixel(at, color + (255,))
    c = blank()
    # Head and shoulders at the picture's own size, one source pixel each.
    place(c, raven, raven.height, (14.5, 29.5), flip=True)
    return shrink(c, 1.1, 1.05)


STEEL = [(52, 58, 72), (104, 116, 134), (160, 176, 192), (224, 234, 240)]
WOOD = [(62, 34, 24), (128, 74, 42), (196, 128, 72), (240, 190, 120)]


def arrow():
    """The Piercing Shot rune's arrow in steel and wood: broad enough to read this small."""
    image = part('RuneGlyphPiercingShot', shadows=False)
    out = Image.new('RGBA', image.size)
    for top, bottom, ramp in ((0, 0.29, STEEL), (0.29, 0.65, WOOD), (0.65, 1, STEEL)):
        box = (0, round(image.height * top), image.width, round(image.height * bottom))
        out.paste(tone(image.crop(box), ramp), box)
    return out


def poacher():
    c = blank()
    bow = part('HuntingBow', (30, 0, 62, 128), shadows=False)
    # Twice as wide, so its limbs stay thick and curved.
    bow = bow.resize((bow.width * 2, bow.height), Image.NEAREST)
    place(c, bow, 42, (16.5, 17.5), turn=45, flip=True)
    place(c, arrow(), 43, (19, 19), turn=135)
    return shrink(c, 1.15, 1.1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview')
    args = parser.parse_args()
    emblems = {'Miner': miner(), 'Scholar': scholar(), 'RavenKeeper': raven_keeper(), 'Poacher': poacher()}

    strip = Image.new('RGB', (SIZE * len(emblems), SIZE))
    solid = []
    for i, image in enumerate(emblems.values()):
        solid += [p[:3] for p in image.getdata() if p[3]]
    swatch = Image.new('RGB', (len(solid), 1))
    swatch.putdata(solid)
    table = swatch.quantize(COLORS, method=Image.MEDIANCUT)
    raw = table.getpalette()[:COLORS * 3]
    colors = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]

    def code(rgb):
        return min(range(len(colors)), key=lambda i: sum((a - b) ** 2 for a, b in zip(rgb, colors[i])))

    lines = ['// Written by Tools/ItemArt/origins.py from Assets/ItemArt; do not edit by hand.',
             '// The class emblems of the character creation menu, a letter per color.',
             'HellfeatherOriginPictures', '#{',
             '    -int ColorOf(int code)', '    {']
    lines += [f'        if code == {ord(CODES[i])} {{ return 0x{r:02X}{g:02X}{b:02X} }}' for i, (r, g, b) in enumerate(colors)]
    lines += ['        return -1', '    }', '',
              '    -Row(QuaxelUi& ui, int x, int y, string text)', '    {',
              '        for i : (long)0; i < Length(text); i++ {',
              '            int rgb = ColorOf((int)CodeUnitAt(text, i))',
              '            if rgb >= 0 { HellfeatherInventoryArt.Put(ui, x + (int)i, y, rgb) }',
              '        }', '    }']
    shown = Image.new('RGB', (len(emblems) * 80, 48), (21, 16, 15))
    for n, (name, image) in enumerate(emblems.items()):
        lines += ['', f'    {name}(QuaxelUi& ui, int x, int y)', '    {']
        for y in range(SIZE):
            row = ''.join('.' if not image.getpixel((x, y))[3] else CODES[code(image.getpixel((x, y))[:3])] for x in range(SIZE))
            if row.strip('.'):
                lines.append(f'        Row(ui, x, y + {y}, "{row}")')
            for x, c in enumerate(row):
                if c != '.':
                    shown.putpixel((n * 80 + 21 + x, 5 + y), colors[CODES.index(c)])
        lines.append('    }')
    lines.append('}')
    (ROOT / 'Source/UI/Panels/OriginPictures.dk').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    if args.preview:
        shown.resize((shown.width * 5, shown.height * 5), Image.NEAREST).save(args.preview)


if __name__ == '__main__':
    main()
