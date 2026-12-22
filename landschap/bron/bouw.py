"""Bouwt het complete landschap: python bouw.py  ->  ../model/landschap.{blend,glb}
Alles wordt ontworpen in vlakke coördinaten (u=rechts, v=vooruit, h=omhoog) en daarna om een cilinder gebogen."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import assets as A, random
import shapely, shapely.geometry as sg, shapely.ops as so, shapely.affinity as sa
import triangle as tri
from scipy.interpolate import PchipInterpolator
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model')); os.makedirs(OUT, exist_ok=True)
TX = os.path.join(OUT, 'texturen'); os.makedirs(TX, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rnd = random.Random(1726); T0 = time.time()
def log(*a): print(f'[{time.time()-T0:5.1f}s]', *a, flush=True)
make_materials(TX)

R, VC, W, V0, V1 = 230., 220., 92., -42., 512.
WL, PT = -.72, .55; N_STONES = 140
def bend(p):
    p = np.asarray(p, float); a = (p[:, 1]-VC)/R; r = R+p[:, 2]
    return np.column_stack([p[:, 0], r*np.sin(a), r*np.cos(a)-R])
def frame(u, v, h, rot=0, sc=1):
    a = (v-VC)/R; o = bend([(u, v, h)])[0]
    B = Matrix(((1, 0, 0, o[0]), (0, cos(a), sin(a), o[1]), (0, -sin(a), cos(a), o[2]), (0, 0, 0, 1)))
    S = Matrix.Diagonal((*((sc,)*3 if not isinstance(sc, tuple) else sc), 1))
    return B @ Matrix.Rotation(rot, 4, 'Z') @ S

# ---------------------------------------------------------------- hiërarchie
ROOT = bpy.data.objects.new('Nederland_Landschap', None); bpy.context.scene.collection.objects.link(ROOT)
GR = {}
def group(n):
    if n not in GR:
        c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
        e = bpy.data.objects.new(n, None); c.objects.link(e); e.parent = ROOT; GR[n] = (c, e)
    return GR[n]
def obj(name, me, grp, M=None, parent=None):
    c, e = group(grp); o = bpy.data.objects.new(name, me); c.objects.link(o); o.parent = parent or e
    if M is not None: o.matrix_local = M
    return o
CNT = {}
def put(me, grp, u, v, h=0, rot=0, sc=1, name=None):
    b = name or me.name[3:]; CNT[b] = CNT.get(b, 0)+1; return obj(f'{b}_{CNT[b]:02d}' if not name else name, me, grp, frame(u, v, h, rot, sc))

# ---------------------------------------------------------------- tracé van het pad
CP = [(-6, 0), (0, 0), (20, 1), (36, 4), (52, 2), (68, -8), (84, -12), (100, -6), (116, 3), (130, 6), (140, 6), (172, 6), (178, 6), (188, 1), (193, 0), (207, 0), (213, -1),
      (228, 5), (242, 9), (258, 3), (274, -7), (290, -9), (306, 0), (322, 6), (338, 3), (347, 0), (388, 0), (398, 4), (410, 9), (424, 6), (436, 0), (446, 0)]
fu = PchipInterpolator(*zip(*CP)); END = 440.
vv = np.linspace(0, END, 8001); uu = fu(vv); ss = np.concatenate([[0], np.cumsum(np.hypot(np.diff(vv), np.diff(uu)))])
line = sg.LineString(np.column_stack([uu, vv])[::20])
SV = np.interp(np.linspace(0, ss[-1], N_STONES), ss, vv); SPACING = ss[-1]/(N_STONES-1)
BR = dict(erasmus=(136., 172.), boog=(194., 207.), zee=(349., 386.))
log('padlengte', round(ss[-1], 1), 'steenafstand', round(SPACING, 2))
smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))

# ---------------------------------------------------------------- water
def spline(pts, n=200):
    p = np.array(pts, float); t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); q = np.linspace(0, t[-1], n)
    from scipy.interpolate import CubicSpline
    return np.column_stack([CubicSpline(t, p[:, 0])(q), CubicSpline(t, p[:, 1])(q)])
def river(pts, w, seed=0, var=.28):
    p = spline(pts); r = random.Random(seed); f = [r.uniform(0, 6) for _ in range(3)]; L = np.arange(len(p))
    ww = w/2*(1+var*np.sin(L*.11+f[0])+var*.6*np.sin(L*.23+f[1]))
    g = so.unary_union([sg.LineString([p[i], p[i+1]]).buffer(ww[i]) for i in range(len(p)-1)]); return g.buffer(2).buffer(-4).buffer(2)
def blob(u, v, ru, rv, seed=0, k=.16, rot=0):
    r = random.Random(seed); f = [r.uniform(0, 6) for _ in range(3)]; t = np.linspace(0, tau, 72, endpoint=False)
    q = 1+k*np.sin(2*t+f[0])+k*.7*np.sin(3*t+f[1])+k*.3*np.sin(5*t+f[2])
    return sa.rotate(sg.Polygon(np.column_stack([u+ru*q*np.cos(t), v+rv*q*np.sin(t)])), rot)
world = sg.box(-W, V0, W, V1)
island = so.unary_union([blob(-14, 406, 50, 20, 4, .1), blob(24, 404, 32, 15, 9, .14), blob(4, 392, 12, 10, 2, .1), blob(8, 443, 25, 13.5, 6, .1), sg.box(-2, 418, 10, 434)]).buffer(3).buffer(-6).buffer(3)
islet = [blob(-58, 452, 11, 6, 3), blob(56, 366, 13, 7, 5)]
coast = sg.LineString(spline([(-110, 354), (-70, 344), (-40, 352), (-12, 350), (0, 349), (14, 351), (40, 343), (70, 352), (110, 346)]))
sea = sg.Polygon(list(coast.coords)+[(110, 540), (-110, 540)]).difference(so.unary_union([island]+islet))
quay_l = so.unary_union([sg.box(-86, 118, -26, 139), sg.box(-86, 136, -70, 158), sg.box(-56, 136, -43, 158)])
waters = [
    river([(-110, 34), (-60, 26), (-30, 31), (0, 28), (28, 33), (60, 24), (110, 32)], 10, 1), blob(16, 74, 9, 5, 1),
    blob(-34, 88, 8, 5, 2), river([(-110, 112), (-70, 106), (-34, 113), (-22, 124), (-20, 150)], 7, 3, .2),
    river([(-110, 152), (-60, 150), (-20, 155), (6, 154), (36, 152), (66, 158), (110, 150)], 25, 4, .12),
    river([(-110, 206), (-66, 196), (-34, 203), (0, 200.5), (30, 197), (62, 206), (110, 198)], 8.6, 5, .15), river([(52, 160), (58, 180), (54, 204)], 6, 9, .2),
    blob(-10, 226, 11, 6.5, 11), blob(9, 240, 10, 7.5, 12, .1), blob(-13, 243, 8, 6, 13), blob(-28, 234, 7, 5, 14), blob(24, 222, 9, 4.5, 15), blob(-6, 257, 6.5, 4.5, 16), blob(18, 258, 6, 4, 17),
    river([(-110, 262), (-70, 268), (-48, 262), (-36, 268), (-62, 300), (-110, 312)], 7, 7, .15),
    river([(48, 262), (60, 280), (56, 306), (80, 318), (110, 312)], 7, 8, .15), blob(26, 340, 9, 5, 19), sea]
erb = so.unary_union(waters).difference(quay_l.buffer(.01))
# bruggenhoofden: genoeg land bij begin/eind van iedere brug
for v, r in ((134, 5), (174, 5), (192.5, 3.6), (208.5, 3.6), (347, 5), (388, 5), (440, 7.5), (0, 8)): erb = erb.difference(sg.Point(float(fu(v)), v).buffer(r))
water = erb.intersection(world).buffer(-1.2).buffer(2.2).buffer(-1).intersection(world)
shore = so.unary_union([g.exterior for g in shapely.get_parts(water)]+[sg.LineString(i) for g in shapely.get_parts(water) for i in g.interiors]).difference(world.boundary.buffer(.3))

# ---------------------------------------------------------------- vaste plekken (u, v, straal of breedte/diepte)
RAIL_V = float((SV[np.argmin(abs(SV-326))]+SV[np.argmin(abs(SV-326))+1])/2)
rail_c = spline([(-110, RAIL_V-13), (-60, RAIL_V-7), (-22, RAIL_V), (0, RAIL_V), (14, RAIL_V), (34, RAIL_V+2), (66, RAIL_V+8), (110, RAIL_V+4)], 300)
rail = sg.LineString(rail_c)
PL = dict(kerk=(-22, 52, 15), kath=(24, 104, 19), boer1=(27, 60, 11), boer2=(-40, 74, 12), boer3=(-32, 100, 9), haven=(-56, 136, 0), boer4=(34, 182, 11), dorp1=(-34, 180, 0), molens=(33, 243, 0),
          boer5=(-40, 252, 0), stad=(-33, 291, 21), dom=(33, 288, 17), paleis=(-40, 331, 0), boer6=(42, 340, 0), boer7=(-27, 404, 13), vuur=(15, 443, 6))
plots = so.unary_union([sg.Point(u, v).buffer(r) for u, v, r in PL.values() if r]+[quay_l.buffer(2), sa.rotate(sg.box(-61, 334, -21, 347), -4).buffer(1)])
mill_field = blob(35, 243, 9.5, 26, 21, .07, 8)
flat = shapely.STRtree([line.buffer(3), plots, rail.buffer(3)])
def und(p):
    u, v = p[:, 0], p[:, 1]
    h = .55*np.sin(u*.09+1)*np.cos(v*.07)+.35*np.sin(u*.19-v*.13)+.35
    hill = smooth(26, 62, abs(u))*(1-smooth(58, 118, v))*4.2+smooth(8, 22, abs(u))*(1-smooth(12, 24, v))*2.4
    dune = smooth(14, 40, abs(u))*smooth(386, 400, v)*1.4
    pt = shapely.points(p); d = np.full(len(p), 1e9)
    for g, r in ((line, 3.), (rail, 3.)): d = np.minimum(d, shapely.distance(g, pt)-r)
    d2 = shapely.distance(plots, pt); return h*smooth(0, 14, d)*smooth(0, 7, d2)+(hill+dune)*smooth(2, 18, d)*smooth(0, 9, d2)
def seg_tree(geom):
    s = []
    for g in shapely.get_parts(geom):
        c = np.array(g.coords); s += [sg.LineString(x) for x in np.stack([c[:-1], c[1:]], 1)]
    return shapely.STRtree(s)
def dist(tree, p):
    if not len(p): return np.zeros(0)
    i, d = tree.query_nearest(shapely.points(p), return_distance=True, all_matches=False); o = np.zeros(len(p)); o[i[0]] = d; return o
SHT = seg_tree(shore)
def ground(p):
    """Hoogte van het maaiveld, met afgeronde oevers."""
    p = np.asarray(p, float); d = dist(SHT, p); t = np.clip(d/2.4, 0, 1); b = np.sqrt(1-(1-t)**2)
    return -1.25*(1-b)+und(p)*b

# ---------------------------------------------------------------- vlakvulling
def ring_pts(r, step):
    c = np.array(r.coords)[:-1]; L = r.length; n = max(6, int(L/step)); return np.array([r.interpolate(i/n, normalized=True).coords[0] for i in range(n)])
def resample(poly, step): return sg.Polygon(ring_pts(poly.exterior, step), [ring_pts(i, step) for i in poly.interiors if i.length > 3*step])
def surface(poly, insets, grid, step):
    """Nette driehoeksvulling van een polygoon met ringen langs de rand. Geeft (punten, driehoeken, randlussen)."""
    P, S, H, loops = [], [], [], []; n = 0
    def ring(q, keep):
        nonlocal n
        q = np.asarray(q); P.append(q); i = np.arange(len(q)); S.append(np.column_stack([i, np.roll(i, -1)])+n); 
        if keep: loops.append(i+n)
        n += len(q)
    for g in shapely.get_parts(poly):
        if g.area < .5: continue
        ring(ring_pts(g.exterior, step), True)
        for i in g.interiors:
            if i.length > 3*step: ring(ring_pts(i, step), True); H.append(sg.Polygon(i).representative_point().coords[0])
        for d in insets:
            for q in shapely.get_parts(g.buffer(-d, quad_segs=6)):
                if q.is_empty or q.area < .4: continue
                for r in [q.exterior, *q.interiors]:
                    if r.length > 3*step: ring(ring_pts(r, step*(1 if d < 1.2 else 1.6)), False)
    x0, y0, x1, y1 = poly.bounds; ys = np.arange(y0, y1, grid*.866); G = np.concatenate([np.column_stack([np.arange(x0+(j % 2)*grid/2, x1, grid), np.full(len(np.arange(x0+(j % 2)*grid/2, x1, grid)), y)]) for j, y in enumerate(ys)]) if len(ys) else np.zeros((0, 2))
    inner = poly.buffer(-(insets[-1] if insets else 0)-grid*.5); shapely.prepare(inner)
    if len(G): G = G[shapely.contains_xy(inner, G[:, 0], G[:, 1])]; P.append(G)
    d = dict(vertices=np.concatenate(P), segments=np.concatenate(S))
    if H: d['holes'] = np.array(H)
    t = tri.triangulate(d, 'p'); V = t['vertices']; F = t['triangles']
    c = V[F].mean(1); q = poly.buffer(.02); shapely.prepare(q); F = F[shapely.contains_xy(q, c[:, 0], c[:, 1])]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0])
    F[ar < 0] = F[ar < 0][:, ::-1]; return V, F[abs(ar) > 1e-7], loops
def flatmesh(name, V, h, F, mat, loops=None, wall=None, uvs=3.6, split=False):
    """Gebogen mesh uit vlakke driehoeken; optioneel met opstaande rand tot hoogte `wall`."""
    P = np.column_stack([V, h]); faces = [tuple(f) for f in F.tolist()]; uv = V/uvs; nt = len(faces); mats = mat if isinstance(mat, list) else [mat]
    if wall is not None:
        for lp in loops:
            q = np.array(P[lp]); o = len(P); w = q.copy(); w[:, 2] = wall; t = q.copy()
            c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))])/uvs
            P = np.concatenate([P, t, w]); uv = np.concatenate([uv, np.column_stack([c, q[:, 2]/uvs]), np.column_stack([c, w[:, 2]/uvs])])
            A2 = sum(q[i, 0]*q[(i+1) % len(q), 1]-q[(i+1) % len(q), 0]*q[i, 1] for i in range(len(q))); n = len(q)
            for i in range(n-(0 if split is False else 0)):
                j = (i+1) % n; f = (o+i, o+n+i, o+n+j, o+j); faces.append(f if A2 > 0 else f[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(bend(P).tolist(), [], faces); [me.materials.append(MAT[m]) for m in mats]
    if len(mats) > 1: me.polygons.foreach_set('material_index', [0]*nt+[1]*(len(faces)-nt))
    me.polygons.foreach_set('use_smooth', [True]*len(faces)); l = me.uv_layers.new(name='UVMap'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
    l.data.foreach_set('uv', uv[idx].ravel()); me.update(); return me
def slab(name, poly, top, bottom, mat, grp, r=.12, grid=3., step=.6):
    """Plaat met afgeronde bovenrand (pad, kade, plein)."""
    V, F, L = surface(poly, [r*.3, r], grid, step); d = dist(seg_tree(poly.boundary), V); t = np.clip(d/r, 0, 1)
    return obj(name, flatmesh(name, V, top-r*(1-np.sqrt(1-(1-t)**2)), F, mat, L, bottom), grp)

# ---------------------------------------------------------------- terrein + water + onderkant
def chunks(poly, n=8):
    """Knip in stroken langs v zodat viewers buiten beeld kunnen overslaan."""
    y = np.linspace(V0, V1, n+1); return [(i, poly.intersection(sg.box(-W, a, W, b))) for i, (a, b) in enumerate(zip(y, y[1:]))]
land = world.difference(water); land = so.unary_union([g for g in shapely.get_parts(land) if g.area > 3])
V, F, L = surface(land, [.12, .35, .75, 1.3, 2.1], 2.4, .95); hh = ground(V); edge = shapely.distance(world.boundary, shapely.points(V)) < .02
cb = np.linspace(V0, V1, 9); ci = np.clip(np.searchsorted(cb, V[F].mean(1)[:, 1])-1, 0, 7)
me = flatmesh('Terrein', V, hh, F, 'f_ground'); nrm = np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal', nrm); nrm = nrm.reshape(-1, 3)
def submesh(name, sel, P, F, mat, uv, N=None):
    f = F[sel]; k, inv = np.unique(f, return_inverse=True); m = bpy.data.meshes.new(name); m.from_pydata(P[k].tolist(), [], inv.reshape(-1, 3).tolist()); m.materials.append(MAT[mat])
    m.polygons.foreach_set('use_smooth', [True]*len(f)); l = m.uv_layers.new(name='UVMap'); idx = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', uv[k][idx].ravel()); m.update()
    if N is not None: m.normals_split_custom_set_from_vertices(N[k].tolist())
    return m
P3 = bend(np.column_stack([V, hh]))
for i in range(8): obj(f'Terrein_{i+1}', submesh(f'Terrein_{i+1}', ci == i, P3, F, 'f_ground', V/3.6, nrm), 'Terrein')
gu, gv = np.meshgrid(np.linspace(-W, W, 24), np.linspace(V0, V1, 161)); G = np.column_stack([gu.ravel(), gv.ravel()])
q = np.array([[j*24+i, j*24+i+1, (j+1)*24+i+1, (j+1)*24+i] for j in range(160) for i in range(23)]); GF = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
WB = water.buffer(3); shapely.prepare(WB); near = shapely.intersects(WB, shapely.polygons(G[GF])); wi = np.clip(np.searchsorted(cb, G[GF].mean(1)[:, 1])-1, 0, 7)
WP = bend(np.column_stack([G, np.full(len(G), WL)])); wa = (G[:, 1]-VC)/R; WN = np.column_stack([0*wa, np.sin(wa), np.cos(wa)])
for i in range(8):
    if (near & (wi == i)).any(): obj(f'Water_{i+1}', submesh(f'Water_{i+1}', near & (wi == i), WP, GF, 'water', G/14., WN), 'Water')
o = MB(); n = 160
o.loft([[(-W, v, -1.3), (W, v, -1.3), (W-3, v, -6), (-W+3, v, -6)] for v in np.linspace(V0, V1, n)], 'slab')
me = o.mesh('Onderkant'); co = np.array([v.co for v in me.vertices]); me.vertices.foreach_set('co', bend(co).ravel()); obj('Onderkant', me, 'Terrein')
# opstaande wereldrand
mb = MB(); 
for g in shapely.get_parts(land.boundary.intersection(world.boundary.buffer(.03))):
    c = np.array(sg.LineString(g).segmentize(1.0).coords); c[:, 0] = np.clip(c[:, 0], -W, W); c[:, 1] = np.clip(c[:, 1], V0, V1); z = ground(c); a = bend(np.column_stack([c, z])); b = bend(np.column_stack([c, z*0-1.35])); k = len(c)
    mb.add([*map(tuple, a), *map(tuple, b)], [(i, i+1, k+i+1, k+i) for i in range(k-1)], 'slab')
obj('Terrein_rand', mb.mesh('Terrein_rand'), 'Terrein'); log('terrein', len(F))

# ---------------------------------------------------------------- akkers: Voronoi-lappendeken met bolle vilten kussens
keep = so.unary_union([water.buffer(2.9), line.buffer(4.4), plots.buffer(.5), rail.buffer(3.2), mill_field.buffer(1.4)]+[sg.Point(float(fu(v)), v).buffer(6) for v in (0, 134, 174, 347, 388, 440)])
avail = world.buffer(-1.5).difference(keep)
seeds = [(u+rnd.uniform(-7, 7), v+rnd.uniform(-5, 5)) for j, v in enumerate(np.arange(V0-10, V1+10, 17)) for u in np.arange(-W-10+(j % 2)*13, W+10, 27)]
cells = shapely.get_parts(shapely.voronoi_polygons(sg.MultiPoint(seeds)))
FIELDS = []
def field(poly, col, H, name=None):
    poly = resample(poly, .8); V, F, L = surface(poly, [.1, .3, .65, 1.2, 2.1, 3.4], 2.1, .9); tr = seg_tree(poly.exterior); w = min(6., max(1.5, np.sqrt(poly.area)*.3))
    t = np.clip(dist(tr, V)/w, 0, 1); h = ground(V)-.16+H*np.sqrt(1-(1-t)**2.4); n = f'Akker_{len(FIELDS)+1:03d}_{col}' if not name else name
    obj(n, flatmesh(n, V, h, F, 'f_'+col, L, None, 3.2), 'Akkers'); shapely.prepare(poly); FIELDS.append((poly, tr, H, w, col))
def height(u, v):
    p = np.array([(u, v)]); g = float(ground(p)[0])
    for poly, tr, H, w, _ in FIELDS:
        if shapely.contains_xy(poly, u, v): t = min(1, dist(tr, p)[0]/w); return g-.16+H*(1-(1-t)**2.4)**.5
    return g
field(mill_field, 'cyan', .9)
cols = []; used = []
for c in cells:
    for g in shapely.get_parts(c.intersection(avail)):
        g = g.buffer(-3.3).buffer(2.75, quad_segs=8)
        for g in shapely.get_parts(g):
            if g.area < 34 or not isinstance(g, sg.Polygon): continue
            cv = g.centroid.y; start = cv < 24
            if rnd.random() < (.0 if start else .16): continue
            nb = [k for q, k in used if q.distance(g) < 3]; opt = [k for k in ('orange', 'navy', 'cyan') if k not in nb[:2]] or ['orange', 'navy', 'cyan']
            wt = dict(orange=1.15, navy=1, cyan=.8); k = rnd.choices(opt, [wt[x] for x in opt])[0]; used.append((g, k))
            field(sg.Polygon(g.exterior), k, (rnd.uniform(1.3, 2.4) if start else rnd.uniform(.55, 1.15))*min(1, g.area/160+.45))
log('akkers', len(FIELDS))

# ---------------------------------------------------------------- pad, bruggen, stapstenen
def pathpart(a, b, da, db, name):
    c = sg.LineString([(float(fu(v)), v) for v in np.linspace(a, b, max(8, int((b-a)*2)))]).buffer(1.5, cap_style='flat')
    g = [c]+[sg.Point(float(fu(v)), v).buffer(2.75) for v, d in ((a, da), (b, db)) if d]
    g = so.unary_union(g).buffer(1.6).buffer(-1.6); slab(name, sg.Polygon(g.exterior), PT, -1.4, 'f_path', 'Pad', .13, 1.4, .45)
e, b, z = BR['erasmus'], BR['boog'], BR['zee']
pathpart(0, e[0]-1.9, 1, 1, 'Pad_1_Heuvelland'); pathpart(e[1]+1.9, b[0]-.1, 1, 0, 'Pad_2_Polder'); pathpart(b[1]+.1, z[0]-1.9, 0, 1, 'Pad_3_Molens_en_Stad'); pathpart(z[1]+1.9, END, 1, 1, 'Pad_4_Wadden')
def bentobj(mb, name, grp): 
    me = mb.mesh(name); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); me.vertices.foreach_set('co', bend(co.reshape(-1, 3)).ravel()); me.update(); return obj(name, me, grp)
def seglong(m, u, a, b, z, w, h, mat, n=None):
    n = n or max(1, int((b-a)/2)); m.loft([[(u-w/2, v, z), (u+w/2, v, z), (u+w/2, v, z+h), (u-w/2, v, z+h)] for v in np.linspace(a, b, n+1)], mat)
# Erasmusbrug
m = MB(); u0 = float(fu(150)); a, bb = e
seglong(m, u0, a, bb, PT-.62, 7.4, .6, 'wall')
for s in (-1, 1):
    seglong(m, u0+s*3.85, a-.2, bb+.2, PT-.8, .55, 1.1, 'cyan'); seglong(m, u0+s*4.55, a+.5, a+12, PT-.6, .7, .75, 'orange')
    for v in np.arange(a+2, bb-1, 4): m.box(u0+s*3.85, v, PT+.3, .12, .12, .75, 'blue')
    seglong(m, u0+s*3.85, a+2, bb-2, PT+1.02, .1, .1, 'blue')
yb = a+12.5; top = (0, yb-3, 27)
for s in (-1, 1):
    kn = (u0+s*2.5, yb-1.3, 13.5); ft = (u0+s*4.5, yb, -1.6); tp = (u0+s*.62, yb-3.2, 27)
    m.beam(ft, kn, 1.0, 1.5, 'orange'); m.beam(kn, tp, .85, 1.15, 'orange'); m.beam((u0+s*4.3, a+1.6, .2), (u0+s*.75, yb-3, 23.6), .5, .5, 'navy', 10)
    for i in range(13):
        t = i/12; pz = 12.5+13.5*t; f = (pz-13.5)/13.5 if pz > 13.5 else 0; px = kn[0]+(tp[0]-kn[0])*max(f, 0); py = kn[1]+(tp[1]-kn[1])*max(f, 0)
        m.beam((px, py, pz), (u0+s*3.85, yb+4+i*1.55, PT+.25), .1, .1, 'navy', 5)
    m.box(u0+s*4.5, yb, -2, 2.4, 3.4, 1.7, 'wall')
m.beam((u0-2.4, yb-1.4, 13.6), (u0+2.4, yb-1.4, 13.6), .6, .7, 'orange'); m.beam((u0-.6, yb-3.2, 26.4), (u0+.6, yb-3.2, 26.4), .5, .8, 'orange')
bentobj(m, 'Erasmusbrug', 'Bruggen')
# zeebrug
m = MB(); a, bb = z; seglong(m, 0, a, bb, PT-.62, 6.6, .45, 'wall'); mid = (a+bb)/2
for s in (-1, 1): seglong(m, s*1.55, a+.4, mid-4, PT-.18, 2.3, .17, 'blue'); seglong(m, s*1.55, mid+4, bb-.4, PT-.18, 2.3, .17, 'blue'); seglong(m, s*3.35, a, bb, PT-.7, .35, 1.0, 'wall')
seglong(m, 0, mid-4, mid+4, PT-.18, 5.4, .17, 'cyan')
for i in range(8):
    v = a+2.6+i*(bb-a-5.2)/7
    for s in (-1, 1):
        m.box(s*4.35, v, -2, 1.55, 1.3, 5.1, 'orange'); m.box(s*4.35, v, 3.1, 1.95, 1.7, .32, 'orange'); m.box(s*4.35, v, 2.6, 1.7, 1.45, .14, 'white')
        c = 'orange' if i % 2 == 0 else 'cyan'; m.loft([[(s*5.4+x*1.0, v+y, zz) for x, y in ((-1, -1.2), (0, -1.9), (1, -1.2), (1, 1.2), (0, 1.9), (-1, 1.2))] for zz in (-1.6, -.25)], c)
        if i in (3, 4): m.cyl(s*4.35, v, 3.42, 1.3, .9, .1, 4, 'navy', False, pi/4); m.beam((s*4.35, v, 4.6), (s*4.35, v, 6), .06, .06, 'gold')
for s in (-1, 1): m.box(s*3.7, a-.2, -1, .9, .7, 2.3, 'wall'); m.box(s*3.7, bb+.2, -1, .9, .7, 2.3, 'wall')
bentobj(m, 'Zeebrug', 'Bruggen')
AB = A.archbridge(); put(AB, 'Bruggen', float(fu(200.5)), 200.5, PT-.02)
for u, vv2, ro in ((29, 197.2, 0), (-36, 203, .1), (62, 205.6, -.15), (-63, 26.5, 0), (40, 31, .1), (-62, 268, 0), (57, 300, 1.5)): put(AB, 'Bruggen', u, vv2, .05, ro, (1, 1, 1))
DB = A.drawbridge(); put(DB, 'Bruggen', -45, 262.5, .05, .1); put(DB, 'Bruggen', 54, 178, .05, 1.5)

LID = A.stone_lid(); BASE = {c: A.stone_base(c) for c in ('navy', 'red', 'cyan')}; STONES = []
for i, v in enumerate(SV):
    u = float(fu(v)); d = float(fu.derivative()(min(v, END-.01))); n = i+1; h = PT; pitch = 0
    if e[0]-1 < v < e[1]+1 or z[0]-1 < v < z[1]+1: h = PT-.01
    if b[0] < v < b[1]: y = v-200.5; h = PT+1.7*(1-(2*y/13)**2); pitch = math.atan(-1.7*8*y/169)
    k = 'red' if n in (1, 140) or n % 10 == 0 else 'cyan' if n % 5 == 0 or n % 10 in (3,) else 'navy'
    e2 = group('StepStones')[1]; s = bpy.data.objects.new(f'StepStones{n}', None); s.empty_display_size = .5; GR['StepStones'][0].objects.link(s); s.parent = e2
    s.matrix_local = frame(u, v, h+.02, -math.atan(d)) @ Matrix.Rotation(pitch, 4, 'X'); s['nummer'] = n; s['kleur'] = dict(red='oranje', cyan='cyaan', navy='marine')[k]
    obj(f'StepStone_Goud_{n}', LID, 'StepStones', Matrix(), s); obj(f'StepStone_Voet_{n}', BASE[k], 'StepStones', Matrix(), s); STONES.append([round(u, 3), round(float(v), 3), round(h, 3), round(-math.atan(d), 4)])
log('stapstenen', len(STONES))

# ---------------------------------------------------------------- spoor + trein
m = MB(); rc = rail_c[abs(rail_c[:, 0]) < W-.3]; rs = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(rc, axis=0).T))]); RL = rs[-1]
rp = lambda s, off=0: (lambda x, y, tx, ty: (x+ty*off, y-tx*off))(*[np.interp(s, rs, rc[:, k]) for k in (0, 1)], *(lambda a, b: (np.array(b)-a)/np.hypot(*(np.array(b)-a)))(np.array([np.interp(s-.3, rs, rc[:, 0]), np.interp(s-.3, rs, rc[:, 1])]), [np.interp(s+.3, rs, rc[:, 0]), np.interp(s+.3, rs, rc[:, 1])]))
for off in (-.8, .8):
    S = np.arange(.4, RL-.4, 1.5); m.loft([[(*rp(s, off+o), hh) for o, hh in ((-.08, PT-.1), (.08, PT-.1), (.08, PT+.1), (-.08, PT+.1))] for s in S], 'blue')
for s in np.arange(1, RL-1, 1.35): (x0, y0), (x1, y1) = rp(s, -1.35), rp(s, 1.35); m.beam((x0, y0, PT-.12), (x1, y1, PT-.12), .42, .22, 'navy')
pt = line.buffer(2.2)
bal = sg.LineString(rc).buffer(1.75, cap_style='flat').difference(pt); slab('Spoorbaan_ballast', so.unary_union(list(shapely.get_parts(bal))), PT-.2, -1.6, 'f_ground', 'Spoor', .3, 2, 1)
for s in np.arange(6, RL, 15):
    (x0, y0) = rp(s, 2.1); x1, y1 = rp(s, 0)
    if sg.Point(x0, y0).distance(line) > 4: m.beam((x0, y0, -.2), (x0, y0, 6), .16, .16, 'blue', 6); m.beam((x0, y0, 5.6), (x1, y1, 5.6), .1, .1, 'blue')
bentobj(m, 'Spoor', 'Spoor')
def on_rail(me, s, flip=0, name=None): x, y = rp(s); x2, y2 = rp(s+.5); return put(me, 'Spoor', float(x), float(y), PT-.1, math.atan2(-(x2-x), y2-y)+flip, 1, name)
CF, CM = A.carriage(True), A.carriage(); s0 = 38; on_rail(CF, s0, pi, 'Trein_1'); on_rail(CM, s0+9.5, 0, 'Trein_2'); on_rail(CM, s0+19, 0, 'Trein_3'); on_rail(CF, s0+28.5, 0, 'Trein_4')

# ---------------------------------------------------------------- pleinen en gebouwen
def plaza(name, poly, top=.3): slab(name, poly.buffer(-.8, join_style='mitre').buffer(.8), top, -1.3, 'f_white', 'Pleinen', .1, 4, 1.0)
def jag(u, v, r, seed, n=17, ry=None):
    q = random.Random(seed); return sg.Polygon([(u+(r*q.uniform(.82, 1.04))*cos(tau*i/n), v+((ry or r)*q.uniform(.82, 1.04))*sin(tau*i/n)) for i in range(n)])
G = 'Gebouwen'; P = PL
plaza('Kerkplein', jag(-22, 52, 13.5, 1)); put(A.church(), G, -22, 53, .3, .35)
plaza('Kathedraalplein', jag(24, 105, 14, 2, 15, 19)); put(A.cathedral(), G, 24, 105, .3, -.42, .86)
FO, FN = A.farmhouse('orange', 'navy'), A.farmhouse('navy', 'orange'); BN, BO = A.barn('navy'), A.barn('amber'); SI = A.silo(); VH = A.villagehouse()
def farm(u, v, rot, a=FO, bn=BN, sil=2, gap=11):
    c, s = cos(rot), sin(rot); at = lambda x, y: (u+x*c-y*s, v+x*s+y*c); g = lambda x, y: height(*at(x, y))
    put(a, G, *at(0, -1), g(0, -1), rot); put(bn, G, *at(gap, 3), g(gap, 3), rot)
    for i in range(sil): put(SI, G, *at(gap+6.5, 1+i*3), g(gap+6.5, 1+i*3), rot)
farm(22, 57, -.5, FO, BN); farm(-46, 73, .9, FN, BO, 2, -11); put(VH, G, -32, 99, height(-32, 99), .5); farm(29, 180, -.35, FO, BN); put(FN, G, -34, 182, height(-34, 182), .6)
farm(-47, 250, .8, FO, BN); farm(43, 342, -.7, FN, BN); farm(-31, 401, .5, FO, BN); put(VH, G, 16, 336, height(16, 336), -.5); put(FO, G, 52, 118, height(52, 118), -.9); put(FO, G, 66, 222, height(66, 222), -1.1); put(BO, G, -70, 222, height(-70, 222), .9); put(VH, G, 60, 88, height(60, 88), -.8); put(FN, G, 66, 262, height(66, 262), .4); put(VH, G, -62, 44, height(-62, 44), .9)
# Haven
slab('Havenkade', sg.Polygon(quay_l.buffer(-.6).buffer(.6).exterior), .55, -1.6, 'f_white', 'Pleinen', .12, 4, 1.2)
CR = A.crane(); 
for u, v, r in ((-34, 135, pi), (-49.5, 151, pi/2), (-78, 150, pi/2), (-66, 135, pi)): put(CR, 'Haven', u, v, .55, r, .95)
CS = [A.containers(i) for i in (1, 2, 3)]
for i, (u, v, r) in enumerate(((-32, 124, 0), (-44, 124, 0), (-57, 124, 0), (-69, 125, 0), (-81, 126, 0), (-81, 142, 0))): put(CS[i % 3], 'Haven', u, v, .55, r)
SH = A.ship(); put(SH, 'Haven', -36, 151, WL, 0, 1); put(SH, 'Haven', 44, 153, WL, 1.35, .9); put(SH, 'Haven', -63, 150, WL, pi, .85)
RB, SB = A.rowboat(), A.sailboat()
for u, v, r in ((-4, 149, 1.45), (16, 200, 1.2), (-22, 29.5, 1.2), (19, 74, .6), (-14, 227, .9), (12, 157, 1.8), (9, 360, 1.0), (-14, 244, 2)): put(RB, 'Boten', u, v, WL+.12, r)
for u, v, r in ((-28, 368, .5), (30, 376, -.7), (62, 392, .4), (-66, 390, 1.1), (24, 148, 1.2), (-48, 436, -.5), (48, 432, .9)): put(SB, 'Boten', u, v, WL+.1, r, 1.1)
# Kinderdijk
WM, SA = A.windmill(), A.millsails(); ROT = []
def spinner(base, sails, u, v, h, rot, sc, loc, grp, speed, ph, name):
    o = put(base, grp, u, v, h, rot, sc); r = obj(name, sails, grp, None, o); r.location = loc; ROT.append((r, speed, ph)); return o
for i, (u, v, r) in enumerate(((27, 226, -.75), (32, 241, -.8), (38, 257, -.85))): spinner(WM, SA, u, v, height(u, v)-.05, r, 1.0, (0, -3.35, 10.3), 'Molens', 1, i*.35+.3, f'Molen_Wieken_{i+1}')
spinner(WM, SA, -66, 184, height(-66, 184), .9, 1, (0, -3.35, 10.3), 'Molens', 1, .5, 'Molen_Wieken_4')
TB, RO = A.turbine(), A.rotor()
for i, (u, v) in enumerate(((-60, 366), (-78, 402), (-52, 478), (-26, 470), (4, 480), (34, 472), (62, 484), (78, 448), (66, 410), (72, 374), (74, 60), (80, 292), (-80, 340))):
    w = shapely.contains_xy(water, u, v); spinner(TB, RO, u, v, WL if w else height(u, v), .25*math.copysign(1, -u), 1, (0, -1.15, 18.35), 'Windturbines', 2, i*.37, f'Windturbine_Rotor_{i+1}')
# Stad
plaza('Stadsplein', jag(-33, 291, 20, 5, 19)); CH = [A.canalhouse(i % 5, c, t) for i, (c, t) in enumerate((('navy', 'orange'), ('amber', 'navy'), ('blue', 'orange'), ('wall', 'orange'), ('orange', 'navy'), ('blue', 'cyan'), ('navy', 'cyan'), ('cyan', 'navy')))]
k = 0
for i in range(17):
    a = .5+i*(tau-1.35)/16; r = 14.6; u, v = -33+r*cos(a)*1.0, 291+r*sin(a)
    put(CH[(i*3) % 8], 'Stad', u, v, .3, a+pi/2 if sin(a) < -.35 else a-pi/2, .93)      # gevel naar het plein
TH = A.townhouse()
put(CH[5], 'Stad', -31, 290, .3, .6, 1.05); put(CH[1], 'Stad', -36.2, 292.8, .3, .6, 1.05)
plaza('Domplein', jag(33, 289, 17, 7, 13)); put(A.domtower(), 'Stad', 31, 289, .3, -.3, .92)
for u, v, r in ((22, 281, -.5), (43, 281, .5), (43.5, 296, 1.45), (30, 302, pi), (19.6, 296, -1.3)): put(TH, 'Stad', u, v, .3, r, .88)
plaza('Paleisplein', sa.rotate(sg.box(-61, 334.5, -21, 346), -4), .3); put(A.palace(), 'Stad', -41, 341, .3, .07, .98)
# Wadden
HX = A.hexpillar(); put(HX, 'Straat', 4.6, 2.4, height(4.6, 2.4), .3); LH = A.lighthouse(); put(LH, G, 14, 444, height(14, 444), -.4); put(HX, 'Straat', -4.6, 440, height(-4.6, 440), .3, .7)
log('gebouwen')

# ---------------------------------------------------------------- straatmeubilair, dieren, beplanting
occ = []
def world_to_uv(p): a = math.atan2(p.y, p.z+R); return p.x, a*R+VC
for grp, rad in ((G, .62), ('Stad', .62), ('Molens', .62), ('Haven', .55), ('Windturbines', .5), ('Bruggen', .3)):
    for o in GR[grp][0].objects:
        if o.data and o.parent == GR[grp][1] and o.name not in ('Erasmusbrug', 'Zeebrug'):
            b2 = o.bound_box; r = max(abs(c) for q in b2 for c in q[:2])*o.matrix_local.to_scale().x; occ.append(sg.Point(*world_to_uv(o.matrix_local.translation)).buffer(r*(rad+.25)+.4))
occ.append(so.unary_union([sg.LineString([(6, 130), (6, 178)]).buffer(6.5), sg.box(-7, 344, 7, 391)]))
# zichtlijnen naar de blikvangers vrijhouden
occ += [sg.box(-22, 23, -5, 42), sg.box(2, 80, 24, 95), sg.box(8, 205, 30, 247), sg.box(-32, 262, -8, 284), sg.box(6, 268, 32, 286), sg.box(6, 414, 18, 440), sg.box(5, 108, 14, 134), sg.box(-32, 318, -8, 336)]
nogo = so.unary_union(occ+[line.buffer(3.4), water.buffer(.7), rail.buffer(3)]+[sg.Point(float(fu(v)), v).buffer(4.6) for v in (0, 440)]); shapely.prepare(nogo)
placed = []
def free(u, v, r): return abs(u) < W-2 and V0+2 < v < V1-2 and not shapely.intersects(nogo, sg.Point(u, v).buffer(r)) and all((u-a)**2+(v-b)**2 > (r+c)**2 for a, b, c in placed)
Cc = ('orange', 'navy', 'cyan'); TR = {}
def tree(kind, c, i=0):
    key = (kind.__name__, c, i)
    if key not in TR: TR[key] = kind(c, i)
    return TR[key]
def plant(kind, c, u, v, sc, i=0, r=1.1, sink=.05, force=False):
    if not force and not free(u, v, r*sc): return False
    placed.append((u, v, r*sc*.8)); put(tree(kind, c, i), 'Bomen' if kind not in (A.reeds, A.tulips, A.bush) else 'Beplanting', u, v, height(u, v)-sink, rnd.uniform(0, tau), sc); return True
# vaste bomen rond het startbeeld (compositie van referentie 5 en 13)
for kd, c, u, v, s, i in ((A.cypress, 'navy', -13.5, 9, 1.0, 0), (A.cypress, 'orange', -11, 10.5, .85, 1), (A.cloudtree, 'orange', 12.5, 8, 1.25, 0), (A.cypress, 'navy', -8.6, 20.5, .95, 0), (A.cypress, 'orange', -7.2, 19, .8, 1), (A.cypress, 'orange', -5.9, 21, .95, 0),
    (A.cloudtree, 'navy', 24, 40, 1, 1), (A.roundtree, 'orange', 21.5, 41, .8, 0), (A.cloudtree, 'orange', -34, 38, 1.1, 1), (A.cypress, 'cyan', -36, 60, 1.1, 0), (A.cloudtree, 'navy', -31.5, 60, .9, 0), (A.cypress, 'navy', -6.5, 74, 1.1, 0), (A.cypress, 'orange', -4.4, 75, 1, 0)): plant(kd, c, u, v, s, i, .8)
kinds = [(A.cypress, 0, .9, 5), (A.cypress, 1, .9, 3), (A.cloudtree, 0, 1.9, 3), (A.cloudtree, 1, 1.9, 3), (A.roundtree, 0, 1.3, 2.4), (A.roundtree, 1, 1.3, 2), (A.pine, 0, 1.6, 1.6), (A.padpine, 0, 1.6, 1.5), (A.bush, 0, 1, 2)]
tries = 0; target = 330; nt = 0
while nt < target and tries < 6000:
    tries += 1; v = rnd.uniform(V0+4, 432); near = rnd.random() < .62; u = float(fu(min(max(v, 0), 440)))+rnd.choice((-1, 1))*(rnd.uniform(7, 36) if near else rnd.uniform(30, 90))
    on = any(shapely.contains_xy(f[0], u, v) for f in FIELDS)
    if on and rnd.random() < .82: continue
    for _ in range(rnd.randint(1, 4)):
        kd, i, r, _w = rnd.choices(kinds, [q[3] for q in kinds])[0]; c = rnd.choices(Cc, (4, 4, 2))[0]
        if plant(kd, c, u+rnd.uniform(-3.4, 3.4), v+rnd.uniform(-3, 3), rnd.uniform(.72, 1.15), i, r): nt += 1
log('bomen', nt)
nr = 0; SHL = [g for g in shapely.get_parts(so.linemerge(shore)) ]; wts = [g.length for g in SHL]
for _ in range(1500):
    if nr >= 170: break
    g = rnd.choices(SHL, wts)[0]; p = g.interpolate(rnd.random(), normalized=True); a = rnd.uniform(0, tau); u, v = p.x+2.3*cos(a), p.y+2.3*sin(a)
    if shapely.contains_xy(water, u, v) or abs(u-float(fu(min(max(v, 0), 440)))) > 48: continue
    if sg.Point(u, v).distance(water) > .8 and plant(A.reeds, rnd.choices(Cc, (3, 5, 2))[0], u, v, rnd.uniform(.7, 1.15), rnd.randint(0, 1), .8, .1): nr += 1
nogo = so.unary_union([line.buffer(2.6), water.buffer(.4)]); shapely.prepare(nogo); nb = 0
def bed(u0, v0, du, dv, c, sp=1.9, rot=0):
    global nb
    for i in range(int(-du/sp), int(du/sp)+1):
        for j in range(int(-dv/sp), int(dv/sp)+1):
            x, y = i*sp+rnd.uniform(-.35, .35), j*sp+rnd.uniform(-.3, .3)
            if (x/du)**2+(y/dv)**2 < 1 and free(u0+x*cos(rot)-y*sin(rot), v0+x*sin(rot)+y*cos(rot), .3): nb += plant(A.tulips, c, u0+x*cos(rot)-y*sin(rot), v0+x*sin(rot)+y*cos(rot), rnd.uniform(.85, 1.1), 0, .3, .02)
bed(11.5, 47, 6, 5.5, 'orange'); bed(-17, 182, 8, 6, 'orange'); bed(-17, 192, 6, 3, 'cyan'); bed(16, 316, 5, 4, 'orange'); bed(-14, 214, 6, 3.2, 'red'); bed(12, 184, 4, 5, 'cyan')
BK, LP, BE, FE, SP = A.bicycle(), A.lamp(), A.bench(), A.fence(), A.sheep(); S = 'Straat'
for u, v, r in ((5.8, 51, 1.2), (-9.5, 79, .4), (-18, 281, 1), (-16.8, 281.6, 1), (22, 276, .3), (-4, 190, 1.5), (13, 404, .8)):
    put(BK, S, u, v, height(u, v)+(.3 if 270 < v < 300 and abs(u) > 12 else 0), r)
for v in np.concatenate([np.arange(276, 304, 6), np.arange(328, 346, 6)]):
    for s in (-1, 1): put(LP, S, float(fu(v))+s*2.5, v, height(float(fu(v))+s*2.5, v), 0)
for v, s in ((14, 1), (58, -1), (112, 1), (186, 1), (250, -1), (300, 1), (404, -1), (432, 1)): u = float(fu(v))+s*3.2; put(BE, S, u, v, height(u, v), -s*pi/2)
for u, v, r in ((13, 62, .3), (14.8, 69, .3), (-26, 74, -.4), (22, 189, 1.4), (30, 190, 1.4), (-24, 393, 1.4), (-16, 394, 1.4)): put(FE, S, u, v, height(u, v), r)
for cu, cv in ((-14, 104), (14, 118), (-20, 262), (20, 270), (-14, 402), (20, 396), (-16, 14)):
    for _ in range(5):
        u, v = cu+rnd.uniform(-4, 4), cv+rnd.uniform(-3, 3)
        if free(u, v, .6): placed.append((u, v, .5)); put(SP, 'Dieren', u, v, height(u, v), rnd.uniform(0, tau), rnd.uniform(.9, 1.15))

# ---------------------------------------------------------------- lucht
CL = [A.cloud(i) for i in range(4)]; 
for i in range(46):
    v = V0+18+i*(V1-V0-20)/46+rnd.uniform(-5, 5); s = rnd.choice((-1, 1)); u = s*rnd.uniform(18, 105); put(CL[i % 4], 'Wolken', u, v, rnd.uniform(24, 46), rnd.uniform(-.4, .4), rnd.uniform(.6, 1.35))
BA = A.balloon()
for i, (u, v, h, s) in enumerate(((-15, 82, 20, 1), (26, 128, 27, .9), (-19, 214, 18, 1.1), (15, 268, 24, 1), (-46, 312, 22, 1), (22, 362, 20, 1.05), (-24, 424, 21, 1), (52, 196, 26, 1), (-58, 150, 30, .9))): put(BA, 'Ballonnen', u, v, h, i, s, f'Luchtballon_{i+1:02d}')
m = MB(); m.turn([(0, -7)]+[(7*sin(pi*i/14), -7*cos(pi*i/14)) for i in range(1, 14)]+[(0, 7)], 24, 'sun'); obj('Zon', m.mesh('Zon'), 'Lucht', Matrix.Translation((60, 420, 150)))
log('lucht')

# ---------------------------------------------------------------- animatie: wieken en rotoren (10 s, naadloze lus)
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 0; sc.frame_end = 240
for r, turns, ph in ROT:
    for f in range(0, 241, 40):
        r.rotation_euler = (0, ph+tau*turns*f/240, 0); r.keyframe_insert('rotation_euler', index=1, frame=f)
    act = r.animation_data.action; act.name = 'Draaien_'+r.name
    try: fcs = act.fcurves
    except AttributeError: fcs = act.layers[0].strips[0].channelbags[0].fcurves
    for fc in fcs:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
sc.frame_set(0)
json.dump(dict(R=R, VC=VC, WL=WL, V0=V0, V1=V1, W=W, spacing=SPACING, stones=STONES, bridges=BR), open(os.path.join(OUT, 'pad.json'), 'w'))
bpy.context.view_layer.update()
tot = sum(len(o.data.loop_triangles) or (o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in bpy.data.objects if o.type == 'MESH'); log('objecten', len(bpy.data.objects), 'driehoeken', tot, 'unieke meshes', len(bpy.data.meshes))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'landschap.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'landschap.glb'), export_format='GLB', export_animations=True, export_animation_mode='SCENE', export_force_sampling=True, export_frame_step=20, export_extras=True, export_image_format='AUTO', export_yup=True, export_cameras=False, export_lights=False)
log('klaar'); os.system(f'ls -la {OUT}')
