"""Stills met Cycles: python render.py [naam ...] [--breed 1600] [--samples 64]"""
import bpy, sys, os, math, json
from mathutils import Matrix, Vector
D = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(D, '..', 'model'); O = os.path.join(D, '..', 'renders')
a = sys.argv[1:]; opt = lambda k, d: int(a[a.index(k)+1]) if k in a else d
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, 'landschap.blend')); P = json.load(open(os.path.join(M, 'pad.json'))); R, VC = P['R'], P['VC']; S = P['stones']
def at(u, v, h): q = (v-VC)/R; return Vector((u, (R+h)*math.sin(q), (R+h)*math.cos(q)-R))
# naam: camera (u,v,h), doel (u,v,h), brandpunt mm, zonhoogte, zon-azimut
V = {'01_start': ((3.2, -13, 8.6), (-1.5, 30, 1.0), 30, 17, -8), '02_heuvelland': ((2, 62, 7), (6, 104, 4), 28, 20, 12), '03_erasmusbrug': ((9.5, 118, 9), (2, 160, 4), 26, 34, 40),
     '04_kinderdijk': ((3, 212, 6.5), (9, 250, 4.5), 26, 17, 22), '05_stad': ((-3, 262, 9), (0, 306, 4), 24, 20, -20), '06_zeebrug': ((.5, 340, 6), (0, 372, 2.2), 26, 15, 20), '07_wadden': ((0, 392, 7), (6, 436, 3), 28, 14, -10),
     '08_overzicht': ((-230, 150, 225), (0, 225, -75), 26, 42, -60), '09_stapsteen': ((2.6, 60.4, 3.4), (-5.2, 66, .6), 45, 22, 10)}
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = opt('--samples', 64); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x = opt('--breed', 1600); sc.render.resolution_y = int(sc.render.resolution_x*9/16); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.1
w = bpy.data.worlds.new('Lucht'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
g = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeVectorRotate'); mp.rotation_type = 'X_AXIS'; sep = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(g.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs['Z'], rp.inputs['Fac']); nt.links.new(rp.outputs[0], bg.inputs['Color'])
e = rp.color_ramp.elements; L = lambda h: [(lambda x: x/12.92 if x < .04 else ((x+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (0, 2, 4)]+[1]
e[0].position = 0; e[0].color = L('E9B7A0'); e[1].position = .75; e[1].color = L('3E8199')
for p, c in ((.03, 'F6B36A'), (.10, 'F3C9A8'), (.17, 'E2C2BC'), (.3, 'A9C4BC'), (.5, '6FA7AE')): q = e.new(p); q.color = L(c)
bg.inputs['Strength'].default_value = .9
sl = bpy.data.lights.new('Zon', 'SUN'); sl.energy = 4.2; sl.angle = .02; sl.color = (1, .78, .54); so = bpy.data.objects.new('Zonlicht', sl); sc.collection.objects.link(so)
cd = bpy.data.cameras.new('Camera'); co = bpy.data.objects.new('Camera', cd); sc.collection.objects.link(co); sc.camera = co; cd.clip_end = 3000
sun = bpy.data.objects['Zon']
for n, (c, t, f, el, az) in V.items():
    if [x for x in a if x[0] == '0'] and not any(n.startswith(x) for x in a): continue
    k = (c[1]-VC)/R; B = Matrix(((1, 0, 0), (0, math.cos(k), math.sin(k)), (0, -math.sin(k), math.cos(k)))); p, q = at(*c), at(*t); up = B @ Vector((0, 0, 1))
    z = (p-q).normalized(); x = up.cross(z).normalized(); y = z.cross(x); co.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4(); cd.lens = f
    s = B @ Vector((math.sin(math.radians(az))*math.cos(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el))))
    so.rotation_euler = s.to_track_quat('Z', 'Y').to_euler(); mp.inputs['Angle'].default_value = k
    vis = B @ Vector((math.sin(math.radians(az))*.97, math.cos(math.radians(az))*.97, .15)); sun.matrix_world = Matrix.Translation(p+vis*520) @ Matrix.Scale(1.9, 4); sun.visible_shadow = False; sun.visible_diffuse = False
    sc.render.filepath = os.path.join(O, n+'.jpg'); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; bpy.ops.render.render(write_still=True); print('OK', n, flush=True)
