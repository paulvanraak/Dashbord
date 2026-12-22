import bpy,math
from mathutils import Vector
from model import lin
def look(sc,bg='#F1E2C6'):
    r=sc.render; r.engine='CYCLES'; r.resolution_x=1080; r.resolution_y=1920; r.fps=30; r.use_persistent_data=True; r.threads_mode='AUTO'
    c=sc.cycles; c.device='CPU'; c.samples=24; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.adaptive_min_samples=3; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; c.transmission_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3
    try: sc.view_settings.view_transform='Khronos PBR Neutral'
    except Exception as e: print('VT',e)
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; n=w.node_tree; n.nodes.clear(); N=n.nodes.new; L=n.links.new
    out=N('ShaderNodeOutputWorld'); mix=N('ShaderNodeMixShader'); lp=N('ShaderNodeLightPath'); amb=N('ShaderNodeBackground'); cam=N('ShaderNodeBackground'); amb.name='AMB'
    amb.inputs[0].default_value=(1,.95,.9,1); amb.inputs[1].default_value=.45
    tc=N('ShaderNodeTexCoord'); vm=N('ShaderNodeVectorMath'); vm.operation='DISTANCE'; vm.inputs[1].default_value=(.5,.52,0); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.1; mr.inputs[2].default_value=.75; mr.inputs[3].default_value=1.0; mr.inputs[4].default_value=.72
    rgb=N('ShaderNodeRGB'); rgb.name='BG'; rgb.outputs[0].default_value=lin(bg); L(tc.outputs['Window'],vm.inputs[0]); L(vm.outputs['Value'],mr.inputs[0]); L(rgb.outputs[0],cam.inputs[0]); L(mr.outputs[0],cam.inputs[1])
    L(lp.outputs['Is Camera Ray'],mix.inputs[0]); L(amb.outputs[0],mix.inputs[1]); L(cam.outputs[0],mix.inputs[2]); L(mix.outputs[0],out.inputs[0])
    li={}
    def area(n,loc,tgt,sx,sy,p,col):
        d=bpy.data.lights.new(n,'AREA'); d.shape='RECTANGLE'; d.size=sx; d.size_y=sy; d.energy=p; d.color=col; o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; li[n]=o; return o
    area('Key',(-16,-18,16),(0,0,0),12,12,5200,(1,.95,.88)); area('Rim',(18,8,10),(0,0,0),6,22,4200,(1,.9,.8)); area('Fill',(17,-20,-3),(0,0,0),5,18,1300,(.85,.95,1)); area('RimL',(-15,14,0),(0,0,0),6,20,2200,(1,1,1))
    cd=bpy.data.cameras.new('Cam'); co=bpy.data.objects.new('Cam',cd); sc.collection.objects.link(co); sc.camera=co; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_end=500
    return co,li,rgb,amb
def aim(co,loc,tgt,roll=0):
    q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); from mathutils import Quaternion
    co.location=loc; co.rotation_euler=(q@Quaternion((0,0,1),roll)).to_euler()
