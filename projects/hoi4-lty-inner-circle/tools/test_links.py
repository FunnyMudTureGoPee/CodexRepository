"""Verify the UI geometry, including the actual TGA line pixels and the T4 routes."""
import json
from panels import wiring,ui,Image
from layout import (BUILD,bar_y,plate_height,placement,icon_center,focus_size,cols,
                    member_bar_y,choices,personal,nodes,members,tabs)
from preview import base,dic

# Test against reachable choices rather than inferring connectivity from the painter.
pools={
    1:[(['v4_t3a','v4_t3b','ym_t3'],['end_p1']),(['ym_t3','vj_t3a','vj_t3b'],['end_p2'])],
    2:[(['sg_t3a','sg_t3b','es_t3'],['end_i1','end_i2']),(['sy_t3'],['end_i2'])],
    3:[(['ai_t3','yh_t3b'],['end_s1']),(['yh_t3a','rk_t3'],['end_s2'])],
    4:[(['qy_t3','pt_t3','sl_t3a','sl_t3b'],['end_m1','end_m2'])],
}

def run():
    widgets={dic(v)['name']:dic(v) for typ,_,v in base if typ in ('iconType','buttonType')}
    for key,size in [('hit',(170,106)),('pick_finale',(288,85))]:
        with Image.open(ui/f'{key}.tga') as image:
            assert image.size==size and image.getchannel('A').getextrema()==(2,2),key
    for state in ('active','done','ready'):
        with Image.open(ui/f'{state}_ring.tga') as image:
            assert image.size==(75,75),state
    results={}
    for t in tabs:
        lines,joints,exclusive=wiring(t)
        assert len(exclusive)=={1:2,2:2,3:1,4:2}[t]
        with Image.open(ui/f'links_{t}.tga') as image:
            assert image.size==(1040,720)
            px=image.load()
            for x,y,xx,yy in lines:
                assert (x==xx) != (y==yy)
                for u in range(x,xx+1):
                    for v in range(y,yy+1):
                        assert px[u,v][3]==255,(t,u,v)
            for a,b,y in exclusive:
                assert px[(a+b)//2,y][:3]==(251,92,69)
                assert any(px[x,y][:3]==(149,166,166) for x in range(a+30,(a+b)//2-10))

        def vertical(x,top,bottom):
            return any(x==u==xx and y<=top and yy>=bottom for u,y,xx,yy in lines)
        def across(x1,x2,top,bottom):
            a,b=sorted((x1,x2))
            return any(y==yy and top<y<bottom and x<=a and b<=xx and
                       vertical(x1,top,y) and vertical(x2,y,bottom)
                       for x,y,xx,yy in lines)

        for k,m in members.items():
            if m['tab']!=t:continue
            for i in personal[k]:
                n=nodes[i]
                x,y,w=placement(i)
                if n['tier']==1:
                    ox=cols[(m['id']-1)%3]
                    top=member_bar_y+plate_height
                else:
                    prev=next(j for j in personal[k] if nodes[j]['tier']==n['tier']-1
                              and nodes[j]['side'] in ('',n['side']))
                    ox=placement(prev)[0]
                    top=bar_y(prev)+plate_height
                # The medal ends at 262. Keep five pixels before T1 and six between tiers.
                assert y-top>=(5 if n['tier']==1 else 6),i
                assert vertical(x,top,y) if ox==x else across(ox,x,top,y),i
                if n['side'] and choices[k][1]==i:
                    a,b=sorted(placement(j)[0] for j in choices[k][1:])
                    assert (a,b,icon_center(i)[1]) in exclusive
        for sources,targets in pools[t]:
            for source in sources:
                for target in targets:
                    x=placement(source)[0]
                    dx,dy,_=placement(target)
                    if source=='ym_t3':x+=-32 if dx<x else 32
                    assert dy-(bar_y(source)+plate_height)>=13,(source,target)
                    assert across(x,dx,bar_y(source)+plate_height,dy),(source,target)
        results[t]=dict(orthogonal_segments=len(lines),exclusive_pairs=len(exclusive))
    assert placement('yh_t3b')[0]<placement('yh_t3a')[0]
    for i in nodes:
        tier=nodes[i]['tier']
        x,y,w=placement(i)
        assert focus_size(i)=={4:70,5:72}.get(tier,66)
        assert bar_y(i)+plate_height <= (708 if tier==5 else 617)
        prefix='lty_node_'+i
        assert prefix+'_inspect' not in widgets
        for suffix in ['_icon','_active_bar','_locked_bar','_done_bar']:
            assert widgets[prefix+suffix]['pdx_tooltip']==prefix+'_tt'
        if tier==5:
            hit=widgets[prefix+'_pick']
            assert hit['quadtexturesprite']=='GFX_lty_ui_pick_finale' and hit['pdx_tooltip']==prefix+'_tt'
            pos=dic(hit['position'])
            assert (int(pos['x']),int(pos['y']))==(x-w//2,y)
    folder=BUILD/'orthogonal'
    folder.mkdir(exist_ok=True)
    (folder/'tests.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
    print('Right-angle connectors and 55 hover targets PASS',results)

if __name__=='__main__':
    run()
