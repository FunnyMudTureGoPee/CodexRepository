"""Produce independent enamel textures for the LTY council.

Run from this checkout with python3.13 tools/art.py. Dependencies for this
authoring tool only: Pillow 13.0, resvg-py 0.5.0 in build/py. No game files or
reference photos are loaded. Coordinates and motifs are hand-drawn in SVG.
"""
from pathlib import Path
from math import sin,cos,pi
from io import BytesIO
from random import Random
import json,sys,struct
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'build'/'py'))
from PIL import Image,ImageDraw,ImageFont,ImageChops
import resvg_py
OUT=ROOT/'build/art'
for part in ['portraits','focuses','spirits']:
    (OUT/part).mkdir(parents=True,exist_ok=True)

# Jewel, deep enamel, fabric, lining, hair, sky
colors={
 'v4':'66ccff 175389 f9faf4 ffda38 bbc8de 284982',
 'yuming':'73cfea 565181 d7ecf4 f2b8cc eae6e6 5a517f',
 'v4j':'ffd46b 47709d fff7df 94d9ff 879abd 315984',
 'shiguang_white':'559aff 1a3970 fffcf4 afdbff e4e1e9 25539f',
 'shiguang_black':'f5c95c 231d2b 191a28 fff2dc d9d8de 683847',
 'eshifu':'f2a04b 81302a bc4631 fff0c8 bfb6b3 844339',
 'sanyueyu':'73dbc0 163742 258782 dc3737 416575 15535e',
 'ai':'6ceeff 2a2367 f9fbff 9976fa b9cbef 503589',
 'yehangxing':'47f7dd 16222f 222833 30828b e1e8ed 165967',
 'rock_pink':'ff749d 4d2446 ec518c ffabc1 b8cee3 8e3659',
 'rock_purple':'b990ff 32244b e6dff0 ce73bc d5bbda 5b3f85',
 'rock_black':'e44b49 260f25 151522 bd334b a7a7c1 582d46',
 'quanyu':'6ea2f7 172e63 fbf5de ae3427 dddbe3 243964',
 'potianguang':'ff6648 12535b e23829 fff2d9 cdbaca 922f25',
 'sailor':'44e2ef 182e50 f8f7e8 c94739 7d95b6 14678b',
 'yuebingchuan':'83e3ff 16348c 5d9de8 f2fbff d0dcf1 2263ab',
}
G='url(#gold)'; S='url(#silver)'; BR='url(#bronze)'; BG='url(#sky)'; PALE='#ffecb8'
K='#131522'; W='#fff4d9'; O='#704627'; H='#eebc69'; SK='#fff0d7'; R='#ae2832'; N='none'
M='url(#coat)'; HAIR='url(#hair)'; JADE='#3ae2af'
def palette(key): return ['#'+v for v in colors[key].split()]
def grad(name,cols,radial=False):
    tag='radialGradient' if radial else 'linearGradient'
    attr='cx=".38" cy=".3" r=".83"' if radial else 'x1=".16" x2=".53" y1="0" y2="1"'
    return f'<{tag} id="{name}" {attr}>'+''.join(f'<stop offset="{i/(len(cols)-1):.4f}" stop-color="{v}"/>' for i,v in enumerate(cols))+f'</{tag}>'
def defs(key):
    a,b,c,l,h,z=palette(key)
    return ('<defs>'+grad('gold',['#915326','#f5c275','#fff6c7','#c5813d','#ffdf8d','#99562a','#f8d28d'])+
      grad('silver',['#fafbec','#d6dade','#6d859c','#ced9e3','#71849a'])+
      grad('bronze',['#7b5637','#482c23','#d69447','#7b5029','#352123'])+
      grad('sky',[z,b,'#131629','#0c1220'],True)+grad('hair',['#fff9ec' if key!='sanyueyu' else '#819ead',h,h,b])+
      grad('coat',[c,c,c,l])+grad('aurora',['#f3f6f8','#7adfff','#6989fe','#c789f3'])+
      grad('shade',['#172032','#06080f'])+grad('gem',[W,a,b],True)+
      '<clipPath id="window"><rect x="13" y="13" width="130" height="184" rx="5"/></clipPath></defs>')
def p(d,f=N,s=H,w=.6):
    return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}"/>'
def e(x,y,r,f=N,s=H,w=.6,ry=None):
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry or r}" fill="{f}" stroke="{s}" stroke-width="{w}"/>'
def box(x,y,w,h,f,s=H,sw=.6,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'
def g(data,tx=0,ty=0,rot=0,s=1,sy=None,o=1):
    return f'<g transform="translate({tx} {ty}) rotate({rot}) scale({s} {sy if sy is not None else s})" opacity="{o}">{data}</g>'
def mirror(data): return data+g(data,156,0,0,-1,1)
def star(x,y,r,col=G,n=4,inner=.32,stroke=N):
    return g(p('M'+' '.join(f'{round(sin(i*pi/n)*(inner if i%2 else 1)*r,2)},{round(-cos(i*pi/n)*(inner if i%2 else 1)*r,2)}' for i in range(2*n))+'Z',col,stroke,.45),x,y)
def jewel(x,y,r,c): return e(x,y,r,'url(#gem)',G,1.2)+e(x-.27*r,y-.36*r,.21*r,W,N)
def bud(x,y,s=1,c=W,n=5):
    return g(''.join(g(p('M0 0 Q-5 -6 0 -10 Q5 -6 0 0Z',c,H,.4),rot=i*360/n) for i in range(n))+e(0,0,2,G,O),x,y,s=s)
def ribbon(x,y,s,c,trim=H,rot=0):
    return g(''.join(g(p('M0 0 Q12 -5 9 13 L6 10 L3 13 Q4 5 0 0Z M0 0 Q14 -14 11 2 Q10 6 0 0Z',c,trim,.8)+p('M0 0 L8 -2',N,trim,.55),s=u,sy=1) for u in (1,-1))+e(0,0,2,G,trim),x,y,rot,s)
def fine(data,c=H,w=.55): return p(data,N,c,w)
def rod(data,c=G,w=2): return p(data,N,O,w+1.8)+p(data,N,c,w)
def render(key,svg,w,h,scale=4):
    txt=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" stroke-linejoin="round" stroke-linecap="round">'+defs(key)+svg+'</svg>'
    raw=resvg_py.svg_to_bytes(svg_string=txt,zoom=scale,skip_system_fonts=True)
    im=Image.open(BytesIO(raw)).convert('RGBA').resize((w,h),Image.Resampling.LANCZOS)
    # Patina and mild edge vignette, seeded per colourway.
    rand=Random(key)
    grain=Image.frombytes('L',im.size,bytes(max(0,min(255,int(131+rand.gauss(0,4)-12*((x/w-.5)**2+(y/h-.5)**2)*2))) for y in range(h) for x in range(w)))
    rgb=ImageChops.add(im.convert('RGB'),grain.convert('RGB'),offset=-128)
    rgb.putalpha(im.getchannel('A').point(lambda x: 0 if x<4 else x))
    return rgb
def output(im,part,name):
    f=OUT/part/(name+'.tga')
    im.save(f,format='TGA',compression=None)
    with f.open('rb') as fp:
        assert struct.unpack_from('<B9xHHB',fp.read(18)[2:])==(2, *im.size,32)
    assert Image.open(f).tobytes()==im.tobytes()

def sky(key):
    a,b,c,l,h,z=palette(key); rng=Random(key)
    data=box(11,10,134,190,BG,O)
    # Cut rays behind the head, astrolabe and engraved dial.
    data+=g(''.join(g(p('M0 0 L-6 -180 L9 -180Z',a,N),78,61,r) for r in range(0,360,15)),o=.105)
    data+=g(''.join(e(78,61,i,N,G,.7) for i in (29,32,42,48,59))+
      ''.join(g(fine('M0 -42V-46',PALE,.68),78,61,r) for r in range(0,360,6)),o=.73)
    data+=''.join(star(rng.randrange(15,142),rng.randrange(17,191),rng.uniform(.55,2.8),rng.choice([a,W,H])) for _ in range(67))
    if key in ('sanyueyu','yehangxing') or key.startswith('rock'):
        data+=g(''.join(fine(f'M{rng.randrange(8,180)} {rng.randrange(0,175)} l-27 36',W,.5) for _ in range(68)),o=.47)
    if key in ('yuming','quanyu','potianguang','eshifu'):
        cloud=p('M0 15 Q4 4 12 9 C16 0 24 7 24 9 Q32 -4 39 8 Q48 4 53 15Z',W,H,1)
        data+=g(g(cloud,1,60)+g(cloud,102,84)+g(cloud,80,96,0,1.5),o=.68)
    if key in ('sailor','v4j','yuebingchuan','sanyueyu'):
        for i in range(5):
            data+=g(p('M-5 0 Q14 -13 34 -2 T75 -2 T115 -2 T166 -4 V30 H-5Z',a if i%2==0 else b,PALE,1),0,135+i*14,o=.6)
        data+=p('M7 177 Q41 141 51 167 C28 155 44 189 86 192 L3 206Z',b,W,2)
    else:
        data+=g(''.join(e(78,178,56-i*7,N,G,.9,14-i*1.6) for i in range(5)),o=.75)
    if key in ('ai','yehangxing','yuebingchuan'):
        data+=g(''.join(g(e(0,0,93,N,a,1.1,21),78,108,r) for r in (-38,-33,22)),o=.8)
    if key in ('potianguang','quanyu','sanyueyu','yuming'):
        data+=''.join(g(p('M0 0 Q-1 -6 8 -8 Q8 -1 0 0Z',W,H,.5),rng.randrange(17,132),rng.randrange(23,176),rng.randrange(360),rng.uniform(.4,.95)) for _ in range(12))
    if key in ('shiguang_black','shiguang_white','yuming','rock_pink','rock_black','rock_purple'):
        data+=''.join(g(fine('M5 154 Q42 105 89 143 T154 120',G,.85),0,i*3) for i in range(5))
        data+=''.join(g(e(0,0,3,G,O,.25,2)+fine('M3 0V-15l6 4',G,1.15),x,y,-14) for x,y in ((22,147),(115,158),(132,151)))
    return '<g clip-path="url(#window)">'+data+'</g>'
def frame(key):
    a,b,*_=palette(key)
    line=box(10,10,136,190,N,K,5)+box(10,10,136,190,N,G,3.7)+box(13,13,130,184,N,a,.9)+box(15,15,126,180,N,H,.7)
    wing=p('M7 39 Q15 29 7 22 Q15 20 15 7 Q28 14 37 8 C47 19 65 11 78 2 L78 11 Q48 29 29 13 Q14 30 12 55Z',b,G,1.6)
    wing+=fine('M14 26 C20 9 32 19 24 22 C14 25 28 5 50 14 Q65 23 78 10 M12 76 Q12 32 40 17',G,1.2)
    wing+=p('M10 10 Q20 11 16 17 Q8 20 10 10Z M21 26 Q33 14 35 17 Q28 24 21 26Z',G,H,.5)+star(12,58,4,PALE)
    wing+=p('M18 13 L26 11 25 14 20 15Z',a,N)
    line+=mirror(wing+g(wing,0,210,0,1,-1))
    line+=mirror(''.join(star(11,y,2.1,PALE) for y in range(68,145,9)))
    for y in (10,200):
        line+=p(f'M78 {y-8} l12 8 -12 8 -12 -8Z',b,G,1.5)+jewel(78,y,4,a)
    return line

def back_hair(key):
    a,b,c,l,h,z=palette(key)
    if key.startswith('shiguang'):
        tail=p('M67 46 C55 53 61 66 49 75 C43 86 23 91 24 113 Q25 125 36 121 Q27 108 40 107 Q28 118 46 119 Q36 110 49 100 Q56 90 55 77 C77 59 55 60 67 46Z', HAIR,H,.7)
        tail+=fine('M59 62 Q59 72 38 92 Q22 106 31 116 M50 77 Q52 92 38 101',W,1.2)
        return mirror(tail+ribbon(52,76,.8,b if key.endswith('white') else K,G))
    if key=='potianguang':
        tail=p('M69 36 C56 17 37 36 39 58 Q46 104 25 134 Q39 160 50 135 C60 91 29 47 67 44Z',HAIR,H,.7)
        tail+=fine('M58 31 Q38 31 45 70 T33 133 M48 89 Q59 134 40 142',W,1)
        tail+=p('M34 146 Q10 155 23 178 C23 160 34 179 30 184 Q56 169 42 145Z',HAIR)+box(30,137,16,13,R,G,2,6)
        return mirror(tail+ribbon(58,36,1,R,G))
    if key.startswith('rock'):
        side=p('M61 54 C35 57 53 81 27 84 Q36 88 45 81 Q34 95 23 92 Q40 112 51 89 Q44 107 31 103 Q51 117 56 91 Q55 59 67 61Z',HAIR,H,.7)+fine('M59 59 Q48 60 51 80 Q52 101 34 99',a,3.5)
        return side+g(side,155,-3,-6,-.94,.98)
    if key in ('v4j','ai','yuebingchuan'):
        tail=p('M60 49 C65 87 33 64 28 119 Q31 135 44 132 Q33 128 45 109 Q32 154 72 146 L83 127 L86 145 C121 145 104 101 122 101 Q111 126 137 124 Q125 119 131 113 Q132 97 108 80 C98 72 97 59 96 42Z', 'url(#aurora)' if key=='ai' else HAIR,PALE,.7)
        return tail+fine('M58 74 Q22 116 37 128 M104 80 Q119 101 110 109 M55 85 Q43 119 52 127 M93 57 Q101 96 122 95',W,1)
    if key=='eshifu':
        return mirror(p('M63 48 Q43 70 51 78 C67 84 62 58 67 50 L63 56 Q57 80 54 72 Q51 69 66 55Z', HAIR,H,.8))
    if key in ('quanyu','yehangxing','sailor','v4'):
        return mirror(p('M69 52 Q66 82 34 111 C10 151 19 170 41 151 C13 163 29 131 42 120 Q72 94 69 52Z',a if key!='sailor' else R,G,.7))
    return ''

def head(key):
    a,b,c,l,h,z=palette(key)
    ink='#8f7f84' if key!='sanyueyu' else '#183240'
    j=p('M60 46 C52 9 103 14 97 49 Q95 59 102 62 L91 60 L88 66 Q79 61 73 64 L66 60 L58 62 Q60 57 60 46Z',HAIR,H,.9)
    j+=p('M63 44 Q63 27 80 30 Q97 30 94 47 Q94 56 79 64 Q66 60 63 44Z',SK,'#cb9161',.8)
    j+=p('M62 52 Q65 43 76 36 L69 47 Q78 43 79 39 Q82 49 92 51 L88 42 Q98 57 90 63 L98 59 Q102 54 98 43 C96 12 57 16 58 44 Q54 58 65 62 Q61 56 68 46Z',HAIR,ink,.8)
    j+=p('M77 23 Q53 44 76 53 Q69 46 74 34 Q73 45 88 49 Q78 40 82 22',HAIR,ink,.6)
    j+=fine('M79 25 Q85 30 86 38 M74 24 Q63 31 62 38 M85 27 Q94 31 95 39 M65 31 Q60 34 60 43',W if key!='sanyueyu' else '#6897a0',1.05)
    j+=fine('M59 41 Q59 22 78 22 T99 43',G,.7)
    if key in ('v4','ai','sailor','sanyueyu','potianguang') or key.startswith('rock'):
        loop=p('M78 23 Q71 2 60 14 Q51 27 78 23 Q58 25 63 16 Q69 9 78 23Z',a if key!='sanyueyu' else h,HAIR,1.8)
        if key.startswith('rock'): loop=p('M78 24 Q57 -2 62 20 L69 26 Q56 4 78 24Z',a,HAIR,1.8)
        j+=mirror(loop)+star(78,23,3.5,G)
    if key in ('v4','ai'):
        j+=ribbon(77,23,.7,a,G)+mirror(p('M59 39 L55 36 55 49 62 54 62 45Z',b,a,1.5)+star(59,47,4,W))
        if key=='ai': j+=star(94,36,7,W)+star(102,39,3,a)
    if key=='v4j':
        j+=mirror(p('M62 41 Q47 39 48 20 Q53 30 58 29 L58 25 L65 37 Q60 26 68 27Z',W,G,1)+bud(60,41,.66,W))
    if key=='eshifu':
        j+=rod('M59 22 L99 14 M59 14 L98 22',b,2.5)+jewel(78,18,4,G)
        j+=mirror(p('M58 45 Q43 41 43 25 L55 37 L54 20 Q60 26 58 45Z','#73a34a',G)+e(58,38,8,W,G,1.1)+fine('M52 36 L57 35 L53 41 M57 35 L58 42 M57 35 L62 38',H,.7))
    if key.startswith('shiguang'):
        j+=ribbon(78,24,1.42,c,G)+ribbon(78,24,.86,b,G)+bud(63,36,.84,b)+bud(59,45,.53,a)
    if key in ('quanyu','yuming'):
        j+=mirror(p('M78 24 Q68 4 78 9 Q86 11 78 24Z M78 23 Q62 15 63 10 Q72 7 78 23Z M76 24 Q59 15 53 19 Q63 28 76 24Z',G,PALE,.67))
        j+=jewel(78,18,4,a)
        if key=='yuming':
            j+=mirror(fine('M59 21 L56 39 L55 56',G,1)+bud(59,28,.58,W)+bud(56,38,.53,l)+e(55,55,2,l,G))
    if key=='yehangxing':
        j+=fine('M59 43 Q62 7 97 39',K,5)+fine('M59 44 Q65 10 97 38',a,.85)
        j+=mirror(e(60,48,5,K,G,.7,8)+e(60,48,2,a,N,.5,4))
    if key.startswith('rock'):
        j+=star(91,34,6,G,5,.5,K)+star(65,39,4,a,5,.5,K)+e(62,55,3,K,G,.7)+star(62,55,3,W)
    if key=='potianguang':
        j+=p('M60 38 Q74 32 97 37 L96 41 Q76 35 59 43Z',R,G)+star(78,38,6,G)
    if key=='yuebingchuan':
        j+=p('M49 31 Q52 14 37 22 Q45 -2 76 14 Q94 23 104 29 Q120 27 119 38 Q87 27 36 46 Q19 38 49 31Z',b,G,1.3)+p('M46 39 Q77 13 114 34 Q89 30 46 39Z',a,PALE)+ribbon(62,26,1.3,a,W)+star(69,26,6,W)
    if key in ('v4','v4j','sailor','sanyueyu'):
        side=p('M64 53 C66 80 49 101 59 124 C56 104 77 84 68 55Z',HAIR,ink,.7)+fine('M66 59 Q66 88 59 99',G,.6)+box(63,55,6,6,a if key!='sailor' else R,G,1,2)
        if key=='sanyueyu':
            side=''.join(g(p('M0 0 Q-6 2 -1 7 Q-1 3 0 0 Q6 3 2 7Z',h,K,.6),65-i*.6,54+4*i) for i in range(19))
            side+=p('M54 134 Q44 151 51 153 L56 150 L59 138Z',HAIR)+ribbon(54,134,.52,l)
        j+=mirror(side)
    return g(j,0,0,0) if key in ('potianguang','quanyu','v4') else f'<g transform="rotate({-5 if key in ("v4j","yuming","rock_purple","sailor","shiguang_black") else 4} 78 62)">{j}</g>'

def legs(key):
    a,b,c,l,h,z=palette(key)
    # Alternating stance, stockings and boots.
    width={'v4':5,'v4j':4,'rock_pink':12,'rock_purple':7,'rock_black':10,'quanyu':10,'potianguang':10,'yehangxing':7,'eshifu':1,'sailor':-3}.get(key,4)
    parts=''
    stances={'v4':(4,-6),'yuming':(0,0),'v4j':(12,-6),'shiguang_white':(22,-4),'shiguang_black':(-3,3),'sanyueyu':(-7,4),'sailor':(7,-10),'ai':(20,-5),'rock_pink':(0,18),'rock_purple':(17,1),'rock_black':(10,6),'yehangxing':(-3,11),'potianguang':(7,16),'quanyu':(16,5),'yuebingchuan':(-3,-4)}
    for i in (0,1):
        sock={'v4':b,'ai':b,'v4j':'#cee8ff','sailor':W,'shiguang_white':W,'eshifu':l,'quanyu':W if i else b,'yuebingchuan':W,'sanyueyu':K}.get(key,K)
        boot={'v4':W if i else a,'sanyueyu':l,'sailor':'#77453b','quanyu':b if i else W,'v4j':W,'eshifu':b,'shiguang_white':W,'yuebingchuan':a}.get(key,K)
        t=SK if key not in ('potianguang','shiguang_white','yuebingchuan','sanyueyu','shiguang_black') else sock
        leg=p('M57 106 Q57 127 62 144 C59 155 65 169 64 179 L70 180 Q71 158 73 148 L72 142 Q76 127 77 106Z',t,H,.7)
        y={'v4':122 if i else 146,'yehangxing':123 if i else 148,'ai':125 if i else 150,'v4j':125,'quanyu':129,'sailor':154,'eshifu':144}.get(key,146)
        x=59 if y<135 else 62
        leg+=p(f'M{x} {y} l{76-x if y<135 else 11} -1 Q73 163 70 179 L64 180 Q60 160 {x} {y}Z',sock,H,.65)
        leg+=fine(f'M{x} {y+3} H{75 if y<135 else 72}',a,1.35)
        leg+=p('M63 172 L71 172 L72 187 Q63 191 52 187 Q51 182 57 182Z',boot,H,.95)
        leg+=fine('M54 186 L71 186 M65 175 L69 178 M69 175 L63 179',G,.95)
        if key in ('yehangxing','quanyu','v4','potianguang') or key.startswith('rock'):
            leg+=p('M61 156 L74 150 L71 176 L61 177Z',boot,G,1)+fine('M63 164 L71 160 M63 168 L70 165 M63 172 L70 169',a,1.25)
        if key=='shiguang_black':
            for yy in range(124,145,7): leg+=star(67,yy,3.2,l,4,.64)
        if key=='eshifu': leg+=e(60,181,4,c,G)
        if key=='v4j': leg+=ribbon(67,176,.45,b,G)
        angle=width + (7 if key in ('v4j','shiguang_white','sailor','ai','sanyueyu') and i==0 else 0)
        if key in stances: angle=stances[key][i]
        leg=f'<g transform="rotate({angle} 69 110)">{leg}</g>'
        parts+=leg if not i else g(leg,156,0,0,-1,1)
    return parts

def pleats(color,hem,x=78,y=99,rot=0,s=1):
    skirt=p('M-13 0 Q-22 9 -29 26 Q-1 33 29 26 Q20 10 13 0Z',color,G,1)
    for i in (-3,-2,-1,0,1,2,3):
        skirt+=g(p(f'M{i*3.5} 1 L{i*7.3-2} {29-abs(i)} L{i*7.3+2} {29-abs(i)}Z',K,N),o=.38)
    skirt+=fine('M-26 22 Q0 29 26 22',hem,2.7)
    return g(skirt,x,y,rot,s)

def costume(key):
    a,b,c,l,h,z=palette(key)
    data=p('M73 54 L72 64 L61 68 L62 94 L69 103 L86 101 L94 68 L84 65 L83 55Z',SK,G,1.1)
    if key not in ('quanyu','potianguang'): data+=legs(key)
    upper=p('M59 68 L72 64 L79 72 L85 64 L96 69 Q95 79 89 95 L95 105 L61 105 L67 94Z',M,G,1.1)
    # Hands held open at different heights. Broad sleeves get separate cuffs.
    for i in (0,1):
        if key in ('v4','yuming','v4j','eshifu','potianguang','sanyueyu') or key.startswith('shiguang') or i and key in ('yehangxing','sailor','quanyu'): continue
        angle={'v4':-6,'yuming':28,'v4j':14,'sanyueyu':13,'shiguang_white':26,'shiguang_black':15,'ai':7,'yehangxing':-1,'quanyu':8,'potianguang':-3,'sailor':8,'yuebingchuan':24,'eshifu':9}.get(key,-15)
        angle+=(0 if not i else 9 if key.startswith('rock') else -4)
        if key.startswith('rock'): angle=24 if i else -19
        if key=='quanyu': angle=-18 if i else -6
        if key=='sailor': angle=32 if i else -4
        if key=='ai': angle=37 if i else -14
        if key=='yuming': angle=19 if i else -11
        if key=='yehangxing': angle=-23 if i else 10
        arm=p('M65 68 Q58 66 51 79 Q47 87 42 89 L25 97 L19 96 L22 99 L16 101 Q18 104 27 103 L48 96 L61 87Z',SK,H,.76)
        if key in ('yuming','eshifu','potianguang','quanyu','yuebingchuan'):
            tone=c if key!='potianguang' or i else l
            arm+=p('M63 68 Q49 80 28 88 L39 115 Q61 106 66 80Z',tone,G,1.3)
            arm+=p('M26 87 L36 85 L46 112 L37 116Z',l if key!='potianguang' else G,G,.8)+fine('M31 90 L39 111 M58 83 Q54 99 39 107',G,.9)
            arm+=bud(44,94,.6,b if key!='yuming' else W)
        elif key in ('v4','ai','yehangxing','sanyueyu','sailor'):
            arm+=p('M65 67 Q56 66 46 81 L55 91 L67 83Z',M,G,1)+fine('M49 79 L58 87',b,2.7)
            if key in ('ai','v4','yehangxing'):
                arm+=p('M47 84 L52 94 L26 106 L20 95Z',W if key=='ai' else b,G,1)+fine('M26 94 L32 103',a,2.4)
        elif key.startswith('rock'):
            arm+=p('M64 65 Q49 63 43 86 L27 92 L30 104 L54 98 L69 77Z',K,G,.8)
            arm+=fine('M34 92 L37 101 M39 91 L42 100 M44 89 L47 98',a,1.7)+star(54,81,6,a,5)
        elif key.startswith('shiguang') or key=='v4j':
            arm+=e(61,74,8,c,G,.8,9)+ribbon(55,79,.49,b,G)
            arm+=p('M48 83 L51 94 L25 104 L21 95Z',c,G,.8)+ribbon(29,99,.5,b,G)
        arm=f'<g transform="rotate({angle} 63 72)">{arm}</g>'
        data+=arm if not i else g(arm,156,0,0,-1,1)
    if key in ('v4','ai'):
        data+=pleats(a,W)+upper+p('M66 67 L72 60 L83 60 L89 66 L86 109 L71 113Z',W,b,1.6)
        data+=p('M76 68 L81 67 L85 85 L79 91 L75 85Z',l,G)+jewel(78,67,3,JADE)
        data+=fine('M64 96 Q57 111 48 142 M90 93 Q95 118 113 137',a,1.8)+ribbon(90,96,.7,a,G)
        if key=='ai': data+=star(79,84,6,W)+fine('M64 90 L92 100',b,1.4)
    if key=='yuming':
        data+=p('M63 92 Q49 126 33 172 Q78 196 119 172 L89 92Z',M,PALE,1.2)
        data+=p('M65 94 Q59 126 72 136 L57 176 L105 181 Q89 143 84 95Z',l,G)
        data+=p('M91 101 Q101 147 115 164 Q86 161 75 111Z',b,G)+fine('M36 166 Q64 179 83 157 T116 153 M40 160 Q55 168 73 151',G,1.4)
        data+=upper+p('M63 66 L80 78 L91 65 L96 69 L68 95 L64 84 L74 81Z',l,PALE)
        data+=box(64,94,27,6,b,G)+jewel(78,97,4,a)
        data+=''.join(e(65+i*2,70+sin(i/13*pi)*15,1.6,JADE if i%2 else G,O,.3) for i in range(14))
        data+=fine('M68 99 L62 126 M88 99 L96 135',G,1.5)+ribbon(96,132,.75,H,G)+ribbon(62,125,.8,H,G)
    if key=='v4j':
        data+=mirror(p('M65 98 Q50 109 57 119 L54 123 Q65 126 77 124 L78 103Z',a,G,1.1)+fine('M58 118 L76 120 M67 104 L65 117',W,1.8))
        data+=upper+p('M58 69 Q77 80 99 69 Q101 77 95 79 L86 78 L78 82 L68 78 L58 80Z',W,H,.7)
        data+=fine('M73 66 Q78 71 85 66 M66 96 Q89 100 92 96',b,1)
        data+=fine('M67 98 L71 92 L74 98',b,1)+e(67,98,2.6,R,N)+e(74,98,2.6,R,N)
    if key.startswith('shiguang'):
        data+=p('M60 99 Q40 106 39 129 Q81 148 117 129 Q111 108 90 99Z',M,G,1.1)
        data+=p('M70 100 Q61 115 61 131 L67 132Z M89 103 L99 132 L106 129Z',b,G)
        data+=''.join(fine(f'M41 {119+i*2} Q80 {135+i*2} 114 {118+i*2}',G,.63) for i in range(5))
        data+=upper+ribbon(78,68,.64,b,G)+p('M61 90 L95 101 L94 109 L61 96Z',b,G,1)+fine('M62 93 L92 104',G,1)
        data+=ribbon(91,109,1.25,l,G)+star(90,102,8,G,5,.52,O)+jewel(90,102,3,a)
    if key=='eshifu':
        data+=pleats(l,W,78,99,3,1.18)+upper+p('M63 66 L78 77 L89 64 L92 67 L69 95 L64 91 L73 82Z',l,G)
        data+=box(64,95,29,5,b,G)+jewel(78,78,3,JADE)+fine('M91 68 Q77 98 49 104','#432b28',3)
        data+=g(box(-12,-9,24,20,'#65392b',H,1.2,2)+e(0,0,8,W,H,.5,6)+e(0,0,4,'#ffbb1f',N),54,108,15)
    if key=='sanyueyu':
        data+=pleats(K,a)+upper+box(72,62,12,9,c,G)+fine('M80 65 L80 100 M75 73 H86 M75 79 H86 M75 85 H86 M75 91 H86',K,1.5)
    if key=='sailor':
        data+=pleats(b,H,78,99,2,1.12)+upper+p('M62 68 L70 65 L79 76 L87 64 L96 68 L79 87Z',b,H,1)
        data+=fine('M64 68 L79 83 L94 68',W,1.4)+ribbon(79,82,1.2,a,PALE)+box(63,99,32,5,b,G)
    if key=='yehangxing':
        data+=pleats(c,b)+upper+box(63,95,31,6,K,G)+box(76,96,8,5,b,a)
        data+=fine('M68 66 L73 84 L92 99 M88 67 L83 84 L66 99',K,3)+star(78,73,5,G,5)+fine('M70 86 L70 89 M86 86 L86 89',a,2.4)+box(90,103,4,18,G,N)
    if key.startswith('rock'):
        data+=p('M63 97 Q67 106 40 126 L76 125 L112 142 L93 96Z',M,G)+fine('M41 124 L75 120 L111 137',a,2)
        data+=upper+p('M64 67 L75 81 L70 97 L50 116 L58 94Z M95 68 L84 82 L90 100 L110 119Z',K,G,1)
        data+=p('M90 67 L96 68 L69 105 L63 100Z M61 95 L97 96 L97 104 L62 103Z',K,H,.6)
        data+=''.join(e(66+i*5,99,1.4,a,N) for i in range(6))
    if key in ('potianguang','quanyu'):
        data+=p('M65 92 Q43 132 27 165 L57 150 L75 178 L93 167 L126 173 Q117 131 89 92Z',b,G,1)
        data+=p('M67 96 L86 96 L96 151 L87 168 L64 161 L61 117Z',b,G)
        data+=fine('M67 154 Q84 165 94 155 M66 148 Q82 159 93 149 M67 141 Q81 152 92 142 M46 128 L58 117 M109 142 L96 133',G,2.4)
        data+=legs(key)
        data+=p('M63 94 Q60 120 35 172 L55 162 L68 178 L77 96Z' if key=='potianguang' else 'M63 94 L51 134 L78 111 L109 137 L91 95Z',c,G,1)
        data+=upper+p('M64 68 L71 63 L80 72 L89 63 L96 69 L80 86 L65 102 L70 82Z',l if key=='potianguang' else b,G,1)
        data+=p('M68 63 L76 85 L62 90Z',W,G)+box(63,93,32,7,b,G)+ribbon(78,98,1.2,H if key=='potianguang' else W,G)
        data+=mirror(p('M64 64 Q51 61 53 73 L58 80 L67 75 L60 73Z',G,O,1))
        data+=jewel(77,97,3,JADE)
    if key=='yuebingchuan':
        data+=p('M60 96 C57 119 23 173 23 181 L70 154 L87 132 L109 174 L136 158 L94 92Z',b,G)
        data+=pleats(M,W,77,100,-7,1.3)+upper+p('M62 68 L75 81 L78 72 L90 67 L87 97Z',W,G)+ribbon(78,97,1.3,b,G)+star(79,97,6,W)
    return data

# Emblems share a 40-unit box. The same motifs appear in the border breaks.
motifs={
'v4_t1':'seal','v4_t2a':'dividers','v4_t3a':'radio','v4_t2b':'cap','v4_t3b':'decree',
'ym_t1':'lute','ym_t2':'hall','ym_t3':'world',
'vj_t1':'mail','vj_t2':'book','vj_t3a':'binoculars','vj_t3b':'freighter',
'end_p1':'crown','end_p2':'dove',
'sg_t1a':'derrick','sg_t2a':'flask','sg_t3a':'factory','sg_t1b':'shells','sg_t2b':'caliper','sg_t3b':'gear',
'es_t1':'wheat','es_t2':'steamer','es_t3':'train','sy_t1':'umbrella','sy_t2':'case','sy_t3':'fort',
'end_i1':'industry','end_i2':'heart',
'ai_t1':'atom','ai_t2':'observatory','ai_t3':'prism',
'yh_t1':'radar','yh_t2a':'key','yh_t3a':'cipher','yh_t2b':'rocket','yh_t3b':'plane',
'rk_t1':'mic','rk_t2':'tower','rk_t3':'guitar','end_s1':'orbiter','end_s2':'eye',
'qy_t1':'flag','qy_t2':'swords','qy_t3':'tank','pt_t1':'drum','pt_t2':'cannon','pt_t3':'fire',
'sl_t1':'anchor','sl_t2':'helm','sl_t3a':'battleship','sl_t3b':'sub',
'end_m1':'wing','end_m2':'medal','finale_a':'lyre','finale_b':'chord'}
def logo(kind,key):
    a,b,c,l,h,z=palette(key)
    def q(path,fill=G,sw=1.25,stroke=O):return p(path,fill,stroke,sw)
    def both(d):return d+g(d,s=-1,sy=1)
    def teeth():return ''.join(g(box(-3,-20,6,8,G,O,1,.7),rot=i*30) for i in range(12))
    def numline(n,x,y,col=K):return ''.join(fine(f'M{x+i*4} {y} v{3 if i%2 else 6}',col,.9) for i in range(n))
    if kind=='seal':
        return q('M-15 7 L-8 2 L-5 -6 Q-14 -16 0 -19 Q14 -16 5 -6 L8 2 L15 7Z')+box(-17,7,34,10,'#249882',H,2,2)+fine('M-11 1H11 M-7 -6H7 M-14 10H13',W,1.5)+box(-14,16,28,3,R,O,1)
    if kind=='scale':
        return rod('M0 -18V17 M-17 -10H17 M-9 17H9',G,2.4)+both(fine('M9 4L15 -10 L22 4',W,1)+q('M6 4 H25 Q15 16 6 4Z'))+jewel(0,-10,4,JADE)+star(0,-18,4,W)
    if kind=='dividers':
        return e(0,1,15,N,a,2)+rod('M-12 7H12',S,2)+q('M-2 -14L-17 20L-7 11L0 -5L8 12L17 20L3 -14Z')+e(0,-13,6,G,O,1.1)+jewel(0,-13,2,a)
    if kind=='radio':
        return rod('M-8 -8L13 -19',S,1.7)+box(-19,-11,38,28,BR,O,1.4,4)+box(-16,-8,32,22,'#87362e',G,1.4,2)+e(-7,3,8,K,G,1.3)+''.join(fine(f'M-13 {i}H-2',H,1) for i in range(-2,10,3))+box(4,-4,9,4,a,O)+e(8,7,4,G,O)+fine('M7 8L10 5',K,1)
    if kind=='cap':
        return q('M-15 5 Q-30 -9 0 -16 Q30 -9 15 5Z',S,1.3,K)+q('M-16 1 Q0 -4 16 1 V8 Q1 22 -16 8Z',K,1.3,G)+fine('M-14 6 Q0 11 14 6',G,2)+star(0,-3,9,G,5,.56,O)+star(0,-3,4,R,5)
    if kind in ('decree','blueprint'):
        return g(q('M-14 -18 H11 Q18 -18 16 -12 V13 H10 Q10 19 6 18 H-15 Q-19 18 -17 13 L-13 7V-13Z',S if kind=='decree' else '#2b699d',1.5,H)+fine('M-15 11H8L10 13 M10 -16V11',O if kind=='decree' else W,1.4)+fine('M-9 -11H5 M-9 -6H4 M-9 -1H0 M-9 4H-2',O if kind=='decree' else W,1.5)+q('M5 6 L1 18 L7 15 L12 20 L10 6Z',R)+e(8,5,5,R,G,1.5)+star(8,5,3,G,5),rot=12)
    if kind=='lute':
        return g(rod('M0 8V-21 M-4 -15H4M-4 -19H3',G,2)+q('M0 -10 Q-5 -11 -5 -3 C-4 3 -15 6 -11 14 Q0 24 10 14 C14 6 6 3 5 -3 Q5 -11 0 -10Z',G)+e(0,8,5,b,H,.8)+fine('M-1 -13V14 M1 -13V14 M-4 14H4',W,.9),rot=27)
    if kind in ('hall','fort'):
        if kind=='hall':
            return q('M-20 -7L0 -18L20 -7Z M-17 12H17L20 17H-20Z')+e(0,-11,2,K,H)+''.join(box(i,-6,4,17,S,H,.9) for i in (-15,-6,2,11))
        return q('M-18 16V-15H-12V-10H-7V-15H-3V-3H3V-15H7V-10H12V-15H18V16H5V10Q0 2 -5 10V16Z',S,1.4,H)+fine('M-18 -5H-5 M5 -5H18 M-11 1V6 M11 1V6 M-18 11H-6 M7 11H18',K,1.7)
    if kind=='world':
        return g(e(0,0,16,'url(#gem)',G,2.5)+e(0,0,7,N,W,1.15,16)+fine('M-16 0H16 M-13 -9Q-1 -7 13 -9 M-13 9Q-1 7 13 9 M0 -17V17',W,1)+fine('M0 -21 A20 20 0 0 1 0 21',G,2),rot=24)
    if kind=='mail':
        return g(box(-18,-12,36,25,S,G,1.8,2)+q('M-17 -11 L0 3 L17 -11Z',W)+fine('M-17 12L-5 -1 M17 12L5 -1',O,1.2)+e(0,2,4,R,G,1)+star(0,2,2,H),rot=-16)
    if kind=='book':
        return box(-19,-10,38,25,b,H,1.4,2)+both(q('M0 -10 Q-6 -16 -17 -14 L-17 10 Q-7 8 0 13 Z',W)+fine('M-13 -8 L-4 -6 M-13 -3 L-4 -1M-13 2 L-4 4',O,1.4))+p('M8 -13V2 L11 -1 L14 2V-13Z',R,N)
    if kind=='binoculars':
        return both(q('M3 7L5 -13H12L19 7Z',S)+e(11,7,9,G,O)+e(11,7,6,'url(#gem)',K,1.5)+box(4,-15,9,4,K,H,1.1,1))+box(-5,-6,10,10,BR,H,1.4,2)+e(0,-1,3,G,K)
    if kind in ('freighter','battleship','sub'):
        base=q('M-20 3H14L21 -1L16 10L8 15H-14Z',S,1.45,H)+fine('M-17 9H13',R,2.2)
        if kind=='freighter':
            sup=box(-16,-6,10,9,a,O)+box(-4,-6,10,9,G,O)+box(7,-10,9,13,S,O)+box(8,-16,5,6,R,H)+fine('M-7 -6V-17L4 -10',G,1.6)
        elif kind=='battleship':
            sup=box(-10,-6,20,9,S,O)+box(-5,-13,8,7,BR,H)+rod('M-13 -5L-20 -11 M8 -4L21 -11 M0 -13V-20 M-6 -17H6',S,2.4)
        else:
            base=box(-21,0,42,12,S,H,1.4,6)+fine('M-14 4H12',K,2.1)+q('M-17 6L-24 0V12Z')
            sup=box(-8,-7,12,8,BR,H)+rod('M-4 -7V-15H2 M0 -6V-9',G,2.5)
        return sup+base+fine('M-18 16 q5 -3 10 0 t10 0 t10 0 t10 0',a,2.2)
    if kind=='crown':
        return q('M-19 -10L-10 0L0 -17L10 0L19 -10L15 11H-15Z',G)+box(-15,11,30,5,G,O,1,1)+star(0,2,6,R,4,.65)+both(e(18,-10,2.5,G,O)+e(10,5,2,b,O))+jewel(0,-16,3,a)
    if kind=='dove':
        return q('M-1 -2 Q-6 -13 -18 -17 Q-16 -10 -11 -4 Q-15 -10 -20 -10 Q-14 2 -9 3 L-19 11 L-10 16 Q-6 11 2 9 Q11 6 13 0 L21 -2 Q14 -3 13 -6 Q8 -11 5 -5Z',W,1.2)+fine('M-14 -11 Q-6 -2 -7 2 L3 0',H,1.4)+e(11,-4,1,K,N)+fine('M16 -3Q21 3 19 13',G,1.8)+p('M19 9Q9 8 12 4 Q19 5 19 9Z M19 11Q25 3 24 10Q21 14 19 11Z','#98b960',G)
    if kind in ('derrick','tower'):
        core=q('M-14 16 L-3 -18 H3 L14 16 L9 16 L0 -11 L-9 16Z')+fine('M-10 12L6 2H-6L10 12Z M-9 -5H9 M-17 16H17',G,2.1)
        if kind=='derrick':return core+box(-6,-18,12,4,S,O)+rod('M-13 -8V14',S,3)+e(10,11,7,b,G,1.6)+q('M10 5Q1 16 10 16Q19 16 10 5Z',a)
        return core+both(fine('M10 -18 Q18 -12 10 -5 M15 -21 Q26 -11 15 -2',a,2.4))+e(0,-14,4,G,O)
    if kind=='flask':
        return q('M-5 -16 H5 V-5L17 13 Q18 17 13 17H-13 Q-19 17 -17 13L-5 -5Z',S,1.5,H)+q('M-6 1Q0 4 6 1 L14 14H-14Z',a,1,b)+box(-8,-18,16,5,G,O,1,2)+e(-3,9,2,W,N)+e(4,6,1,W,N)+e(9,-8,3,a,G)
    if kind in ('factory','industry'):
        plant=q('M-19 15 V-17H-13L-11 -2 L-4 -8 V-2 L6 -8V-2L15 -8L17 15Z',S,1.5,H)+''.join(box(i,3,5,7,K,H,1) for i in (-15,-7,1,9))+box(-20,13,40,4,G,O)
        return plant if kind=='factory' else g(logo('gear',key),5,-6,0,.78)+g(plant,-3,4,0,.88)+star(10,8,6,R,5,.53,H)
    if kind=='shells':
        return ''.join(g(q('M-5 14V-5Q-4 -12 0 -16Q4 -12 5 -5V14Z')+box(-6,10,12,5,S,O)+fine('M-4 -5H4',K,1.5),x,y,r) for x,y,r in ((-10,1,-12),(10,1,12),(0,-4,0)))
    if kind=='caliper':
        return g(q('M-17 -19H6V-15H-7V19H-14V-15H-17Z',S,1.2,H)+q('M-11 -15H-1L11 -12L3 -9H-11Z M-14 3H-2L12 0L2 -3H-14Z',G)+box(-17,-5,11,10,BR,H)+e(-11,0,3,S,O)+fine('M-11 7H-7 M-11 10H-7 M-11 13H-7',K,1),5,1,29)
    if kind=='gear':
        return teeth()+e(0,0,16,G,O,1.3)+e(0,0,11,K,H,1.5)+''.join(g(fine('M0 -11V11',S,3),rot=r) for r in (0,60,120))+e(0,0,6,G,O,1.3)+e(0,0,3,b,O)
    if kind=='wheat':
        stem=fine('M0 19V-14',H,1.8)+''.join(g(q('M0 0Q-9 -3 -6 -10Q1 -7 0 0Z',G,.65),0,i,0,u,1) for i in (10,3,-4) for u in (1,-1))+q('M0 -8Q-4 -16 0 -20Q4 -16 0 -8Z',G,.7)
        return both(g(stem,9,1,20,.88))+g(stem,0,-1)+ribbon(0,11,.94,R,G)
    if kind=='steamer':
        return fine('M-8 -20 Q-3 -18 -7 -14 M2 -22 Q7 -20 2 -16',W,1.5)+e(0,0,19,BR,G,1.3,6)+''.join(g(q('M0 -10 C-13 -4 -11 6 0 5 C11 6 13 -4 0 -10Z',W,.8)+fine('M-6 -3 L0 -7 L-1 -1 M0 -7 L5 -3',H,1.3),x,y,0,.95) for x,y in ((-8,-2),(8,-2),(0,2)))+q('M-19 1Q0 8 19 1L17 14Q0 22 -17 14Z',G)+fine('M-18 7Q0 14 18 7 M-14 6 L-14 13 M12 5 L12 13 M-3 8 L-3 15',O,1)
    if kind=='train':
        return q('M-13 6V-14H13V6 L17 13H-17Z',S,1.4,H)+box(-16,-16,32,4,BR,H)+box(-10,-10,20,8,K,H)+e(0,3,9,K,G,1.45)+e(0,2,4,W,O)+both(rod('M7 12L14 19',G,2))+fine('M-9 16H9',H,2)
    if kind=='umbrella':
        return g(rod('M0 -18V15Q0 22 -6 16',G,1.8)+q('M-21 1 Q-18 -13 0 -14 Q18 -13 21 1 Q15 -3 10 1 Q5 -3 0 1 Q-6 -3 -11 1 Q-17 -3 -21 1Z',a,1.2,H)+fine('M-11 0Q-10 -10 0 -14Q10 -10 10 0 M0 -14V0',b,1.2),rot=18)
    if kind=='case':
        return box(-7,-17,14,10,N,S,3,2)+box(-19,-11,38,27,'#553d30',G,1.45,4)+both(box(11,-10,3,25,G,O))+e(0,2,10,W,H)+fine('M0 -4V8 M-6 2H6',R,4.2)
    if kind=='heart':
        return q('M0 13 C-33 -3 -10 -25 0 -10 C10 -25 33 -3 0 13Z',R,1.4,H)+both(q('M0 17Q-23 14 -21 -1 L-17 1 L-12 7 L-4 11Z',W))+star(8,-6,5,W)

    if kind in ('atom','orbiter'):
        if kind=='atom':
            return ''.join(g(e(0,0,21,N,G,2,8)+e(20,0,2.5,a,K,.7),rot=i) for i in (-60,0,60))+jewel(0,0,4,a)
        return e(0,0,14,'url(#gem)',G,1.2)+g(fine('M-13 -4 C-39 1 -6 17 18 3 Q25 0 13 -4',G,3),rot=-27)+star(11,-14,7,W)+star(-16,7,4,a)
    if kind=='observatory':
        return q('M-16 16V-1A16 16 0 0 1 16 -1V16Z',S)+box(-17,11,34,6,G,O)+fine('M-16 1H16 M-6 -13Q-11 -8 -9 0 M5 -13Q9 -9 8 0',O,1.5)+g(box(-3,-21,8,23,BR,H)+box(-5,-22,13,4,G,O),0,-3,52)+star(-13,-13,5,W)
    if kind=='prism':
        return q('M0 -20L15 -6L12 8L0 20L-14 7L-16 -5Z','url(#gem)',1.6,W)+q('M0 -20 L4 -3 L-16 -5Z',W,.6,H)+fine('M14 -6L4 -3L0 20 M-14 7L4 -3 L11 8',W,1.5)+star(-12,-11,6,a)+star(13,10,6,W)
    if kind=='radar':
        return e(0,0,17,b,G,2)+e(0,0,12,N,a,1.2)+e(0,0,6,N,a,1)+q('M0 0L0 -17Q11 -16 15 -8Z',a,1,W)+fine('M0 -17V17 M-17 0H17',G,1.1)+e(-6,-6,2.5,W,N)+e(8,4,2.2,W,N)
    if kind=='key':
        return g(rod('M0 -7V20H-6 M0 12H-5',G,4)+e(0,-9,10,G,O)+e(0,-9,5,b,K),rot=37)
    if kind=='cipher':
        return box(-18,-15,36,30,BR,H,1.7,3)+box(-15,-12,30,9,K,H)+''.join(e(-12+6*i,j+1,2,a if (i+j)%3 else W,K,.7) for i in range(5) for j in (0,6))+numline(7,-12,-11,a)+box(-8,11,16,2,G,O)
    if kind=='rocket':
        return g(q('M-5 -1 L-12 7V14 L0 8 L12 14V7L5 -1Z',R)+q('M-6 8Q-10 -10 0 -22Q10 -10 6 8Z',S,1.2,H)+e(0,-6,3,a,K,1.2)+box(-6,6,12,5,G,O)+q('M-4 11L0 23L4 11Z',G),rot=33)
    if kind=='plane':
        return g(q('M-3 -10Q0 -28 3 -10L5 -5L21 3V8L3 4L2 12L9 16V19L0 17L-9 19V16L-2 12L-3 4L-21 8V3L-5 -5Z',S,1.2,H)+fine('M0 -9V11',K,1.4)+both(star(14,4,3,R,5,.5)),rot=23)
    if kind=='mic':
        return rod('M0 9V18 M-7 18H7',G,2.5)+fine('M-12 -6V1C-12 13 12 13 12 1V-6',G,2.5)+box(-8,-19,16,24,S,O,1.3,8)+''.join(fine(f'M-5 {y}H5',K,2) for y in (-13,-8,-3))+both(fine('M16 -13Q21 -8 16 -4',a,2))
    if kind=='guitar':
        return g(q('M-3 -9 C-13 -10 -4 -5 -10 0 C-24 6 -13 19 0 18 C11 19 18 7 11 4 C4 2 12 -7 11 -9 Q7 -2 3 -5Z',K,1.4,G)+q('M-14 4 Q-18 21 -2 17 L7 8 L0 6Z',a,.6,H)+box(-2,-21,4,30,BR,G,.8)+q('M-2 -18L-3 -25L2 -30L3 -20Z',K,.75,H)+box(-6,6,12,3,S,K)+fine('M-1 7V-21 M1 7V-21',W,.5),0,3,36,.87)
    if kind=='eye':
        return q('M-22 1 Q0 -24 22 1 Q0 24 -22 1Z',W)+e(0,0,11,'url(#gem)',O,1.45)+e(0,0,6,K,G,1.25)+e(3,-4,2,W,N)+both(fine('M7 -14L12 -19 M14 -10L21 -14',G,2.2))
    if kind=='flag':
        return g(rod('M-14 -18V21',G,2.8)+q('M-14 -16 Q-5 -21 4 -15 T19 -13V6 Q10 10 3 4T-14 3Z','#8c2729',1.5,G)+star(0,-7,7,G,5,.53,O)+jewel(-14,-18,3,a),rot=-15)
    if kind=='swords':
        blade=rod('M0 6V19 M-6 9H6',G,2.6)+q('M-3 7V-14L0 -21L3 -14V7Z',S,1.2,H)+fine('M0 -17V6',W,1)+e(0,10,2,b,H)
        return both(g(blade,rot=45))+star(0,0,5,G)
    if kind=='tank':
        return box(-19,2,38,13,K,G,1,6)+''.join(e(x,9,4,S,O,1) for x in (-13,-5,4,13))+q('M-20 4 L-15 -4H11L18 4Z',G)+rod('M-4 -7 L21 -14',S,3.5)+box(-13,-14,17,10,S,H,1,3)+star(-5,-9,4,R,5,.5)
    if kind=='drum':
        return box(-16,-5,32,19,R,G,1.2)+e(0,12,16,R,G,1.5,5)+e(0,-5,16,W,G,1.6,6)+fine('M-15 0L-9 12L-4 1L2 15L8 0L13 11L16 -1',G,1.6)+both(rod('M-13 -20L7 -5',G,2)+e(8,-4,2.3,b,H))
    if kind=='cannon':
        return g(box(-11,-5,33,10,S,O,1.3)+box(16,-7,6,14,G,O)+box(-18,-7,8,14,BR,H)+box(-18,4,19,4,G,O),-1,-4,-30)+e(-6,7,11,K,G,2)+''.join(g(fine('M0 -11 V11',G,1.7),-6,7,r) for r in (0,45,90,135))+e(-6,7,4,G,O)
    if kind=='fire':
        return q('M0 19C-20 19 -18 2 -10 -7Q-11 2 -6 1Q0 -6 -3 -20Q11 -12 9 2Q13 1 13 -7Q27 14 0 19Z',R,1.5,G)+q('M0 16Q-12 12 1 -5Q1 0 8 5Q12 14 0 16Z',G)+star(0,9,5,W)
    if kind=='anchor':
        return e(0,-13,5,N,G,3.2)+rod('M0 -9V15M-10 -6H10',G,3)+both(q('M0 19Q-14 14 -17 5L-20 7L-18 -3L-9 3L-13 3Q-9 11 0 12Z',G,.85))+fine('M-3 -9Q12 -1 -2 3T8 13',W,1.3)
    if kind=='helm':
        return ''.join(g(rod('M0 -20V20',G,1.95),rot=a) for a in (0,45,90,135))+e(0,0,14,N,O,5)+e(0,0,14,N,G,3)+e(0,0,6,G,O)+e(0,0,3,b,H)
    if kind=='wing':
        return both(q('M0 -4L23 -11L19 -5L11 -3L21 -3L16 2L8 3L16 4L9 9L0 9Z',S,1,H))+star(0,0,14,G,5,.55,O)+star(0,0,7,b,5,.53)
    if kind=='medal':
        return q('M-15 -18H15L7 -4L0 0L-7 -4Z',R,1.25,G)+box(-4,-18,8,17,W,H)+star(0,5,15,G,8,.72,O)+e(0,5,8,b,H)+star(0,5,6,G,5,.5)
    if kind=='lyre':
        return both(q('M-10 13 C-22 1 -7 -5 -18 -17 Q-9 -15 -8 -8L-2 -10 L0 -7 L-8 -5 C-12 4 -11 9 0 10V16Z',G,.9)+jewel(-16,-15,3,a))+box(-11,13,22,4,G,O)+''.join(fine(f'M{i} -7V10',W,1.15) for i in (-6,-3,0,3,6))+star(0,-16,5,G)
    if kind=='chord':
        return fine('M-9 10V-10L13 -16V5',G,3)+q('M-10 -12L14 -19V-11L-10 -4Z',G)+e(-13,10,7,G,O,1.1,5)+e(9,5,7,G,O,1.1,5)+star(-18,-4,5,W)+star(0,15,4,a)
    raise ValueError(kind)


def scene(key,kind):
    """Stamped landscapes, secondary objects and related scenes in the medallions."""
    a,b,c,l,h,z=palette(key)
    ground=''
    details=''
    hero=logo(kind,key)
    if kind in ('seal','dividers','decree','mail','key','cipher','book','radio','binoculars','cap'):
        ground=g(box(-16,-17,32,34,'#a89068',G,.9,1)+''.join(fine(f'M-11 {i}H11','#4b3530',1.2) for i in range(-13,17,4)),4,-1,23,.94,o=.85)
        ground+=g(box(-16,-17,32,34,'#8e775b',W,.9,1)+''.join(fine(f'M-11 {i}H11','#53413b',1) for i in range(-13,17,4)),0,3,-21,.9,o=.94)
        ground+=g(fine('M-27 -4 L15 14 M-20 4 L9 18',W,.6),o=.52)
    elif kind in ('anchor','battleship','helm','sub','freighter','world','dove','wing'):
        ground=e(-10,-4,13,'#e69951',G,.7)+g(e(-10,-4,10,W,N),o=.4)
        if kind!='world': ground+=p('M-23 0Q-15 -8 -6 -3 Q6 3 10 -3 Q15 -7 22 -4 L25 10L9 20H-12L-24 12Z','#1a536b',W,.9)
        for j in range(3):
            ground+=fine(f'M-23 {4+j*3} q4 -4 9 0 t10 0 t10 0 t10 0 t8 0',a,1.4)
        if kind in ('sub','freighter','battleship'):
            details=fine('M-20 9q4 7 8 5t8 0t8 0t8 -1l5 -6',W,1.15)
    elif kind in ('derrick','factory','shells','industry','gear','caliper','flask','train','hall','case','wheat','umbrella','fort','steamer','heart'):
        ground=e(9,-10,11,'#d37c3d',G,.8)
        ground+=p('M-22 -4 L-15 -13L-11 -5L-6 -10L-1 -6L5 -9L7 -4L16 -10L24 3L16 20H-13L-24 5Z','#486275',S,1)
        if kind not in ('heart','steamer','wheat','umbrella'):
            ground+=p('M-23 15 V-4H-20V-13H-17V-4H-13V-9H-7V0 H9V-7L15 -12V-3H19V-17H22V14Z','#242431',BR,1.2)
            ground+=''.join(box(x,1,2,4,'#fac876',N) for x in (-20,-16,-12,12,16,20))
        else:
            ground+=g(logo('wheat',key),-14,4,-24,.62)+g(logo('wheat',key),15,3,26,.6)
    elif kind in ('rocket','plane','prism','observatory','atom','orbiter','radar','tower','eye','chord','lyre'):
        ground=g(''.join(e(0,0,24,N,a,.65,r) for r in (8,13,18)),-1,-3,-38,o=.84)
        ground+=g(e(0,0,30,'#374968',S,1)+fine('M-24 -17 Q-28 -6 0 -5T24 -17 M-6 -30L-11 -5 M6 -30L11 -5',a,.95),0,38,0,o=.84)
        ground+=''.join(star(x,y,2.6,W) for x,y in ((-16,-14),(17,-4),(12,-16),(-7,-21),(-19,4)))
    else:
        ground=e(-9,-10,9,'#b05234',G)+fine('M-24 2 L-14 -2 L-5 1L7 -10L19 -5L24 0',W,1)
        ground+=p('M-24 3 L-14 -4 L-2 3 L6 -4 L15 0L24 -3 V13L9 20H-9L-22 11Z','#4e4242',BR,1)
        ground+=p('M-24 9 L-14 6 L-7 9L4 4L14 10L24 4V16L11 22H-11L-24 14Z','#221c2c',G,1)
    # Cast dark enamel at the centre to preserve legibility at 40px.
    ground=g(ground,o=.89)+g(e(0,0,20,b,N),o=.49)
    # Miniature compositions specific to each unlocked council power.
    accents={
      'seal':('decree',-6,-2,-12,1.04,False),'dividers':('gear',-10,6,-1,.72,False),
      'decree':('swords',1,0,0,1.18,False),'radio':('tower',-10,-6,-10,.73,False),
      'cap':('wing',0,7,-9,1.17,False),'lute':('chord',13,5,-6,.54,True),
      'hall':('flag',-13,-10,-7,.57,False),'world':('heart',13,10,11,.55,True),
      'mail':('world',-7,-8,-10,.77,False),'book':('gear',-6,-9,-12,.76,False),
      'binoculars':('plane',12,-14,12,.57,False),'freighter':('gear',-13,-9,15,.54,False),
      'crown':('swords',0,1,-8,1.24,False),'dove':('world',-1,0,-2,1.12,False),
      'derrick':('gear',-11,5,10,.66,False),'flask':('factory',-9,1,1,.8,False),
      'factory':('dividers',11,3,13,.65,True),'shells':('gear',5,1,0,1.08,False),
      'caliper':('gear',-7,5,-3,.86,False),'gear':('shells',8,3,15,.69,True),
      'wheat':('steamer',11,12,3,.55,True),'steamer':('train',-9,-7,-2,.68,False),
      'train':('wheat',13,4,20,.63,True),'umbrella':('heart',-12,10,-10,.6,True),
      'case':('dividers',9,-10,4,.78,False),'fort':('dove',3,-12,4,.6,True),
      'industry':('shells',-11,-8,-8,.67,False),'heart':('wheat',-12,4,-19,.72,False),
      'atom':('book',-8,14,-2,.54,True),'observatory':('prism',-13,-10,-10,.64,False),
      'prism':('atom',0,0,9,1.19,False),'radar':('plane',10,-9,20,.59,True),
      'key':('world',-2,0,-5,1.05,False),'cipher':('key',12,-4,-6,.72,True),
      'rocket':('orbiter',-10,-6,-12,.67,False),'plane':('rocket',-12,-5,1,.64,False),
      'mic':('eye',-1,-1,-5,1.2,False),'tower':('radio',12,10,-3,.66,True),
      'guitar':('fire',-8,-4,-10,.89,False),'orbiter':('rocket',-7,-6,-1,.8,True),
      'eye':('key',0,-1,-2,1.18,False),'flag':('swords',0,4,-15,1.19,False),
      'swords':('flag',2,-4,8,.94,False),'tank':('fire',-12,-10,-12,.66,False),
      'drum':('flag',-6,-9,6,.76,False),'cannon':('fire',-5,-6,-1,.84,False),
      'fire':('fort',-5,2,4,1.04,False),'anchor':('book',0,7,0,.98,False),
      'helm':('case',11,10,14,.58,True),'battleship':('anchor',-10,-5,-16,.74,False),
      'sub':('radar',7,-10,-7,.65,False),'wing':('anchor',0,-2,-4,1.14,False),
      'medal':('swords',-1,-2,5,1.22,False),'lyre':('wing',0,1,0,1.19,False),
      'chord':('lute',-9,-3,-37,.84,False)}
    other,x,y,rot,size,front=accents[kind]
    addition=g(logo(other,key),x,y,rot,size)
    if front:
        details+=addition
        hero=g(hero,-x*.34,-y*.29,-4,.97)
    else:
        ground+=g(addition,o=.92)
        hero=g(hero,-x*.42,-y*.58,3 if x<0 else -3,.98)
    return ground+hero+details

def medal(key,kind,tier=3,side=''):
    a,b,c,l,h,z=palette(key)
    wings=p('M-36 -17L-43 -20L-39 -7L-36 -5L-41 -5L-38 3L-34 6L-38 6L-32 14L-20 18L-17 -10Z',S if tier<4 else G,K,1.65)
    wings+=fine('M-39 -14 L-25 -8 M-36 -9 L-28 -5 M-40 -5L-26 2 M-37 1L-27 5 M-34 7L-26 10',BR,1.9)
    ring= wings+g(wings,s=-1,sy=1)+e(0,0,34,BR,K,2)+e(0,0,32,G,O,1.2)+e(0,0,29,K,H,1.2)
    if tier==1:
        ring+=e(0,0,27,BG,S,1.35)
    elif tier==2:
        ring+=p('M0 -29L26 -18L24 13L0 32L-24 13L-26 -18Z',BG,G,1.65)
    elif tier==3:
        ring+=star(0,0,29,BG,8,.85,H)+e(0,0,24,N,G,1.05)
    else:
        ring+=star(0,0,38,G,8,.74,O)+e(0,0,28,BG,G,2.6)+e(0,0,24,N,H,.8)
    ring+=g(''.join(g(p('M0 0 L-2 -23 L3 -23Z',a,N),rot=i*22.5) for i in range(16)),o=.14)
    ring+=''.join(g(e(0,-31,1.15,S,O,.6),rot=i*15) for i in range(24))
    # Four enamel ribbons, laurel and a character-colour jewel
    sideleaf=p('M-24 17L-42 20 L-37 24L-41 31 L-19 28Z',b,G,.9)+p('M-31 17L-27 31L-19 26Z',BR,K,.9)
    sideleaf+=fine('M-15 25Q-33 19 -32 -3',G,1.45)
    for i in range(4):
        sideleaf+=g(p('M0 0 Q-11 -5 -8 -10 Q-3 -9 0 0Z M0 0 Q6 -6 1 -11 Q-4 -6 0 0Z',G,O,.85),-31+1.2*i*i,5+6*i,-i*14,.81)
    ring+=sideleaf+g(sideleaf,s=-1,sy=1)
    ring+=p('M-31 18 Q0 30 31 18 L29 28 Q0 42 -29 28Z',b,K,2)+p('M-31 17 Q0 29 31 17 L29 27 Q0 41 -29 27Z',a,G,1.25)
    ring+=fine('M-29 19Q0 30 29 19 M-27 26 Q0 39 27 26',W,.85)
    ring+=p('M-13 28 L0 21 L13 28 L0 41Z',G,O,1)+p('M-8 28 L0 24 L8 28L0 37Z',b,K,.85)+jewel(0,30,4,a)
    ring+=''.join(star(x,28-abs(x)*.17,2.6,b,5,.6) for x in (-23,-15,15,23))
    ring+=''.join(star((i-(tier-1)/2)*10,-30-((tier-1)/2-abs(i-(tier-1)/2)),4 if tier<4 else 5,G,5,.53,O) for i in range(tier))
    ring+=g(scene(key,kind),0,-2,0,1.017)
    return g(ring,45,44)

def focus_key(name,node):
    nm=node.get('member')
    if nm=='shiguang': return 'shiguang_white' if name.endswith('a') else 'shiguang_black'
    if nm=='rock': return 'rock_'+['pink','purple','black'][node['tier']-1]
    if nm in colors: return nm
    return {'end_p1':'v4','end_p2':'yuming','end_i1':'shiguang_black','end_i2':'sanyueyu','end_s1':'ai','end_s2':'yehangxing','end_m1':'quanyu','end_m2':'potianguang','finale_a':'v4j','finale_b':'ai'}[name]


def gestures(key):
    """Individual sleeve, cuff and prop gestures, drawn over the bodice."""
    a,b,c,l,h,z=palette(key)
    def sleeve(shape,cloth=M,hand=None,skin=SK,trim=None):
        return ((p(hand,skin,H,.7) if hand else '')+p(shape,cloth,G,.85)+(fine(trim,PALE,1.5) if trim else ''))
    if key=='v4':
        ledger=g(box(-9,-16,18,32,'#284670',G,.95,1)+box(-6,-14,1,28,G,H,.5)+fine('M-2 -10H6 M-2 -7H4',a,1.2),55,85,-23)
        return ledger+sleeve('M60 73 Q52 76 47 89 Q42 103 59 97 L69 93 L65 86 L56 88 L62 77Z',b,'M64 87L71 83L76 85L72 91L67 92Z',trim='M62 86L64 95 M57 79L52 89')+sleeve('M95 73 Q106 77 110 91 L94 104 L88 96 L100 89L94 83Z',b,'M91 95L84 97 L86 104L92 101Z',trim='M95 95 L99 100 M97 77L104 87')+ribbon(87,109,.6,JADE,H)+fine('M87 112L90 126M89 113L95 124',PALE,.95)
    if key=='yuming':
        left=sleeve('M61 69 Q50 74 45 92 Q45 113 60 116 L65 88 L61 80Z',M,trim='M48 88L59 97 M49 93L58 102')
        neck=g(logo('lute',key),60,103,5,1.94)
        arm=sleeve('M94 71 Q125 113 94 130 Q92 105 72 93 L79 80L93 91Z',M,'M87 82 L75 75 L72 79 L78 88 L85 88Z',trim='M79 84 Q91 94 96 119 M83 85 Q96 97 99 112')
        return left+neck+arm+bud(100,102,.73,l)+p('M41 98Q35 104 38 108L50 113L56 110L54 106Z',W,H,1)
    if key=='v4j':
        arms=sleeve('M64 70 Q58 63 48 78 L41 69 L28 75 Q37 100 48 94 Q62 89 64 70Z',W,'M31 74L21 66L25 63L33 64L40 62L38 74Z',trim='M32 80L44 73')+ribbon(34,72,.61,b)
        arms+=sleeve('M94 70Q100 71 102 88 Q115 107 77 94 L76 78 L92 82Z',W,'M79 83L65 79L66 89L78 92Z')+ribbon(80,91,.58,b)
        return arms+g(logo('mail',key),78,83,1,.56)+p('M95 86L87 83L83 87L87 90L98 93Z',SK,H)
    if key.startswith('shiguang'):
        if key.endswith('white'):
            arms=sleeve('M95 73 Q122 68 130 38L123 33Q112 53 92 63Z',W,'M121 36L122 25L124 28L134 19L133 27L128 37Z')
            arms+=sleeve('M61 67Q43 81 28 77L25 87Q47 94 67 74Z',W,'M27 79L18 76L20 80L11 78L13 84L26 87Z')
            arms+=ribbon(119,46,.63,b)+ribbon(39,84,.64,b)
        else:
            arms=sleeve('M64 68Q57 61 50 79L41 97L51 102L68 77Z',c,'M43 89L44 103L49 105L55 92Z',W)
            arms+=sleeve('M94 69L103 85L112 72L122 75Q105 122 90 81Z',c,'M113 76L111 63L116 68L125 62L119 74Z',W)
            arms+=ribbon(47,90,.58,W)+ribbon(114,77,.65,W)
        return arms+mirror(e(61,70,7,c,G)+p('M68 103L55 122L62 117L67 123Z',b,G,.6))
    if key=='eshifu':
        arms=sleeve('M60 67 Q42 63 32 100 Q40 107 57 108 L66 78Z',c,'M50 96L61 99L71 95L68 88L57 91Z',trim='M51 93L44 105')+sleeve('M95 68 Q106 64 122 90 Q102 117 94 94 L102 85Z',c,'M103 94L88 94L88 88L102 84Z',trim='M104 85L111 98')
        return arms+bud(47,82,.58,W)+bud(110,83,.62,l)+g(logo('steamer',key),80,95,-1,.78)+mirror(p('M55 94L69 100L75 100L73 104L66 104L55 100Z',SK,H,.65))
    if key=='sanyueyu':
        return sleeve('M96 70Q108 70 107 94Q95 106 78 99L79 89L94 89Z',c,'M79 89L73 84L67 83L65 89 L75 97 L80 97Z',trim='M84 91L84 99')+sleeve('M60 68Q53 65 47 74L38 100L50 107L64 82Z',c,'M40 98L37 106L33 114 L38 112L51 103Z',trim='M41 97L54 103')
    if key=='yehangxing':
        return sleeve('M93 68 Q102 69 112 73 L99 50 L105 47 Q142 89 110 88 L91 79Z',K,'M97 54 L92 45L94 38L99 46L103 40L104 51Z',K,'M105 57L110 54')+fine('M106 60L114 69M93 107L103 119',a,2)
    if key=='quanyu':
        return sleeve('M95 67 Q108 68 114 89 L94 105 L87 97L103 88L96 82Z',W,'M92 93 L83 93 L83 98L92 101Z',b)+p('M110 83 L117 91 L96 105 L87 96Z',b,G)+fine('M94 94 L100 101 M104 88 L111 94',G,1.6)+p('M60 66 Q63 61 56 63 L45 76 L58 80 L64 75Z',G,O)
    if key=='potianguang':
        return rod('M104 105L137 89',S,2.65)+e(138,89,4,R,G)+sleeve('M97 68Q112 78 117 97L104 102L90 85Z',c,'M105 96L103 103L108 108L115 104L114 96Z',K,trim='M102 98L117 91')+sleeve('M61 63Q50 69 41 90L50 101L57 92L68 75Z',W,'M46 99L56 106L61 100L56 93Z',K)+bud(51,85,.64,c)
    if key=='sailor':
        return sleeve('M93 68Q98 66 109 78L101 87L92 79Z',W,'M103 79L116 67 L99 45 L84 44 L96 40L103 41 L126 68 L107 87Z',SK,trim='M97 81L104 73')+fine('M99 84L107 76',b,3)
    return ''

def pose(key):
    body=back_hair(key)+costume(key)+head(key)+gestures(key)
    angle={'v4':-3,'yuming':4,'v4j':-6,'shiguang_white':-7,'shiguang_black':3,'sanyueyu':6,'ai':5,'yehangxing':-2,'rock_pink':-3,'rock_black':3,'sailor':5}.get(key,0)
    # Keep the scenic props on the frame. Tilt the characters around their centre.
    return f'<g transform="rotate({angle} 78 103)">{body}</g>'

def procession(key):
    """Large things that break the frame but lie behind the figure."""
    a,b,c,l,h,z=palette(key)
    if key.startswith('shiguang'):
        tail=p('M65 93 C38 117 53 142 16 174 C50 175 56 138 75 126 L93 113 L94 99Z',c,G)+p('M90 95 C126 124 106 164 137 178 Q117 183 105 157 L91 149 Q113 155 88 118Z',b,G,.95)
        return tail+fine('M57 117 Q55 158 23 172 M129 176 Q119 165 118 152',a,2.1)
    if key=='quanyu':
        wave=p('M98 47 L138 18 Q132 40 151 61 L154 98 L143 83 L148 115 L133 98 Q116 101 105 112 L107 84 Q114 63 98 47Z','#642426',G,1.25)
        wave+=p('M102 47L136 24Q134 48 148 60L150 82L141 74L142 99L135 90L132 94Q124 82 123 100L111 104L113 88Q118 60 102 47Z',K,G,.88)
        wave+=g(fine('M-12 -6 H10 M-3 -13 Q-2 5 -10 10 M0 -4 V7 Q3 13 10 6 M4 -10L8 -13 M8 -3L2 2',G,2.35)+fine('M-13 -12 C-22 4 -5 22 11 11',G,1.45),128,57,-28,1.12)
        return wave+rod('M4 122 L146 12',G,3.3)+fine('M4 122L145 12',K,1.7)+star(145,14,6,G)
    if key=='sanyueyu':
        canopy=g(p('M-53 0Q-34 -22 0 -22Q36 -22 54 0Q41 -6 27 0Q14 -8 0 0Q-13 -9 -27 0Q-38 -6 -53 0Z',c,G,1.25)+fine('M-27 0Q-20 -17 0 -22Q20 -16 27 0 M0 -24V0 M-48 -2Q-6 -17 49 -2',W,1.05)+e(0,-23,2,G,O),52,60,-29)
        return canopy+rod('M43 40 L101 159',G,2)+fine('M12 87L12 100',G,1.5)+ribbon(13,97,.45,l)
    if key=='potianguang':
        return g(logo('swords',key),78,100,0,4.2)+g(logo('fire',key),25,148,0,1.16)
    if key.startswith('rock'):
        return rod('M129 59 L134 178 M134 178 L119 190 M134 178 L151 186',S,1.9)+g(logo('mic',key),127,69,54,.74)+p('M9 165 L115 96 L44 150 L112 111 L17 194 L74 130Z',a,G)
    if key=='v4':
        return g(logo('scale',key),122,61,-9,1.3)
    if key=='v4j':
        return g(logo('world',key),30,52,-12,1.04)+g(logo('freighter',key),121,148,-14,.89)
    if key=='yuming':
        return g(logo('world',key),129,96,0,.95)
    if key=='yehangxing':
        return g(logo('rocket',key),120,53,0,1.34)+fine('M104 77 L32 176 M108 73 L53 166 M91 84 L28 182',a,1.2)
    if key=='sailor':
        return g(logo('helm',key),122,63,0,1.32)
    if key=='eshifu':
        return g(logo('wheat',key),120,148,16,1.6)
    if key=='ai':return g(logo('atom',key),128,64,0,1.17)+fine('M8 149L24 149L29 147L31 139L33 158L37 149L42 149L46 126L51 158L59 149L69 149',a,1.65)
    if key=='yuebingchuan':
        return ''.join(g(box(-3,0,7,25,W,b,1.4)+box(-2,0,3,11,b,K),14+i*5,117+sin(i/5)*12,-42,.84) for i in range(12))
    return ''

def props(key):
    a,b,c,l,h,z=palette(key)
    if key.startswith('rock'):
        # Blue-black, angular electric guitar and double-cutaway body.
        guitar=p('M-8 -3 C6 0 11 -15 17 -10 L28 -15 C26 -4 19 -8 19 -1 L25 2 Q17 8 30 12 Q22 17 13 14 C5 12 4 26 -12 19 Q-30 14 -19 4 Z',K,G,1.45)
        guitar+=p('M-16 9 C-10 18 -6 1 1 4 L17 4 L17 9 Q-5 6 -6 16 Q-14 16 -16 9Z',a,G,.8)
        guitar+=box(12,-4,97,7,K,G,.85)+box(-3,-4,8,9,S,O)
        guitar+=p('M107 -4L122 -10L137 -8L119 4L107 3Z',K,G,1.2)
        guitar+=''.join(fine(f'M{i} -4V3',H,.76) for i in range(15,110,5))
        guitar+=''.join(fine(f'M-3 {i} L119 {i}',W,.5) for i in (-2,0,2))
        # Fingertips at the bridge and neck.
        guitar+=g(p('M-7 -32 Q-2 -28 4 -9 L10 -2 Q14 3 7 5 L1 2 L-4 -4 L-11 -15Z',K,G,.9)+fine('M5 -4L8 -1 M0 -3L7 2',W,.9)+fine('M-8 -9L1 -14',a,2.5),3,0)
        guitar+=p('M61 -13 Q67 1 74 1 L85 -3 L85 2Q77 11 68 8L59 0Z',K,G,.93)+fine('M80 -3V2 M77 -2V3 M74 -1V4',W,.92)
        return g(guitar,35,122,-27,.91)
    if key=='quanyu':
        table=box(0,0,49,37,W,G,1.8,2)
        table+=''.join(fine(f'M{x} 3V34',O,.6) for x in range(4,49,5))
        table+=''.join(fine(f'M3 {y}H46',O,.6) for y in range(4,36,5))
        table+=''.join(e(x,y,3.4,t,O,.7) for x,y,t in ((14,14,K),(24,19,W),(24,9,K),(34,14,K),(14,24,W),(34,24,W)))
        return g(table,92,170,-21,1,.86)+p('M26 99Q31 95 36 101L29 109Q22 109 26 99Z',b,G)+fine('M27 101L30 105 M31 100L33 102',W,.7)
    if key=='yuming': return g(logo('chord',key),21,132,13,.81)
    if key=='v4':return g(logo('seal',key),26,145,14,1.13)+g(logo('decree',key),119,164,-28,.82)
    if key=='v4j':return g(logo('mail',key),27,151,-14,1.02)+g(logo('mail',key),120,119,39,.57)
    if key=='shiguang_white':return g(logo('blueprint',key),26,141,-28,1.2)+g(logo('derrick',key),126,149,9,1.16)
    if key=='shiguang_black':return g(logo('gear',key),125,139,0,1.28)+g(logo('caliper',key),29,135,0,1.25)
    if key=='eshifu':return g(logo('train',key),25,148,-16,1.01)
    if key=='sanyueyu':return g(logo('case',key),121,151,13,1.39)+bud(55,38,.64,l)
    if key=='ai':return g(logo('prism',key),27,118,-18,1.16)+star(136,139,11,W)+star(119,151,6,a)
    if key=='yehangxing':return g(logo('radar',key),30,142,0,1.4)+g(logo('key',key),118,151,18,.73)
    if key=='potianguang':return g(logo('drum',key),125,131,8,1.36)
    if key=='sailor':return g(logo('anchor',key),30,143,-18,1.46)+g(logo('book',key),127,160,-21,1.03)
    if key=='yuebingchuan':return g(logo('prism',key),129,118,18,1.28)+star(22,75,11,W,6)
    return ''

def render_cards():
    cards={}
    for key in colors:
        geometry=sky(key)+frame(key)+procession(key)+pose(key)+props(key)
        im=render(key,geometry,156,210)
        output(im,'portraits',key)
        cards[key]=im
    return cards

def render_badges(nodes):
    assert set(nodes)==set(motifs),set(nodes)^set(motifs)
    icons={}
    for name,node in nodes.items():
        key=focus_key(name,node)
        im=render(key,medal(key,motifs[name],node['tier']),90,90)
        output(im,'focuses',name)
        icons[name]=im
    return icons

def render_spirits():
    spirits={}
    for j,(key,kind) in enumerate([('v4','lyre'),('yuming','chord'),('rock_pink','lute'),('v4j','crown')],1):
        title='slot_'+str(j) if j<4 else 'finale'
        a,b,c,l,h,z=palette(key)
        geometry=star(30,28,26,BR,12,.86,K)+e(30,28,24,BG,G,2.3)+e(30,28,20,N,H,.8)+g(logo(kind,key),30,26,0,.91)
        geometry+=p('M7 39 Q30 53 53 39 L50 49 Q30 60 10 49Z',b,G,1.1)
        if j<4: geometry+=''.join(fine(f'M{30+(i-(j-1)/2)*4} 46V52',W,2.35) for i in range(j))
        else:geometry+=star(30,48,8,G,5,.6,O)
        im=render(key,geometry,60,60)
        output(im,'spirits',title)
        spirits[title]=im
    return spirits

def gallery(cards,icons,spirits,nodes):
    names=['V4 公式服','乐鸣东方','V4J 公式服','白拾光','黑拾光','饿师傅','三月雨','AI 公式服','夜航星','摇滚洛 · 粉','摇滚洛 · 紫','摇滚洛 · 黑','权御天下','破天光','水手服','越冰船 · 备选']
    fonts=Path('C:/Windows/Fonts')
    text=ImageFont.truetype(str(fonts/'msyh.ttc'),16)
    label=ImageFont.truetype(str(fonts/'msyh.ttc'),13)
    title=ImageFont.truetype(str(fonts/'msyhbd.ttc'),26)
    deco=ImageFont.truetype(str(fonts/'timesbd.ttf'),14)
    def mat(w,h,sub,heading):
        canvas=Image.new('RGB',(w,h),'#101521')
        d=ImageDraw.Draw(canvas)
        d.rectangle((11,11,w-12,h-12),outline='#786044')
        d.rectangle((16,16,w-17,h-17),outline='#39352f')
        d.text((37,32),heading,font=title,fill='#f4d298')
        d.text((w-38,48),sub,font=deco,fill='#d2ae6f',anchor='rm')
        d.line((36,77,w-36,77),'#805c3e',1)
        return canvas,d
    canvas,draw=mat(846,1174,'01     /     PORTRAITS      156 × 210','声律中枢   ·   立绘图鉴')
    for i,im in enumerate(cards.values()):
        cx,cy=132+i%4*194,97+int(i/4)*262
        canvas.paste(im,(cx-78,cy),im)
        draw.text((cx,cy+230),names[i],anchor='mm',font=text,fill='#f1dfbd')
    canvas.save(OUT.parent/'portraits.png')
    canvas,draw=mat(1210,1184,'02     /     INSIGNIA      90 × 90    +    60 × 60','声律中枢   ·   节点与民族精神')
    for i,(name,im) in enumerate(icons.items()):
        cx,cy=105+i%8*143,96+int(i/8)*135
        canvas.paste(im,(cx-45,cy),im)
        draw.text((cx,cy+104),nodes[name]['title'].split(' · ')[0],anchor='mm',font=label,fill='#f1dfbd')
    draw.line((36,1042,1174,1042),'#805c3e',1)
    for i,im in enumerate(spirits.values()):
        x=189+270*i
        canvas.paste(im,(x-30,1055),im)
        draw.text((x,1136),['核心圈 · 槽位一','核心圈 · 槽位二','核心圈 · 槽位三','声律中枢 · 终章'][i],anchor='mm',font=label,fill='#f1dfbd')
    canvas.save(OUT.parent/'insignia.png')

if __name__=='__main__':
    nodes=json.loads((ROOT/'build/nodes.json').read_text(encoding='utf-8-sig'))
    gallery(render_cards(),render_badges(nodes),render_spirits(),nodes)

