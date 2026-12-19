"""Convert the four 2x2 art sheets into 16 one-to-one TGA resources."""
from spec import *
import sys
sys.path.insert(0,str(BUILD/'py'))
from PIL import Image,ImageDraw,ImageFont
pages=['v4 yuming v4j shiguang_white','shiguang_black eshifu sanyueyu ai','yehangxing rock_pink rock_purple rock_black','quanyu potianguang sailor yuebingchuan']
names='V4 公式服 乐鸣东方 V4J 公式服 白拾光 黑拾光 饿师傅 三月雨 AI 公式服 夜航星 摇滚洛·粉 摇滚洛·紫 摇滚洛·黑 权御天下 破天光 水手服 越冰船'.replace(' 公式服','公式服').split()
dest=BUILD/'painted/portraits'
dest.mkdir(exist_ok=True,parents=True)
sheet=Image.new('RGB',(1000,1424),'#11161b')
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
def seam(p):
    w,h=p.size
    def energy(n):
        pix=p.crop((n,0,n+1,h)).convert('L').histogram()
        return sum(pix[35:]),abs(n-w//2)
    return min(range(w//2-28,w//2+28),key=energy)
for number,keys in enumerate(pages):
    p=Image.open(BUILD/'sheets'/f'sheet_{number}.png').convert('RGB')
    xs=[0,seam(p),p.width];ys=[0,seam(p.transpose(Image.Transpose.TRANSPOSE)),p.height]
    print(number,xs,ys)
    for pos,k in enumerate(keys.split()):
        row,col=divmod(pos,2)
        c=p.crop((xs[col],ys[row],xs[col+1],ys[row+1]))
        c.convert('RGBA').resize((156,210),Image.Resampling.LANCZOS).save(dest/(k+'.tga'))
        x=(pos%4)*250+12;y=number*356+9
        sheet.paste(c.resize((226,304),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+113,y+321),names[4*number+pos],anchor='mm',fill='#ecd8a9',font=font)
sheet.save(ROOT/'docs/CARDS.png')
