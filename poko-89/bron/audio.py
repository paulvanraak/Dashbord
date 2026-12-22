import sys,json,numpy as np
from scipy.io import wavfile; from scipy.signal import butter,sosfilt
S=sys.argv[1]; SR=48000; N=30*SR; E=json.load(open(S+'/events.json')); rng=np.random.default_rng(1)
bus={k:np.zeros((N+SR*3,2)) for k in('mus','drm','sfx')}
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(bus[b])-i); bus[b][i:i+n]+=np.stack([x[:n]*(1-max(0,pan)),x[:n]*(1+min(0,pan))],1)*g
T=lambda d:np.arange(int(d*SR))/SR
def env(n,a,d,r=.02): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)*np.minimum(1,(n/SR-t)/r)
hz=lambda m:440*2**((m-69)/12)
def pulse(f,d,w=.25,vib=0,dec=.3):
    t=T(d); fr=np.broadcast_to(f,t.shape)*(1+vib*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.15)); ph=np.cumsum(fr)/SR; y=sum(np.sin(2*np.pi*k*ph)*np.sin(np.pi*k*w)/k for k in range(1,14))*.6; return y*env(len(t),.003,dec)
def tri(f,d,dec=.6): t=T(d); ph=np.cumsum(np.broadcast_to(f,t.shape))/SR; y=2*np.abs(2*(ph%1)-1)-1; y=np.round(y*7.5)/7.5; return y*env(len(t),.004,dec)
def filt(x,k,f): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def noise(d,dec,k='highpass',f=6000): x=filt(rng.standard_normal(int(d*SR)),k,f); return x*env(len(x),.001,dec)
def kick(): t=T(.28); return np.sin(2*np.pi*np.cumsum(48+130*np.exp(-t/.022))/SR)*env(len(t),.001,.11)
def snare(): return noise(.2,.06,'highpass',1500)*.6+np.sin(2*np.pi*190*T(.2))*env(int(.2*SR),.001,.04)*.6
def sweep(a,b,d,w=.5,dec=1): return pulse(a*(b/a)**(T(d)/d),d,w,0,dec)
def whoosh(d,up=True):
    x=rng.standard_normal(int(d*SR)); t=np.linspace(0,1,len(x)); y=sum(filt(x,'bandpass',[f,f*1.8])*np.exp(-((t-(i+1)/6)/.22)**2) for i,f in enumerate((300,600,1200,2400,4800))); return y*(t**1.5 if up else (1-t)**1.5)
def thunk(): t=T(.3); return np.sin(2*np.pi*np.cumsum(60+90*np.exp(-t/.02))/SR)*env(len(t),.001,.07)+noise(.3,.018,'bandpass',[900,5000])*.7
def click(): return noise(.05,.006,'bandpass',[1800,7000])+np.sin(2*np.pi*1100*T(.05))*env(int(.05*SR),.0005,.008)*.4
# original tune, 120 bpm, D dorian -> F. eighth=.25s
CH={'Dm':(38,(62,65,69,72)),'G':(43,(62,67,71,74)),'Bb':(34,(62,65,70,74)),'C':(36,(64,67,72,76)),'F':(41,(65,69,72,77)),'Am':(33,(64,69,72,76))}
bars=[None,'Dm','Dm','G','C',None,'F','C','Dm','Bb','F','G','C','Bb','F']   # bar i starts at 2i ; bar5=10-12 quiet
LEAD={6:[77,None,76,72,None,69,72,None],7:[79,None,76,72,None,76,79,81],8:[77,None,74,77,None,81,79,77],9:[74,None,77,82,None,81,77,74],10:[84,None,81,77,79,None,81,None],
 11:[83,None,79,86,None,83,79,74],12:[84,None,79,76,79,None,84,86],13:[82,None,86,None,84,82,81,79]}
for b,c in enumerate(bars):
    t0=b*2; 
    if c is None: continue
    root,ch=CH[c]; last=b==14; full=b>=6; 
    if last:
        for m in ch+(ch[0]+12,): add('mus',28,pulse(hz(m),2,.25,.004,.9),.1,(m%3-1)*.4)
        add('mus',28,tri(hz(root),2,1.2),.35)
        for i,m in enumerate((65,69,72,77,81,84,89)): add('mus',28+i*.125,pulse(hz(m),.3,.125,0,.15),.13)
        add('drm',28,kick(),.9); add('drm',28,noise(1.8,.5,'highpass',5000),.18); continue
    for i in range(8):
        if full or b>=2: add('mus',t0+i*.25,tri(hz(root+(12 if i%4==3 else 0)),.24,.25),.36)
        elif i%2==0: add('mus',t0+i*.25,tri(hz(root),.45,.4),.36)
    for i in range(16):
        g=.07 if full else .05+.012*b; add('mus',t0+i*.125,pulse(hz(ch[(i*3)%4]+(12 if i%8>4 else 0)),.12,.125,0,.07),g,.5 if i%2 else -.5)
    if b in LEAD:
        s=LEAD[b]
        for i,m in enumerate(s):
            if m: d=.5 if i<7 and s[i+1] is None else .25; add('mus',t0+i*.25,pulse(hz(m),d,.25,.006,.35),.17); add('mus',t0+i*.25+.1875,pulse(hz(m),d,.25,0,.2),.045,.6)
    for i in range(16):
        q=i/4
        if q%1==0 and (b>=3 or q%2==0): add('drm',t0+i*.125,kick(),.85)
        if q in(1,3) and b>=2: add('drm',t0+i*.125,snare(),.42)
        if i%4==2 or (full and i%2==0): add('drm',t0+i*.125,noise(.06,.015),.16,.2)
    if b in(4,9,12):
        for i in range(8): add('drm',t0+1.5+i*.0625,snare(),.12+.035*i)
# hook hits
for i,m in enumerate((62,69,74,81)): add('mus',i*.5,pulse(hz(m),.45,.25,0,.2),.2); add('mus',i*.5,tri(hz(m-24),.4,.25),.4); add('drm',i*.5,kick(),.9); add('sfx',i*.5,whoosh(.18,False),.35)
# sfx
for n,t in E['land'].items():
    big=n in('pcb','back','front','bezel','cart','handle','batt'); add('sfx',t,thunk() if big else click(),.75 if big else .5); 
    if big: add('sfx',t-.4,whoosh(.4),.4)
for t in E['press']: add('sfx',t-.02,click(),.35)
add('sfx',10,np.sin(2*np.pi*55*T(1.5))*np.minimum(1,T(1.5)/.3)*np.minimum(1,(1.5-T(1.5))/.1),.12)
add('sfx',10.95,click(),1); add('sfx',10.97,thunk(),.5)
for i,m in enumerate((69,74,77,86)): add('sfx',11.5+i*.11,pulse(hz(m),.3 if i<3 else .7,.5,0,.18),.2)   # own boot jingle
add('sfx',11.4,whoosh(.6),.4); add('sfx',12,noise(1.4,.35,'highpass',4000),.25)
import importlib.util; sp=importlib.util.spec_from_file_location('g',S+'/poko/game.py'); g=importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
for t in g.GEMS:
    if t<28: add('sfx',t,pulse(hz(93),.06,.5,0,.05),.055); add('sfx',t+.05,pulse(hz(98),.14,.5,0,.06),.055)
for t in g.DEL:
    if t<28.1: add('sfx',t,sweep(500,1500,.16),.08); 
for i,m in enumerate((72,76,79,84,88,91,96)): add('sfx',20+i*.0625,pulse(hz(m),.25,.5,0,.12),.12)
for t in(4,6,8,14,16,17,18,19,20,22): add('sfx',t-.25,whoosh(.25),.3)
env_d=np.ones(len(bus['mus'])); 
for t in np.arange(12,28,.5): i=int(t*SR); n=int(.16*SR); env_d[i:i+n]=np.minimum(env_d[i:i+n],np.linspace(.55,1,n))
x=bus['mus']*env_d[:,None]*.9+bus['drm']*.7+bus['sfx']*.8; x=x[:N]; x=np.tanh(x*1.5)/1.1; f=int(.6*SR); x[-f:]*=np.linspace(1,0,f)[:,None]
wavfile.write(S+'/audio.wav',SR,(x/np.abs(x).max()*.89*32767).astype(np.int16)); print('rms per 2s',np.round([np.sqrt((x[i*2*SR:(i+1)*2*SR]**2).mean()) for i in range(15)],2))
