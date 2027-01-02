"""Models the sports car and writes sports-car.glb (open it in any 3D program)
and sports-car.js (the same file as text, so the game needs no fetch).
Run: python3 models/build.py      Units: metres, +z forward, +y up."""
import base64, json, math, pathlib, struct
D = pathlib.Path(__file__).parent
WZ, WY, WR, ARCH = 1.36, .355, .355, .415     # wheel z, height, radius, arch radius

def curve(pts):
    """smooth (monotone-ish cubic) interpolation through (t, value) pairs"""
    pts = sorted(pts)
    def f(t):
        if t <= pts[0][0]: return pts[0][1]
        if t >= pts[-1][0]: return pts[-1][1]
        i = max(k for k in range(len(pts) - 1) if pts[k][0] <= t)
        def m(k):
            a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
            return (b[1] - a[1]) / (b[0] - a[0])
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; h = x1 - x0; u = (t - x0) / h
        return (2*u**3 - 3*u*u + 1)*y0 + (u**3 - 2*u*u + u)*h*m(i) + (3*u*u - 2*u**3)*y1 + (u**3 - u*u)*h*m(i + 1)
    return f

parts = {}                                    # node -> material -> [positions, normals, indices]
def add(node, mat, verts, norms, tris):
    P, N, I = parts.setdefault(node, {}).setdefault(mat, [[], [], []]); b = len(P)
    P += verts; N += norms; I += [b + i for t in tris for i in t]
def unit(v):
    l = math.sqrt(sum(c*c for c in v)) or 1; return tuple(c / l for c in v)
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def flat(node, mat, quads):
    for q in quads:
        n = unit(cross(sub(q[1], q[0]), sub(q[2], q[0])))
        add(node, mat, list(q), [n]*len(q), [(0, i, i + 1) for i in range(1, len(q) - 1)])
def box(node, mat, c, s, taper=1, sweep=0):
    """taper narrows the front (+z) end, sweep raises it"""
    x, y, z = c; a, b, d = (k / 2 for k in s)
    v = [(x+i*a*(taper if k > 0 else 1), y+j*b+(sweep if k > 0 else 0), z+k*d) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    flat(node, mat, [[v[i] for i in f] for f in ((0,1,3,2), (4,6,7,5), (0,4,5,1), (2,3,7,6), (0,2,6,4), (1,5,7,3))])

def grid(node, G, mat_of, keep=lambda *a: True):
    """G[i][j] = points of the left half; mirrored, smooth-shaded, one material per face"""
    R, K = len(G), len(G[0]); N = [[(0, 0, 0)]*K for _ in range(R)]
    F = [(i, j) for i in range(R - 1) for j in range(K - 1) if keep(i, j)]
    for i, j in F:
        a, b, c, d = G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]
        n = cross(sub(c, a), sub(d, b))
        for p, q in ((i, j), (i+1, j), (i+1, j+1), (i, j+1)): N[p][q] = tuple(x + y for x, y in zip(N[p][q], n))
    for i in range(R):                        # the centre line is shared by both halves
        N[i][-1] = (0, N[i][-1][1], N[i][-1][2])
    by = {}
    for i, j in F: by.setdefault(mat_of(i, j), []).append((i, j))
    for m, fs in by.items():
        ids = {}; V = []; M = []; T = []
        def v(i, j):
            if (i, j) not in ids: ids[i, j] = len(V); V.append(G[i][j]); M.append(unit(N[i][j]))
            return ids[i, j]
        for i, j in fs:
            a, b, c, d = v(i, j), v(i+1, j), v(i+1, j+1), v(i, j+1); T += [(a, b, c), (a, c, d)]
        add(node, m, V, M, T)
        add(node, m, [(-x, y, z) for x, y, z in V], [(-x, y, z) for x, y, z in M], [(a, c, b) for a, b, c in T])

# ---- body shell: cross-sections from tail to nose
width = curve([(-2.2, .90), (-1.9, .97), (-1.36, 1.01), (-.6, .93), (.1, .89), (.7, .92), (1.36, .985), (1.8, .93), (2.1, .80), (2.3, .58)])
deck = curve([(-2.2, .86), (-1.9, .90), (-1.36, .88), (-.6, .84), (.3, .80), (.9, .74), (1.36, .665), (1.8, .58), (2.1, .50), (2.3, .42)])
crest = curve([(-2.2, .87), (-1.9, .93), (-1.36, .965), (-.7, .86), (.1, .79), (.75, .79), (1.36, .825), (1.75, .70), (2.1, .52), (2.3, .42)])
floor = curve([(-2.2, .36), (-1.9, .22), (-1.4, .16), (1.5, .15), (2.0, .16), (2.3, .22)])
NS, NP = 120, 34
def section(z):
    w, t, c, b = width(z), deck(z), crest(z), floor(z)
    knots = [(0, w*.90, b), (.10, w*.975, b+.05), (.24, w*.985, b+.16), (.40, w*.965, (b+c)/2+.0), (.55, w, c-.14), (.66, w*.965, c-.045), (.75, w*.86, c), (.86, w*.62, t+(c-t)*.28), (1, 0, t)]
    fx, fy = curve([(k[0], k[1]) for k in knots]), curve([(k[0], k[2]) for k in knots])
    return [(max(0, fx(j/NP)), fy(j/NP), z) for j in range(NP + 1)]
Z = [-2.2 + 4.5*i/NS for i in range(NS + 1)]
G = [section(z) for z in Z]; inside = [[False]*(NP+1) for _ in Z]
for i, row in enumerate(G):                   # push points inside a wheel arch out to its edge
    for j, (x, y, z) in enumerate(row):
        for s in (1, -1):
            dz, dy = z - s*WZ, y - WY; r = math.hypot(dz, dy)
            if r < ARCH and x > .6 and j < NP*.72:
                inside[i][j] = True; row[j] = (x, WY + dy/(r or 1)*ARCH, s*WZ + dz/(r or 1)*ARCH)
def body_mat(i, j):
    z, t = (Z[i]+Z[i+1])/2, (j+.5)/NP
    if t < .11: return 'dark'
    if .95 < z < 1.45 and .90 < t < .96: return 'dark'                               # bonnet vents
    return 'paint'
grid('body', G, body_mat, lambda i, j: not all(inside[p][q] for p in (i, i+1) for q in (j, j+1)))
for row, s, m in ((G[-1], 1, 'paint'), (G[0], -1, 'dark')):   # close nose and tail
    full = row + [(-x, y, z) for x, y, z in reversed(row[:-1])]; c = (0, sum(p[1] for p in full)/len(full), row[0][2]+s*.02); n = len(full)
    add('body', m, full+[c], [(0, 0, s)]*(n+1), [((i, i+1, n) if s > 0 else (i+1, i, n)) for i in range(n-1)] + [((n-1, 0, n) if s > 0 else (0, n-1, n))])

def patch(mat, z0, z1, lo, hi, lift=.007, n=18, k=8):
    """a smooth-edged panel laid just above the shell, between profile heights lo(u) and hi(u)"""
    P = []
    for a in range(n + 1):
        u = a/n; row = section(z0 + (z1-z0)*u); q = []
        for b in range(k + 1):
            t = (lo(u) + (hi(u)-lo(u))*b/k)*NP; m = min(NP-1, int(t)); f = t-m; A, B = row[m], row[m+1]
            o = unit((B[1]-A[1], -(B[0]-A[0]), 0)); q.append((A[0]+(B[0]-A[0])*f+o[0]*lift, A[1]+(B[1]-A[1])*f+o[1]*lift, A[2]+lift*.6))
        P.append(q)
    fn = [[unit(cross(sub(P[min(n, a+1)][b], P[max(0, a-1)][b]), sub(P[a][min(k, b+1)], P[a][max(0, b-1)]))) for b in range(k+1)] for a in range(n+1)]
    V = [v for q in P for v in q]; M = [v for q in fn for v in q]; w = k+1
    T = [t for a in range(n) for b in range(k) for t in ((a*w+b, (a+1)*w+b, (a+1)*w+b+1), (a*w+b, (a+1)*w+b+1, a*w+b+1))]
    add('body', mat, V, M, T); add('body', mat, [(-x, y, z) for x, y, z in V], [(-x, y, z) for x, y, z in M], [(a, c, b) for a, b, c in T])
bulge = lambda u: max(.06, math.sqrt(max(0, 1-(2*u-1)**2)))   # never zero: a closed tip has no normal
patch('dark', 1.66, 2.10, lambda u: .735-.045*u-.055*bulge(u), lambda u: .735-.045*u+.075*bulge(u))
patch('head', 1.71, 2.06, lambda u: .735-.045*u-.030*bulge(u), lambda u: .735-.045*u+.028*bulge(u), .014)
patch('dark', -.92, -.34, lambda u: .465-.13*(1-u)**.7, lambda u: .475+.11*(1-u)**.7)

# ---- cabin: glass with painted roof and pillars
top = curve([(-1.75, .885), (-1.3, 1.0), (-.8, 1.125), (-.3, 1.185), (.05, 1.165), (.4, 1.02), (.95, .735)])
foot = curve([(-1.75, .50), (-1.2, .70), (-.6, .80), (.1, .79), (.5, .74), (.95, .60)])
CZ = [-1.75 + 2.7*i/60 for i in range(61)]; CP = 20; H = []
for z in CZ:
    w, h, b = foot(z), top(z), min(deck(z) - .03, top(z) - .02); up = h - b; f = min(1, up/.3)
    knots = [(0, w, b), (.3, w*(1-.09*f), b+up*.48), (.55, w*(1-.22*f), b+up*.84), (.72, w*(1-.38*f), b+up*.965), (1, 0, h)]
    fx, fy = curve([(k[0], k[1]) for k in knots]), curve([(k[0], k[2]) for k in knots]); H.append([(max(0, fx(j/CP)), fy(j/CP), z) for j in range(CP+1)])
def cabin_mat(i, j):
    z, t = (CZ[i]+CZ[i+1])/2, (j+.5)/CP
    if -.95 < z < -.02 and t > .55: return 'paint'      # roof
    if .5 < t < .62: return 'paint'                     # pillars
    if t < .55 and (-.62 < z < -.52 or z < -1.05): return 'paint'
    return 'glass'
grid('body', H, cabin_mat)

# ---- details
box('body', 'dark', (0, .315, 2.27), (.98, .12, .12), .94)
for s in (-1, 1):
    box('body', 'dark', (s*.70, .31, 2.07), (.20, .17, .2), .8)
    box('body', 'paint', (s*.97, .87, .50), (.20, .11, .17), .8); box('body', 'dark', (s*.87, .82, .5), (.14, .035, .06))
    box('body', 'dark', (s*.60, 1.02, -1.98), (.05, .27, .2)); box('body', 'dark', (s*.90, 1.17, -2.03), (.03, .16, .40))
    box('body', 'dark', (s*.95, .17, 0), (.10, .06, 1.75)); box('body', 'dark', (s*.3, .25, -2.2), (.03, .2, .22)); box('body', 'dark', (s*.62, .25, -2.2), (.03, .2, .22))
box('body', 'dark', (0, .155, 2.14), (1.55, .03, .34), .72)
box('body', 'paint', (0, 1.165, -2.03), (1.80, .035, .34), 1, -.03)
box('body', 'tail', (0, .745, -2.225), (1.62, .05, .03)); box('body', 'dark', (0, .28, -2.15), (1.5, .09, .2))
for s in (-1, 1): box('body', 'tail', (s*.70, .69, -2.225), (.24, .09, .035))
def ring(node, mat, prof, cx, cy, cz, n=28, axis='x'):
    """turn a (along, radius) profile round an axis"""
    V, M, T = [], [], []; k = len(prof)
    for a in range(n + 1):
        t = a/n*2*math.pi; c, s = math.cos(t), math.sin(t)
        for q, (u, r) in enumerate(prof):
            p0, p1 = prof[max(0, q-1)], prof[min(k-1, q+1)]; nu, nr = -(p1[1]-p0[1]), p1[0]-p0[0]
            if axis == 'x': V.append((cx+u, cy+r*c, cz+r*s)); M.append(unit((nu, nr*c, nr*s)))
            else: V.append((cx+r*s, cy+r*c, cz+u)); M.append(unit((nr*s, nr*c, nu)))
    for a in range(n):
        for q in range(k-1):
            i = a*k+q; T += [(i, i+1, i+k), (i+1, i+k+1, i+k)] if axis == 'x' else [(i, i+k, i+1), (i+1, i+k, i+k+1)]
    add(node, mat, V, M, T)
mark = None
for s in (-1, 1):
    for x in (.40, .52): ring('body', 'chrome', [(-.10, .035), (-.10, .05), (.08, .05)], s*x, .36, -2.2, 14, 'z')
    mark = mark or len(parts['body']['dark'][0])
    for z in (WZ, -WZ):                       # wheel wells
        ring('body', 'dark', [(-.02, .01), (-.02, ARCH+.004), (.33, ARCH+.004)] if s > 0 else [(-.33, ARCH+.004), (.02, ARCH+.004), (.02, .01)], s*.58, WY, z)
P = parts['body']['dark'][0]                  # keep the wells under the bonnet and above the sill
for i in range(mark, len(P)):
    x, y, z = P[i]; P[i] = (x, min(max(y, .17), .62 if z > 0 else .74), z)
# ---- wheels, each centred on its own node
places = {}
for fz, nz in ((WZ, 'front'), (-WZ, 'back')):
    for s, nx in ((1, 'left'), (-1, 'right')):
        n = f'wheel-{nz}-{nx}'; places[n] = (s*.845, WY, fz); w = .125 if nz == 'front' else .14
        ring(n, 'tyre', [(-w, .25), (-w, .325), (-w+.03, WR), (w-.03, WR), (w, .325), (w, .25)], 0, 0, 0)
        ring(n, 'chrome', [(s*(w-.01), .262), (s*(w+.004), .25), (s*(w-.03), .232), (s*(w-.13), .225)][::s], 0, 0, 0)
        ring(n, 'dark', [(s*(w-.13), .24), (s*(w-.13), .005)][::s], 0, 0, 0); ring(n, 'chrome', [(s*(w-.11), .17), (s*(w-.10), .17), (s*(w-.10), .05)][::s], 0, 0, 0, 20)
        for k in range(10):                   # five double spokes
            t = (k//2)/5*2*math.pi + (.13 if k % 2 else -.13); c, d = math.cos(t), math.sin(t); q = []
            for r, h, x in ((.03, .02, w-.035), (.24, .016, w-.012)):
                q += [(s*x, r*c-h*d, r*d+h*c), (s*x, r*c+h*d, r*d-h*c), (s*(x-.035), r*c+h*d, r*d-h*c), (s*(x-.035), r*c-h*d, r*d+h*c)]
            flat(n, 'chrome', [[q[i] for i in (f if s > 0 else f[::-1])] for f in ((0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7))])
        ring(n, 'chrome', [(s*(w-.05), .05), (s*(w-.02), .045), (s*(w-.015), .001)][::s], 0, 0, 0, 14)

# ---- write glTF 2.0
looks = {'paint': ([.8, .02, .02, 1], .1, .3), 'glass': ([.01, .03, .04, 1], .3, .05), 'dark': ([.012, .014, .017, 1], .1, .55), 'tyre': ([.01, .01, .011, 1], 0, .95), 'chrome': ([.75, .78, .8, 1], 1, .2), 'head': ([1, 1, .95, 1], 0, .2), 'tail': ([1, .03, .01, 1], 0, .3)}
names = list(looks); buf = b''; acc = []; views = []; meshes = []; nodes = []; tris = 0
def put(data, fmt, kind, target, lim=False):
    global buf
    flatd = [c for v in data for c in (v if isinstance(v, tuple) else (v,))]; raw = struct.pack(f'<{len(flatd)}{fmt}', *flatd); raw += b'\0'*(-len(raw) % 4)
    views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(raw), 'target': target}); buf += raw
    a = {'bufferView': len(views)-1, 'componentType': {'f': 5126, 'H': 5123}[fmt], 'count': len(data), 'type': kind}
    if lim: a['min'] = [struct.unpack('<f', struct.pack('<f', min(v[i] for v in data)))[0] for i in range(3)]; a['max'] = [struct.unpack('<f', struct.pack('<f', max(v[i] for v in data)))[0] for i in range(3)]
    acc.append(a); return len(acc)-1
for node, mats in parts.items():
    prims = []
    for m, (P, N, I) in mats.items():
        assert len(P) < 65536; tris += len(I)//3
        prims.append({'attributes': {'POSITION': put(P, 'f', 'VEC3', 34962, True), 'NORMAL': put(N, 'f', 'VEC3', 34962)}, 'indices': put(I, 'H', 'SCALAR', 34963), 'material': names.index(m)})
    meshes.append({'name': node, 'primitives': prims}); nodes.append({'name': node, 'mesh': len(meshes)-1, **({'translation': places[node]} if node in places else {})})
doc = {'asset': {'version': '2.0', 'generator': 'island race build.py'}, 'scene': 0, 'scenes': [{'name': 'sports-car', 'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes,
       'materials': [{'name': k, 'pbrMetallicRoughness': {'baseColorFactor': c, 'metallicFactor': m, 'roughnessFactor': r}, 'doubleSided': True} for k, (c, m, r) in looks.items()], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}
j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
glb = struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(buf)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(buf), b'BIN\0') + buf
(D/'sports-car.glb').write_bytes(glb); (D/'sports-car.js').write_text('/* made by build.py from sports-car.glb */\nwindow.CAR_GLB="'+base64.b64encode(glb).decode()+'";\n')
print(tris, 'triangles', len(glb), 'bytes')
