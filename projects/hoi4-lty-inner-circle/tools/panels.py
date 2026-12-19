"""Native-size UI painting. Leaders, nameplates and the progression graph use layout.py."""
from layout import *
import sys,math,random
sys.path.insert(0,str(BUILD/'py'))
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
ui=MOD/'gfx/interface/lty/ui'
ui.mkdir(exist_ok=True,parents=True)
rng=random.Random(768)
gold='#c6a462'
def paint(w,h):
    global im,d
    im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
def save(key):
    im.save(ui/(key+'.tga'))
def line(points,color,w=1):d.line(points,fill=color,width=w,joint='curve')
def diamond(x,y,r,color,outline=None):
    d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=color,outline=outline)
def plate(x,y,w,h,hi,lo,border,r=7,noise=5):
    def shape(o):
        return [(x+o+r,y+o),(x+w-1-r-o,y+o),(x+w-1-o,y+o+r),(x+w-1-o,y+h-r-1-o),(x+w-1-r-o,y+h-1-o),(x+r+o,y+h-1-o),(x+o,y+h-r-1-o),(x+o,y+o+r)]
    d.polygon(shape(0),fill='#060708',outline='#080b0d')
    d.polygon(shape(1),fill=border)
    d.polygon(shape(2),fill='#121214')
    mask=Image.new('L',(w,h));ImageDraw.Draw(mask).polygon([(xx-x,yy-y) for xx,yy in shape(3)],255)
    img=Image.new('RGB',(w,h)); pix=img.load()
    for j in range(h):
        f=min(1,j*1.45/h)
        base=tuple(int(a+(b-a)*f) for a,b in zip(hi,lo))
        for i in range(w):
            m=rng.randint(-noise,noise)+(7 if j==3 else 0)
            pix[i,j]=tuple(c+m for c in base)
    im.paste(img,(x,y),mask)
    line(shape(1)[:2],'#f4e0ac' if border==gold else '#9a9487')
def slab(w,h,col='#736453',hi=(55,49,43),lo=(26,25,24)):
    plate(0,0,w,h,hi,lo,col)
def emblem(cx,cy,r):
    for i in range(-8,9):
        h=round(r*(0.25+.65*math.cos(i/3)**2)*(.85+.15*math.cos(i*4)))
        x=cx+i*2
        line([(x,cy-h),(x,cy+h)],'#e3c585' if abs(i)>4 else '#8edafd')
    diamond(cx,cy,5,'#122836',gold)
    diamond(cx,cy,2,'#b1ecff')
def hit_area(key,w,h):
    paint(w,h)
    d.rectangle((0,0,w-1,h-1),fill=(0,0,0,2))
    save(key)
def state_ring(key,col):
    paint(75,75)
    for r in range(34,38):
        d.ellipse((37-r,37-r,37+r,37+r),outline=col+f'{(38-r)*26:02x}')
    d.ellipse((4,4,70,70),fill=col+'22',outline=col)
    save(key+'_ring')
def base():
    paint(1040,720)
    slab(1040,720,'#a58b59',(49,49,48),(23,22,23))
    for y in (34,155,617,708):
        line([(12,y),(1027,y)],'#101116',3);line([(13,y),(1026,y)],'#937b52')
        diamond(520,y,4,'#292623',gold)
    for x in (11,1028):
        line([(x,13),(x,706)],'#74664b')
        for y in (13,34,155,617,706):diamond(x,y,4,'#231c14',gold)
    for x in sx:
        plate(x,36,328,84,(48,58,61),(26,31,34),'#736b57',5,4)
        line([(x+69,40),(x+69,115)],'#806e4d')
    for x in (349,690):
        for y in range(161,516,6):
            d.point((x,y),'#64615a')
    cy=medal_y+45
    for x in cols:
        for r in (43,46):
            d.ellipse((x-r,cy-r,x+r,cy+r),outline='#554f40')
        for side in (-1,1):
            for m in range(9):
                px=x+side*(65+m*6);h=(10-m)*(1+math.sin(m*1.3))
                line([(px,cy-h),(px,cy+h)],'#625540',2)
    for x in [315,725]:
        line([(x-37,17),(x+37,17)],'#94784b')
        diamond(x,17,4,'#121618',gold)
    emblem(42,17,12)
    for x in [36,1004]:
        for y in [icon_center('end_m1')[1],icon_center('finale_a')[1]]:
            for r in [13,16]:
                d.ellipse((x-r,y-r,x+r,y+r),outline='#706044')
            diamond(x,y,7,None,gold)
    for x in (402,638):
        cross(x,icon_center('finale_a')[1])
    save('board')
    for name,w,h in [('slot',328,84),('dismiss',112,25),('tab',250,31),('tab_on',250,31),('close',28,26),('open',58,39)]:
        paint(w,h);on=name in ('tab_on','open')
        slab(w,h,gold if on else '#776c5f',(54,93,113) if on else (65,61,57),(18,47,66) if on else (31,27,27))
        if on:
            line([(10,h-4),(w-11,h-4)],'#66ccff',2)
            if name=='open':emblem(29,18,14)
        if name=='close':
            for a,b in [((9,8),(19,18)),((9,18),(19,8))]:line([a,b],'#e0cd9f',2)
        if name!='slot':save(name)
    for w in [148,216,224,288,170]:
        for key,color,hi,lo in [('locked','#696560',(52,47,46),(25,20,20)),('active','#69cfff',(44,93,119),(14,39,58)),('done',gold,(113,79,38),(54,34,18))]:
            paint(w,plate_height)
            slab(w,plate_height,color,hi,lo)
            for x in (7,w-8):diamond(x,plate_height//2,3,'#28201c',color)
            save(f'{key}_{w}')
    for key,col in [('active','#66ccff'),('done','#e5b75f'),('ready','#91efbe')]:
        state_ring(key,col)
    paint(128*31,8)
    for i in range(31):
        x=i*128
        d.rectangle((x,0,x+127,7),fill='#0f1114',outline='#81735a')
        if i:
            d.rectangle((x+3,2,x+2+4*i,5),fill='#538ba2')
            line([(x+3,2),(x+2+4*i,2)],'#92e6ff')
    save('progress')
    paint(156,210);plate(4,4,148,202,(61,65,62),(27,32,35),'#a18c65')
    for r in [34,42]:d.ellipse((78-r,105-r,78+r,105+r),outline=gold,width=2)
    for a,b in [((78,83),(78,127)),((56,105),(100,105))]:line([a,b],'#b7b3a0',6)
    save('empty')
    hit_area('hit',170,member_bar_y+plate_height-medal_y)
    # Only the unlocked finales are clickable. Other nodes use hover text.
    _,y,w=placement('finale_a')
    hit_area('pick_finale',w,bar_y('finale_a')+plate_height-y)
    # Teal indicates a manual decision. The existing blue and gold stay
    # reserved for the active and completed states.
    paint(288,plate_height)
    slab(288,plate_height,'#80dfb7',(39,105,84),(12,49,41))
    for x in (15,272):diamond(x,plate_height//2,4,'#b8f9d4','#73bb9b')
    save('ready_288')
    paint(17,17)
    diamond(8,8,8,'#151d1e')
    diamond(8,8,7,'#1d5744','#a3ffd5')
    line([(8,4),(8,9)],'#f7efbe',2)
    d.rectangle((8,11,9,12),'#f7efbe')
    save('choice_marker')
def cross(x,y):
    for f in (1,-1):
        d.polygon([(x+3*f,y),(x+11*f,y-7),(x+11*f,y+7)],'#5f9962',outline='#183624')
    d.rectangle((x-2,y-9,x+2,y+3),'#fb5c45',outline='#4c170e')
    d.rectangle((x-2,y+5,x+2,y+9),'#fb5c45',outline='#4c170e')
def wiring(t):
    """Route the graph in the gutters between nameplates and the next row."""
    segments=set()
    joints=set()
    exclusions=[]
    def edge(x,y,xx,yy):
        assert x==xx or y==yy, (t,x,y,xx,yy)
        if x!=xx or y!=yy:
            segments.add((min(x,xx),min(y,yy),max(x,xx),max(y,yy)))
    def exclusive(a,b):
        (left,y),(right,yy)=sorted((icon_center(a),icon_center(b)))
        assert y==yy
        exclusions.append((left,right,y))
    def trunk(starts,ends,top,rail,bottom):
        """One shared horizontal run, with a separate vertical for each port."""
        assert starts and ends and top<rail<bottom
        all_x=starts+ends
        edge(min(all_x),rail,max(all_x),rail)
        for x in starts:edge(x,top,x,rail)
        for x in ends:
            edge(x,rail,x,bottom)
            if min(all_x)<x<max(all_x):joints.add((x,rail))

    for i,n in nodes.items():
        if n['tab']!=t or n['tier']>3:continue
        x,y,_=placement(i)
        k=n['member']
        if n['tier']==1:
            prev=cols[(members[k]['id']-1)%3]
            top=member_bar_y+plate_height
        else:
            p=next(j for j in personal[k] if nodes[j]['tier']==n['tier']-1 and nodes[j]['side'] in ('',n['side']))
            prev=placement(p)[0]
            top=bar_y(p)+plate_height
        if prev==x:
            edge(x,top-2,x,y+9)
        elif choices[k][1]==i:
            # Draw a fork once, centred under the parent plate. Its two legs
            # always reach the same row, irrespective of A/B display order.
            a,b=choices[k][1:]
            trunk([prev],[placement(a)[0],placement(b)[0]],top-2,(top+y)//2,y+9)
            exclusive(a,b)

    left,right=[i for i,n in nodes.items() if n['tab']==t and n['tier']==4]
    lx,ly,_=placement(left)
    rx,ry,_=placement(right)
    last=[i for i,n in nodes.items() if n['tab']==t and n['tier']==3]
    top=bar_y(last[0])+plate_height
    assert ly==ry and all(bar_y(j)+plate_height==top for j in last)
    rail=(top+ly)//2
    def inputs(goal):
        return [placement(j)[0] for j in last if nodes[j]['member'] in owners(goal)
                and (nodes[j]['member']!='yehangxing' or (goal=='end_s2')==(nodes[j]['side']=='a'))]
    a,b=inputs(left),inputs(right)
    if t in (2,4):
        # All shared candidates enter one bus. March Rain has a separate,
        # lower right-angle feed into I2, below the shared line.
        assert set(a)<=set(b)
        exclusive(left,right)
        split=sorted(set(b)-set(a))
        upper=rail-2 if split else rail
        trunk(a,[lx,rx],top-2,upper,ly+10)
        if split:
            trunk(split,[rx],top-2,rail+3,ry+10)
            joints.add((rx,rail+3))
    else:
        # Two ports under Eastern Melody keep the P1 and P2 pools separate.
        shared=set(a)&set(b)
        a=[x-32 if x in shared else x for x in a]
        b=[x+32 if x in shared else x for x in b]
        assert max(a+[lx])<min(b+[rx])
        trunk(a,[lx],top-2,rail,ly+10)
        trunk(b,[rx],top-2,rail,ry+10)
    return segments,joints,exclusions

def web(t):
    paint(1040,720)
    segments,joints,exclusions=wiring(t)
    # Paint all shadows first so subsequent legs never cut a dark notch
    # into the previous line. Rectangles give exact 90-degree joins.
    for color,pad in [('#111417',1),('#7e98ab',0)]:
        for x,y,xx,yy in sorted(segments):
            d.rectangle((x-1-pad,y-1-pad,xx+pad,yy+pad),fill=color)
    for x,y in sorted(joints):diamond(x,y,3,'#b4bbad')
    for left,right,y in exclusions:
        mid=(left+right)//2
        for offset in range(17,(right-left)//2-32,7):
            for x in (mid-offset-1,mid+offset-1):
                d.rectangle((x,y-1,x+2,y),fill='#95a6a6')
        cross(mid,y)
    save('links_'+str(t))
if __name__=='__main__':
    base()
    for t in tabs:web(t)
