"""Export a standalone reference pack without adding HD files to the game."""
from hashlib import sha256
from io import BytesIO, StringIO
from zipfile import ZipFile, ZIP_DEFLATED
import csv, json, re
from spec import MOD, ROOT, nodes, members
from relief_slice import OVERRIDES, atlas_sources, APPROVED, SAMPLES, OUT, separate, encode, SY_T2_SHA
from icon_catalog import board, DOCS, fonts, variants
from PIL import Image


def hi_res(manifest):
    # Use the same isolated sprite regions as the TGA compiler, retaining alpha.
    original = {}
    for path,names in atlas_sources():
        with Image.open(path) as page:
            for k,(sprite,_) in zip(names,separate(page,len(names)//2,2),strict=True):
                if k=='-':
                    continue
                original[k.removeprefix('m:')]=sprite
    for item in manifest:
        k=item['node']
        p=ROOT/item['source']
        if p.parent == APPROVED:
            assert p.stem == SAMPLES.get(k,SAMPLES.get('m:'+k))
            with Image.open(APPROVED.parent/'png-hd'/f'{p.stem}.png') as art:
                original[k]=art.copy()
        elif p.parent == OVERRIDES:
            with Image.open(p) as art:
                original[k]=separate(art,1,1)[0][0]
        if p.parent != APPROVED:
            assert sha256(encode(original[k])).hexdigest()==item['sha256'], k
        assert original[k].mode=='RGBA' and min(original[k].size)>250
    assert len(original)==len(manifest)==70
    return original


def series(original,game):
    proof,d=board((1054,465),'三月雨',4)
    d.line((35,76,1018,76),fill='#534a3c')
    for idx,name in enumerate(('sanyueyu','sy_t1','sy_t2','sy_t3')):
        x=155+idx*248
        art=original[name].copy()
        art.thumbnail((216,212),Image.Resampling.LANCZOS)
        proof.paste(art,(x-art.width//2,192-art.height//2),art)
        caption='任命勋章' if idx==0 else 'T'+str(idx)+'   '+nodes[name]['title']
        d.text((x,321),caption,anchor='mm',font=fonts[1],fill='#f4e3bf')
        with Image.open(BytesIO(game[name])) as item:
            proof.paste(item,(x-45,341),item)
    proof.save(DOCS/'MARCH-RAIN.png')


def archive():
    manifest=json.loads((OUT/'relief_map.json').read_text(encoding='utf-8'))
    art=hi_res(manifest)
    seq=[]
    game={}
    version=re.search(r'(?m)^version="(\d+\.\d+\.\d+)"$',(MOD/'descriptor.mod').read_text(encoding='utf8'))[1]
    dist=ROOT/'dist'
    target=dist/f'LTY-70-Icons-{version}.zip'
    with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=6) as out:
        for item in manifest:
            group,k=item['group'],item['node']
            src=MOD/'gfx/interface/lty'/group/f'{k}.tga'
            game[k]=src.read_bytes()
            assert sha256(game[k]).hexdigest()==item['sha256']
            out.writestr(f'tga-90/{group}/{k}.tga',game[k])
            png=BytesIO()
            art[k].save(png,'PNG')
            out.writestr(f'png-hd/{group}/{k}.png',png.getvalue())
            if group=='medals':
                gfx='GFX_lty_medal_'+k
                label=variants.get(k,members[k.split('_')[0]]['name'])
            else:
                gfx='GFX_lty_focus_'+k
                label=nodes[k]['title']
            seq.append((label,gfx,src.relative_to(MOD).as_posix(),*art[k].size,item['sha256']))
        series(art,game)
        for name in ('ICONS.png','MEDALS.png','MARCH-RAIN.png'):
            out.write(DOCS/name,name)
        table=StringIO(newline='')
        csv.writer(table).writerows([('名称','GFX','Mod路径','高清宽','高清高','TGA SHA256'),*seq])
        out.writestr('index.csv',table.getvalue().encode('utf-8-sig'))
    with ZipFile(target) as z:
        assert z.testzip() is None and len(z.namelist())==144
        assert sha256(z.read('tga-90/focuses/sy_t2.tga')).hexdigest()==SY_T2_SHA
        with ZipFile(dist/f'LTY-Inner-Circle-{version}-HOI4-1.20.zip') as mod:
            for _,_,path,_,_,digest in seq:
                data=z.read('tga-90/'+path.split('/lty/')[1])
                assert data==mod.read('lty_inner_circle/'+path)
                assert sha256(data).hexdigest()==digest
    print('Checked 70 HD images and their 70 in-game textures:',target)

if __name__=='__main__':
    archive()
