"""Rewrites qvox 1 models as qvox 2, which run-length encodes the rows: `.N.`
for N empty cells in a row and `empty N` for N rows with no voxels. The
engine reads both versions. Each file is checked before it is replaced: its
packed rows must expand back to exactly the original rows.

    python Tools/Models/qvox_pack.py                    every Assets/**/*.qvox
    python Tools/Models/qvox_pack.py Assets/Warrior.qvox   some of them
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from act1 import DIRECTIVES, pack, unpack_row  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def rows_v1(lines):
    """Every grid row and directive of a version 1 file, in order."""
    out = []
    for line in lines[2:]:
        text = line.strip()
        if text and not text.startswith('#'):
            out.append(text)
    return out


def rows_v2(lines):
    """The same list rebuilt from a version 2 file, rows expanded again."""
    width, _, _ = (int(v) for v in lines[1].split()[1:4])
    symbol_width = 1
    out = []
    for line in lines[2:]:
        text = line.strip()
        if not text or text.startswith('#'):
            continue
        if text.startswith('empty '):
            out.extend(['.' * (width * symbol_width)] * int(text.split()[1]))
        elif text.startswith(DIRECTIVES):
            if text.startswith('color '):
                symbol_width = len(text.split()[1])
            out.append(text)
        else:
            out.append(''.join(unpack_row(text, width, symbol_width)))
    return out


def convert(path):
    """Packs one file; returns (bytes before, bytes after), or None if it is
    already version 2."""
    source = path.read_text(encoding='ascii')
    lines = source.split('\n')
    if lines[0].strip() != 'qvox 1':
        return None
    packed = pack(lines)
    if rows_v2(packed) != rows_v1(lines):
        raise ValueError(f'{path}: packed rows do not expand back to the original')
    text = '\n'.join(packed) + '\n'
    path.write_text(text, encoding='ascii', newline='\n')
    return len(source.encode('ascii')), len(text)


def main():
    paths = [Path(a) for a in sys.argv[1:]] or sorted((ROOT / 'Assets').rglob('*.qvox'))
    before = after = done = 0
    for path in paths:
        sizes = convert(path)
        if sizes is None:
            continue
        done += 1
        before += sizes[0]
        after += sizes[1]
        print(f'{path.name}: {sizes[0] / 1048576:.1f} MB -> {sizes[1] / 1048576:.2f} MB')
    print(f'{done} packed, {len(paths) - done} already qvox 2: {before / 1048576:.1f} MB -> {after / 1048576:.1f} MB')


if __name__ == '__main__':
    main()
