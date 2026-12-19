"""Exercise the actual GUI bindings, old save markers, and 140-day finale queue."""
import json
from preview import (ROOT, BUILD, MOD, base, sg, conditions, assets, dic, render, select_key)
from PIL import Image, ImageDraw, ImageFont
from test_engine import Country, N, asdict, parse, effects, events

OUT=BUILD/'manual'
BUTTONS=asdict(sg['effects'])
WIDGETS={dic(item)['name']:dic(item) for tag,_,item in base
         if tag in ('iconType','buttonType','instantTextBoxType')}
TOP=asdict(asdict(parse(MOD/'common/scripted_guis/lty_inner_circle_gui.txt')[0][2])['lty_topbar_window_controller'])
MARKER=asdict(TOP['triggers'])['lty_finale_available_visible']


def press(country,side):
    country.run(BUTTONS['lty_node_finale_'+side+'_pick_click'])


def ready(country,expected):
    assert country.test(MARKER)==expected
    for side in 'ab':
        key='lty_node_finale_'+side
        for suffix in ('_pick_visible','_pick_click_enabled','_ready_ring_visible','_ready_bar_visible'):
            assert country.test(conditions[key+suffix])==expected, (side,suffix)
    assert (select_key(country,'LtyMandateFooter')=='lty_report_choose_finale')==expected


def bounds():
    sequence=list(WIDGETS)
    for side,x in [('a',260),('b',780)]:
        key='lty_node_finale_'+side
        name=key+'_pick'
        w=WIDGETS[name]
        pos=dic(w['position'])
        assert (int(pos['x']),int(pos['y']))==(x-144,623)
        with Image.open(assets[w['quadtexturesprite']][0]) as image:
            assert image.size==(288,85) and image.getchannel('A').getextrema()==(2,2)
            assert int(pos['y'])==int(dic(WIDGETS[key+'_icon']['position'])['y'])
            assert int(pos['y'])+image.height==int(dic(WIDGETS[key+'_ready_bar']['position'])['y'])+23
        assert w['pdx_tooltip']==key+'_tt'
        assert all(sequence.index(name)>sequence.index(key+suffix) for suffix in ('_icon','_title','_ready_bar'))


def simulate():
    bounds()
    for n,ai in [(0,False),(1,False),(2,True)]:
        c=Country(ai=ai)
        c.vars.update(lty_t4_count=n,lty_next_finale=0)
        c.flags.add('lty_open')
        ready(c,False)
        for side in 'ab':press(c,side)
        assert c.v('next_finale')==0
    for count in (2,3,6):
        for chosen,other in (('a','b'),('b','a')):
            c=Country()
            c.pp=0
            c.vars['lty_t4_count']=count
            c.days(365)
            ready(c,True)
            assert c.v('timer_finale')==c.v('prog_finale')==c.v('next_finale')==0
            assert not c.events and not c.dm
            press(c,chosen)  # even a stale direct handler cannot act while closed
            assert c.v('next_finale')==0
            c.pick_finale(chosen)
            ready(c,False)
            assert c.v('next_finale')==N['finale_'+chosen] and c.v('prog_finale')==0
            assert c.pp==0 and not any(c.v(f'slot_{s}_id') for s in (1,2,3))
            assert select_key(c,'LtyStatefinale_'+other)=='lty_state_locked'
            c.days(64)
            press(c,chosen);press(c,other)
            assert c.v('prog_finale')==64
            c.run(BUTTONS['lty_close_click'])
            c.days(75)
            assert c.v('prog_finale')==139 and c.dm==set()
            c.days(1)
            c.flags.add('lty_open')
            press(c,other);c.days(150)
            ready(c,False)
            assert c.dm=={'lty_dm_finale'} and not c.has('done_finale_'+other)
            assert c.events==['lty_complete.'+str(N['finale_'+chosen])]
    # An event already queued by 1.2.0 may expire before or after the first new daily tick.
    for when in (0,1):
        for index in (0,1):
            c=Country()
            c.flags.discard('lty_manual_finales')
            c.flags.update(('lty_wait_choice_finale','lty_ask_finale'))
            c.vars.update(lty_t4_count=2,lty_timer_finale=1)
            c.days(when)
            opt=[v for k,_,v in events['lty_choice.12'] if k=='option'][index]
            c.run(asdict(opt)['hidden_effect'])
            c.days(150)
            ready(c,True)
            assert not c.has('ask_finale') and not c.has('wait_choice_finale')
            assert c.v('next_finale')==c.v('timer_finale')==0 and not c.dm
            c.pick_finale('b')
            c.call('choose_finale_a')
            assert c.v('next_finale')==N['finale_b']
    for side in 'ab':
        c=Country()
        c.flags.discard('lty_manual_finales')
        c.flags.add('lty_route_finale_'+side)
        c.vars.update(lty_t4_count=2,lty_prog_finale=139,lty_total_finale=140,lty_next_finale=N['finale_'+side])
        c.days(1)
        assert c.has('done_finale_'+side) and c.dm=={'lty_dm_finale'}
        ready(c,False)
    assert 'lty_choose_finale_' not in str(effects['lty_daily'])
    for name,body in effects.items():
        if not name.startswith('lty_start_finale_'):
            assert 'lty_start_finale_' not in str(body),name
    return dict(ok=True,unselected_days=365,required_mandates=2,tested_counts=[0,1,2,3,6],
                manual_routes=2,automatic_routes=0,legacy_popup_orders=4,legacy_in_progress=2,days=140)


def proof():
    c=Country()
    c.flags.add('lty_open')
    rows=[]
    def row(label):
        image=render(c,1,'simp_chinese',save=False)
        rows.append((label,image.crop((0,618,1040,720))))
    row('01    完成两项全权前')
    c.vars['lty_t4_count']=2
    c.days(180)
    row('02    解锁后等待 180 日，仍可自由选择')
    c.pick_finale('b')
    c.days(42)
    row('03    点击「众声协奏」后，另一条路线锁定')
    c.days(98)
    row('04    满 140 日，终章永久生效')
    paper=Image.new('RGB',(1080,631),'#141920')
    d=ImageDraw.Draw(paper)
    font=lambda size: ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size)
    d.text((20,15),'声律中枢   /   手动选择终章',font=font(23),fill='#edd2a5')
    d.text((1058,31),'离线排版预览',font=font(15),anchor='rm',fill='#aab8c3')
    for i,(caption,image) in enumerate(rows):
        y=57+i*141
        d.text((22,y),caption,font=font(16),fill='#94e2c1' if i==1 else '#b9c7d2')
        paper.paste(image,(20,y+29))
    paper.save(ROOT/'docs/FINALE.png')


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    result=simulate()
    proof()
    (OUT/'tests.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('Manual finale PASS',result)
