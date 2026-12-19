"""Offline event proofs and HOI4 1.20 text-width checks.

python3.13 -B tools/notice_proof.py
python3.13 -B tools/notice_proof.py --pages build/completion/preflight/pages.json --output build/completion/preflight/proof.png

Only the local bitmap font metrics are read. The proof uses Windows fonts
and original paper geometry; it does not sample any vanilla game textures.
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'build/completion'
sys.path.insert(0, str(ROOT/'build/py'))
from PIL import Image, ImageDraw, ImageFont

# EventWindow and event_option_entry in interface/eventwindow.gui.
LIMIT = {'title': (551,32), 'body': (512,230), 'option': (340,40)}
FONT = {'title':'hoi4_typewriter22', 'body':'hoi4_typewriter16', 'option':'hoi_20bs'}
LANG = ('simp_chinese','english')
SPECIMENS = ('v4_t1','yh_t2a','finale_b')
# Non-breaking sign, percentage and decimal groups. Prefer a wrap before
# opening punctuation or after closing punctuation in the Chinese edition.
TOKENS = re.compile(r"[A-Za-zÀ-ÿ]+(?:[’'.-][A-Za-zÀ-ÿ]+)*|[×+−-]?\d+(?:\.\d+)?%?|\s+|.")
OPEN = '「『【《（“‘〔([{'
CLOSE = '，：。！？；、…」』】》）”’〕)]}.,!?:;%'

def wrap(text, measure, width):
    lines=[]
    for para in text.split('\n'):
        chunks=[]
        for token in TOKENS.findall(para.strip()):
            if chunks and (token in CLOSE or chunks[-1][-1] in OPEN):
                chunks[-1]+=token
            else:
                chunks.append(token)
        row=''
        for chunk in chunks:
            if row and measure(row+chunk)>width:
                lines.append(row.rstrip())
                row=''
            row=(row+chunk).lstrip()
        lines.append(row.rstrip())
    return lines


def metrics(game, lang, field):
    # Read the active declarations, not the commented font variants.
    cfg=game/'interface'/('core_chinese.gfx' if lang=='simp_chinese' else 'core.gfx')
    src=re.sub(r'(?m)#.*$', '', cfg.read_text(encoding='utf-8-sig'))
    decl=re.search(r'\bname\s*=\s*"'+FONT[field]+r'"\s*fontfiles\s*=\s*\{([^}]*)\}',src)
    if not decl:
        raise ValueError(f'{cfg}: missing {FONT[field]}')
    files=re.findall(r'"(gfx/fonts/[^"]+)"',decl[1])
    widths={}
    heights=[]
    for f in files:
        data=(game/(f+'.fnt')).read_text(encoding='utf-8-sig')
        heights.append(int(re.search(r'lineHeight=(\d+)',data)[1]))
        for num,advance in re.findall(r'(?m)^char\s+id=(\d+).*?\bxadvance=(-?\d+)',data):
            widths.setdefault(chr(int(num)),int(advance))
    if not widths:
        raise ValueError(f'No width map for {lang}/{field}')
    return widths, max(heights), files


def fit(pages, game):
    report=dict(ok=True, variants=len(pages), nodes=len({p['id'] for p in pages}),
        measurements=0, languages={}, overflow=[], unknown_glyphs={},
        method='HOI4 EventWindow. Bitmap xadvance and lineHeight; hard breaks, word and CJK punctuation wrapping. Single-line title and button. Unknown glyphs conservatively cost one em.')
    for i,lang in enumerate(LANG):
        stats=report['languages'][lang]={}
        for field,(w,h) in LIMIT.items():
            advance,height,files=metrics(game,lang,field)
            def length(s):
                return sum(advance.get(c,height) for c in s)
            peaks=stats[field]=dict(font=FONT[field],fontfiles=files,width_limit=w,height_limit=h,
                                    line_height=height,max_width=0,max_lines=0,max_height=0)
            missing=set()
            for p in pages:
                raw=p[field][i]
                clean=re.sub('§.', '', raw).replace(r'\n','\n')
                missing.update(set(clean)-advance.keys()-set('\n'))
                lines=wrap(clean,length,w) if field=='body' else clean.split('\n')
                widest=max(map(length,lines))
                total=height*len(lines)
                ref=f"{p['id']}/{p['variant']}"
                if widest>peaks['max_width']:
                    peaks.update(max_width=widest,widest=ref)
                if total>peaks['max_height']:
                    peaks.update(max_lines=len(lines),max_height=total,tallest=ref)
                if widest>w or total>h or (field!='body' and len(lines)!=1):
                    report['overflow'].append(dict(page=ref,language=lang,field=field,
                                                   width=widest,height=total,lines=len(lines)))
                report['measurements']+=1
            if missing:
                report['unknown_glyphs'][lang+'/'+field]=''.join(sorted(missing))
    report['ok']=not report['overflow']
    return report


@lru_cache(None)
def face(px,bold=False):
    name='msyhbd' if bold else 'msyh'
    return ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttc',px)


def example(pages,key):
    matches=[p for p in pages if p['id']==key and p['variant'].startswith('normal_')]
    if not matches:
        raise ValueError(f'{key} has no standard variant')
    return next((p for p in matches if p['variant']=='normal_lar'),matches[0])


def specimen(p,number,pictures):
    width=850
    left=47
    gold='#a37c43'
    ink='#2a251e'
    font=face(21)
    body=re.sub('§.','',p['body'][0]).replace(r'\n','\n')
    rows=wrap(body,font.getlength,width-2*left-3)
    content=96+sum(32 if row else 13 for row in rows)
    h=content+192
    paper=Image.new('RGB',(width,h),'#f5e5c3')
    d=ImageDraw.Draw(paper)
    # A warm edge, two fine rules and a small ornament at each corner.
    d.rectangle((0,0,width-1,h-1),outline='#cda467',width=3)
    d.rectangle((10,10,width-11,h-11),outline='#b19263')
    for x in (10,width-11):
        for y in (10,h-11):
            d.polygon([(x-4,y),(x,y+4),(x+4,y),(x,y-4)],fill='#81603b')
    def label(x,y,value,size,maxw,color,bold=False,anchor='mm'):
        while size>14 and face(size,bold).getlength(value)>maxw:
            size-=1
        if face(size,bold).getlength(value)>maxw:
            raise ValueError(f'Preview too wide: {value}')
        d.text((x,y),value,fill=color,font=face(size,bold),anchor=anchor)
    label(width//2,47,p['title'][0],27,width-200,ink,True)
    label(left,47,f'{number:02}',17,58,'#795b32',True,'lm')
    for k,dy in enumerate((5,9,15,9,5)):
        x=width-left-5*k
        d.line((x,47-dy//2,x,47+dy//2),fill=gold,width=2)
    d.line((left,77,width-left,77),fill=gold)
    y=96
    for line in rows:
        if line:
            if font.getlength(line)>width-2*left:
                raise ValueError(f'Unbreakable line: {line}')
            d.text((left,y+12),line,font=font,anchor='lm',fill=ink)
        y+=32 if line else 13
    with Image.open(pictures/(p['id']+'.tga')) as image:
        art=image.convert('RGBA')
        art.thumbnail((216,169),Image.Resampling.LANCZOS)
        paper.paste(art,(left+106-art.width//2,content+83-art.height//2),art)
    x1,x2=left+251,width-left
    cy=content+83
    answers=p['choices'] if 'choices' in p else [p['option'][0]]
    for i,answer in enumerate(answers):
        center_y=cy+(2*i-len(answers)+1)*34
        d.rectangle((x1+2,center_y-27,x2+2,center_y+31),fill='#c7ad80')
        d.rectangle((x1,center_y-29,x2,center_y+29),fill='#232832',outline='#3b3327',width=2)
        d.rectangle((x1+4,center_y-25,x2-4,center_y+25),outline='#a58550')
        for x in (x1+23,x2-23):
            d.polygon([(x-4,center_y),(x,center_y-4),(x+4,center_y),(x,center_y+4)],fill='#c9a368')
        label((x1+x2)//2,center_y,answer,21,x2-x1-82,'#fcf3dc',True)
    return paper


def choice_proof(pictures):
    from engine import MOD,choices,pair_key
    data=(MOD/'localisation/simp_chinese/lty_events_l_simp_chinese.yml').read_text(encoding='utf-8-sig')
    text=dict(re.findall(r'(?m)^ +([\w.]+):\d+ "(.*)"',data))
    n=2
    _,a,b=list(choices.values())[n-1]
    key='lty_choice.'+str(n)
    example=dict(id=pair_key(a,b),title=[text[key+'.t']],body=[text[key+'.d']],
                 choices=[text[key+'.a'],text[key+'.b']])
    specimen(example,n,pictures).save(ROOT/'docs/CHOICE.png')


def render(pages,pictures):
    panels=[specimen(example(pages,key),i,pictures) for i,key in enumerate(SPECIMENS,1)]
    w=panels[0].width+76
    h=93+sum(item.height+21 for item in panels)+16
    board=Image.new('RGB',(w,h),'#171b22')
    d=ImageDraw.Draw(board)
    d.rectangle((9,9,w-10,h-10),outline='#776447')
    d.rectangle((13,13,w-14,h-14),outline='#373635')
    d.text((38,46),'声律中枢    /    国策完成简报',font=face(24,True),anchor='lm',fill='#eed2a1')
    d.text((w-38,47),'标准倍率    ·    离线排版预览',font=face(16),anchor='rm',fill='#aebdcc')
    d.line((38,76,w-39,76),fill='#605546')
    y=93
    for item in panels:
        board.paste(item,(38,y))
        y+=item.height+21
    return board


def main():
    env=ROOT.parent/'hoi4/.local/environment.json'
    game=Path(json.loads(env.read_text(encoding='utf-8-sig'))['root']) if env.exists() else Path('D:/steam/steamapps/common/Hearts of Iron IV')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pages',type=Path,default=WORK/'pages.json')
    cli.add_argument('--output',type=Path,default=ROOT/'docs/COMPLETION.png')
    cli.add_argument('--report',type=Path)
    cli.add_argument('--pictures',type=Path,default=WORK/'pictures/gfx/interface/events/lty')
    cli.add_argument('--game-root',type=Path,default=game)
    args=cli.parse_args()
    report_path=args.report or args.pages.with_name('fit.json')
    pages=json.loads(args.pages.read_text(encoding='utf-8-sig'))
    if not pages or len({(p['id'],p['variant']) for p in pages})!=len(pages):
        raise ValueError('Empty or duplicate notice variants')
    result=fit(pages,args.game_root)
    result['preview']={k:example(pages,k)['variant'] for k in SPECIMENS}
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Measured',result['nodes'],'nodes,',result['variants'],'variants,',result['measurements'],'text fields.')
    for lang,stats in result['languages'].items():
        print(lang,'title',stats['title']['max_width'],'body',stats['body']['max_height'],'button',stats['option']['max_width'])
    if result['unknown_glyphs']:
        print('Estimated missing glyph advances:',result['unknown_glyphs'])
    page=render(pages,args.pictures)
    choice_proof(args.pictures)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    page.save(args.output)
    print(args.output,page.size,report_path)
    if not result['ok']:
        raise SystemExit(str(result['overflow'][:8]))


if __name__=='__main__':
    main()
