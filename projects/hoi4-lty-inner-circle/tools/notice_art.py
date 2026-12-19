"""Package the existing HD focus emblems for the vanilla 210 x 176 event slot.

Run python3.13 -B tools/notice_art.py after relief_slice.py. Outputs stay in
build/completion, including a native-size proof read back from the game TGAs.
"""
import json
import struct
from hashlib import sha256
from io import BytesIO

from spec import BUILD, nodes
from relief_archive import hi_res
from PIL import Image, ImageDraw, ImageFont
from engine import choice_pictures

OUT = BUILD / 'completion'
PICTURES = OUT / 'pictures/gfx/interface/events/lty'
SIZE = (210, 176)
CX, CY = 108, 88
PAIR_POS=((18,43),(115,43))

def picture(original):
    # One plain focus emblem on the native report paper. Keep padding for
    # the paperclip, with the same relative aspect and alpha as the tree.
    scale = 164/max(original.size)
    size = tuple(round(length * scale) for length in original.size)
    art=original.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    sprite=Image.new('RGBA',SIZE)
    sprite.paste(art,(CX-art.width//2,CY-art.height//2))
    return serialize(sprite)


def choice_picture(pair):
    # Copy the two actual 90x90 tree sprites in event option order, even
    # for Night Star whose visual tree columns are reversed.
    sprite=Image.new('RGBA',SIZE)
    for key,xy in zip(pair,PAIR_POS,strict=True):
        with Image.open(BUILD/'painted/focuses'/(key+'.tga')) as tile:
            assert tile.size==(90,90)
            sprite.paste(tile,xy)
    return serialize(sprite)


def serialize(sprite):
    data = BytesIO()
    sprite.save(data, format='TGA', compression=None)
    return data.getvalue()


def validate(key, data):
    header = struct.unpack_from('<BBB9xHHBB', data)
    if header not in [(0, 0, 2, *SIZE, 32, 8), (0, 0, 2, *SIZE, 32, 40)]:
        raise ValueError(f'{key} is not uncompressed 32-bit TGA')
    with Image.open(BytesIO(data)) as im:
        a = im.getchannel('A')
        l, t, r, b = a.getbbox()
        if (im.mode != 'RGBA' or im.size != SIZE or a.getextrema() != (0, 255)
                or min(l, t, SIZE[0]-r, SIZE[1]-b) < 2):
            raise ValueError(f'{key} has missing opacity or insufficient blank margin')
        return im.copy()


def proof():
    keys = ('v4_t1', 'sy_t2', 'yh_t2b', 'finale_b')
    paper = Image.new('RGB', (936, 239), '#ecd5a7')
    d = ImageDraw.Draw(paper)
    d.rectangle((8, 8, 927, 230), outline='#b49056')
    font = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 16)
    for index, key in enumerate(keys):
        x = 21 + index * 226
        art = validate(key, (PICTURES / (key + '.tga')).read_bytes())
        paper.paste(art, (x, 14), art)
        d.text((x+CX, 202), nodes[key]['title'], anchor='mm', fill='#382d21', font=font)
    paper.save(OUT / 'art-proof.png')


def main():
    manifest = json.loads((BUILD / 'painted/relief_map.json').read_text(encoding='utf-8'))
    keys = [item['node'] for item in manifest if item['group'] == 'focuses']
    if len(keys) != 55 or set(keys) != set(nodes):
        raise ValueError('The focus manifest must match all 55 specification nodes.')
    originals = hi_res(manifest)
    images = {k: picture(originals[k]) for k in keys}
    images.update({key:choice_picture(pair) for key,pair in choice_pictures.items()})
    if len({sha256(data).digest() for data in images.values()}) != len(images):
        raise ValueError('Duplicate event artwork')
    for key, data in images.items():
        validate(key, data)
    PICTURES.mkdir(parents=True, exist_ok=True)
    if set(p.stem for p in PICTURES.glob('*.tga')) - set(images):
        raise ValueError('Unexpected TGA in the event picture directory')
    for key, data in images.items():
        target = PICTURES / (key + '.tga')
        target.write_bytes(data)
        if target.read_bytes() != data:
            raise OSError(f'Failed to verify {target}')
    proof()
    print(f'Verified {len(images)} unique 210 x 176 TGA event pictures in {PICTURES}')


if __name__ == '__main__':
    main()
