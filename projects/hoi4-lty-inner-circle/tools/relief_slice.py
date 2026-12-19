"""Compile relief art into the 70 game-ready icons. No input art is changed.

    python3.13 -B tools/relief_slice.py --review   # proofs, accepts missing sheets
    python3.13 -B tools/relief_slice.py            # require all assets before writing

RGB values are sampled only inside the intended alpha component. Thus the
source outlines may interleave across a nominal grid boundary without cutting
off a tip or pulling in a neighbouring emblem. Overrides use the output key.
"""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import argparse
import json
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
sys.path.insert(0, str(BUILD / "py"))
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SOURCE = BUILD / "relief-final"
APPROVED = ROOT / "docs/relief/tga-90"
OUT = BUILD / "painted"
REVIEW = SOURCE / "review"
# Row-major. 'm:' denotes a medal and '-' marks an unused art variant.
# Only the eight non-portrait mandates still use the original two atlases.
SHEETS = {
    "ends": "end_p1 end_p2 end_i1 end_i2 - -",
    "military": "end_s1 end_s2 end_m1 end_m2",
}
FACES = {
    "yh": "m:yehangxing yh_t1 yh_t2a yh_t3a yh_t2b yh_t3b",
    "ai": "m:ai ai_t1 ai_t2 ai_t3",
    "vj": "m:v4j vj_t1 vj_t2 vj_t3a vj_t3b -",
    "v4": "m:v4 v4_t1 v4_t2a v4_t3a v4_t2b v4_t3b",
    "ym": "m:yuming ym_t1 ym_t2 ym_t3",
    "day": "m:shiguang_white sg_t1a sg_t2a sg_t3a",
    "night": "m:shiguang_black sg_t1b sg_t2b sg_t3b",
    "es": "m:eshifu es_t1 es_t2 es_t3",
    "sy": "m:sanyueyu sy_t1 sy_t3 finale_b",
    "rk": "m:rock_pink m:rock_purple m:rock_black rk_t1 rk_t2 rk_t3",
    "qy": "m:quanyu qy_t1 qy_t2 qy_t3",
    "pt": "m:potianguang pt_t1 pt_t2 pt_t3",
    "sl": "m:sailor sl_t1 sl_t2 sl_t3a sl_t3b finale_a",
}
OVERRIDES = SOURCE / "faces/overrides"
# Keep the approved medical badge with two braids byte-identical.
SAMPLES = {"sy_t2":"sy_t2"}


def atlas_sources():
    """One source order for both the game compiler and the HD export."""
    for folder, entries in (("sheets", SHEETS), ("faces/art", FACES)):
        for stem, sequence in entries.items():
            yield SOURCE/folder/(stem+".png"), sequence.split()


SY_T2_SHA = "c09188c7e3ac12ffb2454be05201180580b0b7b231d833d866529c26689576e6"
MEDAL_ORDER = "v4 yuming v4j shiguang_white shiguang_black eshifu sanyueyu ai yehangxing rock_pink rock_purple rock_black quanyu potianguang sailor".split()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def regions(binary):
    """Find 8-connected opaque runs. Coordinates are (left, right_exclusive, row)."""
    parent = []
    runs = []
    previous = []
    def find(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n

    pixels = binary.tobytes()
    width = binary.width
    for y in range(binary.height):
        current = []
        k = 0
        for match in re.finditer(b"\xff+", pixels[y * width:(y + 1) * width]):
            left, right = match.span()
            while k < len(previous) and previous[k][1] < left:
                k += 1
            anchor = len(parent)
            parent.append(anchor)
            j = k
            while j < len(previous) and previous[j][0] <= right:
                parent[find(previous[j][2])] = find(anchor)
                j += 1
            current.append((left, right, anchor))
            runs.append((left, right, y, anchor))
        previous = current
    groups = defaultdict(list)
    for left, right, y, index in runs:
        groups[find(index)].append((left, right, y))
    for group in groups.values():
        area = sum(r - l for l, r, _ in group)
        box = (min(row[0] for row in group), group[0][2],
               max(row[1] for row in group), group[-1][2]+1)
        yield area, box, group


def separate(sheet, cols, rows):
    """Assign each isolated, complete silhouette to its cell; refuse ambiguous grids."""
    check(sheet.mode == "RGBA", f"sheet lacks alpha channel: {sheet.mode}")
    alpha = sheet.getchannel("A")
    width, height = sheet.width / cols, sheet.height / rows
    check(.73 < width/height < 1.37, f"wrong aspect ratio for {cols}x{rows}: {sheet.size}")
    # A higher threshold can break a bridge formed only by edge antialiasing.
    for threshold in (32, 96, 160, 224):
        significant = {}
        extra = []
        for mass, (l,t,r,b), spans in regions(alpha.point(lambda a: 255 if a >= threshold else 0)):
            col, row = int((l+r)/(2*width)), int((t+b)/(2*height))
            cell = row * cols + col
            if mass >= width*height*.16:
                if cell in significant or r-l > width*1.22 or b-t > height*1.22:
                    break
                significant[cell] = spans
            elif mass > 30:
                extra.append((cell, spans))
        else:
            if len(significant) == cols*rows:
                for cell, spans in extra:
                    significant[cell].extend(spans)
                break
    else:
        raise ValueError(f"could not resolve all {cols}x{rows} sprites in {sheet.size}")
    results = []
    for index in range(rows*cols):
        mask = Image.new("L", sheet.size)
        d = ImageDraw.Draw(mask)
        for l,r,y in significant[index]:
            d.line((l,y,r-1,y), fill=255)
        l,t,r,b = mask.getbbox()
        check((r-l) > width*.56 and (b-t) > height*.56, f"small sprite in cell {index+1}")
        bounds = max(0,l-1), max(0,t-1), min(sheet.width,r+1), min(sheet.height,b+1)
        tile = sheet.crop(bounds)
        # Preserve the native antialiased edge without picking up distant dust.
        edge = mask.crop(bounds).filter(ImageFilter.MaxFilter(3))
        tile.putalpha(ImageChops.multiply(tile.getchannel("A"), edge))
        results.append((tile, bounds))
    return results


def encode(source):
    """One resampling pass in premultiplied alpha, maximum side 86 and clear margin."""
    tile = source.convert("RGBa")
    scale = 86 / max(tile.size)
    target = (round(tile.width*scale), round(tile.height*scale))
    tile = tile.resize(target, Image.Resampling.LANCZOS).convert("RGBA")
    image = Image.new("RGBA", (90,90))
    image.paste(tile, ((90-tile.width)//2,(90-tile.height)//2))
    data = BytesIO()
    image.save(data, format="TGA", compression=None)
    return data.getvalue()


def validate(data, key):
    check(struct.unpack_from("<B9xHHBB", data, 2)[:4] == (2,90,90,32) and data[17] & 15 == 8,
          f"{key}: not a 90x90 uncompressed 32-bit RGBA TGA")
    with Image.open(BytesIO(data)) as image:
        check(image.mode == "RGBA", f"{key}: not RGBA")
        a = image.getchannel("A").tobytes()
        check(max(a)==255 and not any(a[:90]+a[-90:]+a[::90]+a[89::90]), f"{key}: missing transparency")
        box = image.getchannel("A").getbbox()
        check(max(box[2]-box[0], box[3]-box[1]) <= 86, f"{key}: oversized")
        check(abs(box[2]+box[0]-90)<=2 and abs(box[3]+box[1]-90)<=2, f"{key}: off center")
        if key == "sy_t2":
            check(sha256(data).hexdigest() == SY_T2_SHA, "expected the corrected two-braid March Rain")
        return image.copy()


def collect(review):
    result = {}
    missing = []
    for key, ref in SAMPLES.items():
        path = APPROVED / (ref + ".tga")
        result[key] = path.read_bytes(), path, None, None
    for path, keys in atlas_sources():
        if path.exists():
            with Image.open(path) as sheet:
                slices = separate(sheet, len(keys)//2, 2)
        else:
            slices = [(None,None)]*len(keys)
        for index, (key, (sprite, box)) in enumerate(zip(keys, slices, strict=True),1):
            if key == "-":
                continue
            if sprite is None:
                missing.append(key)
            else:
                result[key] = (encode(sprite), path, index, box)
    # Per-key regenerated PNGs take precedence over atlas art. Never silently
    # modify the approved two-braid version or reuse any earlier output file.
    available = {k.removeprefix("m:"):k for k in [*result,*missing]}
    for path in sorted(OVERRIDES.glob("*.png")):
        key = available[path.stem]
        with Image.open(path) as source:
            sprite, box = separate(source, 1, 1)[0]
        result[key] = (encode(sprite), path, None, box)
        if key in missing:
            missing.remove(key)
    if missing:
        print("Missing:", ", ".join(missing))
        check(review, f"Missing {len(missing)} assets. Output not changed.")
    return result


def proof(icons):
    """A detail-size audit sheet for the developer, including the file keys."""
    REVIEW.mkdir(parents=True,exist_ok=True)
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf",13)
    ncols = 8
    board = Image.new("RGB",(144*ncols,124*((len(icons)+ncols-1)//ncols)),"#191d23")
    d = ImageDraw.Draw(board)
    for i,(key,image) in enumerate(icons.items()):
        x,y = i%ncols*144,i//ncols*124
        board.paste(image,(x+27,y+5),image)
        d.text((x+72,y+107),key.removeprefix("m:"),font=font,fill="#e3cf9b",anchor="mm")
    board.save(REVIEW/"sheet.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", action="store_true", help="render a proof, do not publish TGAs")
    args = parser.parse_args()
    nodes = json.loads((BUILD/"nodes.json").read_text(encoding="utf-8-sig"))
    ordered = list(nodes)+["m:"+name for name in MEDAL_ORDER]
    assigned = [k for _,keys in atlas_sources() for k in keys if k != "-"]+list(SAMPLES)
    check(sorted(ordered)==sorted(assigned) and len(set(ordered))==70,"asset declarations do not match spec")
    compiled = collect(args.review)
    rendered = {}
    data_out = {}
    manifest = []
    for key in ordered:
        if key not in compiled:
            continue
        data, source, position, bounds = compiled[key]
        rendered[key] = validate(data, key)
        group, name = ("medals",key[2:]) if key.startswith("m:") else ("focuses",key)
        destination = OUT/group/(name+".tga")
        data_out[destination] = data
        manifest.append(dict(group=group, node=name, source=source.relative_to(ROOT).as_posix(),
                             grid_position=position, crop=bounds, title=nodes.get(name,{}).get("title",name),
                             sha256=sha256(data).hexdigest()))
    check(len({im.tobytes() for im in rendered.values()})==len(rendered),"duplicate pixels")
    proof(rendered)
    print(f"{len(rendered)} unique textures. Review: {REVIEW/'sheet.png'}")
    if args.review:
        return
    check(len(data_out)==70, "refusing partial output")
    for group in ("focuses","medals"):
        check(not (set((OUT/group).glob("*.tga"))-data_out.keys()),f"unexpected old files under {group}")
    for dst,data in data_out.items():
        dst.parent.mkdir(exist_ok=True,parents=True)
        dst.write_bytes(data)
        check(dst.read_bytes()==data,f"output mismatch for {dst}")
    (OUT/"relief_map.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("55 focus icons + 15 character medals written to",OUT)


if __name__=="__main__":
    main()
