from engine import *
tabs=range(1,5)
sx=[16,356,696]
cols=[180,520,860]
medal_y=156
member_bar_y=239
plate_height=23
def focus_size(i):
    return {4:70,5:72}.get(nodes[i]['tier'],66)
def focus_scale(i):
    # Keep an even footprint in renderers that truncate instead of rounding.
    return ((focus_size(i)*1000+89)//90)/1000
def bar_y(i):
    return placement(i)[1]+focus_size(i)-10
def icon_center(i):
    x,y,_=placement(i)
    return x,y+focus_size(i)//2
def placement(i):
    n=nodes[i]
    if n['tier']==5:return (260 if i=='finale_a' else 780,623,288)
    if n['tier']==4:return (350 if i.endswith('1') else 690,529,224)
    x=cols[(members[n['member']]['id']-1)%3]
    if n['side']:
        # Night Star B leads to the left mandate, A to the right. Mirror only
        # her two columns so each can meet its destination without crossing.
        left='b' if n['member']=='yehangxing' else 'a'
        x+= -84 if n['side']==left else 84
    return x,267+(n['tier']-1)*85,148 if n['side'] else 216
def portraits(k):
    if k=='shiguang':return [(has('route_shiguang_b'),'shiguang_black'),('', 'shiguang_white')]
    if k=='rock':return [(done('rk_t2'),'rock_black'),(done('rk_t1'),'rock_purple'),('','rock_pink')]
    return [('',k)]
def owners(i):return [k for k in members if i in targets(k)]
def working(i):
    if i.startswith('finale'):return nextis('finale',i)
    return OR(*(AND(active(k),nextis(k,i)) for k in owners(i)))
