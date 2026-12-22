import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
S,OUT=sys.argv[1:3]; only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
F=ImageFont.truetype(S+'/fonts/dela.ttf',190)
def strip(s,bg,fg):
    b=F.getbbox(s); im=Image.new('RGBA',(b[2]-b[0]+90,b[3]-b[1]+80),bg); ImageDraw.Draw(im).text((45-b[0],40-b[1]),s,font=F,fill=fg); return im.rotate(5,expand=True,resample=Image.BICUBIC)
A=strip('PRESS',(38,34,33,255),(241,226,198,255)); B=strip('START',(241,226,198,255),(255,91,31,255))
FL={2:.6,12:.75,20:.55,22:.6}
def comp(f):
    t=f/30; im=Image.open(f'{S}/out/{f:04d}.png').convert('RGB')
    if t<2:
        for L,t0,x,y in((A,0,60,130),(B,.5,170,345)):
            if t>=t0:
                k=max(0,1-(t-t0)/.13) if t0 else 0; z=1+.5*k*k; l=L.resize((int(L.width*z),int(L.height*z)),Image.BICUBIC) if k else L; im.paste(l,(int(x-(l.width-L.width)/2),int(y-(l.height-L.height)/2)),l)
    a=0
    for c,g in FL.items():
        if 0<=t-c<.2: a=g*(1-(t-c)/.2)**2
    if a>.01: im=Image.blend(im,Image.new('RGB',im.size,(255,246,228)),a)
    return im
if only:
    for f in only: comp(f).save(f'{S}/test/p{f}.png')
    sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',S+'/audio.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','30',OUT],stdin=subprocess.PIPE)
for f in range(900): p.stdin.write(comp(f).tobytes())
p.stdin.close(); sys.exit(p.wait())
