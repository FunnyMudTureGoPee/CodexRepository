"""Check the native event bindings and regression guard the removal of the focus reader."""
import json,re
from test_engine import Country,asdict,parse
from engine import BUILD,MOD,nodes,choices
from notice_art import Image, SIZE

def run():
    art={}
    for kind,_,entries in parse(MOD/'interface/lty_complete_event_pictures.gfx'):
        for _,_,sprite in entries:
            d=asdict(sprite)
            art[d['name']]=MOD/d['texturefile']
    used=set()
    totals={'lty_choice':0,'lty_complete':0}
    for family in totals:
        for kind,_,body in parse(MOD/f'events/{family}_events.txt'):
            if kind!='country_event':continue
            meta=asdict(body)
            index=int(meta['id'].split('.')[1])-1
            path=art[meta['picture']]
            used.add(path)
            with Image.open(path) as img:
                assert img.mode=='RGBA' and img.size==SIZE
                if family=='lty_choice':
                    _,a,b=list(choices.values())[index]
                    opts=[asdict(options) for key,_,options in body if key=='option']
                    assert [opt['custom_effect_tooltip'] for opt in opts]==['lty_'+k+'_tt' for k in [a,b]]
                    for k,x in [(a,18),(b,115)]:
                        with Image.open(MOD/f'gfx/interface/lty/focuses/{k}.tga') as source:
                            assert img.crop((x,43,x+90,133)).tobytes()==source.tobytes(),(path,k)
                else:
                    assert path.stem==list(nodes)[index]
                    l,t,r,b=img.getchannel('A').getbbox()
                    assert max(r-l,b-t)>=158 and min(l,t,210-r,176-b)>=4,path
            totals[family]+=1
    assert totals=={'lty_choice':12,'lty_complete':55}
    assert used==set(art.values()) and len(used)==64
    for p in MOD.rglob('*'):
        if not p.is_file():continue
        assert not re.search(r'/details/|/(?:inspect|detail)_',p.as_posix())
        if p.suffix in ('.txt','.gui','.gfx','.yml'):
            assert not re.search(r'\blty_(?:detail|replay|read_)|LtyRead|GFX_lty_detail_|_inspect\b|GFX_report_event_generic_sign_treaty2',
                                 p.read_text(encoding='utf-8-sig')),p
    # Obsolete view state in a loaded save cannot disable the tree or select a finale.
    c=Country()
    c.flags.update({'lty_detail','lty_replay','lty_open'})
    c.vars.update(lty_detail_id=54,lty_t4_count=2)
    c.days(15)
    assert c.v('next_finale')==0
    c.pick_finale('b')
    assert c.v('next_finale')==55 and not c.has('route_finale_a')
    out=BUILD/'event_icons'
    out.mkdir(exist_ok=True)
    (out/'checks.json').write_text(json.dumps(dict(totals,unique_pictures=len(used),legacy_view_ignored=True),indent=2),encoding='utf8')
    print('PASS: all 67 event pictures, A/B order, native tooltips and direct finale selection.')

if __name__=='__main__':run()
