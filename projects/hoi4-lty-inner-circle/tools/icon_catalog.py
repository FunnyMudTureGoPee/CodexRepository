"""Native 90 px proof sheets drawn from the registered game textures."""
from hashlib import sha256
from spec import ROOT, MOD, BUILD, nodes, members
from relief_slice import MEDAL_ORDER
from PIL import Image, ImageDraw, ImageFont
import json

DOCS = ROOT / 'docs'
PAINTED = BUILD / 'painted'
groups = ['政局与外交', '工业与民生', '科研与暗战', '三军与锋芒  /  全域终章']
colors = ['#b1cbe6', '#91d0bd', '#cab6e4', '#eca990']
variants = {'shiguang_white':'拾光 · 白', 'shiguang_black':'拾光 · 黑',
            'rock_pink':'摇滚洛 · 粉','rock_purple':'摇滚洛 · 紫','rock_black':'摇滚洛 · 黑'}
fonts = [ImageFont.truetype(f'C:/Windows/Fonts/{file}',size) for file,size in
         [('msyhbd.ttc',24),('msyhbd.ttc',17),('msyh.ttc',14),('consola.ttf',13),('msyh.ttc',12)]]
def board(size,title,count):
    im = Image.new('RGB',size,'#171b22')
    d = ImageDraw.Draw(im)
    w,h = size
    d.rectangle((9,9,w-10,h-10),outline='#776447')
    d.rectangle((13,13,w-14,h-14),outline='#373635')
    d.text((36,47),'声律中枢    /    '+title,anchor='lm',font=fonts[0],fill='#eed2a1')
    d.text((w-35,48),f'HOI4  1.20     /     {count}   x   90 PX',anchor='rm',font=fonts[3],fill='#bea985')
    return im,d

def icon(im,d,sprite,x,y,title,subtitle,color):
    im.paste(sprite,(x-45,y),sprite)
    font = fonts[2] if d.textlength(title,font=fonts[2])<=145 else fonts[4]
    d.text((x,y+103),title,font=font,anchor='mm',fill='#f4ebda')
    d.text((x,y+123),subtitle,font=fonts[3],anchor='mm',fill=color)

def main():
    catalog = json.loads((PAINTED/'relief_map.json').read_text(encoding='utf8'))
    icons = {}
    for item in catalog:
        name = item['node']
        file = MOD/'gfx/interface/lty'/item['group']/(name+'.tga')
        assert sha256(file.read_bytes()).hexdigest()==item['sha256']
        with Image.open(file) as art:
            assert art.size==(90,90) and art.mode=='RGBA'
            icons[name] = art.copy()
    assert len(icons)==70
    im,d = board((1120,1410),'国策图鉴',len(nodes))
    for tab,(group,color) in enumerate(zip(groups,colors),1):
        top=79+(tab-1)*325
        d.line((35,top,1084,top),fill='#575046')
        d.text((41,top+20),f'0{tab}    {group}',font=fonts[1],anchor='lm',fill=color)
        items=[n for n in nodes.values() if n['tab']==tab or (tab==4 and n['tier']==5)]
        for i,n in enumerate(items):
            x=110+(i%7)*150
            y=top+39+(i//7)*140
            owner=members[n['member']]['name'] if n['member'] else ('全域终章' if n['tier']==5 else '页签全权')
            level=('T'+str(n['tier'])+n['side'].upper()) if n['tier']<=3 else ('T4' if n['tier']==4 else n['id'][-1].upper())
            icon(im,d,icons[n['id']],x,y,n['title'],'',color)
            d.text((x,y+123),owner+'   /   '+level,anchor='mm',font=fonts[4],fill=color)
    im.save(DOCS/'ICONS.png')
    (PAINTED/'icons.png').write_bytes((DOCS/'ICONS.png').read_bytes())
    manifest = [item for item in catalog if item['group']=='focuses']
    (PAINTED/'icon_map.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    im,d=board((846,553),'任命勋章',len(MEDAL_ORDER))
    for i,k in enumerate(MEDAL_ORDER):
        row,col=divmod(i,5)
        if not col:
            d.line((35,79+row*150,810,79+row*150),fill='#524b40')
        member=members[k.split('_')[0]]
        icon(im,d,icons[k],111+col*156,89+row*150,variants.get(k,member['name']),k,colors[member['tab']-1])
    im.save(DOCS/'MEDALS.png')
    print('Catalogued',len(icons),'game textures at native resolution.')

if __name__=='__main__':
    main()
