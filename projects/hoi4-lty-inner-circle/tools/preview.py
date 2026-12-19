"""Render layout proofs from the actual GUI, scripted property bindings and 32-bit sprites."""
from test_engine import *
from layout import ROOT,BUILD,focus_size,placement,bar_y,medal_y,icon_center
import sys
sys.path.insert(0,str(BUILD/'py'))
from PIL import Image,ImageDraw,ImageFont
def dic(seq):return {k.lower():v for k,_,v in seq}
assets={}
for _,_,sps in parse(MOD/'interface/lty_inner_circle.gfx'):
    for _,_,elem in sps:
        e=dic(elem); assets[e['name']]=(MOD/e['texturefile'],int(e['noofframes']))
base=parse(MOD/'interface/lty_inner_circle.gui')[0][2][0][2]
sg=dic(asdict(parse(MOD/'common/scripted_guis/lty_inner_circle_gui.txt')[0][2])['lty_inner_circle_window_controller'])
conditions=asdict(sg['triggers']);props=asdict(sg['properties'])
functions={}
for p in (MOD/'common/scripted_localisation').glob('*.txt'):
    for head,_,items in parse(p):
        functions[asdict(items)['name']]=[asdict(x) for k,_,x in items if k=='text']
def select_key(country,name):
    return next(item['localization_key'] for item in functions[name] if country.test(item.get('trigger',[])))

def check_art():
    """Check all three seat bindings against the active appointment variant."""
    widgets={dic(v)['name']:dic(v) for k,_,v in base if k in ('iconType','buttonType','instantTextBoxType')}
    z={n:i for i,n in enumerate(widgets)}
    def position(name):
        p=dic(widgets[name]['position'])
        return int(p['x']),int(p['y'])
    def sprite(c,name):
        prop=dic(props.get(name,[]))
        return select_key(c,prop['image'][1:-1]) if 'image' in prop else widgets[name]['spritetype']
    variants={'shiguang':[('shiguang_white',()),('shiguang_black',('route_shiguang_b',))],
              'rock':[('rock_pink',()),('rock_purple',('done_rk_t1',)),('rock_black',('done_rk_t1','done_rk_t2'))]}
    checked=set()
    for k,m in members.items():
        prefix=f'lty_member_{k}'
        art,button=prefix+'_art',prefix+'_hire'
        assert z[art]<z[button] and widgets[button]['pdx_tooltip']==prefix+'_tt'
        assert widgets[art]['alwaystransparent']=='yes'
        x,y=position(art)
        hx,hy=position(button)
        assert (x,y)==(hx+40,medal_y)
        with Image.open(assets[widgets[button]['quadtexturesprite']][0]) as hit:
            hw,hh=hit.size
            assert hit.getchannel('A').getextrema()[1]<=3
        for key,flags in variants.get(k,[(k,())]):
            country=Country()
            country.flags.add('lty_open')
            country.vars['lty_tab']=m['tab']
            country.flags.update('lty_'+flag for flag in flags)
            assert country.test(conditions[button+'_visible']) and country.test(conditions[art+'_visible'])
            assert country.test(conditions[button+'_click_enabled'])
            medal=sprite(country,art)
            assert medal=='GFX_lty_medal_'+key
            with Image.open(assets[medal][0]) as im:
                assert im.size==(90,90)
                left,top,right,bottom=im.getchannel('A').getbbox()
            assert hx<=x+left and x+right<=hx+hw and hy<=y+top and y+bottom<=hy+hh, key
            assert y+bottom<=position(prefix+'_label')[1]+2
            for s in (1,2,3):
                slot=f'lty_slot_{s}_id'
                country.vars[slot]=m['id']
                assert not country.test(conditions[button+'_click_enabled'])
                assert sprite(country,f'lty_s{s}_portrait')=='GFX_lty_portrait_'+key
                country.vars[slot]=0
                assert sprite(country,f'lty_s{s}_portrait')=='GFX_lty_ui_empty'
            checked.add(key)
    assert len(checked)==15
    for key in nodes:
        name='lty_node_'+key
        icon=widgets[name+'_icon']
        assert icon['spritetype']=='GFX_lty_focus_'+key
        pixels=90*float(icon['scale'])
        size=focus_size(key)
        assert 65<size<=72 and int(pixels)==round(pixels)==size
        x,y,w=placement(key)
        assert position(name+'_icon')==(x-size//2,y)
        assert position(name+'_title')==(x-w//2+3,bar_y(key)+5)
        for state in ('active','done'):
            assert position(name+'_'+state+'_ring')==(x-37,icon_center(key)[1]-37)
            assert position(name+'_'+state+'_bar')==(x-w//2,bar_y(key))
        assert all(z[f'{name}_{state}_bar']<z[name+'_icon'] for state in ('locked','active','done'))
    print(f'Checked {len(checked)} appointment medals x 3 seats, click areas and {len(nodes)} focus bindings.')

def render(c,t,lang,*,save=True):
    c.vars['lty_tab']=t
    langdir=MOD/'localisation'/lang
    loc={k:v for p in langdir.glob('*.yml') for k,v in re.findall(r'(?m)^ +([\w.]+):0 "(.*)"',p.read_text(encoding='utf-8-sig'))}
    def resolve(v):
        def dec(m):
            f=m[1]
            if f.startswith('?'):return str(round(c.vars[f[1:].split('|')[0]]))
            return resolve(select_key(c,f))
        return re.sub(r'\[([^\]]+)\]',dec,loc.get(v,v)).replace(r'\n','\n')
    out=Image.new('RGBA',(1040,720),'#0c0f12');d=ImageDraw.Draw(out)
    for typ,_,params in base:
        if typ not in ['background','iconType','instantTextBoxType','buttonType']:continue
        g=dic(params);name=g['name'];prop=dic(props.get(name,[]))
        if not c.test(conditions.get(name+'_visible',[])):continue
        pos=dic(g.get('position',[]));x=int(pos.get('x',0));y=int(pos.get('y',0))
        if typ=='instantTextBoxType':
            val=resolve(g['text'])
            val=re.sub('§.','',val)
            w=int(g['maxwidth']);size=int(g['font'][4:6])-2
            font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size)
            if d.textlength(val,font=font)>w:
                print('Too wide',name,lang,val)
                font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',int(size*w/d.textlength(val,font=font)))
            a={'center':'m','right':'r','left':'l'}[g['format']]
            x+=dict(m=w//2,l=0,r=w)[a]
            color='#e2bf7c' if name in ['lty_heading','lty_end_title','lty_fee'] or name.endswith('_member') else '#f4e9d7'
            d.text((x,y+size//2+1),val,fill=color,font=font,anchor=a+'m',stroke_width=1,stroke_fill='#100f0e')
        else:
            key=resolve(prop.get('image',g.get('spritetype',g.get('quadtexturesprite'))))
            p,num=assets[key];im=Image.open(p).convert('RGBA')
            if num>1:
                w=im.width//num
                f=round(c.vars[prop['frame']])-1
                assert 0<=f<num
                im=im.crop((w*f,0,w*(f+1),im.height))
            z=float(g.get('scale',1))
            if z!=1:im=im.resize((round(im.width*z),round(im.height*z)),Image.Resampling.LANCZOS)
            assert x+im.width<=1040 and y+im.height<=720
            out.alpha_composite(im,(x,y))
    dest=ROOT/'docs'/f'GUI-{t}{"-en" if lang=="english" else ""}.png'
    if save:out.convert('RGB').save(dest)
    return out.convert('RGB')
if __name__=='__main__':
    check_art()
    c=Country()
    c.hire('v4');c.hire('sailor');c.hire('rock')
    c.days(70);c.choose('v4','a');c.days(105);c.choose('sailor','b');c.days(53)
    for lang in ['simp_chinese','english']:
        for t in (1,2,3,4):render(c,t,lang)
