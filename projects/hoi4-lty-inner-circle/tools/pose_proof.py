"""Compare four routes directly from two released LTY art packs.

    python3.13 -B tools/pose_proof.py
    python3.13 -B tools/pose_proof.py --before 1.1.0 --after 1.1.1 --output docs/POSES.png

Both version arguments also accept paths to art ZIPs. The HD sprites supply
the artwork. Change markers compare the decoded in-game TGA pixels.
"""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import re
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'build' / 'py'))
from PIL import Image, ImageDraw, ImageFont

ROUTES = (
    ('#b1cbe6', ('v4', 'v4_t1', 'v4_t2b', 'v4_t3b')),
    ('#91d0bd', ('shiguang_white', 'sg_t1a', 'sg_t2a', 'sg_t3a')),
    ('#cab6e4', ('yehangxing', 'yh_t1', 'yh_t2b', 'yh_t3b')),
    ('#eca990', ('sailor', 'sl_t1', 'sl_t2', 'sl_t3a')),
)
GOLD = '#eed2a1'
GRID = '#575046'


def read_pack(version):
    path = (ROOT / 'dist' / f'LTY-70-Icons-{version}.zip'
            if re.fullmatch(r'\d+(\.\d+)+', version) else Path(version))
    sprites = {}
    with ZipFile(path) as pack:
        entries = csv.reader(StringIO(pack.read('index.csv').decode('utf-8-sig')))
        next(entries)
        records = {Path(row[2]).stem: row for row in entries}
        for _, keys in ROUTES:
            for column, key in enumerate(keys):
                title, _, _, width, height, digest = records[key]
                base = ('medals/' if column == 0 else 'focuses/') + key
                raw = pack.read(f'tga-90/{base}.tga')
                if sha256(raw).hexdigest() != digest:
                    raise ValueError(f'{path}: checksum mismatch for {key}')
                with Image.open(BytesIO(raw)) as tga:
                    if tga.size != (90, 90) or tga.mode != 'RGBA':
                        raise ValueError(f'{path}: invalid TGA for {key}')
                    pixels = tga.tobytes()
                with Image.open(BytesIO(pack.read(f'png-hd/{base}.png'))) as art:
                    if art.size != (int(width), int(height)) or art.mode != 'RGBA':
                        raise ValueError(f'{path}: invalid PNG for {key}')
                    art.thumbnail((116, 116), Image.Resampling.LANCZOS)
                    sprites[key] = (title, art.copy(), pixels)
    return path.stem.removeprefix('LTY-70-Icons-'), sprites


def render(before, after, output):
    if output.suffix.lower() != '.png':
        raise ValueError('Expected a PNG output path')
    old, new = read_pack(before), read_pack(after)
    changed = {key for key in old[1] if old[1][key][2] != new[1][key][2]}
    w, h = 1176, 820
    board = Image.new('RGB', (w, h), '#171b22')
    d = ImageDraw.Draw(board)
    d.rectangle((9, 9, w-10, h-10), outline='#776447')
    d.rectangle((13, 13, w-14, h-14), outline='#373635')
    title, version, name, label, stage = [
        ImageFont.truetype(f'C:/Windows/Fonts/{file}.ttc', size)
        for file, size in [('msyhbd', 24), ('msyhbd', 19), ('msyhbd', 16),
                           ('msyh', 15), ('msyh', 14)]]

    def diamond(x, y):
        d.polygon([(x-5,y), (x,y-5), (x+5,y), (x,y+5)], fill=GOLD)

    d.text((36, 47), '声律中枢    /    角色姿态与国策构图', anchor='lm', font=title, fill=GOLD)
    if changed:
        diamond(w-146, 47)
        d.text((w-35, 47), '本次重绘图标', anchor='rm', font=label, fill=GOLD)
    d.line((35, 78, w-36, 78), fill=GRID)
    d.line((w//2, 93, w//2, h-35), fill=GRID)
    for side, (release, sprites) in enumerate((old, new)):
        center = 300 + side * 576
        heading = ('旧版', '新版')[side] + '   ' + release
        d.text((center, 104), heading, anchor='mm', font=version,
               fill=('#c2cad2', GOLD)[side])
        for slot, text in enumerate(('任命勋章', '第一阶段', '第二阶段', '第三阶段')):
            x = center - 198 + 132 * slot
            d.text((x, 136), text, anchor='mm', font=stage, fill='#a9b7bf')
        for row, (accent, keys) in enumerate(ROUTES):
            y = 157 + row * 160
            d.line((center-264, y, center+264, y), fill='#3b4048')
            for slot, key in enumerate(keys):
                x = center - 198 + 132 * slot
                text, sprite, _ = sprites[key]
                board.paste(sprite, (x-sprite.width//2, y+67-sprite.height//2), sprite)
                face = name if slot == 0 else label
                if side and key in changed:
                    diamond(x-round(d.textlength(text, font=face)/2)-11, y+140)
                d.text((x, y+140), text, anchor='mm', font=face,
                       fill=accent if slot == 0 else '#f4ebda')
    output.parent.mkdir(exist_ok=True, parents=True)
    board.save(output)
    print(f'{output}: {len(changed)}/16 changed', ', '.join(sorted(changed)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', default='1.1.0')
    parser.add_argument('--after', default='1.1.1')
    parser.add_argument('--output', type=Path, default=ROOT / 'docs' / 'POSES.png')
    args = parser.parse_args()
    render(args.before, args.after, args.output)
