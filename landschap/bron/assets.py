"""Alle losse objecten: stapsteen, bomen, gebouwen, molens, bruggen-onderdelen, enz. Lokale assen: x=rechts, y=vooruit, z=omhoog."""
from kit import *
import random

def rrect(w, d, r, z, n=4):
    o = []
    for cx, cy, a in ((w/2-r, d/2-r, 0), (-w/2+r, d/2-r, pi/2), (-w/2+r, -d/2+r, pi), (w/2-r, -d/2+r, 1.5*pi)):
        o += [(cx+r*cos(a+pi/2*i/n), cy+r*sin(a+pi/2*i/n), z) for i in range(n+1)]
    return o

def stone_lid():
    m = MB(); w, d = 1.92, 1.2
    P = [(0, .0, .40), (0, 0, .43), (-.0, 0, .60)]
    rings = [rrect(w-.06, d-.06, .2, .40), rrect(w, d, .23, .43), rrect(w, d, .23, .60)]
    for i in (1, 2, 3): a = i/3*pi/2; rings.append(rrect(w-.12*(1-cos(a)), d-.12*(1-cos(a)), .22, .60+.06*sin(a)))
    rings += [rrect(w-.24, d-.24, .17, .665), rrect(w-.30, d-.30, .15, .655), rrect(w-.66, d-.58, .07, .565), rrect(w-.70, d-.62, .06, .56)]
    m.loft(rings, 'gold', False)
    for i in range(len(m.s)): m.s[i] = True
    m.s[-1] = m.s[-2] = False
    return m.mesh('SM_Steen_Goud')
def stone_base(col):
    m = MB(); w, d = 2.0, 1.28
    if col == 'navy': w, d = 1.93, 1.21
    m.loft([rrect(w, d, .24, -.02), rrect(w, d, .24, .30), rrect(w-.05, d-.05, .22, .335)], col)
    m.loft([rrect(1.84, 1.12, .2, .33), rrect(1.84, 1.12, .2, .41)], 'deep')
    return m.mesh('SM_Steen_Voet_'+col)

# ---------------------------------------------------------------- groen
def cypress(c, v=0):
    m = MB(); h = (7, 5.6)[v]; w = (1.35, 1.25)[v]; pr = [(0, .7)]
    for i in range(1, 15):
        t = i/15; pr.append((w*max(0, 1-abs(2*t**.8-1)**2.5)**.55, .7+h*t))
    pr.append((0, .7+h)); m.turn(pr, 18, c)
    m.turn([(.55, -.3), (.36, .3), (.3, 1.2)], 8, c, False); return m.mesh(f'SM_Cipres{v}_{c}')
def cloudtree(c, v=0):
    r = random.Random(3+v); S = [(0, 0, 5.2, 1.7, 1.6, 1.5)]
    for i in range(7): a = i/7*tau+r.random(); S.append((1.5*cos(a), 1.3*sin(a), 4.7+r.random()*1.3, 1.0+.35*r.random(), 1.0, .95))
    S.append((.3, 0, 6.5, 1.1, 1.1, 1))
    def tr(m):
        m.turn([(.55, -.3), (.32, .5), (.24, 2.3)], 8, c, False)
        m.beam((0, 0, 2.1), (-1.1, .1, 4.2), .34, .34, c, 7); m.beam((0, 0, 2.1), (1.1, -.1, 4.3), .36, .36, c, 7)
    return blobmesh(f'SM_Wolkboom{v}_{c}', S, c, .22, 1500, tr)
def roundtree(c, v=0):
    r = random.Random(8+v); S = [(0, 0, 3.7, 1.25, 1.2, 1.35)]+[(r.uniform(-.8, .8), r.uniform(-.8, .8), 3.1+r.random()*1.5, .8, .8, .8) for _ in range(5)]
    return blobmesh(f'SM_Bolboom{v}_{c}', S, c, .2, 750, lambda m: m.turn([(.42, -.3), (.24, .6), (.2, 2.8)], 8, c, False))
def pine(c, v=0):
    m = MB(); m.cyl(0, 0, -.3, 1.6, .3, .25, 8, c)
    n = 10
    for i in range(5):
        t = i/5; r = 2.0*(1-t*.8); z = 1+i*1.15; rings = []
        for rr, zz in ((r*.35, z+.12), (r, z-.12), (r*.97, z+.06), (r*.32, z+1.35)):
            rings.append([(rr*(1+.1*(j % 2))*cos(tau*j/(2*n)+i), rr*(1+.1*(j % 2))*sin(tau*j/(2*n)+i), zz-(.12*(j % 2) if rr > r*.5 else 0)) for j in range(2*n)])
        m.loft(rings, c, False)
    m.cyl(0, 0, 6.6, 1.1, .4, 0, 10, c, False); return m.mesh(f'SM_Spar_{c}')
def padpine(c, v=0):
    r = random.Random(4); S = []
    m0 = [(0, 0, 8.4, .4, .4, .6)]
    for i in range(15):
        z = 1.9+i*.43; a = i*2.4; l = (1-(z-1.9)/7.5)*1.9+.25; S.append((l*cos(a), l*sin(a), z, .3+l*.33, .3+l*.33, .24))
    def tr(m):
        m.turn([(.32, -.3), (.2, 1), (.08, 8.4)], 8, c, False)
        for x, y, z, *_ in S: m.beam((0, 0, z-.15), (x, y, z-.05), .1, .1, c, 5)
    return blobmesh(f'SM_Etage_Den_{c}', S+m0, c, .13, 1700, tr, 3)
def bush(c, v=0): return blobmesh(f'SM_Struik_{c}', [(0, 0, .5, .9, .8, .8), (.7, .2, .4, .6, .6, .6), (-.6, .3, .45, .65, .6, .7)], c, .18, 420)
def reeds(c, v=0):
    m = MB(); r = random.Random(11+v)
    for i in range(11):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-.55, .55); h = r.uniform(.8, 2.1); w = r.uniform(.13, .22); lx, ly = x*.22, r.uniform(-.15, .15); p = r.random()*6
        R = lambda k, z, f: [(x+lx*f+w*k*cos(p+tau*j/5), y+ly*f+w*k*sin(p+tau*j/5), z) for j in range(5)]
        m.loft([R(.75, -.3, 0), R(1.15, h*.6, .6), R(.75, h*.84, .85), R(.04, h, 1)], c)
    return m.mesh(f'SM_Riet{v}_{c}')
def tulips(c, v=0):
    m = MB(); r = random.Random(v)
    for i in range(9):
        x, y = r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2); h = r.uniform(.55, .85)
        m.cyl(x, y, -.2, h+.2, .035, .03, 5, 'navy'); m.beam((x, y, .05), (x+.16, y+.06, .42), .1, .03, 'navy')
        m.turn([(.04, h-.03), (.15, h+.07), (.17, h+.2), (.13, h+.32)], 6, c, True, x=x, y=y)
        for k in range(3): a = k*tau/3+i; m.cyl(x+.1*cos(a), y+.1*sin(a), h+.26, .16, .07, 0, 4, c, False)
    return m.mesh(f'SM_Tulpen_{c}')

# ---------------------------------------------------------------- lucht
def cloud(v):
    r = random.Random(20+v); S = []; n = 8+v; L = (7.5, 5.5, 9, 4.6)[v]
    for i in range(n):
        t = (i+.5)/n*2-1; e = 1-abs(t)**1.6; q = .8+2.5*e*r.uniform(.6, 1); S.append((t*L, r.uniform(-1, 1)*e, q*.7, 1.5+q*.7, q*1.0, q*1.15))
    S += [(0, 0, .3, L*1.12, 2.3, .8)]
    return blobmesh(f'SM_Wolk{v}', S, 'cloud', .45, 2600, None, 10, squash=0)
def balloon():
    m = MB(); N = 48; prof = []
    for i in range(19):
        t = i/18; a = pi*(.02+.79*t); r = 4.2*sin(a); z = 9.2+4.4*cos(a)
        if t > .62: k = (t-.62)/.38; r = r*(1-k)+(.75)*k+.35*sin(pi*k)*(1-k)
        prof.append((max(r, .06), z))
    prof = prof[::-1]; rings = [[(r*(1+.035*abs(sin(j/N*tau*6)))*cos(tau*j/N), r*(1+.035*abs(sin(j/N*tau*6)))*sin(tau*j/N), z) for j in range(N)] for r, z in prof]
    def mf(i, j):
        g = (j//4) % 2; band = i/len(prof)
        return ('orange', 'navy')[g] if band > .66 or band < .22 else ('navy', 'cyan')[g]
    m.loft(rings, None, True, matfn=mf)
    zb = prof[0][1]
    for sx in (-1, 1):
        for sy in (-1, 1): m.beam((sx*.5, sy*.5, 2.7), (sx*.42, sy*.42, zb+.2), .05, .05, 'deep')
    m.loft([rrect(1.05, 1.05, .15, 1.7), rrect(1.25, 1.25, .18, 2.65)], 'navy'); m.loft([rrect(1.36, 1.36, .2, 2.6), rrect(1.36, 1.36, .2, 2.78)], 'orange')
    return m.mesh('SM_Luchtballon')

# ---------------------------------------------------------------- boerderijen en dorp
def farmhouse(roof='orange', trim='navy'):
    m = MB(); w, d, h = 7, 11, 2.7; m.box(0, 0, -.6, w, d, h+.6, 'wall'); m.box(0, 0, -.6, w+.1, d+.1, .95, 'white')
    m.hip(0, 0, h, w, d, 4.3, 5.2, roof, .55)
    m.box(1.3, 1.4, h+2, .9, .9, 3.1, trim); m.box(1.3, 1.4, h+5, 1.15, 1.15, .22, 'deep')
    k = dict(frame=roof if roof == 'orange' else 'orange', pane='deep', shutter=trim)
    for s, x in (('l', -3.5), ('r', 3.5)): m.row(s, (x, .4), 9.5, 4, .85, .8, 1.25, **k)
    m.row('f', (0, -5.5), 6.2, 3, .85, .85, 1.3, frame='orange', pane='sky', shutter='orange' if trim == 'navy' else trim); m.win(0, 5.5, 0, 1.2, 2.1, 'b', 'orange', 'navy')
    for s in (-1, 1):
        with m.at(s*2.1, -1.4, h+.5, s*pi/2): m.gable(0, -.2, 0, 1.6, 2.2, 1.1, .8, 'wall', roof, .15, .12); m.win(0, -1.3, .25, .8, .8, 'f', 'orange', 'deep')
    return m.mesh(f'SM_Boerderij_{roof}')
def barn(roof='navy'):
    m = MB(); w, d = 9, 16; m.gable(0, 0, -.6, w, d, 4, 3.6, 'wall', roof, .5, .3); m.box(0, 0, -.6, w+.12, d+.12, .9, 'deep')
    for y in (-8, 8): m.win(0, y, 0, 3, 2.9, 'f' if y < 0 else 'b', 'orange', 'blue'); m.win(0, y, 4.3, 1, 1.1, 'f' if y < 0 else 'b', 'orange', 'deep')
    for s, x in (('l', -4.5), ('r', 4.5)): m.row(s, (x, 0), 14, 7, 1.5, 1.1, .8, frame='orange', pane='cyan', bars=False)
    for i in range(6):
        for s in (-1, 1): m.beam((s*.5, -6.6+i*2.6, 6.9), (s*4.6, -6.6+i*2.6, 3.63), .16, .2, 'cyan')
    m.box(0, 0, 7.1, .7, 14, .5, 'cyan'); return m.mesh(f'SM_Schuur_{roof}')
def silo():
    m = MB(); m.turn([(1.15, 1.2), (1.15, 6), (.9, 6.5), (.25, 6.9)], 18, 'cyan'); m.turn([(.2, .4), (1.15, 1.25)], 18, 'blue')
    for i in range(4): m.cyl(0, 0, 1.6+i*1.2, .1, 1.2, 1.2, 18, 'blue')
    for i in range(4): a = pi/4+i*pi/2; m.beam((1.05*cos(a), 1.05*sin(a), -.4), (1.05*cos(a), 1.05*sin(a), 1.6), .14, .14, 'deep')
    for x in (-.2, .2): m.beam((x, -1.28, 0), (x, -1.28, 6.3), .05, .05, 'deep')
    for i in range(14): m.beam((-.2, -1.28, .4+i*.42), (.2, -1.28, .4+i*.42), .04, .04, 'deep')
    return m.mesh('SM_Silo')
def villagehouse():
    m = MB(); m.gable(0, 0, -.5, 5.6, 10, 4.4, 2.6, 'wall', 'navy', rot=pi/2); m.gable(-1.2, -1.3, -.5, 4.2, 4.2, 4.8, 2.9, 'wall', 'navy')
    m.row('f', (2.6, -2.8), 3.8, 2, .7, .9, 1.4, frame='orange', pane='sky', shutter='blue'); m.row('f', (-1.2, -3.4), 3.6, 2, .7, .8, 1.4, frame='orange', pane='sky', shutter='blue')
    m.row('f', (-1.2, -3.4), 2.6, 2, 3.1, .75, 1.2, frame='orange', pane='sky'); m.row('l', (-5, 0), 4.6, 2, .7, .8, 1.4, frame='orange', pane='sky', shutter='blue')
    m.row('r', (5, 0), 4.6, 2, .7, .8, 1.4, frame='orange', pane='sky', shutter='blue'); m.row('b', (0, 2.8), 9, 4, .7, .9, 1.4, frame='orange', pane='sky', shutter='blue')
    m.box(3.2, 0, 5.5, .8, .8, 2.2, 'orange'); return m.mesh('SM_Dorpshuis')
def church():
    m = MB()
    m.gable(0, 4, -.6, 6.4, 13, 6.4, 4.2, 'wall', 'navy'); m.box(0, 4, -.6, 6.7, 13.3, 1, 'white')
    for s, x in (('l', -3.2), ('r', 3.2)): m.row(s, (x, 4.5), 11, 4, 1.8, 1, 2.9, frame='white', pane='lit', arch=True)
    for x in (-3.4, 3.4):
        for i in range(5): m.box(x, -1+i*2.75, -.6, .5, .5, 5.4, 'white')
    m.box(0, -5, -.6, 4.4, 4.4, 11.6, 'wall'); m.box(0, -5, -.6, 4.8, 4.8, 1.2, 'white'); m.box(0, -5, 5.6, 4.7, 4.7, .25, 'white'); m.box(0, -5, 10.9, 5, 5, .35, 'white')
    k = pi/8; R = lambda r, z, q=8: [(r*cos(k+tau*j/8), -5+r*sin(k+tau*j/8), z) for j in range(8)]
    sq = lambda a, z: [(a*max(-1, min(1, 1.42*cos(k+tau*j/8))), -5+a*max(-1, min(1, 1.42*sin(k+tau*j/8))), z) for j in range(8)]
    m.loft([sq(2.75, 11.2), sq(2.3, 12.3), R(1.75, 14), R(.05, 22)], 'navy')
    m.beam((0, -5, 21.8), (0, -5, 23.4), .1, .1, 'gold'); m.beam((-.45, -5, 22.9), (.45, -5, 22.9), .1, .1, 'gold')
    for s, x, y in (('f', 0, -7.2), ('l', -2.2, -5), ('r', 2.2, -5), ('b', 0, -2.8)): m.row(s, (x, y), 3, 2, 7.6, .8, 2.3, frame='white', pane='lit', arch=True)
    m.win(0, -7.2, -.1, 1.7, 3.1, 'f', 'white', 'orange', arch=True); m.win(0, -7.2, 4, .8, 1.3, 'f', 'white', 'lit', arch=True)
    with m.at(5.8, 1.2, 0): m.gable(0, 0, -.6, 5, 6.4, 3.8, 2.4, 'wall', 'navy', rot=pi/2); m.row('f', (.2, -2.5), 5.4, 3, .8, .9, 1.7, frame='orange', pane='sky', shutter='blue'); m.row('r', (3.2, 0), 3.8, 2, .8, .8, 1.6, frame='orange', pane='sky')
    with m.at(-6.4, 6, 0): m.gable(0, 0, -.6, 5.6, 7, 5, 2.6, 'wall', 'navy', rot=pi/2); m.row('f', (0, -2.8), 6, 4, .7, .75, 1.3, frame='orange', pane='cyan', shutter='blue'); m.row('f', (0, -2.8), 6, 4, 2.9, .75, 1.2, frame='orange', pane='cyan', shutter='blue'); m.row('l', (-3.5, 0), 4.4, 3, .7, .7, 1.3, frame='orange', pane='cyan')
    return m.mesh('SM_Dorpskerk')
def cathedral():
    m = MB(); L = 26
    m.box(0, 3, -.6, 14.5, L+3, 1, 'white')
    m.gable(0, 3, 0, 8, L, 11, 6, 'wall', 'navy', .4); m.gable(0, 7, 0, 7, 17, 10.6, 5.4, 'wall', 'navy', .4, rot=pi/2)
    for s in (-1, 1):
        m.poly([(s*4, 0), (s*7, 0), (s*7, 4.4), (s*4, 6.6)][::s], -9, 3, 'wall'); m.poly([(s*7.4, 4.1), (s*4, 6.6), (s*4, 6.95), (s*7.4, 4.45)][::s], -9.2, 3, 'navy')
        m.poly([(s*4, 0), (s*7, 0), (s*7, 4.4), (s*4, 6.6)][::s], 11, 16, 'wall'); m.poly([(s*7.4, 4.1), (s*4, 6.6), (s*4, 6.95), (s*7.4, 4.45)][::s], 11, 16.2, 'navy')
        sd = 'r' if s > 0 else 'l'
        for i in range(4):
            y = -7.6+i*2.9; m.win(s*7, y, 1, 1.2, 2.7, sd, 'white', 'lit', arch=True); m.win(s*4, y, 7.2, 1.1, 3, sd, 'white', 'cyan', arch=True)
            q = y+1.45; m.box(s*7.4, q, 0, .9, .55, 5.6, 'white'); m.cyl(s*7.4, q, 5.6, 1.7, .42, 0, 4, 'cyan', False, pi/4); m.beam((s*7.3, q, 5.3), (s*4.1, q, 9), .3, .4, 'white')
        for y in (12.4, 14.8): m.win(s*7, y, 1, 1.2, 2.7, sd, 'white', 'lit', arch=True); m.win(s*4, y, 7.2, 1.1, 3, sd, 'white', 'cyan', arch=True)
        m.win(s*8.5, 7, 3.4, 3, 7, sd, 'white', 'orange', arch=True); m.win(s*8.5, 7, .4, 1.5, 2.4, sd, 'cyan', 'deep', arch=True)
        for y in (3.4, 10.6): m.box(s*8.6, y, 0, .8, .8, 11.6, 'white'); m.cyl(s*8.6, y, 11.6, 2.6, .55, 0, 4, 'cyan', False, pi/4)
        x = s*4.6; y = -11.5
        m.box(x, y, -.6, 5, 5, 17.6, 'wall'); m.box(x, y, -.6, 5.4, 5.4, 1.4, 'white')
        for z in (6, 11.4, 16.8): m.box(x, y, z, 5.3, 5.3, .3, 'white')
        m.cyl(x, y, 17.1, 10, 3.0, 0, 8, 'navy', False, pi/8)
        for a in (-1, 1):
            for b in (-1, 1): m.box(x+a*2.4, y+b*2.4, 0, .75, .75, 17, 'white'); m.cyl(x+a*2.4, y+b*2.4, 17, 3, .55, 0, 4, 'cyan', False, pi/4)
        for z, h in ((1.4, 3.8), (7, 3.6), (12.3, 3.8)):
            for sd2, xx, yy in (('f', x, y-2.5), (sd, x+s*2.5, y), ('b', x, y+2.5)): m.win(xx, yy, z, 1.5, h, sd2, 'white', 'lit' if z > 2 else 'orange', arch=True)
        m.beam((x, y, 27), (x, y, 28.4), .1, .1, 'gold'); m.beam((x-.4, y, 28), (x+.4, y, 28), .1, .1, 'gold')
    m.gable(0, -11.3, 0, 4.3, 3, 12.6, 3, 'wall', 'navy', .1); m.win(0, -12.8, .2, 2.2, 4.4, 'f', 'cyan', 'orange', arch=True)
    M = Matrix.Translation((0, -12.8, 8.6)) @ Matrix.Rotation(pi/2, 4, 'X')
    with m.by(M):
        m.cyl(0, 0, 0, .15, 1.75, 1.75, 24, 'white', False); m.cyl(0, 0, .1, .1, 1.45, 1.45, 24, 'lit', False)
        for i in range(6): a = i*pi/6; m.beam((-1.45*cos(a), -1.45*sin(a), .22), (1.45*cos(a), 1.45*sin(a), .22), .09, .06, 'white')
    # apsis
    m.cyl(0, 16, 0, 9, 4, 4, 12, 'wall', False); m.cyl(0, 16, 9, 5, 4.5, 0, 12, 'navy', False)
    for i in range(5): a = pi*(i+.5)/5; 
    m.cyl(0, 7, 15.6, 7, .9, 0, 8, 'cyan', False); return m.mesh('SM_Kathedraal')

# ---------------------------------------------------------------- stad
def canalhouse(kind, body, trim):
    m = MB(); w, d, h = 5, 9, (9.5, 10.5, 9, 11, 10)[kind]; f = -d/2
    m.gable(0, .4, -.5, w-.1, d-.8, h+.5, 2.7, body, 'deep' if body != 'navy' else 'blue', .05, .2)
    if kind == 0:  # trapgevel
        p = [(-w/2, -.5), (w/2, -.5), (w/2, h)]; n = 4
        for i in range(n): x = w/2-(i+1)*(w/2-.45)/n; z = h+(i+1)*.95; p += [(x+(w/2-.45)/n, z), (x, z)]
        p += [(-x, z) for x, z in p[3:][::-1]]+[(-w/2, h)]
    elif kind == 1:  # klokgevel
        p = [(-w/2, -.5), (w/2, -.5), (w/2, h)]+[(w/2-1.35*(1-cos(t*pi/2)), h+2.4*sin(t*pi/2)) for t in (.25, .5, .75, 1)]
        p += [(1.05, h+3.0), (.6, h+3.6), (0, h+3.85)]; p += [(-x, z) for x, z in p[2:-1][::-1]]
    elif kind == 2:  # halsgevel
        p = [(-w/2, -.5), (w/2, -.5), (w/2, h), (w/2-.3, h+.7), (1.35, h+1.1), (1.2, h+3), (1.4, h+3.1), (0, h+4)]; p += [(-x, z) for x, z in p[2:-1][::-1]]
    elif kind == 3:  # lijstgevel
        p = [(-w/2, -.5), (w/2, -.5), (w/2, h+.9), (-w/2, h+.9)]
    else:  # tuitgevel
        p = [(-w/2, -.5), (w/2, -.5), (w/2, h), (.6, h+2.9), (.6, h+3.8), (-.6, h+3.8), (-.6, h+2.9), (-w/2, h)]
    m.poly(p, f, f+.55, body)
    if kind == 3: m.box(0, f, h+.7, w+.5, 1.1, .4, trim)
    m.box(0, f+.2, 2.95, w+.14, .6, .22, trim)
    n = 3; fl = [3.5, 6.0]+([8.3] if h > 10 else [])
    for z in fl: m.row('f', (0, f), 4.4, n, z, .85, 1.55 if z < 6 else 1.4, frame='white', pane='cyan' if body != 'cyan' else 'deep')
    m.win(0, f, h+.4, .8, 1.3, 'f', trim, 'deep'); m.beam((0, f-.9, h+2.2), (0, f, h+2.2), .14, .14, trim)
    m.win(-1.4, f, 0, 1, 2.3, 'f', 'white', trim, bars=False); m.row('f', (.9, f), 2.6, 2, .7, .95, 1.6, frame='white', pane='lit')
    m.box(-1.4, f-.45, -.5, 1.5, .9, .65, 'white'); m.box(1.2, 1.5, h+1, .8, .8, 2.6, trim)
    for z in (1, 4, 7): m.row('b', (0, d/2), 4, 2, z, .9, 1.4, frame='white', pane='cyan' if body != 'cyan' else 'deep')
    for s, x in (('l', -w/2+.05), ('r', w/2-.05)):
        for z in (1, 4, 6.8): m.row(s, (x, .6), 6.6, 3, z, .8, 1.4, frame='white', pane='lit' if z == 4 else ('cyan' if body != 'cyan' else 'deep'))
    return m.mesh(f'SM_Grachtenpand{kind}_{body}')
def palace():
    """Lang regeringsgebouw (Binnenhof/paleis) met torentjes."""
    m = MB(); L = 34; w = 8; m.box(0, 0, -.6, L, w, 9.6, 'blue'); m.box(0, 0, -.6, L+.4, w+.4, 1.1, 'white'); m.box(0, 0, 8.9, L+.6, w+.6, .35, 'white')
    m.hip(0, 0, 9.25, w, L, 3.4, L-6, 'deep', .2, rot=pi/2)
    for s, y in (('f', -4), ('b', 4)):
        for z in (1, 3.7, 6.4): m.row(s, (0, y), L-1, 18, z, .85, 1.7, frame='cyan', pane='lit' if z == 3.7 else 'sky')
    for i in range(9): m.gable(-13.6+i*3.4, 0, 9.3, 1.4, w-1, .9, .8, 'cyan', 'navy', .1, .1); m.win(-13.6+i*3.4, -3.5, 9.5, .7, .7, 'f', 'white', 'lit', bars=False)
    m.box(0, -.4, -.6, 8, w+2, 10.6, 'blue'); m.poly([(-4.5, 10), (4.5, 10), (0, 13)], -5.6, 5, 'cyan')
    for x in (-3.3, -1.1, 1.1, 3.3): m.cyl(x, -6, 0, 8.6, .38, .32, 12, 'white')
    m.box(0, -5.9, 8.6, 8.6, 1.6, 1.4, 'white'); m.box(0, -6, -.5, 9, 2.6, .6, 'white'); m.win(0, -5.4, 0, 2, 4, 'f', 'white', 'orange', arch=True)
    for s in (-1, 1): m.win(s*2.3, -5.4, 1, 1, 2.6, 'f', 'white', 'lit'); m.win(s*2.3, -5.4, 5, 1, 2, 'f', 'white', 'sky')
    m.win(0, -5.4, 5, 1, 2, 'f', 'white', 'sky')
    m.cyl(0, 0, 11, 3.6, 1.5, 1.5, 8, 'cyan', False); m.turn([(1.8, 14.6), (1.7, 15.4), (1, 16.4), (.35, 17), (.3, 18.2), (0, 19.4)], 12, 'orange')
    for s in (-1, 1): m.cyl(s*L/2, -4, -.6, 13, 1.9, 1.9, 8, 'blue', False, pi/8); m.cyl(s*L/2, -4, 12.4, .4, 2.15, 2.15, 8, 'white', False, pi/8); m.cyl(s*L/2, -4, 12.8, 5.5, 2.2, 0, 8, 'orange', False, pi/8)
    return m.mesh('SM_Paleis')
def domtower():
    m = MB()
    def tier(z, h, a, n, wn):
        m.box(0, 0, z, a, a, h, 'blue'); m.box(0, 0, z+h-.4, a+.7, a+.7, .5, 'cyan')
        for s, x, y in (('f', 0, -a/2), ('b', 0, a/2), ('l', -a/2, 0), ('r', a/2, 0)): m.row(s, (x, y), a-1.4, n, z+wn[0], wn[1], wn[2], frame='white', pane='lit', arch=True)
        for i in (-1, 1):
            for j in (-1, 1): m.box(i*a/2, j*a/2, z, .9, .9, h+.6, 'navy'); m.cyl(i*a/2, j*a/2, z+h+.6, 2, .6, 0, 4, 'orange', False, pi/4)
    m.box(0, 0, -.6, 9.6, 9.6, 1.6, 'white'); tier(0, 14, 8.4, 2, (6.6, 1.6, 5.6)); tier(14, 11, 6.8, 2, (2.4, 1.4, 6.6))
    for s, x, y in (('f', 0, -4.2), ('b', 0, 4.2)): m.win(x, y, .4, 2.6, 5, s, 'white', 'orange', arch=True)
    m.cyl(0, 0, 25, 9, 2.7, 2.6, 8, 'blue', False, pi/8)
    for i in range(8):
        a = i*pi/4; M = Matrix.Rotation(a, 4, 'Z')
        with m.by(M): m.win(0, -2.5, 26.4, 1.1, 5.8, 'f', 'white', 'lit', arch=True); 
        b = a+pi/8; m.beam((2.9*cos(b), 2.9*sin(b), 25), (2.8*cos(b), 2.8*sin(b), 34.6), .45, .45, 'navy'); m.cyl(2.8*cos(b), 2.8*sin(b), 34.6, 1.5, .36, 0, 4, 'orange', False)
    m.cyl(0, 0, 33.8, .5, 3.1, 3.1, 8, 'cyan', False, pi/8); m.cyl(0, 0, 34.3, 6.5, 2.4, 0, 8, 'orange', False, pi/8); m.beam((0, 0, 40.5), (0, 0, 43), .12, .12, 'gold'); m.box(0, 0, 42, .9, .12, .12, 'gold')
    return m.mesh('SM_Domtoren')
def townhouse():
    m = MB(); m.gable(0, 0, -.5, 6, 11, 6, 3.4, 'wall', 'navy', rot=pi/2)
    for z in (.8, 3.3):
        for s, y in (('f', -3), ('b', 3)): m.row(s, (0, y), 10, 5, z, .9, 1.5, frame='orange', pane='sky', shutter='blue')
        for s, x in (('l', -5.5), ('r', 5.5)): m.row(s, (x, 0), 5, 3, z, .8, 1.4, frame='orange', pane='sky')
    for x in (-3, 0, 3):
        with m.at(x, -1.9, 6.2): m.gable(0, 0, 0, 1.5, 2, 1.2, .9, 'wall', 'navy', .12, .1); m.win(0, -1, .2, .8, .9, 'f', 'orange', 'lit')
    m.box(3.8, 0, 7.5, .9, .9, 2.6, 'orange'); return m.mesh('SM_Stadshuis')

# ---------------------------------------------------------------- molens, turbines, haven
def windmill():
    m = MB(); k = pi/8
    m.turn([(3.5, -.5), (3.25, 2.4)], 8, 'navy', False, k); m.turn([(3.1, 2.4), (2.05, 9.2)], 8, 'white', False, k); m.turn([(3.55, -.5), (3.5, .3)], 8, 'deep', False, k)
    m.turn([(4.5, 2.35), (4.5, 2.6)], 16, 'orange', False)
    for i in range(16):
        a = tau*i/16; b = tau*(i+1)/16; p = lambda q, z, r=4.4: (r*cos(q), r*sin(q), z)
        m.beam(p(a, 2.5), p(a, 3.5), .1, .1, 'orange'); m.beam(p(a, 3.5), p(b, 3.5), .1, .1, 'orange'); m.beam(p(a, 3.05), p(b, 3.05), .06, .06, 'orange')
        if i % 2 == 0: m.beam(p(a, .9, 3.3), p(a, 2.4, 4.3), .13, .13, 'orange')
    m.turn([(2.35, 9.1), (2.4, 9.5), (2.3, 10.2), (1.9, 11.1), (1.1, 11.8), (0, 12.05)], 16, 'orange'); m.turn([(2.45, 9), (2.45, 9.25)], 16, 'navy')
    m.beam((0, -3.0, 10.3), (0, .5, 10.4), .5, .5, 'navy', 8)
    m.beam((0, 1.8, 10.2), (0, 5.2, 4), .16, .16, 'orange'); 
    for s in (-1, 1): m.beam((s*1.8, 1.2, 10), (s*.3, 5.2, 4), .12, .12, 'orange')
    m.win(0, -3.18, 0, 1.1, 2.1, 'f', 'white', 'orange')
    for z, y in ((4, -2.68), (6.8, -2.28)): m.win(0, y, z, .8, 1.2, 'f', 'orange', 'deep')
    for s, x in (('l', -2.5), ('r', 2.5)): m.win(x, 0, 5.4, .7, 1.1, s, 'orange', 'deep')
    return m.mesh('SM_Molen')
def millsails():
    m = MB(); m.beam((0, -.35, 0), (0, .3, 0), .8, .8, 'navy', 10)
    for q in range(4):
        with m.by(Matrix.Rotation(q*pi/2, 4, 'Y')):
            m.beam((0, 0, 0), (0, 0, 8.4), .24, .2, 'orange', up=(0, 1, 0))
            for i in range(14): m.beam((-.25, 0, 1.5+i*.52), (1.35, .0, 1.5+i*.52), .07, .07, 'orange')
            for x in (.45, .9, 1.35): m.beam((x, 0, 1.5), (x, 0, 8.26), .07, .07, 'orange', up=(0, 1, 0))
            m.box(.72, .06, 1.6, 1.1, .03, 6.5, 'amber')
    return m.mesh('SM_Molenwieken')
def turbine():
    m = MB(); m.turn([(.95, -3), (.95, .8), (.62, .9), (.3, 18)], 14, 'cyan'); m.turn([(1.1, -.6), (1.1, .5)], 14, 'orange')
    m.loft([[(x*r, y, 18.3+z*r) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r in ((-1, .42), (.4, .5), (2, .32))], 'cyan'); return m.mesh('SM_Windturbine')
def rotor():
    m = MB()
    with m.by(Matrix.Rotation(pi/2, 4, 'X')): m.turn([(.5, -.2), (.5, .3), (.3, .75), (0, .9)], 12, 'cyan')
    for q in range(3):
        with m.by(Matrix.Rotation(q*tau/3, 4, 'Y')):
            m.loft([[(x*c+o, y*t-.05, z) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))] for z, c, t, o in ((.2, .2, .2, 0), (1.6, .5, .15, .15), (5, .3, .08, .08), (8.6, .06, .03, 0))], 'cyan')
    return m.mesh('SM_Rotor')
def crane():
    m = MB(); c = 'blue'
    for x in (-3, 3):
        for y in (-3.5, 3.5): m.beam((x, y, 0), (x*.9, y*.9, 13), .5, .5, c); m.box(x, y, -.1, 1.2, 1.8, .7, 'deep')
        m.beam((x, -3.5, 5), (x, 3.5, 5), .4, .4, c); m.beam((x*.95, -3.3, 5), (x*.92, 3.2, 12.5), .25, .25, c); m.beam((x*.9, -3.2, 13), (x*.9, 3.2, 13), .5, .5, c)
    for y in (-3.3, 3.3): m.beam((-3, y, 8), (3, y, 8), .4, .4, c); m.beam((-2.7, y*.96, 13), (2.7, y*.96, 13), .5, .5, c)
    for x in (-.8, .8): m.beam((x, -15, 13.6), (x, 9, 13.6), .3, .5, c); 
    for i in range(17): m.beam((-.8 if i % 2 else .8, -15+i*1.45, 13.6), (.8 if i % 2 else -.8, -13.55+i*1.45, 13.6), .14, .14, c)
    m.beam((-2.6, -3, 13), (0, -2.5, 20), .35, .35, c); m.beam((2.6, -3, 13), (0, -2.5, 20), .35, .35, c); m.beam((0, 3, 13.4), (0, -2.5, 20), .25, .25, c)
    m.beam((0, -2.5, 20), (0, -13.5, 13.8), .13, .13, c); m.beam((0, -2.5, 20), (0, -8, 13.8), .13, .13, c); m.beam((0, -2.5, 20), (0, 8.5, 13.8), .13, .13, c)
    m.box(0, 6.4, 13.9, 2.4, 4, 1.9, 'orange'); m.box(0, -7.5, 12.3, 1.2, 1.3, 1.1, 'orange'); m.box(0, -9, 7.6, 2.3, 1, .3, 'orange')
    for x in (-.8, .8): m.beam((x, -9, 7.8), (x, -9, 13.4), .06, .06, 'deep')
    m.box(0, -9, 5.4, 5, 2, 2.1, 'cyan'); return m.mesh('SM_Havenkraan')
def containers(seed):
    m = MB(); r = random.Random(seed)
    for i in range(3):
        for j in range(3):
            for k in range(r.randint(1, 3)):
                c = r.choice(['orange', 'navy', 'cyan', 'blue', 'amber']); x, y, z = (i-1)*2.4, (j-1)*5.4, k*2.1; m.box(x, y, z, 2.1, 5, 2.05, c)
                for q in range(7):
                    for s in (-1, 1): m.box(x+s*1.06, y-2.1+q*.7, z+.15, .08, .25, 1.75, c)
                m.box(x, y-2.52, z+.15, .08, .08, 1.75, 'white')
    return m.mesh(f'SM_Containers{seed}')
def ship():
    m = MB()
    H = lambda z, s, b: [(x*s, y*b, z) for x, y in ((-2.7, -11), (2.7, -11), (3, -4), (3, 6), (1.6, 10.5), (0, 12.5), (-1.6, 10.5), (-3, 6), (-3, -4))]
    m.loft([H(-1.4, .8, .94), H(.4, .96, .98)], 'orange'); m.loft([H(.4, .96, .98), H(2.1, 1.03, 1.03)], 'navy'); m.loft([H(2.1, 1.05, 1.04), H(2.3, 1.05, 1.04)], 'white')
    m.box(0, -8.4, 2.2, 4.4, 3.4, 4.2, 'white'); m.box(0, -8.2, 6.4, 5.2, 2.6, 1.7, 'white'); m.row('b', (0, -6.9), 4.8, 5, 6.8, .7, .8, frame='blue', pane='deep', bars=False); m.cyl(0, -9.4, 8, 2.4, .7, .6, 10, 'orange')
    r = random.Random(2)
    for i in range(2):
        for j in range(3):
            for k in range(r.randint(1, 3)): m.box((i-.5)*2.4, -3.6+j*4.4, 2.3+k*1.7, 2.2, 4.1, 1.65, r.choice(['orange', 'cyan', 'blue', 'amber']))
    m.beam((0, 10.6, 2.2), (0, 10.6, 5.4), .16, .16, 'white'); return m.mesh('SM_Containerschip')
def rowboat():
    m = MB(); o = [(0, 2.5), (.5, 1.7), (.85, .4), (.85, -1), (.6, -2.2), (-.6, -2.2), (-.85, -1), (-.85, .4), (-.5, 1.7)]
    R = lambda s, z, q=1: [(x*s, y*(1-(1-s)*.5), z+(.22 if y > 2 else .1 if y > 1.5 else 0)*q) for x, y in o]
    m.loft([R(.6, -.35, .4), R(.88, 0), R(1, .5)], 'wall', cap1=False); m.loft([R(1.06, .5), R(1.06, .62), R(.9, .62), R(.84, .5), R(.7, .02)], 'navy', cap0=False)
    for y in (-1.5, -.2, 1): m.box(0, y, .33, 1.35, .35, .1, 'navy')
    for s in (-1, 1): m.beam((s*.5, -.6, .7), (s*1.9, .9, .1), .07, .07, 'orange'); m.box(s*2, 1.02, .02, .2, .55, .08, 'orange')
    return m.mesh('SM_Roeiboot')
def sailboat():
    m = MB(); o = [(0, 4), (1, 2), (1.3, -.5), (1, -3), (-1, -3), (-1.3, -.5), (-1, 2)]
    m.loft([[(x*s, y*(.9+.1*s), z) for x, y in o] for s, z in ((.5, -.6), (.9, .2), (1, .9))], 'orange'); m.loft([[(x*s, y*s, z) for x, y in o] for s, z in ((1.05, .85), (1.05, 1))], 'white')
    m.box(0, -1, 1, 1.4, 2, .7, 'white'); m.beam((0, .4, .8), (0, .4, 9.5), .16, .16, 'navy', 8)
    m.loft([[(0, .3, 1.8), (0, -3, 1.9), (.12, -1.4, 2.4)], [(0, .3, 9.2), (0, .1, 9.2), (.02, .2, 9.2)]], 'cyan'); m.loft([[(0, .6, 8), (.01, .65, 8), (0, .62, 7.9)], [(0, 3.7, 1.3), (.35, 2, 1.5), (0, .7, 1.7)]], 'white')
    return m.mesh('SM_Zeilboot')
def lighthouse():
    m = MB(); m.turn([(3.2, -.6), (3.2, .5), (2.9, .6)], 16, 'white', False)
    pr = [(2.3, .5), (2.05, 3.5), (1.8, 7), (1.6, 10), (1.45, 13)]; m.turn(pr, 20, None, matfn=lambda i, j: ('orange', 'white', 'orange', 'white')[i])
    m.turn([(1.4, 12.9), (2.2, 13.3), (2.2, 13.6)], 20, 'navy', False)
    for i in range(14):
        a, b = tau*i/14, tau*(i+1)/14; p = lambda q, z: (2.1*cos(q), 2.1*sin(q), z)
        m.beam(p(a, 13.5), p(a, 14.4), .07, .07, 'navy'); m.beam(p(a, 14.4), p(b, 14.4), .07, .07, 'navy'); m.beam(p(a, 14), p(b, 14), .05, .05, 'navy')
    m.cyl(0, 0, 13.6, 2, 1.05, 1.05, 10, 'lit', False)
    for i in range(10): a = tau*i/10; m.beam((1.08*cos(a), 1.08*sin(a), 13.6), (1.08*cos(a), 1.08*sin(a), 15.6), .1, .1, 'navy')
    m.turn([(1.45, 15.5), (1.4, 15.8), (.9, 16.6), (.2, 17), (.16, 17.5), (0, 17.7)], 16, 'orange'); m.beam((0, 0, 17.4), (0, 0, 19), .07, .07, 'navy')
    m.win(0, -2.32, .5, 1.1, 2.2, 'f', 'white', 'navy')
    for z, y in ((4.4, -2.0), (7.6, -1.77), (10.6, -1.57)): m.win(0, y, z, .6, 1, 'f', 'navy', 'lit')
    m.gable(4.6, 0, -.5, 4, 5, 2.8, 1.8, 'wall', 'navy', rot=pi/2); m.row('f', (4.8, -2), 3.4, 2, .7, .8, 1.1, frame='orange', pane='lit'); return m.mesh('SM_Vuurtoren')

# ---------------------------------------------------------------- bruggetjes en straatmeubilair
def archbridge():
    """Houten boogbrug, 13 lang (y), 3.4 breed."""
    m = MB(); L = 13; W = 3.4; hz = lambda y: 1.7*(1-(2*y/L)**2)-.05; n = 26
    for i in range(n):
        y0 = -L/2+L*i/n; y1 = y0+L/n*.86; m.beam((0, y0, hz(y0)), (0, y1, hz(y1)), W+.3, .14, 'cyan')
    for s in (-1, 1):
        N = 12; Y = [-L/2+L*i/N for i in range(N+1)]
        for a, b in zip(Y, Y[1:]): m.beam((s*W/2, a, hz(a)-.28), (s*W/2, b, hz(b)-.28), .22, .42, 'blue'); m.beam((s*W/2, a, hz(a)+1.05), (s*W/2, b, hz(b)+1.05), .13, .13, 'orange'); m.beam((s*W/2, a, hz(a)+.6), (s*W/2, b, hz(b)+.6), .08, .08, 'orange')
        for y in Y[::1]: m.beam((s*W/2, y, hz(y)-.45), (s*W/2, y, hz(y)+1.22), .16, .16, 'orange')
        for y in (-3, 3): m.beam((s*W/2*.9, y, -2), (s*W/2*.9, y, hz(y)-.3), .3, .3, 'orange')
    return m.mesh('SM_Boogbrug')
def drawbridge():
    """Ophaalbrug, 12 lang (y)."""
    m = MB(); m.box(0, 0, .5, 3.6, 12, .28, 'cyan')
    for s in (-1, 1):
        x = s*1.9; m.beam((x, 1.5, -1.5), (x, 1.5, 6), .35, .35, 'white'); m.beam((x, 5.2, 6.4), (x, -4.8, 6), .3, .38, 'orange'); m.beam((x, -4.7, 6), (x, -4.7, .7), .07, .07, 'navy')
        for y in range(-6, 7, 2): m.beam((x, y, .5), (x, y, 1.7), .12, .12, 'white')
        m.beam((x, -6, 1.7), (x, 6, 1.7), .12, .12, 'white')
    m.beam((-1.9, 1.5, 6), (1.9, 1.5, 6), .3, .4, 'white'); m.beam((-1.9, 5, 6.35), (1.9, 5, 6.35), .8, .7, 'navy'); return m.mesh('SM_Ophaalbrug')
def bicycle():
    m = MB(); c = 'orange'; 
    for y in (-.62, .62):
        for i in range(20): a, b = tau*i/20, tau*(i+1)/20; m.beam((0, y+.42*cos(a), .42+.42*sin(a)), (0, y+.42*cos(b), .42+.42*sin(b)), .06, .06, 'navy')
        for i in range(4): a = pi*i/4; m.beam((0, y+.4*cos(a), .42+.4*sin(a)), (0, y-.4*cos(a), .42-.4*sin(a)), .015, .015, 'white')
    for a, b in (((0, -.62, .42), (0, -.2, .95)), ((0, -.62, .42), (0, -.05, .4)), ((0, -.05, .4), (0, -.24, 1.05)), ((0, -.05, .4), (0, .42, .9)), ((0, -.2, .92), (0, .4, .95)), ((0, .62, .42), (0, .4, 1.15)), ((-.28, .3, 1.15), (.28, .3, 1.15)), ((-.15, -.05, .3), (.15, -.05, .5))): m.beam(a, b, .055, .055, c)
    m.box(0, -.27, 1.05, .2, .32, .08, 'navy'); return m.mesh('SM_Fiets')
def fence():
    m = MB()
    for i in range(6): m.box(0, i*1.5-3.75, -.3, .14, .14, 1.4, 'white')
    for z in (.45, .85): m.box(0, 0, z, .07, 7.7, .12, 'white')
    return m.mesh('SM_Hek')
def hexpillar():
    m = MB(); m.turn([(.95, -.5), (.95, 4.1), (.82, 4.25), (0, 5.3)], 6, 'cyan', False); m.turn([(1.1, -.5), (1.1, .15)], 6, 'blue', False); return m.mesh('SM_Grenspaal')
def lamp():
    m = MB(); m.turn([(.2, -.2), (.16, .3), (.07, .5), (.05, 3)], 8, 'navy'); m.turn([(.12, 3), (.24, 3.5)], 6, 'lit', False); m.turn([(.32, 3.5), (0, 3.85)], 6, 'navy', False); return m.mesh('SM_Lantaarn')
def bench():
    m = MB()
    for x in (-.8, .8): m.box(x, 0, -.1, .1, .5, .5, 'navy'); m.beam((x, .2, .3), (x, .32, .95), .1, .1, 'navy')
    for y in (-.18, 0, .18): m.box(0, y, .42, 2, .14, .07, 'orange')
    for z in (.6, .8): m.box(0, .3, z, 2, .07, .13, 'orange')
    return m.mesh('SM_Bank')
def sheep():
    m0 = [(0, 0, .75, .42, .62, .4), (0, .35, .85, .34, .3, .32), (0, -.35, .8, .36, .34, .36)]
    def ex(m):
        m.loft([[(x*.8, .62, .95+y) for x, y in ((-.16, -.18), (.16, -.18), (.13, .16), (-.13, .16))], [(x*.6, .98, .82+y) for x, y in ((-.16, -.14), (.16, -.14), (.13, .12), (-.13, .12))]], 'navy')
        for x in (-.2, .2):
            for y in (-.32, .32): m.box(x, y, -.05, .11, .11, .5, 'navy')
    return blobmesh('SM_Schaap', m0, 'cloud', .1, 420, ex, 2)
def carriage(front=False):
    m = MB(); c = 'amber'; L = 9
    prof = lambda s, y, z0=0: [(-1.25*s, y, .75+z0), (1.25*s, y, .75+z0), (1.3*s, y, 2), (1.2*s, y, 3), (.8*s, y, 3.4*s+3.4*(1-s)*.8), (-.8*s, y, 3.4*s+3.4*(1-s)*.8), (-1.2*s, y, 3), (-1.3*s, y, 2)]
    m.loft([prof(1, -L/2), prof(1, L/2)]+([prof(.9, L/2+.9), prof(.62, L/2+1.7, .1)] if front else []), c)
    for s, x in (('l', -1.27), ('r', 1.27)): m.row(s, (x, 0), 8.4, 6, 1.75, 1, .85, frame='blue', pane='sky', bars=False, t=.06)
    for x in (-1.3, 1.3): m.box(x, 0, 1, .06, L, .4, 'blue')
    if front: m.box(0, L/2+1.1, 2.1, 1.7, .9, .75, 'deep')
    for y in (-3, 3): m.box(0, y, .15, 1.9, 2, .6, 'deep')
    return m.mesh('SM_Trein'+('kop' if front else 'stel'))
