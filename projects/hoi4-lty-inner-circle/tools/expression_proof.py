"""Build two Chinese contact sheets from source models and released art packs.

    python3.13 -B tools/expression_proof.py
    python3.13 -B tools/expression_proof.py --before 1.1.1 --after 1.1.2 --output-dir docs

Pass an art ZIP path in place of either version to review another build.
"""
import argparse
import csv
from functools import lru_cache
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import re
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'build/py'))
from PIL import Image, ImageDraw, ImageFont

# Pixel boxes frame each head and shoulders, excluding the other model and UI.
MODELS = (
    ('yehangxing', '08_yehangxing_057.jpg', (264, 39, 592, 367),
     '银灰短发   ·   机械发带   ·   金色星饰', ('yh_t1', 'yh_t3a', 'yh_t2b')),
    ('ai', '07_ai_official_003.jpg', (61, 10, 265, 214),
     '深灰双环   ·   蓝紫长发   ·   几何领饰', ('ai_t1', 'ai_t2', 'ai_t3')),
    ('v4j', '03_v4j_official_096.jpg', (109, 18, 341, 250),
     '蓝灰长发   ·   白羽发饰   ·   荷叶袖', ('vj_t1', 'vj_t2', 'vj_t3b')),
)
TABS = (
    ('政局与外交', '#b1cbe6', (
        ('v4', 'v4_t1', 'v4_t2a', 'v4_t3a'),
        ('yuming', 'ym_t1', 'ym_t2', 'ym_t3'),
        ('v4j', 'vj_t1', 'vj_t2', 'vj_t3a'))),
    ('工业与民生', '#91d0bd', (
        ('shiguang_white', 'sg_t1a', 'sg_t2a', 'sg_t3a'),
        ('eshifu', 'es_t1', 'es_t2', 'es_t3'),
        ('sanyueyu', 'sy_t1', 'sy_t2', 'sy_t3'))),
    ('科研与暗战', '#cab6e4', (
        ('ai', 'ai_t1', 'ai_t2', 'ai_t3'),
        ('yehangxing', 'yh_t1', 'yh_t2a', 'yh_t3a'),
        ('rock_pink', 'rk_t1', 'rk_t2', 'rk_t3'))),
    ('三军与锋芒', '#eca990', (
        ('quanyu', 'qy_t1', 'qy_t2', 'qy_t3'),
        ('potianguang', 'pt_t1', 'pt_t2', 'pt_t3'),
        ('sailor', 'sl_t1', 'sl_t2', 'sl_t3a'))),
)
GOLD, IVORY, MUTED = '#eed2a1', '#f4ebda', '#aebdcc'
BG, RULE, HAIRLINE = '#171b22', '#605546', '#363f49'


def read_pack(version, wanted):
    path = (ROOT/'dist'/f'LTY-70-Icons-{version}.zip'
            if re.fullmatch(r'\d+(\.\d+)+', version) else Path(version))
    sprites = {}
    with ZipFile(path) as pack:
        rows = csv.reader(StringIO(pack.read('index.csv').decode('utf-8-sig')))
        next(rows)
        for row in rows:
            if not row:
                continue
            name, _, file, w, h, checksum = row
            key = Path(file).stem
            if key not in wanted:
                continue
            base = f'{Path(file).parent.name}/{key}'
            if sha256(pack.read(f'tga-90/{base}.tga')).hexdigest() != checksum:
                raise ValueError(f'{path}: checksum mismatch for {key}')
            with Image.open(BytesIO(pack.read(f'png-hd/{base}.png'))) as art:
                if art.mode != 'RGBA' or art.size != (int(w), int(h)):
                    raise ValueError(f'{path}: invalid PNG for {key}')
                sprites[key] = name, art.copy()
    if wanted - sprites.keys():
        raise ValueError(f'{path}: missing sprites {sorted(wanted - sprites.keys())}')
    return path.stem.removeprefix('LTY-70-Icons-'), sprites


@lru_cache(maxsize=None)
def font(size, bold):
    face = 'msyhbd' if bold else 'msyh'
    return ImageFont.truetype(f'C:/Windows/Fonts/{face}.ttc', size)


def text(draw, x, y, words, size, color=IVORY, bold=False, anchor='mm', width=None):
    while width and draw.textlength(words, font=font(size, bold)) > width and size > 12:
        size -= 1
    draw.text((x, y), words, font=font(size, bold), anchor=anchor, fill=color)


def board(size, title, subtitle):
    w, h = size
    page = Image.new('RGB', size, BG)
    draw = ImageDraw.Draw(page)
    draw.rectangle((9, 9, w-10, h-10), outline='#776447')
    draw.rectangle((13, 13, w-14, h-14), outline='#373635')
    text(draw, 36, 46, '声律中枢    /    '+title, 24, GOLD, True, 'lm')
    text(draw, w-36, 47, subtitle, 16, MUTED, False, 'rm', w//2)
    draw.line((34, 78, w-35, 78), fill=RULE)
    return page, draw


def sprite(page, art, x, y, size=156):
    im = art.copy()
    im.thumbnail((size, size), Image.Resampling.LANCZOS)
    page.paste(im, (x-im.width//2, y-im.height//2), im)


def comparison(before, after):
    old_label, old = before
    new_label, new = after
    page, d = board((1152, 799), '角色神态与造型', f'{old_label}    →    {new_label}')
    centers = (115, 294, 472, 676, 856, 1036)
    for x, label in zip(centers[:3], ('官模参考', '旧版任命', '新版任命')):
        text(d, x, 104, label, 17, GOLD if x==centers[2] else MUTED, True)
    text(d, 856, 104, '新版国策图标', 17, GOLD, True)
    d.line((591, 90, 591, 759), fill=RULE)
    for i, (key, filename, box, traits, nodes) in enumerate(MODELS):
        y = 129 + i*212
        d.line((34, y, 1117, y), fill=HAIRLINE)
        cy = y+91
        with Image.open(ROOT/'docs/refs/models'/filename) as photo:
            crop = photo.crop(box)
            if crop.width != crop.height:
                raise ValueError(f'Non-square portrait region for {key}')
            thumb = crop.convert('RGB').resize((144, 144), Image.Resampling.LANCZOS)
            page.paste(thumb, (centers[0]-72, cy-72))
        d.rectangle((centers[0]-75, cy-75, centers[0]+74, cy+74), outline='#75684e')
        text(d, centers[0], y+188, new[key][0], 18, GOLD, True)
        for x, items in zip(centers[1:3], (old, new)):
            sprite(page, items[key][1], x, cy)
        text(d, 383, y+188, traits, 16, MUTED, width=350)
        for x, node in zip(centers[3:], nodes):
            title, art = new[node]
            sprite(page, art, x, cy)
            text(d, x, y+188, title, 16, width=166)
    return page


def cast(after):
    release, items = after
    page, d = board((1272, 1250), '十二席图鉴', f'任命勋章与个人国策    /    {release}')
    d.line((636, 94, 636, 1214), fill=RULE)
    for group, (name, accent, rows) in enumerate(TABS):
        top = 89 + (group//2)*566
        left = 31 + (group%2)*620
        d.line((left+1, top+40, left+588, top+40), fill=RULE)
        text(d, left+6, top+18, f'0{group+1}    {name}', 18, accent, True, 'lm')
        for col in range(1, 4):
            text(d, left+74+col*147, top+18, ('第一阶段', '第二阶段', '第三阶段')[col-1],
                 15, MUTED)
        for row, keys in enumerate(rows):
            y = top+40+row*171
            if row:
                d.line((left+1, y, left+588, y), fill=HAIRLINE)
            for col, key in enumerate(keys):
                x = left+74+col*147
                title, art = items[key]
                sprite(page, art, x, y+73, size=126)
                text(d, x, y+150, title, 15 if col else 16,
                     IVORY if col else accent, not col, width=141)
    return page


def render(before, after, output):
    medals = {row[0] for row in MODELS}
    keys = {key for _, _, group in TABS for row in group for key in row}
    keys.update(key for *_, nodes in MODELS for key in nodes)
    old, new = read_pack(before, medals), read_pack(after, keys)
    output.mkdir(exist_ok=True, parents=True)
    for name, page in (('EXPRESSIONS', comparison(old, new)), ('CAST', cast(new))):
        path = output / f'{name}.png'
        page.save(path)
        print(path, page.size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', default='1.1.1')
    parser.add_argument('--after', default='1.1.2')
    parser.add_argument('--output-dir', type=Path, default=ROOT/'docs')
    args = parser.parse_args()
    render(args.before, args.after, args.output_dir)
