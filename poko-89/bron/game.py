# Comet Post - original mini game, 192x160, 4 colours. Frames 0..899 @30fps
import sys,math,random
from PIL import Image,ImageDraw,ImageFont
S=sys.argv[1]
C=[(38,18,48),(142,44,72),(255,122,47),(255,236,190)]
W,H=192,160
f8=ImageFont.truetype(S+'/fonts/silk.ttf',8); f16=ImageFont.truetype(S+'/fonts/silkb.ttf',16); f24=ImageFont.truetype(S+'/fonts/silkb.ttf',32)
def txt(d,x,y,s,f,c,anchor='mm',o=None):
    d.fontmode='1'
    if o is not None:
        for a in(-1,0,1):
            for b in(-1,0,1,2): d.text((x+a,y+b),s,font=f,fill=C[o],anchor=anchor)
    d.text((x,y),s,font=f,fill=C[c],anchor=anchor)
R=random.Random(4)
stars=[(R.random()*W,R.randrange(14,125),R.choice([.25,.5,1])) for _ in range(46)]
def poko(d,x,y,t,boost=False):
    x=int(x);y=int(y)
    # board
    d.rounded_rectangle((x-13,y+11,x+13,y+14),1,fill=C[2]); d.rectangle((x-9,y+15,x+9,y+15),fill=C[1])
    fl=4+int(t*30)%3*3+(8 if boost else 0)
    d.polygon([(x-14,y+10),(x-14-fl,y+13),(x-14,y+15)],fill=C[3])
    # legs, body, bag
    d.rectangle((x-5,y+7,x-3,y+10),fill=C[3]); d.rectangle((x+3,y+7,x+5,y+10),fill=C[3])
    d.rounded_rectangle((x-13,y-4,x-7,y+5),1,fill=C[1],outline=C[2])
    d.ellipse((x-9,y-9,x+9,y+8),fill=C[3])
    # single visor eye
    d.rounded_rectangle((x-3,y-5,x+8,y+2),3,fill=C[0])
    if int(t*30)%70>3: d.rectangle((x+2,y-3,x+4,y),fill=C[2])
    # sprout antenna
    s=int(round(math.sin(t*14))); d.line((x,y-9,x-1+s,y-14),fill=C[2]); d.rectangle((x-3+s,y-17,x+1+s,y-14),fill=C[2])
    # scarf
    for i in range(5):
        yy=y+5+int(round(math.sin(t*16-i)*1.5)); d.rectangle((x-10-i*3,yy,x-8-i*3,yy+2),fill=C[2] if i%2==0 else C[1])
def gem(d,x,y,t):
    w=[4,3,1,3][int(t*10)%4]; x=int(x);y=int(y); d.polygon([(x,y-5),(x+w,y),(x,y+5),(x-w,y)],fill=C[3],outline=C[2])
def rock(d,x,y,r,seed):
    q=random.Random(seed); p=[(x+math.cos(a*.785)*r*q.uniform(.8,1.1),y+math.sin(a*.785)*r*q.uniform(.8,1.1)) for a in range(8)]
    d.polygon(p,fill=C[1],outline=C[2]); d.ellipse((x-r*.4,y-r*.3,x-r*.05,y+.1*r),fill=C[0]); d.ellipse((x+r*.15,y+r*.2,x+r*.5,y+r*.5),fill=C[0])
def house(d,x,delivered,t):
    x=int(x); d.ellipse((x-24,124,x+24,172),fill=C[1],outline=C[2]); d.rectangle((x-9,108,x+9,126),fill=C[3]); d.polygon([(x-13,108),(x,97),(x+13,108)],fill=C[2]); d.rectangle((x-3,115,x+3,126),fill=C[0])
    d.rectangle((x+15,113,x+16,127),fill=C[3]); d.rectangle((x+12,107,x+20,113),fill=C[2] if delivered else C[3])
SP=62. # px/s
PX=52
# events on beat times
GEMS=[14.5+.25*i for i in range(6)]+[16.5+.25*i for i in range(4)]+[18+.25*i for i in range(6)]+[21+.25*i for i in range(3)]+[23+.25*i for i in range(40)]
DEL=[16,18,20,24,26,28]
ROCKS=[(15.25,30,9),(16.75,104,11),(17.75,34,8),(19.0,100,12),(21.6,30,10),(23.3,104,10),(25.2,32,11),(27.2,100,9),(29.3,36,10)]
def py(t): return 66+26*math.sin((t-14)*1.7)+6*math.sin((t-14)*3.9)
def play(t):
    im=Image.new('RGB',(W,H),C[0]); d=ImageDraw.Draw(im)
    boost=20<=t<22
    for x,y,s in stars:
        xx=(x-(t-12)*s*SP*(3 if boost else 1))%W
        d.rectangle((xx,y,xx+(9*s if boost else 0),y),fill=C[2 if s==1 else 1])
    # ringed planet
    px=int(150-(t-14)*3); d.ellipse((px-19,25,px+19,63),fill=C[1]); d.arc((px-31,36,px+31,53),-20,200,fill=C[2],width=2)
    for k in range(-1,9):
        xx=k*32-((t-12)*SP*.5)%32; d.polygon([(xx-22,H),(xx,136+(k%2)*5),(xx+22,H)],fill=C[1])
    for g in DEL: house(d,PX+(g-t)*SP+16,t>=g,t)
    for g in GEMS:
        if t<g: gem(d,PX+(g-t)*SP*1.6,py(g),t+g) if g-t<2 else None
        elif t-g<.25:
            r=int(3+(t-g)*50); y=py(g)
            for a in range(6): d.rectangle((PX+math.cos(a)*r,y+math.sin(a)*r,PX+math.cos(a)*r+1,y+math.sin(a)*r+1),fill=C[3])
    for i,(g,y,r) in enumerate(ROCKS): rock(d,PX+(g-t)*SP*1.3,y,r,i)
    for g in DEL:
        u=(t-(g-.45))/.45
        if 0<=u<1:
            x=PX+16*u; y=py(g-.45)+(108-py(g-.45))*u*u; d.rectangle((x-4,y-4,x+4,y+4),fill=C[3],outline=C[1]); d.line((x,y-4,x,y+4),fill=C[2])
        if 0<=t-g<.8: txt(d,PX+18,92-(t-g)*18,'+500',f8,3,o=0)
    poko(d,PX,py(t),t,boost)
    score=sum(100 for g in GEMS if g<=t)+sum(500 for g in DEL if g<=t)
    d.rectangle((0,0,W,12),fill=C[2]); txt(d,4,6,f'{score:06d}',f8,0,'lm'); txt(d,W-4,6,'LV '+('2' if t>=20 else '1'),f8,0,'rm'); 
    for i in range(3): d.rectangle((88+i*8,4,92+i*8,8),fill=C[0])
    if 20<=t<22:
        u=min(1,(t-20)/.2); h=int(17*u); d.rectangle((0,78-h,W,78+h),fill=C[3]); d.rectangle((0,78-h,W,80-h),fill=C[2]); d.rectangle((0,76+h,W,78+h),fill=C[2])
        if u==1: txt(d,W//2,77,'LEVEL UP!',f24 if 0 else f16,0 if int((t-20)*4)%2==0 else 1)
    return im
def title(t):
    im=Image.new('RGB',(W,H),C[0]); d=ImageDraw.Draw(im)
    for x,y,s in stars: 
        xx=(x-(t-12)*s*SP)%W; d.point((xx,y),fill=C[2])
    d.ellipse((-20,112,212,260),fill=C[1],outline=C[2])
    txt(d,W//2,40,'COMET',f24,3,o=1); txt(d,W//2,68,'POST',f24,2,o=1)
    poko(d,96,100+2*math.sin(t*5),t)
    if int(t*4)%2==0: txt(d,W//2,143,'PRESS START',f8,3)
    return im
def boot(t):
    im=Image.new('RGB',(W,H),C[3]); d=ImageDraw.Draw(im); u=t-11.5
    if u<.12: im.paste(C[2],(0,0,W,H)); return im
    v=min(1,(u-.12)/.4); 
    for i,c in enumerate((1,2,0)): 
        w=int(W*v); d.rectangle((0,96+i*6,w,99+i*6),fill=C[c])
    y=int(66*min(1,v*1.3)); txt(d,W//2,y,'POKO-89',f24,0)
    return im
def frame(n):
    t=n/30
    if t<11.5: return Image.new('RGB',(W,H),(12,9,12))
    if t<12.5: im=boot(t)
    elif t<14: im=title(t)
    else: im=play(t)
    return im
if __name__=='__main__':
    for n in range(345,900):
        im=frame(n).resize((W*6,H*6),0); d=ImageDraw.Draw(im)
        for x in range(0,W*6,6): d.line((x,0,x,H*6),fill=None) if 0 else None
        # subtle LCD grid
        px=im.load(); g=Image.new('L',(6,6),255); [g.putpixel((i,5),205) or g.putpixel((5,i),205) for i in range(6)]
        G=Image.new('L',im.size); [G.paste(g,(x,y)) for x in range(0,W*6,6) for y in range(0,H*6,6)] if n==345 else None
        if n==345: GG=G
        im=Image.composite(im,Image.new('RGB',im.size,(20,10,24)),GG); im.save(f'{S}/game/{n:04d}.png')
    Image.new('RGB',(W*6,H*6),(12,9,12)).save(S+'/game/off.png')
    sh=Image.new('RGB',(W*2*3,H*2*2))
    for i,t in enumerate((12.2,13.1,14.7,17.7,20.5,24.1)): sh.paste(frame(int(t*30)).resize((W*2,H*2),0),((i%3)*W*2,(i//3)*H*2))
    sh.save(S+'/sheet_game.png')
    # PCB texture
    r=random.Random(9); P=Image.new('RGB',(1200,1800),(9,92,86)); d=ImageDraw.Draw(P)
    for _ in range(150):
        x,y=r.randrange(0,1200,20),r.randrange(0,1800,20); pts=[(x,y)]
        for _ in range(4):
            dx,dy=r.choice([(1,0),(0,1),(1,1),(-1,1),(0,-1)]); l=r.randrange(2,12)*20; x+=dx*l;y+=dy*l; pts.append((x,y))
        d.line(pts,fill=(24,134,122),width=6)
        for q in(pts[0],pts[-1]): d.ellipse((q[0]-10,q[1]-10,q[0]+10,q[1]+10),fill=(226,170,84)); d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),fill=(10,40,40))
    f=ImageFont.truetype(S+'/fonts/silkb.ttf',48); d.text((130,1640),'POKO-89 MAIN V1.0',font=f,fill=(240,235,215)); P.save(S+'/tex/pcb.png')
    L=Image.new('RGB',(900,520),(255,91,31)); d=ImageDraw.Draw(L); D=ImageFont.truetype(S+'/fonts/dela.ttf',150)
    d.rectangle((0,380,900,520),fill=(35,32,31)); d.ellipse((640,40,860,260),fill=(255,182,39)); d.text((40,10),'COMET',font=D,fill=(255,243,220)); d.text((40,175),'POST',font=D,fill=(255,243,220)); d.text((44,420),'POKO CARTRIDGE 01',font=f,fill=(255,243,220)); L.save(S+'/tex/label.png')
