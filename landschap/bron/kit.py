"""Kleine modelleerkit bovenop bpy: mesh-builder, materialen, texturen."""
import bpy, bmesh, math, os
import numpy as np
from math import sin, cos, pi, tau
from mathutils import Matrix, Vector

# ---------------------------------------------------------------- kleuren (sRGB, uit de referenties)
HEX = dict(ground='B7C3B2', orange='E8651B', amber='F08A1C', navy='0B2E78', deep='0A2459', blue='0E57A6',
           cyan='22A3CB', sky='7CC8E4', path='E6E1E4', gold='F9AE3E', wall='B3BCAA', white='E6E4E2', water='1C5F86',
           cloud='E4E6EA', slab='7C8C84', lit='FFB347', red='F4511E', sun='FFF3C4')
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c]

TEX = {}
def periodic_noise(n, beta, seed):
    """Naadloos herhaalbare ruis via FFT."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)*n
    k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n)))*k**(-beta)*(k > 1.5)).real
    return a/a.std()
def image(name, arr, outdir, srgb=True):
    from PIL import Image
    p = os.path.join(outdir, name+'.jpg')
    Image.fromarray(np.clip(arr*255, 0, 255).astype('uint8')).save(p, quality=88)
    im = bpy.data.images.load(p); im.name = name
    if not srgb: im.colorspace_settings.name = 'Non-Color'
    im.pack(); return im

def material(name, hexkey, rough=.75, metal=0, tex=None, normal=None, nstr=1, emit=0, blend=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(HEX[hexkey]), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*lin(HEX[hexkey]), 1)
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = tex
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = normal
        q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nstr
        nt.links.new(t.outputs['Color'], q.inputs['Color']); nt.links.new(q.outputs['Normal'], b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(HEX[hexkey]), 1); b.inputs['Emission Strength'].default_value = emit
    m.use_backface_culling = False
    return m

MAT = {}
def make_materials(outdir):
    n = 512
    grain = periodic_noise(n, .1, 1)*.026 + periodic_noise(n, 1.2, 2)*.008
    def felt(key):
        c = np.array([int(HEX[key][i:i+2], 16)/255 for i in (0, 2, 4)])
        return image('vilt_'+key, c*(1+grain[..., None]*1.5)+grain[..., None]*.35, outdir)
    def nrm(h, s):
        dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*s; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*s
        v = np.dstack([-dx, dy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True); return v*.5+.5
    # golven: anisotroop, zachte rimpels
    r = np.random.default_rng(5); f = np.fft.fftfreq(n)*n; kx, ky = np.meshgrid(f, f); k = np.hypot(kx*1.0, ky*.55); k[0, 0] = 1
    w = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n)))*np.exp(-(np.log(k/9)**2)/.9)/k**.6).real; w /= w.std()
    wn = image('water_normaal', nrm(w, 1.6), outdir, False); gn = image('vilt_normaal', nrm(grain/.026, .16), outdir, False)
    for key, nm in (('ground', 'Grond'), ('orange', 'Akker_Oranje'), ('navy', 'Akker_Marine'), ('cyan', 'Akker_Cyaan'), ('path', 'Pad'), ('white', 'Kade')):
        MAT['f_'+key] = material(nm, key, .92, tex=felt(key), normal=gn, nstr=.35)
    for key, nm, ro in (('orange', 'Oranje', .6), ('amber', 'Amber', .6), ('navy', 'Marine', .55), ('deep', 'Diepblauw', .5), ('blue', 'Blauw', .55), ('cyan', 'Cyaan', .6),
                    ('sky', 'Lichtblauw', .6), ('wall', 'Muur', .85), ('white', 'Wit', .8), ('cloud', 'Wolk', 1), ('slab', 'Onderkant', 1), ('red', 'Steen_Oranje', .55)):
        MAT[key] = material(nm, key, ro)
    MAT['gold'] = material('Goud', 'gold', .3, .8)
    MAT['water'] = material('Water', 'water', .07, 0, normal=wn, nstr=.35)
    MAT['lit'] = material('Raam_Licht', 'lit', .5, emit=1.2)
    MAT['sun'] = material('Zon', 'sun', .5, emit=6)

# ---------------------------------------------------------------- mesh-builder
class MB:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.s = []; s.mats = []; s.M = Matrix()
    def mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def add(s, vs, fs, mat, smooth=False):
        o = len(s.v); s.v += [tuple(s.M @ Vector(p)) for p in vs]
        for i, f in enumerate(fs):
            s.f.append([o+j for j in f]); s.m.append(s.mi(mat[i] if isinstance(mat, list) else mat)); s.s.append(smooth)
    class _T:
        def __init__(t, s, M): t.s = s; t.M = M
        def __enter__(t): t.o = t.s.M.copy(); t.s.M = t.s.M @ t.M; return t.s
        def __exit__(t, *a): t.s.M = t.o
    def at(s, x=0, y=0, z=0, rot=0, sc=1): return MB._T(s, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(sc, 4))
    def by(s, M): return MB._T(s, M)
    def box(s, x, y, z, sx, sy, sz, mat):
        a, b = sx/2, sy/2
        s.add([(x+i*a, y+j*b, z+k*sz) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    def loft(s, rings, mat, smooth=False, cap0=True, cap1=True, matfn=None):
        n = len(rings[0]); vs = [p for r in rings for p in r]; fs = []; ms = []
        for i in range(len(rings)-1):
            for j in range(n):
                q = (j+1) % n; fs.append((i*n+j, i*n+q, (i+1)*n+q, (i+1)*n+j)); ms.append(matfn(i, j) if matfn else mat)
        s.add(vs, fs, ms, smooth)
        o = len(s.v)-len(vs)
        for c, i in ((cap0, 0), (cap1, len(rings)-1)):
            if c:
                r = [o+i*n+j for j in range(n)]; s.f.append(r[::-1] if i == 0 else r); s.m.append(s.mi(matfn(0 if i == 0 else i-1, 0) if matfn else mat)); s.s.append(False)
    def cyl(s, x, y, z, h, r0, r1, n, mat, smooth=True, ph=0):
        s.loft([[(x+r*cos(ph+tau*j/n), y+r*sin(ph+tau*j/n), zz) for j in range(n)] for r, zz in ((r0, z), (max(r1, .001), z+h))], mat, smooth)
    def turn(s, prof, n, mat, smooth=True, ph=0, x=0, y=0, matfn=None):
        s.loft([[(x+max(r, .001)*cos(ph+tau*j/n), y+max(r, .001)*sin(ph+tau*j/n), z) for j in range(n)] for r, z in prof], mat, smooth, matfn=matfn)
    def beam(s, p, q, w, h, mat, n=4, up=(0, 0, 1)):
        p, q = Vector(p), Vector(q); d = (q-p).normalized(); u = Vector(up)
        if abs(d.dot(u)) > .98: u = Vector((0, 1, 0))
        a = d.cross(u).normalized(); b = a.cross(d)
        if n == 4: o = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
        else: o = [(w/2*cos(tau*i/n), h/2*sin(tau*i/n)) for i in range(n)]
        s.loft([[tuple(c+a*x+b*y) for x, y in o] for c in (p, q)], mat, n > 4)
    def tube(s, pts, r, mat, n=6):
        for a, b in zip(pts, pts[1:]): s.beam(a, b, 2*r, 2*r, mat, n)
    def poly(s, pts, y0, y1, mat):
        """Extrudeer 2D-vorm (x,z) langs y."""
        s.loft([[(x, y, z) for x, z in pts] for y in (y0, y1)], mat)
    def gable(s, x, y, z, w, d, h, rh, wall, roof, o=.35, t=.28, rot=0):
        """Huis met zadeldak; nok langs y."""
        with s.at(x, y, z, rot):
            s.poly([(-w/2, 0), (w/2, 0), (w/2, h), (0, h+rh), (-w/2, h)], -d/2, d/2, wall)
            k = rh/(w/2)
            s.poly([(-w/2-o, h-o*k), (0, h+rh), (w/2+o, h-o*k), (w/2+o, h-o*k+t*1.3), (0, h+rh+t*1.3), (-w/2-o, h-o*k+t*1.3)], -d/2-o, d/2+o, roof)
    def hip(s, x, y, z, w, d, h, ridge, roof, o=.5, t=.2, rot=0):
        with s.at(x, y, z, rot):
            a, b = w/2+o, d/2+o
            r = lambda a, b, z: [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
            s.loft([r(a, b, -t), r(a, b, 0), r(.08, ridge/2, h)], roof)
    def win(s, x, y, z, w, h, side, frame='orange', pane='deep', shutter=None, arch=False, bars=True, t=.09):
        """Raam op een muur. side: 'f'(-y) 'b'(+y) 'l'(-x) 'r'(+x); (x,y) = middelpunt op de muur, z = onderkant."""
        R = dict(f=0, r=pi/2, b=pi, l=-pi/2)[side]
        def shp(w, h, g=0):
            if not arch: return [(-w/2, -g), (w/2, -g), (w/2, h), (-w/2, h)]
            hh = h-w*.75; c = [(-w/2, -g), (w/2, -g), (w/2, hh)]
            for i in range(1, 4): a = i/4*pi/3; c.append((-w/2+w*cos(a), hh+w*sin(a)*.86))
            c.append((0, hh+w*.75))
            for i in (3, 2, 1): a = i/4*pi/3; c.append((w/2-w*cos(a), hh+w*sin(a)*.86))
            return c+[(-w/2, hh)]
        with s.at(x, y, z, R):
            s.poly(shp(w+.2, h+.1, .1), -t, .05, frame); s.poly(shp(w, h), -t-.03, -t+.02, pane)
            if bars and not arch:
                s.box(0, -t-.04, 0, .06, .05, h, frame); s.box(0, -t-.04, h*.55, w, .05, .06, frame)
            if shutter:
                for k in (-1, 1): s.box(k*(w*.75+.12), -.06, -.05, w*.5, .1, h+.1, shutter)
    def row(s, side, c, span, n, z, w, h, **k):
        """n ramen verdeeld over een muur; c=(x,y) muurmidden."""
        for i in range(n):
            q = ((i+.5)/n-.5)*span
            s.win(c[0]+(q if side in 'fb' else 0), c[1]+(q if side in 'lr' else 0), z, w, h, side, **k)
    def mesh(s, name, uv=None, bevel=0):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); 
        for m in s.mats: me.materials.append(MAT[m])
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.s)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6], offset=bevel, segments=1, affect='EDGES')
        bm.to_mesh(me); bm.free(); me.update(); return me

def blobmesh(name, spheres, mat, voxel=.2, tris=1400, extra=None, smooth_it=6, squash=None):
    """Versmelt bollen tot één zachte klei-vorm (boomkruinen, wolken)."""
    bm = bmesh.new()
    for x, y, z, rx, ry, rz in spheres:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((rx, ry, rz, 1)))
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
    if squash is not None:
        for v in me.vertices:
            if v.co.z < squash: v.co.z = squash+(v.co.z-squash)*.12
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    q = o.modifiers.new('s', 'SMOOTH'); q.iterations = smooth_it; q.factor = .5
    dg = bpy.context.evaluated_depsgraph_get(); n = len(o.evaluated_get(dg).to_mesh().polygons)*2
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris/max(n, 1))
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    mb = MB(); mb.add([tuple(v.co) for v in m2.vertices], [tuple(p.vertices) for p in m2.polygons], mat, True)
    if extra: extra(mb)
    return mb.mesh(name)
