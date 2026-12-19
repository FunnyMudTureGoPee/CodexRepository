"""Slice the four original LTY 4x4 painted icon atlases.

Usage: python3.13 tools/art_slice.py folder-containing-atlases
Requires Pillow and build/nodes.json. The source RGBA files are not modified.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'build/py'))
from PIL import Image, ImageDraw, ImageFont

# Historical atlases only. Keep the old cutter away from the current game's inputs.
OUTPUT = ROOT / 'build/legacy-painted'
# Row-major. Slots 15–16 (and 14 on sheet 3) are spare pictures.
SHEETS = (
    ('1350aca4', '政局与外交', 'v4_t1 v4_t2a v4_t3a v4_t2b v4_t3b ym_t1 ym_t2 ym_t3 vj_t1 vj_t2 vj_t3a vj_t3b end_p1 end_p2'),
    ('4498e5fb', '工业与民生', 'sg_t1a sg_t2a sg_t3a sg_t1b sg_t2b sg_t3b es_t1 es_t2 es_t3 sy_t1 sy_t2 sy_t3 end_i1 end_i2'),
    ('d97d8364', '科研与暗战', 'ai_t1 ai_t2 ai_t3 yh_t1 yh_t2a yh_t3a yh_t2b yh_t3b rk_t1 rk_t2 rk_t3 end_s1 end_s2'),
    ('5c2dddd8', '三军与锋芒   /   全域终章', 'qy_t1 qy_t2 qy_t3 pt_t1 pt_t2 pt_t3 sl_t1 sl_t2 sl_t3a sl_t3b end_m1 end_m2 finale_a finale_b'),
)


def cuts(alpha):
    """Find the least opaque gap near each of three approximate row borders."""
    w, h = alpha.size
    result = [0]
    for i in range(1, 4):
        center = round(h * i / 4)
        def score(pos):
            hist = alpha.crop((0, pos, w, pos + 1)).histogram()
            return sum(hist[96:]), sum(hist[42:]), abs(center - pos)
        seam = min(range(center - 13, center + 14), key=score)
        assert score(seam)[0] <= 2, f'No safe gap at coordinate {center}'
        result.append(seam)
    return result + [h]


def split(sheet, names):
    assert sheet.mode == 'RGBA' and sheet.size == (1254, 1254)
    ys = cuts(sheet.getchannel('A'))
    # The gutters on different rows are slightly staggered.
    for row, (top, bottom) in enumerate(zip(ys, ys[1:])):
        strip = sheet.crop((0, top, sheet.width, bottom))
        xs = cuts(strip.getchannel('A').transpose(Image.Transpose.TRANSPOSE))
        for col, (left, right) in enumerate(zip(xs, xs[1:])):
            n = row * 4 + col
            if n >= len(names):
                return
            rect = (left, top, right, bottom)
            cell = sheet.crop(rect)
            alpha = cell.getchannel('A')
            # Suppress near-invisible edge noise. Resample in premultiplied alpha.
            alpha = alpha.point(lambda a: round(max(0, min(255, (a - 32) * 255 / 210))))
            cell.putalpha(alpha)
            bbox = alpha.point(lambda a: 255 if a >= 60 else 0).getbbox()
            assert bbox and bbox[2] - bbox[0] > 245 and bbox[3] - bbox[1] > 245
            tile = cell.crop(bbox).convert('RGBa')
            tile.thumbnail((86, 86), Image.Resampling.LANCZOS)
            result = Image.new('RGBA', (90, 90))
            result.paste(tile.convert('RGBA'), ((90 - tile.width)//2, (90 - tile.height)//2))
            assert result.getchannel('A').getextrema() == (0, 255)
            yield names[n], result, rect


def contact_sheet(icons, nodes):
    board = Image.new('RGB', (1144, 1426), '#111922')
    draw = ImageDraw.Draw(board)
    fonts = Path('C:/Windows/Fonts')
    heading = ImageFont.truetype(str(fonts/'msyhbd.ttc'), 26)
    header = ImageFont.truetype(str(fonts/'msyhbd.ttc'), 16)
    caption = ImageFont.truetype(str(fonts/'msyh.ttc'), 14)
    small = ImageFont.truetype(str(fonts/'consola.ttf'), 13)
    draw.rectangle((11, 11, 1132, 1414), outline='#896744')
    draw.rectangle((15, 15, 1128, 1410), outline='#3b3835')
    draw.text((38, 32), '声律中枢   ·   核心圈节点图鉴', font=heading, fill='#ffdaa2')
    draw.text((1106, 52), '55   /   90 x 90   /   RGBA', font=small, anchor='rm', fill='#c4b49e')
    for page, (_, title, entries) in enumerate(SHEETS):
        y = 84 + page * 328
        draw.line((36, y, 1108, y), fill='#665137')
        draw.text((39, y + 10), f'0{page + 1}    {title}', font=header, fill='#ddb880')
        for k, key in enumerate(entries.split()):
            cx, cy = 113 + (k % 7) * 153, y + 39 + (k // 7) * 141
            icon = icons[key]
            board.paste(icon, (cx - 45, cy), icon)
            draw.text((cx, cy + 102), nodes[key]['title'].split(' · ')[0],
                      font=caption, anchor='mm', fill='#f4e6cc')
            draw.text((cx, cy + 121), key, font=small, anchor='mm', fill='#8ba2b5')
    board.save(OUTPUT/'icons.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='directory with the four published RGBA atlases')
    source = parser.parse_args().folder
    nodes = json.loads((ROOT/'build/nodes.json').read_text(encoding='utf-8-sig'))
    assert list(nodes) == [key for _, _, sequence in SHEETS for key in sequence.split()]
    out = OUTPUT/'focuses'
    out.mkdir(parents=True, exist_ok=True)
    icons = {}
    manifest = []
    for index,(tag, _, sequence) in enumerate(SHEETS):
        path=source/f'sheet_{index+4}.png'
        if not path.exists():
            [path] = list(source.glob('exec-' + tag + '*.png'))
        with Image.open(path) as sheet:
            for idx, (key, icon, box) in enumerate(split(sheet, sequence.split()), 1):
                dst = out/(key+'.tga')
                icon.save(dst, format='TGA', compression=None)
                raw = dst.read_bytes()
                assert struct.unpack_from('<B9xHHB', raw, 2) == (2, 90, 90, 32)
                with Image.open(dst) as check:
                    assert icon.tobytes() == check.tobytes()
                icons[key] = icon
                manifest.append(dict(node=key, atlas=path.name, grid_position=idx, crop=box,
                                     title=nodes[key]['title'], sha256=hashlib.sha256(raw).hexdigest()))
        print(path.name, idx, 'icons')
    assert len(icons) == 55 == len(set(x['sha256'] for x in manifest))
    assert set(f.stem for f in out.glob('*.tga')) == set(nodes)
    contact_sheet(icons, nodes)
    (OUTPUT/'icon_map.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print('55 unique uncompressed 32-bit icons:', out)


if __name__ == '__main__':
    main()

