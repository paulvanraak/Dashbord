import bpy,math,random
from mathutils import Vector
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in v)+(1,)
COL=dict(cream='#F1E2C6',orange='#FF5B1F',teal='#0E8C86',char='#262221',yellow='#FFB627',dark='#141112',silver='#C9C6C0',gold='#D9A04A')
def build(S):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; M={}
    def mat(n,c,rough=.38,metal=0,coat=0,emit=0):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
        if emit: b.inputs['Emission Color'].default_value=lin(c); b.inputs['Emission Strength'].default_value=emit
        M[n]=m; return m
    for n,r,me,co in(('cream',.42,0,.15),('orange',.34,0,.3),('teal',.34,0,.3),('char',.4,0,.1),('yellow',.36,0,.2),('dark',.5,0,0),('silver',.28,1,0),('gold',.3,1,0)): mat(n,COL[n],r,me,co)
    mat('glass','#120F12',.07,0,.6); mat('led','#FF5B1F',.3)
    def texmat(n,path,rough,emis=False):
        m=mat(n,'#000000' if emis else '#ffffff',rough); nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.name='TEX'
        nt.links.new(t.outputs[0],b.inputs['Emission Color' if emis else 'Base Color'])
        if emis: b.inputs['Emission Strength'].default_value=1.0
        return m
    texmat('pcb',S+'/tex/pcb.png',.45); texmat('label',S+'/tex/label.png',.4); texmat('screen',S+'/game/0400.png',.12,True)
    root=bpy.data.objects.new('POKO-89',None); sc.collection.objects.link(root)
    parts={}
    def part(n,home=(0,0,0)):
        e=bpy.data.objects.new('P_'+n,None); e.empty_display_size=.3; sc.collection.objects.link(e); e.parent=root; e.location=home; parts[n]=(e,Vector(home)); return e
    def rr(w,h,r,cx=0,cy=0,r2=None):           # rounded rectangle; r2=bottom radius
        r2=r if r2 is None else r2; k=.5523; P=[]
        def c(x,y,R,a):  # corner, two bezier points
            ca,sa=math.cos(a),math.sin(a); p1=(x+R*ca,y+R*sa); p2=(x-R*sa,y+R*ca); t1=(-sa,ca); t2=(-ca,-sa)
            P.append((p1,(p1[0]+k*R*t1[0],p1[1]+k*R*t1[1]),1)); P.append((p2,(p2[0]-k*R*t2[0],p2[1]-k*R*t2[1]),0))
        c(cx+w/2-r,cy+h/2-r,r,0); c(cx-w/2+r,cy+h/2-r,r,math.pi/2); c(cx-w/2+r2,cy-h/2+r2,r2,math.pi); c(cx+w/2-r2,cy-h/2+r2,r2,1.5*math.pi)
        return P
    def circ(r,cx=0,cy=0): return rr(2*r,2*r,r,cx,cy)
    def slab(name,shapes,z0,z1,bev,m,par,res=10,seg=4):
        cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.resolution_u=res
        cu.extrude=max(1e-4,(z1-z0)/2-bev); cu.bevel_depth=bev; cu.bevel_resolution=seg; cu.offset=-bev
        for sh in shapes:
            s=cu.splines.new('BEZIER'); s.bezier_points.add(len(sh)-1); s.use_cyclic_u=True; n=len(sh)
            for i,(p,h,o) in enumerate(sh):
                b=s.bezier_points[i]; b.co=(*p,0); b.handle_left_type=b.handle_right_type='FREE'
                q=sh[(i+1)%n][0]; pr=sh[i-1][0]
                if o: b.handle_right=(*h,0); b.handle_left=(p[0]+(pr[0]-p[0])/3,p[1]+(pr[1]-p[1])/3,0)
                else: b.handle_left=(*h,0); b.handle_right=(p[0]+(q[0]-p[0])/3,p[1]+(q[1]-p[1])/3,0)
        ob=bpy.data.objects.new(name,cu); sc.collection.objects.link(ob); return fin(ob,m,par,(0,0,(z0+z1)/2))
    def fin(ob,m,par,loc,rot=None,smooth=True):
        if ob.type!='MESH':
            dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); n=ob.name; bpy.data.objects.remove(ob); ob=bpy.data.objects.new(n,me); sc.collection.objects.link(ob)
        ob.data.materials.clear(); ob.data.materials.append(M[m]); ob.parent=par; ob.location=loc
        if rot: ob.rotation_euler=rot
        if smooth:
            for p in ob.data.polygons: p.use_smooth=True
            ob.data.set_sharp_from_angle(angle=math.radians(32))
        return ob
    def plane(name,w,h,x,y,z,m,par,rot=None):
        me=bpy.data.meshes.new(name); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
        for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
        ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); return fin(ob,m,par,(x,y,z),rot,False)
    def cyl(name,r,z0,z1,x,y,m,par,bev=.05): return slab(name,[circ(r,x,y)],z0,z1,min(bev,r*.45),m,par)
    fonts={k:bpy.data.fonts.load(f'{S}/fonts/{k}.ttf') for k in('dela','silk')}
    def text(name,s,size,x,y,z,m,par,f='dela',ext=.012,align='CENTER',rot=None):
        cu=bpy.data.curves.new(name,'FONT'); cu.body=s; cu.font=fonts[f]; cu.size=size; cu.extrude=ext; cu.align_x=align; cu.align_y='CENTER'
        ob=bpy.data.objects.new(name,cu); sc.collection.objects.link(ob); return fin(ob,m,par,(x,y,z),rot,False)
    BW,BH=9.6,15.2
    # --- back shell
    b=part('back'); slab('BackShell',[rr(BW,BH,1.7,r2=3.4)],-1.55,-.09,.55,'cream',b,seg=7)
    slab('BackRim',[rr(BW-.5,BH-.5,1.5,r2=3.2)],-.1,-.02,.02,'char',b)
    for i in range(5): slab(f'Grip{i}',[rr(4.6,.22,.11,0,-3.2-i*.5)],-1.62,-1.4,.05,'orange',b)
    # batteries
    c=part('batt')
    for i,x in enumerate((-1.05,1.05)):
        cu=bpy.data.curves.new('Batt','CURVE'); 
        for (r,z0,z1,m) in((.52,-2.1,1.5,'orange'),(.52,1.5,2.0,'char'),(.2,2.0,2.2,'silver')):
            import bmesh; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=r,radius2=r,depth=z1-z0); me=bpy.data.meshes.new('Batt'); bm.to_mesh(me); bm.free()
            o=bpy.data.objects.new(f'Battery{i}',me); sc.collection.objects.link(o); fin(o,m,c,(x,-3.2+(z0+z1)/2*(1 if i else -1),0),(math.radians(90 if i==0 else -90),0,0))
    # seam band
    c=part('band'); slab('SeamBand',[rr(BW+.12,BH+.12,1.76,r2=3.46),rr(BW-.6,BH-.6,1.4,r2=3.1)],-.11,.11,.05,'orange',c)
    # --- PCB
    c=part('pcb'); slab('PCBcore',[rr(8.3,13.4,.8,r2=2.7)],-.06,.05,.01,'teal',c); 
    s=slab('PCBtop',[rr(8.26,13.36,.79,r2=2.69)],.05,.07,.001,'pcb',c)
    uv=s.data.uv_layers.active or s.data.uv_layers.new()
    for l in s.data.loops: v=s.data.vertices[l.vertex_index].co; uv.data[l.index].uv=((v.x+4.2)/8.4,(v.y+6.8)/13.6)
    def chip(n,w,h,x,y,lab):
        e=part(n,(x,y,.07)); slab(n+'_b',[rr(w,h,.06)],.05,.34,.04,'dark',e); k=int(h/.26)
        for i in range(k):
            for sx in(-1,1): slab(n+'_pin',[rr(.26,.1,.02,sx*(w/2+.08),(i-(k-1)/2)*.24)],.0,.1,.02,'silver',e,res=2,seg=1)
        text(n+'_t',lab,.26,0,0,.345,'cream',e,'silk',.002)
    chip('cpu',2.3,2.3,-.9,2.6,'POKO\nCPU'); chip('ram',1.3,1.9,2.2,2.6,'RAM'); chip('snd',1.7,1.0,.2,-.6,'SOUND')
    e=part('caps',(0,0,.07)); rnd=random.Random(3)
    for i,(x,y) in enumerate(((-3.1,4.6),(-2.3,4.6),(3.2,.3),(3.2,-.5),(-3.2,-.4))): cyl('Cap',.27,0,.62,x,y,'orange' if i%2 else 'yellow',e); cyl('CapTop',.2,.62,.64,x,y,'silver',e,.005)
    for i in range(16): slab('Smd',[rr(.3,.16,.03,-3.4+i%8*.95,(5.6 if i<8 else -1.7)+rnd.uniform(-.1,.1))],0,.12,.02,'silver' if i%3 else 'char',e,res=2,seg=1)
    for x,y in((2.3,-2.65),(1.35,-4.3),(3.25,-4.3),(-2.3,-3.7)): cyl('Pad',.45,0,.06,x,y,'gold',e)
    # --- LCD module
    c=part('lcd'); slab('LcdFrame',[rr(7.3,6.2,.25,0,3.05)],.46,.7,.05,'silver',c)
    # --- front shell with real cut-outs
    BT=((2.3,-2.65,'orange'),(1.35,-4.3,'teal'),(3.25,-4.3,'yellow')); DX,DY=-2.3,-3.7
    c=part('front')
    holes=[rr(8.0,6.9,.75,0,3.1),circ(1.72,DX,DY)]+[circ(.8,x,y) for x,y,_ in BT]+[rr(1.7,.62,.31,2.75,-1.15)]+[rr(.2,(.7,.95,1.05,.95,.7)[i],.1,-.9+i*.45,-6.5) for i in range(5)]+[rr(1.3,.5,.25,0,-5.05)]
    slab('FrontShell',[rr(BW,BH,1.7,r2=3.4)]+holes,.09,1.0,.13,'cream',c,seg=5)
    slab('InnerFloor',[rr(BW-.6,BH-.6,1.4,r2=3.1)],.5,.6,.02,'dark',c)
    text('Logo','POKO-89',.62,-2.28,-1.15,1.0,'orange',c)
    for i,m in enumerate(('orange','yellow','teal')): slab('Stripe'+m,[rr(.13,1.5,.065,-3.75+i*.24+ .35,-6.0+.0)],.98,1.012,.01,m,c)
    for (x,y),s in zip(((2.3,-1.68),(.35,-4.3),(4.25,-4.3)),'ABC'): text('Btn'+s,s,.32,x+(.95 if s=='A' else 0),y-(.97 if s=='A' else 0),1.0,'char',c)
    text('StartT','START',.24,0,-5.56,1.0,'char',c,'silk',.006)
    # --- bezel + screen
    c=part('bezel'); slab('BezelGlass',[rr(7.86,6.76,.68,0,3.1)],.72,1.04,.07,'glass',c)
    text('BezelT','COLOR-4 DOT DISPLAY',.24,0,.13,1.04,'cream',c,'silk',.002)
    plane('Screen',6.84,5.7,0,3.4,1.046,'screen',c)
    c2=cyl('LED',.085,1.02,1.09,-3.62,3.4,'led',c,.03)
    # --- controls
    c=part('dial',(DX,DY,.95)); slab('DialRing',[circ(1.6),circ(1.12)],-.35,.33,.12,'orange',c); slab('DialDisc',[circ(1.16)],-.35,.16,.05,'char',c)
    for i in range(4): a=i*math.pi/2; slab('DialDot',[circ(.13,math.cos(a)*.78,math.sin(a)*.78)],.14,.2,.025,'cream',c,res=6)
    slab('DialNub',[circ(.3)],.1,.34,.1,'orange',c)
    for i in range(24): a=i*math.pi/12; slab('Knurl',[rr(.16,.07,.03,1.36*math.cos(a),1.36*math.sin(a))],.31,.36,.02,'char',c,res=2,seg=1) if 0 else cyl('Knurl',.05,.31,.365,1.36*math.cos(a),1.36*math.sin(a),'char',c,.02)
    for i,(x,y,m) in enumerate(BT): e=part(f'btn{i}',(x,y,.95)); slab('Button',[circ(.72)],-.35,.36,.16,m,e,seg=6)
    e=part('start',(0,-5.05,.95)); slab('StartBtn',[rr(1.18,.4,.2)],-.3,.2,.09,'orange',e)
    e=part('switch',(2.4,-1.15,.95)); slab('SwitchKnob',[rr(.86,.5,.24)],-.3,.24,.08,'orange',e)
    for i in(-1,0,1): slab('SwitchRib',[rr(.05,.3,.02,i*.15,0)],.23,.28,.01,'cream',e,res=2,seg=1)
    # --- cartridge (label faces back) & handle
    c=part('cart',(0,7.0,-.72)); slab('Cart',[rr(4.6,3.6,.35,0,0)],-.3,.3,.1,'teal',c); plane('CartLabel',3.6,1.15,0,1.05,.306,'label',c); plane('CartLabelB',3.9,2.25,0,.2,-.306,'label',c,(0,math.pi,0))
    c=part('handle',(0,7.0,-.72)); cu=bpy.data.curves.new('Handle','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.34; cu.bevel_resolution=8; cu.resolution_u=20; cu.use_fill_caps=True
    s=cu.splines.new('BEZIER'); s.bezier_points.add(3)
    for q,(p,l,r) in zip(s.bezier_points,(((-3.1,0,0),(-3.1,-1,0),(-3.1,.6,0)),((-1.9,2.75,0),(-2.9,2.75,0),(-1,2.75,0)),((1.9,2.75,0),(1,2.75,0),(2.9,2.75,0)),((3.1,0,0),(3.1,.6,0),(3.1,-1,0)))): q.co=p; q.handle_left_type=q.handle_right_type='FREE'; q.handle_left=l; q.handle_right=r
    ob=bpy.data.objects.new('Handle',cu); sc.collection.objects.link(ob); fin(ob,'orange',c,(0,0,0))
    for x in(-3.1,3.1): slab('HandleFoot',[rr(1.15,.55,.2,x,.75)],-.5,.5,.12,'char',c)
    root.rotation_euler=(math.pi/2,0,0)
    return sc,root,parts,M,fonts
