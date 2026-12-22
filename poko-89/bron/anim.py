import sys,math,json,time,argparse
ap=argparse.ArgumentParser(); ap.add_argument('S'); ap.add_argument('--frames',default='0:900:1'); ap.add_argument('--res',type=int,default=720); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--out',default='out'); ap.add_argument('--bench',action='store_true'); ap.add_argument('--threads',type=int,default=0)
A=ap.parse_args(); S=A.S; sys.path.insert(0,S+'/poko')
import bpy,os; from mathutils import Vector,Euler
from model import build,lin,COL
from look import look,aim
sc,root,parts,M,fonts=build(S); co,li,bg,amb=look(sc)
sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
mix=lambda a,b,u:tuple(p+(q-p)*u for p,q in zip(a,b))
eo=lambda u:1-(1-max(0,min(1,u)))**3
# part: landing time, travel duration, offset (local), spin
L=dict(pcb=(2.75,.75,(0,0,16),(2.5,3.2,0)),cpu=(3.0,.35,(0,0,12),(0,0,1.5)),ram=(3.25,.35,(0,0,12),(0,0,-1.5)),snd=(3.5,.35,(0,0,12),(0,0,1.5)),caps=(3.75,.35,(0,0,12),(0,0,0)),
 back=(4.5,.5,(0,0,-17),(0,0,.5)),batt=(5.0,.4,(0,-20,-0),(0,0,0)),band=(5.5,.45,(0,0,14),(0,0,-1.2)),
 lcd=(6.5,.5,(0,0,4),(0,0,0)),front=(7.0,.5,(0,0,7),(0,0,0)),dial=(7.25,.75,(0,0,11),(0,0,-4)),btn0=(7.375,.6,(0,0,12),(0,0,0)),btn1=(7.5,.6,(0,0,13),(0,0,0)),btn2=(7.625,.6,(0,0,14),(0,0,0)),start=(7.75,.6,(0,0,13),(0,0,0)),switch=(7.75,.6,(0,0,13),(0,0,0)),
 bezel=(8.5,.45,(0,0,14),(0,.9,0)),handle=(9.0,.4,(0,14,0),(0,0,.6)),cart=(9.5,.4,(0,15,0),(0,1.6,0)))
HOVER={'lcd','front','dial','btn0','btn1','btn2','start','switch'}   # visible from 6.0, floating exploded
PRESS=[(.625,'btn0'),(.75,'btn1'),(.875,'btn2'),(1.75,'start'),(13.75,'start')]+[(16+.25*i,'btn%d'%(i%3)) for i in range(4)]+[(22+.5*i,'btn%d'%((i*2)%3)) for i in range(4)]+[(28,'btn0'),(28.25,'btn1'),(28.5,'btn2')]
def pstate(n,t):
    o=[0,0,0]; r=[0,0,0]; vis=True
    if t>=2:
        T,D,O,R=L[n]
        if t<T:
            u=max(0,(t-(T-D))/D); k=1-u**2.2
            if n=='pcb': k=1-eo(u)
            o=[c*k for c in O]; r=[c*k for c in R]; vis=(t>=T-D) or (n in HOVER and t>=6)
            if n in HOVER and t<T-D: o[2]+=.25*math.sin(t*5+len(n))
        elif t-T<.3: o[2]-=.12*math.sin((t-T)/.3*math.pi)*(1 if O[2]>=0 else -1)*(n not in('batt','back'))
    for p,m in PRESS:
        if m==n and abs(t-p)<.1: o[2]-=.3*math.cos((t-p)/.1*math.pi/2)
    if n=='switch': o[0]+=.76*sm((t-10.9)/.1) if t>=2 else .76
    if n=='dial':
        for a,b,q in((0,.5,1.2),(18,18.4,1.57),(18.5,18.9,-1.57)):
            if a<=t<b: r[2]+=q*sm((t-a)/(b-a))
        if .5<=t<2: r[2]+=1.2
    return o,r,vis
def shake(t,amp=.35):
    x=y=0
    for T in [v[0] for v in L.values()]+[12,20]:
        if 0<=t-T<.35: k=amp*(1-(t-T)/.35)**2*(1.6 if T in(7.0,12,20,9.5) else 1); x+=k*math.sin((t-T)*70); y+=k*math.cos((t-T)*83)
    return x,y
O,CR,TE,CH,YE='orange','cream','teal','char','yellow'
# shots: t0,t1,bg, f(u,t)->(loc,tgt,lens,yaw,pitch,fstop or None)
def s(a,b,la,lb,ta,tb,lens,yaw=(0,0),pitch=(0,0),dof=None,ease=sm): 
    def f(u): v=ease(u); return mix(la,lb,v),mix(ta,tb,v),lens,yaw[0]+(yaw[1]-yaw[0])*v,pitch[0]+(pitch[1]-pitch[0])*v,dof
    return f
SH=[(0,.5,O,s(0,0,(-9,-12,-9),(-5,-9,-7),(-2.3,-1,-3.7),(-2.3,-1,-3.7),52,dof=2.8,ease=eo)),
 (.5,1,TE,s(0,0,(10,-9,-8),(7,-11,-6.5),(2.2,-1,-3.7),(2.2,-1,-3.6),52,dof=2.8,ease=eo)),
 (1,1.5,YE,s(0,0,(-9,-14,7),(-6,-16,5),(0,-1,3.3),(0,-1,3.3),46,dof=4,ease=eo)),
 (1.5,2,O,s(0,0,(0,-38,0),(0,-46,0),(0,0,1),(0,0,1),60,yaw=(.9,0),ease=eo)),
 (2,4,O,s(0,0,(-15,-30,12),(-8,-29,5),(0,0,0),(0,0,0),62,yaw=(-.3,.35),dof=8)),
 (4,6,CR,s(0,0,(-30,-22,9),(-34,-14,5),(0,0,0),(0,0,0),66,yaw=(0,-.1))),
 (6,8,YE,s(0,0,(-46,-30,16),(-26,-38,7),(0,-4,0),(0,-.5,0),68)),
 (8,10,TE,s(0,0,(10,-54,3),(-5,-50,2),(0,0,1),(0,0,1.2),60,yaw=(.35,-.12))),
 (10,11.5,CH,s(0,0,(6.5,-10.5,-4.5),(4.6,-8,-2.6),(2.4,-1,-1.2),(2.75,-1,-1.1),50,dof=3)),
 (11.5,14,O,s(0,0,(0,-44,1),(0,-51,1),(0,0,1.2),(0,0,1.2),60,yaw=(.0,.12),ease=eo)),
 (14,16,CR,s(0,0,(-17,-33,7),(-9,-36,3),(0,0,1),(0,0,1.2),60,yaw=(.1,-.1))),
 (16,17,TE,s(0,0,(9,-10,-9),(6,-12,-8),(2.3,-1,-3.5),(2.3,-1,-3.5),50,dof=3)),
 (17,18,YE,s(0,0,(-11,-15,8),(-8,-17,5),(0,-1,3.2),(0,-1,3.2),50,dof=5)),
 (18,19,O,s(0,0,(-9,-10,-9),(-7,-11,-8),(-2.2,-1,-3.6),(-2.2,-1,-3.6),50,dof=3)),
 (19,20,CR,s(0,0,(2,-24,3.6),(0,-15,3.4),(0,-1,3.3),(0,-1,3.4),58)),
 (20,22,TE,s(0,0,(0,-46,3),(0,-52,1),(0,0,1),(0,0,1),60,yaw=(-.3,2*math.pi-.35))),
 (22,30.1,O,None)]
def hero(t):
    u=eo((t-22)/1.3); d=mix((-20,-36,14),(0,-54,2.5),u); g=sm((t-23)/7); yaw=-.9*(1-u)+.38*math.sin((t-23.3)*.75)*min(1,(t-22)/1.5)
    return (d[0],d[1]+3*g,d[2]),(0,0,-.55),60,yaw,0,None
def shot(t):
    for i,x in enumerate(SH):
        if x[0]-1e-6<=t<x[1]-1e-6: return i,x
def cam(t):
    i,x=shot(t); return hero(t) if x[3] is None else x[3]((t-x[0])/(x[1]-x[0]))
def bgc(t):
    c=shot(t)[1][2]
    if 11.5<=t<12: c=CH
    if 20<=t<22: c=[TE,O,TE,O][int((t-20)*2)]
    if t>=26: c=TE
    return c
# text behind device: string,t0,t1,ny(0 top..1),width frac,colour
TX=[('BUILT',8,10,.15,.86,CR),('TO PLAY',9,10,.85,.9,YE),
 ('POWER',12,14,.135,.9,CR),('ON',12.5,14,.855,.52,CH),
 ('LEVEL',20,22,.135,.9,CR),('UP',20.5,22,.855,.52,YE),
 ('POKO-89',22.5,30,.1,.86,CR),('SMALL BOX.',24,30,.835,.62,CH),('BIG FUN.',26,30,.885,.62,CR)]
tobs=[]
for i,(st,a,b,ny,wf,c) in enumerate(TX):
    cu=bpy.data.curves.new('TX%d'%i,'FONT'); cu.body=st; cu.font=fonts['dela']; cu.align_x='CENTER'; cu.align_y='CENTER'; ob=bpy.data.objects.new('TX%d'%i,cu); sc.collection.objects.link(ob)
    m=bpy.data.materials.new('TX%d'%i); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=lin(COL[c]); nt.links.new(e.outputs[0],o.inputs[0]); cu.materials.append(m)
    for v in('visible_diffuse','visible_glossy','visible_shadow'): setattr(ob,v,False)
    ob.parent=co; bpy.context.view_layer.update(); tobs.append((ob,max(.1,ob.dimensions.x)))
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=8.2,depth=30,location=(0,.3,-7.62-15)); pod=bpy.context.object; bv=pod.modifiers.new('b','BEVEL'); bv.width=.25; bv.segments=5; bpy.ops.object.shade_smooth_by_angle(); pod.data.materials.append(M['orange'])
def bake():
    prev=None; objs=[root,co]+[p[0] for p in parts.values()]+[o for o,_ in tobs]
    for f in range(901):
        t=f/30; loc,tgt,lens,yaw,pitch,dof=cam(min(t,29.99)); sx,sy=shake(t); aim(co,Vector(loc),Vector(tgt)+Vector((sx,0,sy))) if lens>=56 else aim(co,Vector(loc),Vector(tgt)+Vector((sx*.5,0,sy*.5)))
        if prev is not None: co.rotation_euler.make_compatible(prev)
        prev=co.rotation_euler.copy(); co.data.lens=lens; co.data.keyframe_insert('lens',frame=f)
        fl=0 if t>=22 or 10<=t<11.5 else .12*math.sin(t*2.3); root.location=(0,0,fl); root.rotation_euler=(math.pi/2+pitch,0,yaw)
        for n,(e,h) in parts.items():
            o,r,_=pstate(n,t); e.location=h+Vector(o); e.rotation_euler=r
        dist=(Vector(loc)-Vector(tgt)).length+20
        for (ob,w),(st,a,b,ny,wf,c) in zip(tobs,TX):
            if a>=24: dist=30
            else: dist=(Vector(loc)-Vector(tgt)).length+20
            hh=dist*36/lens; ww=hh*9/16; k=eo((t-a)/.17); sc_=ww*wf/w*(.8+.2*k); ob.location=(0,(.5-ny)*hh-(1-k)*hh*.04,-dist); ob.scale=(sc_,sc_*(1.0),sc_)
        for ob in objs:
            for p in('location','rotation_euler')+(('scale',) if ob.name.startswith('TX') else ()): ob.keyframe_insert(p,frame=f)
    cuts={f for f in range(900) if shot(f/30)[0]!=shot(min(29.99,(f+1)/30))[0]}|{int(a*30)-1 for _,a,*_ in TX}|{59}
    for ac in bpy.data.actions:
        for la in ac.layers:
            for sp in la.strips:
                for cb in sp.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation='CONSTANT' if round(k.co.x) in cuts else 'LINEAR'
def scr(f):
    t=f/30
    if t<2: g=int((t+14.6)*30)
    else: g=f
    p=f'{S}/game/{g:04d}.png'; return p if g>=345 else S+'/game/off.png'
BASE={k:v.data.energy for k,v in li.items()}; simg=M['screen'].node_tree.nodes['TEX'].image; B=lambda m:next(x for x in M[m].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def setup(f):
    t=f/30; sc.render.use_motion_blur=t<24; sc.frame_set(f); p=scr(f)
    if simg.filepath!=p: simg.filepath=p; simg.reload()
    on=t<2 or t>=11.45; B('screen').inputs['Emission Strength'].default_value=1.0 if on else .0
    B('led').inputs['Emission Color'].default_value=lin('#FF5B1F'); B('led').inputs['Emission Strength'].default_value=6 if (t<2 or t>=11) else 0
    dim=1
    if 10<=t<11.5: dim=.42
    elif 11.5<=t<12: dim=.12
    for k,o in li.items(): o.data.energy=BASE[k]*(dim if k!='Rim' else max(dim,.3) if t<12 and t>=10 else 1)
    amb.inputs[1].default_value=.45*dim
    c=bgc(t); col=lin(COL[c]); bg.outputs[0].default_value=col
    for n,(e,h) in parts.items():
        v=pstate(n,t)[2]
        for ch in e.children: ch.hide_render=not v
    pod.hide_render=t<22
    for (ob,_),(st,a,b,*r) in zip(tobs,TX): ob.hide_render=not(a-1e-6<=t<b-1e-6)
    d=cam(t); co.data.dof.use_dof=bool(d[5]); 
    if d[5]: co.data.dof.focus_distance=(Vector(d[0])-Vector(d[1])).length-.4; co.data.dof.aperture_fstop=d[5]/22
if __name__=='__main__':
    json.dump(dict(land={k:v[0] for k,v in L.items()},press=[p for p,_ in PRESS]),open(S+'/events.json','w'))
    bake(); r=sc.render; r.resolution_x=A.res; r.resolution_y=A.res*16//9; sc.cycles.samples=A.spp; r.use_motion_blur=True; r.motion_blur_shutter=.4; r.motion_blur_position='START'; r.image_settings.file_format='PNG'; r.image_settings.compression=15
    if A.threads: r.threads_mode='FIXED'; r.threads=A.threads
    os.makedirs(f'{S}/{A.out}',exist_ok=True); a,b,c=map(int,A.frames.split(':'))
    for f in [x for x in range(a,b,c)]:
        p=f'{S}/{A.out}/{f:04d}.png'
        if os.path.exists(p) and not A.bench: continue
        t0=time.time(); setup(f); r.filepath=p[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'.tmp.png',p); print('FR',f,round(time.time()-t0,2),flush=True)
