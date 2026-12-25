"""Lo que el atlas no trae, modelado a mano: oído interno, sinapsis, zónula, nervio vago, célula…"""
import bpy, bmesh, math, random, os, re
from mathutils import Vector, Matrix, noise
D = os.path.dirname(os.path.abspath(__file__)); tau = math.tau
def obj(n, d, m=None):
    o = bpy.data.objects.new(n, d); bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o
def tubo(pts, rad, m, res=10, cerrado=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = not cerrado; s.use_cyclic_u = cerrado; s.order_u = 4; s.resolution_u = 6
    for i, (p, q) in enumerate(zip(s.points, pts)): p.co = (*q, 1); p.radius = rad(i / (len(pts) - 1)) if callable(rad) else rad
    return obj('t', c, m)
def bola(loc, r, m, esc=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc); o = bpy.context.object; o.scale = esc; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def fundir(obs, m, voxel=.03, suave=6):
    """Une varias piezas en una sola superficie continua."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True) if len(obs) == 1 else None; bpy.ops.object.join(); o = bpy.context.object
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = suave; bpy.ops.object.convert(target='MESH'); o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
def grupo(obs, mat):
    for o in obs: o.matrix_world = mat @ o.matrix_world
def vidrio(M, col, rug=.05, ior=1.33):
    m = bpy.data.materials.new('g'); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Transmission Weight'].default_value = 1; p.inputs['Roughness'].default_value = rug; p.inputs['IOR'].default_value = ior; return m
def liso(col, rug=.35, em=0, coat=.5, metal=0):
    m = bpy.data.materials.new('l'); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rug; p.inputs['Coat Weight'].default_value = coat; p.inputs['Metallic'].default_value = metal
    if em: p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = em
    return m
def ver(M, vista, zoom=.85, obs=None, lente=70):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in obs or [x for x in bpy.data.objects if x.type in ('MESH', 'CURVE')]:
        e = o.evaluated_get(dg); me = e.to_mesh(); V = list(me.vertices); P += [o.matrix_world @ v.co for v in V[::max(1, len(V) // 800)]]
    return M.encuadrar(P, vista, zoom, lente)
def foco(c, f):
    cam = bpy.context.scene.camera; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = f; cam.data.dof.focus_distance = (cam.location - Vector(c)).length

# --- oído interno y huesecillos (unidades: 1 = 4 mm aprox.) ---
def caracol(M, mat):
    V = 2.6; n = 90; pts = []
    for i in range(n):
        t = i / (n - 1); a = t * V * tau; r = 1.12 * (1 - t) ** .85 + .16; pts.append((r * math.cos(a), r * math.sin(a), .2 + 1.15 * t ** .9))
    return tubo(pts, lambda t: .4 * (1 - t) ** .75 + .13, mat, 14)
def laberinto(M, mat, coc):
    c = caracol(M, coc); fin = Vector((1.28, 0, .2)); v = fin + Vector((.55, -1.1, .1)); a = []
    a.append(bola(v, .52, mat, (1.0, 1.35, .95))); a.append(tubo([fin + Vector((0, .1, 0)), fin + Vector((.12, -.35, .02)), v], .4, mat))
    u = v + Vector((.25, -.75, .15)); a.append(bola(u, .5, mat, (1.1, 1, 1)))
    for eje1, eje2, R in ((Vector((.25, -.5, 1)), Vector((1, .1, -.1)), 1.05), (Vector((.1, -1, .25)), Vector((-.3, .1, 1)), 1.05), (Vector((1, -.25, 0)), Vector((0, -1, -.15)), .9)):
        e1 = eje1.normalized(); e2 = (eje2 - eje2.dot(e1) * e1).normalized(); cen = u + e1 * R * .82; pts = [cen + (e1 * math.cos(x) + e2 * math.sin(x)) * R for x in [math.radians(-152 + i * 304 / 40) for i in range(41)]]; pts = [u] + pts + [u]
        a.append(tubo(pts, lambda t: .15 + .17 * math.exp(-((t - .1) / .05) ** 2), mat, 12))
    return c, fundir(a, mat, .035, 8)
def dificil_c(M):
    cart = M.tejido((.72, .45, .42), (.95, .74, .68), .3, .7, .25, 1.4, .2, ((.6, .08, .08), 2.2, .45)); c, l = laberinto(M, cart, M.T['foco']())
    n = [tubo([(0, 0, .4), (.02, .05, -.4), (-.25 + random.uniform(-.1, .1), .25 + random.uniform(-.12, .12), -1.2), (-.9 + random.uniform(-.2, .2), .7 + random.uniform(-.2, .2), -2.1)], .1, M.T['nervio']()) for _ in range(14)]
    ver(M, (-.25, -.75, .95), .9, [c, l])
def estribo(M, mat):
    a = [bola((0, 0, 1.32), .17, mat, (1, .85, .8)), tubo([(0, 0, 1.3), (0, 0, 1.08)], .105, mat)]
    a.append(tubo([(0, 0, 1.12), (-.2, 0, 1.0), (-.42, 0, .66), (-.5, 0, .3), (-.52, 0, .02)], lambda t: .085 - .015 * math.sin(t * math.pi), mat)); a.append(tubo([(0, 0, 1.12), (.24, 0, 1.02), (.54, 0, .7), (.62, 0, .32), (.58, 0, .02)], lambda t: .1 - .02 * math.sin(t * math.pi), mat))
    a.append(bola((.03, 0, -.02), 1, mat, (.76, .34, .055))); a.append(tubo([(.03 + .73 * math.cos(i * tau / 32), .32 * math.sin(i * tau / 32), -.02) for i in range(32)], .05, mat, cerrado=True)); return fundir(a, mat, .016, 5)
def huesecillos(M, mat, matE):
    e = estribo(M, matE); y = [bola((-1.55, .1, 2.65), .42, mat, (1, .8, 1.1)), tubo([(-1.5, .1, 2.7), (-2.0, .35, 2.95), (-2.35, .5, 3.05)], lambda t: .26 - .16 * t, mat), tubo([(-1.4, .1, 2.6), (-.9, .05, 2.45), (-.4, 0, 2.05), (-.1, 0, 1.65), (0, 0, 1.52)], lambda t: .27 - .17 * t, mat), bola((0, 0, 1.52), .13, mat, (1, 1, .6))]
    m = [bola((-1.45, -.55, 3.05), .48, mat, (.95, .95, 1.1)), tubo([(-1.45, -.55, 2.9), (-1.35, -.75, 2.4), (-1.2, -.85, 2.0), (-.95, -1.0, 1.2), (-.75, -1.1, .35)], lambda t: .24 - .14 * t, mat), tubo([(-1.3, -.8, 2.2), (-1.65, -1.1, 2.15)], lambda t: .12 - .05 * t, mat)]
    return e, fundir(y, mat, .03, 6), fundir(m, mat, .03, 6)
def dificil_e(M):
    h = M.tejido((.55, .4, .22), (.86, .74, .53), .5, .25, .15, 1.6, .3, None, None, 14); e, y, m = huesecillos(M, h, M.T['huesoroj']()); ver(M, (.35, -1, .12), .62, [e]); cam = bpy.context.scene.camera; foco(e.matrix_world.translation + Vector((0, 0, .6)), 1.2)
def medio_o(M):
    piel = M.tejido((.62, .36, .25), (.82, .55, .41), .5, .15, .3, 1, .12); ear = [M.pieza(k, piel) for k in M.buscar(r'^ear$')][0]; xs = [(ear.matrix_world @ v.co) for v in ear.data.vertices]; cx = (min(p.x for p in xs) + max(p.x for p in xs)) / 2; M.borra(ear, lambda p: p.x < cx); P = M.puntos([ear]); c = sum(P, Vector()) / len(P); lo = min(p.x for p in P); K = Matrix.Translation(Vector((lo, c.y, c.z))) @ Matrix.Scale(.1, 4)
    for k in M.buscar(r'^skin$'): M.pieza(k, M.velo((.3, .6, .95), .8, .004, 6))
    base = Vector((0, 0, 0)); canal = [base + Vector((.5, -.35, -.05)), base + Vector((0, -.3, 0)), base + Vector((-.9, -.25, .1)), base + Vector((-1.9, -.3, .02))]; rosa = M.tejido((.75, .35, .28), (.92, .55, .45), .4, .4, .3, 1.5, .2); t = tubo(canal, lambda t: .52 - .12 * t, M.velo((1, .6, .5), .9, .12, 1.5), 16)
    d = canal[-1]; s = .52; tim = bola(d, .55, rosa, (.08, 1, 1)); tim.rotation_euler = (0, .35, 0)
    h = M.T['hueso'](); g = list(huesecillos(M, h, M.T['huesoroj']())); R = Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Rotation(math.radians(180), 4, 'Z'); grupo(g, Matrix.Translation(d + Vector((-1.75, -.15, .1))) @ Matrix.Scale(.58, 4) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    c1, l1 = laberinto(M, M.tejido((.5, .35, .7), (.75, .6, .92), .3, .7, .25, 1.4, .2), M.T['foco']()); grupo([c1, l1], Matrix.Translation(d + Vector((-3.0, .1, -.1))) @ Matrix.Scale(.85, 4) @ Matrix.Rotation(math.radians(80), 4, 'X') @ Matrix.Rotation(math.radians(200), 4, 'Z'))
    bpy.context.view_layer.update(); pro = [t, tim, c1, l1] + g; grupo(pro, K); bpy.context.view_layer.update(); print('SIN', [(o.name, [round(x, 2) for x in (sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8)], [round(x, 3) for x in o.dimensions]) for o in [ear] + pro]); ver(M, (.5, -1, .1), .95, [ear, t, c1, l1])

def medio_s(M):
    random.seed(8); az = M.tejido((.1, .18, .5), (.25, .4, .8), .35, .6, .3, 1.2, .3); mem = M.velo((.45, .65, 1), .95, .1, 1.5); perf = [(.42, 5), (.42, 3.9), (.55, 3.1), (1.0, 2.45), (1.55, 1.75), (1.78, 1.1), (1.62, .62), (1.2, .42), (.6, .36), (0, .35)]
    def torno(p, m, esp=1):
        me = bpy.data.meshes.new('r'); n = 96; vs = [(r * math.cos(a * tau / n), r * math.sin(a * tau / n), z) for r, z in p for a in range(n)]; me.from_pydata(vs, [], [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(len(p) - 1) for a in range(n)]); o = obj('r', me, m); [setattr(q, 'use_smooth', True) for q in me.polygons]; o.modifiers.new('s', 'SUBSURF').render_levels = 2; return o
    a = torno(perf, mem); post = [(0, -.3), (.6, -.31), (1.25, -.36), (1.7, -.55), (1.85, -1.0), (1.6, -1.6), (1.0, -2.2), (.7, -2.9), (.75, -3.8), (1.2, -4.6), (2.6, -5.1)]
    b = torno(post, M.tejido((.45, .12, .35), (.75, .3, .55), .38, .6, .3, 1.3, .35)); ve = M.tejido((.9, .4, .05), (1, .65, .2), .25, .8, .2, 2, .1); Q = []
    for _ in range(4000):
        z = random.uniform(.62, 2.6); R = 1.35 if z < 1.5 else 1.35 - (z - 1.5) * .7; t = random.uniform(0, tau); r = R * math.sqrt(random.random()); p = Vector((r * math.cos(t), r * math.sin(t), z))
        if all((p - q).length > .37 for q in Q): Q.append(p); bola(p, .165, ve, seg=24)
    br = liso((1, .75, .2), .3, 5)
    for _ in range(150): t = random.uniform(0, tau); r = 1.25 * math.sqrt(random.random()); bola((r * math.cos(t), r * math.sin(t), random.uniform(-.24, .3)), .038, br, seg=12)
    rc = liso((.2, .85, .75), .3, .4)
    for i in range(34): t = i * 2.4; r = .2 * math.sqrt(i); r = min(r, 1.2); z = -.31 - .05 * r * r; bola((r * math.cos(t), r * math.sin(t), z), .085, rc, (1, 1, 1.4), 20)
    for i in range(3): bola((random.uniform(-.2, .2), random.uniform(-.2, .2), 3.0 + i * .8), .2, M.tejido((.7, .15, .1), (.9, .3, .2), .3), (.8, .8, 1.7))
    ver(M, (.2, -1, .16), .8, [o for o in bpy.data.objects if o.type == 'MESH' and max(abs((o.matrix_world @ Vector(c)).z) for c in o.bound_box) < 3.4])

def dificil_z(M):
    random.seed(5); l = bola((0, 0, 0), 1, vidrio(M, (1, .93, .74), .02, 1.24), (1, 1, .46), 128); fib = liso((.95, .93, .85), .3, .25, .6)
    cil = M.tejido((.2, .07, .04), (.45, .19, .11), .4, .5, .15, 2, .5); n = 72; R = 1.62; me = bpy.data.meshes.new('c'); k = 720; h = 20; vs = []
    for i in range(k):
        a = i * tau / k; s = abs(math.sin(a * n / 2)) ** .7; ent = .3 * s * (.8 + .4 * noise.noise(Vector((math.cos(a) * 9, math.sin(a) * 9, 0))))
        for q in range(h): b = q * tau / h; c = math.cos(b); r = R + .42 + c * .42 - (ent if c < 0 else 0) * abs(c); vs.append((r * math.cos(a), r * math.sin(a), .3 * math.sin(b) * (1 if c < .2 else .8)))
    me.from_pydata(vs, [], [(i * h + q, i * h + (q + 1) % h, ((i + 1) % k) * h + (q + 1) % h, ((i + 1) % k) * h + q) for i in range(k) for q in range(h)]); o = obj('c', me, cil); [setattr(p, 'use_smooth', True) for p in me.polygons]
    for i in range(230): a = i * tau / 230 + random.uniform(-.008, .008); lado = random.choice((-1, 0, 1)); p = Vector((math.cos(a) * (.985 - .05 * abs(lado)), math.sin(a) * (.985 - .05 * abs(lado)), .12 * lado)); q = Vector((math.cos(a) * 1.78, math.sin(a) * 1.78, random.uniform(-.1, .1))); m = (p + q) / 2 + Vector((0, 0, -.015)); tubo([p, m, q], .0062, fib, 2)
    ver(M, (.3, -.62, 1), .86, [o])

def franja(M, obs, z, dz=.035):
    P = [p for o in obs for p in [o.matrix_world @ v.co for v in list(o.data.vertices)] if abs(p.z - z) < dz]; return sum(P, Vector()) / len(P) if P else None
def dificil_n(M):
    v = M.T; hu = v['huesof'](); 
    for k in M.buscar(M.CRANEO + '|^mandible$|' + M.COSTILLA + '|' + M.VERT): M.pieza(k, hu)
    for k in M.buscar(r'^skin$'): M.pieza(k, v['piel']())
    co = [M.pieza(k, v['corazonf']()) for k in M.buscar(M.CORAZON)][0]; es = [M.pieza(k, v['tenue']()) for k in M.buscar(r'^stomach$')][0]; pu = [M.pieza(k, v['pulmonf']()) for k in M.buscar(M.PULMON)]; ef = [M.pieza(k, v['tenue']()) for k in M.buscar(r'^esophagus$')][0]; bu = [M.pieza(k, v['tronco']()) for k in M.buscar(M.TRONCO)]
    ner = liso((1, .72, .08), .3, .35); bpy.context.view_layer.update(); bz = M.puntos([o for o in bu if 'medulla' in o.name]); top = sum(bz, Vector()) / len(bz); ez = [p.z for p in M.puntos([ef])]; e0, e1 = max(ez), min(ez); sp = M.puntos([es]); sc = sum(sp, Vector()) / len(sp); ho = M.puntos([co]); hc = sum(ho, Vector()) / len(ho); todos = [ef]
    random.seed(6)
    for lado, nom in ((1, 'left'), (-1, 'right')):
        ju = [M.pieza(k, v['azulf']()) for k in M.buscar(f'^{nom} internal jugular vein$')][0]; bpy.context.view_layer.update(); jz = [p.z for p in M.puntos([ju])]; pts = [top + Vector((lado * .05, 0, -.03))]
        for i in range(6): q = franja(M, [ju], max(jz) - .04 - (max(jz) - min(jz) - .08) * i / 5); pts += [q + Vector((-lado * .03, .03, 0))] if q else []
        base = pts[-1].z; zs = [base - .15 - (base - .15 - e1 - .03) * i / 7 for i in range(8)]; nq = len(pts)
        for i, z in enumerate(zs): q = franja(M, [ef], z); pts += [q + Vector((lado * (.11 - .008 * i), -.05 if lado > 0 else .03, 0))] if q else []
        f_ = pts[-1]; pts += [f_ + (sc - f_) * .35 + Vector((lado * .03, -.12, 0)), sc + Vector((lado * .06, -.2, -.06))]; todos.append(tubo(pts, lambda t: .024 - .009 * t, ner))
        def rama(a, d, sube): todos.append(tubo([a, a + (d - a) * .35 + Vector((0, -.03, sube)), a + (d - a) * .7 + Vector((0, -.03, sube * .6)), d], lambda t: .011 - .007 * t, ner))
        for i in range(6): a = pts[nq + 1 + i % 2]; rama(a, hc + Vector((random.uniform(-.25, .25), -.3, random.uniform(-.2, .35))), .02)
        for i in range(6): a = pts[nq + 2 + i % 2]; rama(a, a + Vector((lado * random.uniform(.35, .7), random.uniform(-.1, .1), random.uniform(-.55, .3))), .05)
        for i in range(6): a = pts[-3]; d = min(random.sample(sp, 12), key=lambda p: p.y); rama(a, d + Vector((0, -.015, 0)), .03)
    ver(M, (.3, -1, .03), .86, todos + bu)
def medio_m(M):
    h = M.T['hueso'](); d = M.tejido((.6, .62, .62), (.82, .83, .78), .3, .5, .2, 2, .15); V = [M.pieza(k, h) for k in M.buscar(r'^(tenth|eleventh|twelfth|ninth) thoracic vertebra$|^(first|second) lumbar vertebra$')]; Di = [M.pieza(k, d) for k in M.buscar(r'^intervertebral disk of (ninth|tenth|eleventh|twelfth) thoracic vertebra$|^intervertebral disk of first lumbar vertebra$')]; bpy.context.view_layer.update(); cen = []
    for o in V:
        # el agujero vertebral es el punto interior más alejado del hueso, en el plano medio
        P = [o.matrix_world @ v.co for v in o.data.vertices]; mx = (min(p.x for p in P) + max(p.x for p in P)) / 2; zc = sum(p.z for p in P) / len(P); S = [p for p in P if abs(p.z - zc) < .05]; ya, yb = min(p.y for p in S), max(p.y for p in S); mejor = max(((min((p.xy - Vector((mx, y)).xy).length for p in S), y) for y in [ya + (yb - ya) * (.35 + .45 * i / 60) for i in range(61)])); cen.append(Vector((mx, mejor[1], zc))); print('agujero', o.name, round(mejor[0], 2))
    cen.sort(key=lambda p: -p.z); a, b = cen[0], cen[-1]; pts = [a + (a - cen[1]) * 1.1] + cen + [b + (b - cen[-2]) * 1.1]; c = tubo(pts, .052, M.T['nervio'](), 16); X = sum(p.x for p in cen) / len(cen)
    for o in V + Di:
        q = bmesh.new(); q.from_mesh(o.data); bmesh.ops.bisect_plane(q, geom=q.verts[:] + q.edges[:] + q.faces[:], plane_co=(X + .0, 0, 0), plane_no=(1, 0, 0), clear_outer=True); e = [x for x in q.edges if x.is_boundary]; bmesh.ops.holes_fill(q, edges=e, sides=0); q.to_mesh(o.data); q.free()
    for p in cen:
        for l in (1,): tubo([p + Vector((l * .03, 0, .05)), p + Vector((l * .08, -.005, -.02)), p + Vector((l * .15, -.02, -.1)), p + Vector((l * .27, -.07, -.17))], lambda t: .013 + .006 * math.sin(t * 3), M.T['nervio']())
    ver(M, (1, .3, .12), .92, V)
def medio_j(M):
    k = M.buscar(r'^stomach$')[0]; ext = M.pieza(k, M.velo((1, .55, .45), .95, .1, 1.5)); bpy.context.view_layer.update(); li = ext.copy(); li.data = ext.data.copy(); li.data.materials.clear(); bpy.context.scene.collection.objects.link(li); q = bmesh.new(); q.from_mesh(li.data); q.normal_update()
    for v in q.verts: v.co -= v.normal * 1.5
    zs = [v.co.z for v in q.verts]; niv = min(zs) + (max(zs) - min(zs)) * .56; bmesh.ops.bisect_plane(q, geom=q.verts[:] + q.edges[:] + q.faces[:], plane_co=(0, 0, niv), plane_no=(0, 0, 1), clear_outer=True); e = [x for x in q.edges if x.is_boundary]; bmesh.ops.holes_fill(q, edges=e, sides=0); q.to_mesh(li.data); q.free(); jugo = liso((.72, .82, .06), .08, .35, 1); li.data.materials.append(jugo); bur = vidrio(M, (.9, 1, .5), .02, 1.2)
    P = [li.matrix_world @ v.co for v in li.data.vertices]; c = sum(P, Vector()) / len(P); niv = (li.matrix_world @ Vector((0, 0, niv))).z; T = [p for p in P if p.z > niv - .03]; ct = sum(T, Vector()) / len(T); random.seed(2)
    for _ in range(90): p = random.choice(T); q_ = ct + (p - ct) * random.uniform(.2, .93); bola((q_.x, q_.y, niv + .003), random.uniform(.008, .022), jugo, (1, 1, .7), 20)
    es = [M.pieza(x, M.T['tenue']()) for x in M.buscar(r'^(esophagus|duodenum)$')]
    for x in M.buscar(r'^skin$'): M.pieza(x, M.T['piel']())
    ver(M, (.12, -1, .22), .74, [ext])
def medio_q(M):
    random.seed(4)
    def pelo(p, q, R, col):
        L = (Vector(q) - Vector(p)).length; na, nz = 260, int(L * 130); s = random.random() * 50; vs = []
        for i in range(nz):
            z = i / nz * L
            for a in range(na):
                t = a * tau / na; w = noise.noise(Vector((math.cos(t) * 2.2 + s, math.sin(t) * 2.2, z * 1.6))) * .55 + noise.noise(Vector((math.cos(t) * 7 + s, math.sin(t) * 7, z * 3))) * .13; f = (z / (R * .42) + w * 2) % 1; r = R * (1 + .045 * f ** 1.3 + .003 * noise.noise(Vector((math.cos(t) * 20, math.sin(t) * 20, z * 20)))); vs.append((r * math.cos(t), r * math.sin(t), z))
        me = bpy.data.meshes.new('p'); me.from_pydata(vs, [], [(i * na + a, i * na + (a + 1) % na, (i + 1) * na + (a + 1) % na, (i + 1) * na + a) for i in range(nz - 1) for a in range(na)]); o = obj('p', me, M.tejido(*col, .3, .6, .12, 1.2, .06)); [setattr(x, 'use_smooth', True) for x in me.polygons]; o.location = p; o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('Z', 'Y').to_euler(); return o
    m = pelo((-6, .3, -3.4), (6, -.3, 3.0), 1.0, ((.32, .13, .04), (.68, .36, .13))); pelo((-6, 2.8, 3.2), (6.5, 3.4, -1.8), .8, ((.25, .1, .03), (.55, .28, .1))); pelo((-3.4, 4.6, -6), (-1.2, 5, 6), .8, ((.22, .08, .03), (.45, .22, .08)))
    M.encuadrar([Vector((x, 0, z)) for x in (-3, 3) for z in (-3, 3)], (.1, -1, .1), .95); foco((0, -.9, 0), 1.6)
def dificil_m(M):
    # Coordenadas 3D de PubChem (CID 896)
    L = open(D + '/melatonina.sdf').read().splitlines(); n, e = int(L[3][:3]), int(L[3][3:6]); A = [(Vector((float(l[:10]), float(l[10:20]), float(l[20:30]))), l[31:34].strip()) for l in L[4:4 + n]]; col = {'C': liso((.09, .1, .12), .25, 0, .8), 'H': liso((.85, .87, .9), .25, 0, .7), 'N': liso((.05, .2, .85), .25, 0, .8), 'O': liso((.85, .04, .04), .25, 0, .8)}; R = {'C': .42, 'H': .27, 'N': .43, 'O': .42}; pal = liso((.5, .53, .58), .3, 0, .6)
    for p, s in A: bola(p, R[s], col[s], seg=64)
    for l in L[4 + n:4 + n + e]:
        a, b, o = int(l[:3]) - 1, int(l[3:6]) - 1, int(l[6:9]); p, q = A[a][0], A[b][0]; d = (q - p).normalized(); s = d.cross(Vector((.3, .5, .8))).normalized() * .11
        for k in ((0,) if o == 1 else (-1, 1)): tubo([p + s * k, (p + q) / 2 + s * k, q + s * k], .12 if o == 1 else .07, pal)
    ver(M, M.plano([p for p, s in A if s != 'H']) + Vector((.35, -.1, .35)), .9)

def ciencia_c(M):
    random.seed(11); R = 3.2; cyt = M.tejido((.12, .4, .5), (.3, .65, .7), .4, .5, .35, .9, .3)
    def media(r, m, grosor):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=r); o = bpy.context.object; q = bmesh.new(); q.from_mesh(o.data)
        for v in q.verts: v.co += v.co.normalized() * noise.noise(v.co * .9) * .12 * r / 3
        bmesh.ops.bisect_plane(q, geom=q.verts[:] + q.edges[:] + q.faces[:], plane_co=(0, 0, 0), plane_no=Vector((0, -1, .55)).normalized(), clear_outer=True); q.to_mesh(o.data); q.free(); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = grosor; s.offset = -1; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.data.materials.append(m); return o
    media(R, cyt, .2); n = Vector((0, -1, .55)).normalized(); c = Vector((-.45, .1, .1)); nu = bola(c, 1.12, M.tejido((.28, .1, .5), (.5, .25, .75), .35, .6, .3, 1.5, .4)); bola(c + n * .82 + Vector((.25, 0, .1)), .5, M.tejido((.75, .15, .4), (.95, .35, .6), .3))
    er = M.tejido((.8, .35, .25), (.95, .55, .4), .35, .6, .25, 2, .3); X = Vector((1, 0, 0)); Y = n.cross(X).normalized()
    for k in range(5): r = 1.4 + k * .2; pts = [c + n * (.12 - k * .03) + (X * math.cos(a) + Y * math.sin(a)) * (r + .07 * math.sin(a * 9 + k)) for a in [math.radians(200 + i * 130 / 40) for i in range(41)]]; tubo(pts, .075, er)
    mit = M.tejido((.85, .32, .04), (1, .52, .12), .3, .7, .2, 2, .3); cr = liso((1, .8, .35), .35, .2)
    for x, y, g in ((1.75, 1.15, .5), (1.9, -.35, -.7), (-2.15, 1.1, 1.1), (.75, -2.1, .1), (.55, 2.2, 2.6)):
        p = X * x + Y * y + n * .1; o = bola(p, .3, mit, (1.75, 1, .9)); o.rotation_euler = (n.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(g, 3, 'Z')).to_euler(); d = o.rotation_euler.to_matrix() @ Vector((1, 0, 0)); s = o.rotation_euler.to_matrix() @ Vector((0, 1, 0)); tubo([p + n * .275 + d * (-.36 + i * .06) + s * (.13 if i % 2 else -.13) for i in range(13)], .028, cr)
    go = M.tejido((.15, .55, .25), (.35, .8, .4), .3, .7, .25, 2, .2)
    for k in range(5): tubo([X * (1.0 + a) + Y * (-1.15 - k * .17 + .3 * (a - .1) ** 2) + n * .12 for a in [-.75 + i * .1 for i in range(16)]], lambda t, k=k: .07 + .05 * (abs(t - .5) * 2) ** 4, go)
    ve = [M.tejido((.2, .4, .85), (.4, .65, 1), .25, .8), M.tejido((.85, .75, .2), (1, .92, .45), .25, .8), go]
    for _ in range(70):
        a = random.uniform(0, tau); r = random.uniform(1.5, 2.85); p = X * r * math.cos(a) + Y * r * math.sin(a) + n * random.uniform(-.1, .12); bola(p, random.uniform(.05, .15), random.choice(ve), seg=24)
    rb = liso((.35, .08, .1), .4)
    for _ in range(260): a = random.uniform(0, tau); r = random.uniform(1.3, 2.95); bola(X * r * math.cos(a) + Y * r * math.sin(a) + n * random.uniform(-.05, .1), .028, rb, seg=10)
    # citoplasma: superficie del corte
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=R - .12, fill_type='NGON', location=n * -.12, rotation=n.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(M.tejido((.1, .3, .4), (.18, .45, .52), .25, .8, .3, 2, .25))
    ver(M, (.12, -1, .75), .9)
def ciencia_enie(M):
    m = bpy.data.materials.new('t'); m.use_nodes = True; t = m.node_tree; A = t.nodes.new; L = t.links.new; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); im = A('ShaderNodeTexImage'); im.image = bpy.data.images.load(D + '/tierra.jpg'); uv = A('ShaderNodeTexCoord'); se = A('ShaderNodeSeparateXYZ'); L(uv.outputs['UV'], se.inputs[0]); L(uv.outputs['UV'], im.inputs[0])
    def op(o, a, b, c=None):
        n = A('ShaderNodeMath'); n.operation = o
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    u, v = se.outputs[0], se.outputs[1]; ru = A('ShaderNodeTexNoise'); ru.inputs['Scale'].default_value = 26; ru.inputs['Detail'].default_value = 8; L(uv.outputs['UV'], ru.inputs['Vector']); w = op('MULTIPLY', op('SUBTRACT', ru.outputs[0], .5), .035)
    ancho = A('ShaderNodeMapRange'); L(u, ancho.inputs[0]); ancho.inputs[1].default_value = .02; ancho.inputs[2].default_value = .28; ancho.inputs[3].default_value = .018; ancho.inputs[4].default_value = .05
    dy = op('DIVIDE', op('ADD', op('SUBTRACT', v, .492), w), ancho.outputs[0]); g = op('EXPONENT', op('MULTIPLY', op('MULTIPLY', dy, dy), -1), None); s1 = A('ShaderNodeMapRange'); s1.interpolation_type = 'SMOOTHSTEP'; L(u, s1.inputs[0]); s1.inputs[1].default_value = .0; s1.inputs[2].default_value = .17; s2 = A('ShaderNodeMapRange'); s2.interpolation_type = 'SMOOTHSTEP'; L(op('ADD', u, w), s2.inputs[0]); s2.inputs[1].default_value = .32; s2.inputs[2].default_value = .27
    rgb = A('ShaderNodeSeparateColor'); L(im.outputs[0], rgb.inputs[0]); mar = op('GREATER_THAN', op('SUBTRACT', rgb.outputs[2], op('MULTIPLY', rgb.outputs[0], 1.25)), 0.004); k = op('MULTIPLY', op('MULTIPLY', g, op('MULTIPLY', s1.outputs[0], s2.outputs[0])), mar)
    r = A('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.0, .05, .2, 1); e[1].color = (.75, .0, .0, 1); [setattr(e.new(x), 'color', c) for x, c in ((.25, (.02, .5, .45, 1)), (.45, (.95, .75, .05, 1)), (.68, (1, .25, .01, 1)))]; L(k, r.inputs[0]); f = A('ShaderNodeMapRange'); L(k, f.inputs[0]); f.inputs[1].default_value = .06; f.inputs[2].default_value = .3; mx = A('ShaderNodeMix'); mx.data_type = 'RGBA'; L(f.outputs[0], mx.inputs[0]); L(im.outputs[0], mx.inputs[6]); L(r.outputs[0], mx.inputs[7]); L(mx.outputs[2], p.inputs['Base Color']); L(r.outputs[0], p.inputs['Emission Color']); L(op('MULTIPLY', f.outputs[0], .55), p.inputs['Emission Strength']); p.inputs['Roughness'].default_value = .55
    o = bola((0, 0, 0), 3, m, seg=192); bola((0, 0, 0), 3.07, M.velo((.4, .65, 1), .9, 0, 4.5), seg=128); a = math.radians(-100 + 180); M.encuadrar([Vector((x, y, z)) for x in (-1.9, 1.9) for y in (-1.9, 1.9) for z in (-1.9, 1.9)], (math.cos(a) * -1 if False else math.cos(math.radians(-98 - 180 + 180)), math.sin(math.radians(-98)), .05), .82)
def ciencia_f(M):
    random.seed(3); bpy.context.scene.world.node_tree.nodes; m = bpy.data.materials.new('h'); m.use_nodes = True; t = m.node_tree; A = t.nodes.new; L = t.links.new; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); at = A('ShaderNodeAttribute'); at.attribute_name = 'nervio'; n = A('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; r = A('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.03, .2, .012, 1); r.color_ramp.elements[1].color = (.1, .42, .03, 1); L(n.outputs[0], r.inputs[0]); vo = A('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 9; q = A('ShaderNodeValToRGB'); q.color_ramp.elements[0].color = (.5, .5, .5, 1); q.color_ramp.elements[1].color = (0, 0, 0, 1); q.color_ramp.elements[1].position = .05; L(vo.outputs[0], q.inputs[0]); ma = A('ShaderNodeMath'); ma.operation = 'MAXIMUM'; L(q.outputs[0], ma.inputs[0]); L(at.outputs['Fac'], ma.inputs[1]); mx = A('ShaderNodeMix'); mx.data_type = 'RGBA'; L(ma.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.42, .68, .14, 1); L(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .35; p.inputs['Coat Weight'].default_value = .4; tr = A('ShaderNodeBsdfTranslucent'); L(mx.outputs[2], tr.inputs[0]); ms = A('ShaderNodeMixShader'); ms.inputs[0].default_value = .5; out = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'); L(p.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2]); L(ms.outputs[0], out.inputs[0]); b = A('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .03; b.invert = True; L(ma.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    def hoja(mat, largo=5, ancho=1.5, dob=.5):
        nu, nv = 260, 120; vs = []; at_ = []
        for i in range(nu):
            u = i / (nu - 1); w = ancho * (math.sin(math.pi * u ** .8)) ** .85 * (1 - .15 * u) + .001; bor = 1 + .025 * abs(math.sin(u * 60))
            for j in range(nv):
                v = j / (nv - 1) * 2 - 1; x = v * w * bor; y = u * largo; nerv = max(math.exp(-(x / .028 / (1.3 - u)) ** 2), 0); d = (y - abs(x) * .75) / largo * 11; f = abs(d - round(d)); nerv = max(nerv, math.exp(-(f / .05) ** 2) * (1 if 0 < d < 10.6 else 0)); vs.append((x, y, dob * abs(v) ** 1.5 * .5 * w - .13 * y * y / largo - .045 * nerv + .05 * math.sin(u * 14 + abs(v) * 3) * abs(v))); at_.append(nerv)
        me = bpy.data.meshes.new('h'); me.from_pydata(vs, [], [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]); a = me.attributes.new('nervio', 'FLOAT', 'POINT'); a.data.foreach_set('value', at_); [setattr(x, 'use_smooth', True) for x in me.polygons]; o = obj('h', me, m); o.matrix_world = mat; return o
    R = Matrix.Rotation; h = hoja(Matrix.Translation((-1.6, 0, -1.6)) @ R(math.radians(-38), 4, 'Y') @ R(math.radians(68), 4, 'X') @ R(.25, 4, 'Z'), 6, 1.75); hoja(Matrix.Translation((-1.6, .3, -1.8)) @ R(math.radians(40), 4, 'Y') @ R(math.radians(60), 4, 'X'), 4.6, 1.3); hoja(Matrix.Translation((-1.5, .6, -2.2)) @ R(math.radians(80), 4, 'Y') @ R(math.radians(75), 4, 'X'), 4, 1.15); tubo([(-1.6, .1, -1.5), (-1.5, .3, -2.5), (-1.3, .5, -4.5), (-1.2, .5, -7)], .11, liso((.18, .4, .06), .4))
    gota = vidrio(M, (1, 1, 1), 0, 1.33); bpy.context.view_layer.update(); V = list(h.data.vertices)
    for _ in range(46): v = random.choice(V); q_ = h.matrix_world @ v.co; no = (h.matrix_world.to_3x3() @ v.normal).normalized(); no = no if no.y < 0 else -no; s = random.uniform(.03, .11); g = bola(q_ + no * s * .25, s, gota, (1, 1, .62), 32); g.rotation_euler = no.to_track_quat('Z', 'Y').to_euler()
    w = bpy.context.scene.world.node_tree; ra = next(x for x in w.nodes if x.type == 'VALTORGB'); ra.color_ramp.elements[0].color = (.95, .85, .38, 1); ra.color_ramp.elements[1].color = (.05, .2, .03, 1); ra.color_ramp.elements[1].position = .8; dis = next(x for x in w.nodes if x.type == 'VECT_MATH'); dis.inputs[1].default_value = (.82, .9, 0); next(x for x in w.nodes if x.type == 'BACKGROUND').inputs[1].default_value = .5
    random.seed(9); bok = [liso(c, .5, 1.2) for c in ((.5, .75, .15), (.8, .9, .3), (.25, .5, .08))]
    for _ in range(26): bola((random.uniform(-9, 9), random.uniform(9, 16), random.uniform(-7, 7)), random.uniform(.3, .9), random.choice(bok), seg=24)
    c, r_ = M.encuadrar([Vector((x, 0, z)) for x in (-2.3, 3.0) for z in (-2.2, 2.8)], (.05, -1, .1), .98); M.luz((5, 6, 6), (0, 0, 0), 2600, 1.2, (1, .92, .7)); foco((.3, -.4, .6), 2.2)
def ingles_z(M):
    H = '/System/Library/Fonts/Supplemental/'; s = bpy.context.scene; pap = M.tejido((.86, .82, .72), (.95, .92, .84), .8, 0, .05, 3, .12, None, None, 60); mad = M.tejido((.13, .055, .02), (.36, .18, .07), .4, .3, 0, 1.1, .2, None, (.7, 8, 1), 30)
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mad); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .05)); o = bpy.context.object; o.scale = (8.6, 5, .06); b = o.modifiers.new('b', 'BEVEL'); b.width = .03; b.segments = 4; o.data.materials.append(pap); z = .085
    def tx(t, x, y, tam, m, f='Bradley Hand Bold.ttf', al='LEFT'):
        c = bpy.data.curves.new('x', 'FONT'); c.body = t; c.size = tam; c.align_x = al; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(H + f, check_existing=True); q = obj('x', c, m); q.location = (x, y, z); return q
    tin = liso((.02, .04, .16), .5, 0, .1); tx('Emma Brown', -1.9, .55, .62, tin); tx('25 Sunset Boulevard', -1.9, -.2, .62, tin); tx('Beverly Hills, CA', -1.9, -.95, .62, tin); r = tx('90210', 1.05, -1.72, .82, liso((.75, .02, .02), .5, 0, .1)); ro = liso((.8, .02, .02), .4)
    c = tubo([(2.1 + 1.45 * (1 + .01 * i) * math.cos(i / 20 * tau + .4), -1.72 + .56 * (1 + .012 * i) * math.sin(i / 20 * tau + .4), z) for i in range(23)], .035, ro); c.scale = (1, 1, .3); c.location = (0, 0, z * .7)
    for x, y, t in ((3.35, 1.55, 1),): bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); q = bpy.context.object; q.scale = (1.2, 1.45, .012); q.data.materials.append(liso((.95, .95, .93), .6)); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + .008)); q = bpy.context.object; q.scale = (1.02, 1.27, .012); q.data.materials.append(liso((.05, .16, .5), .5)); tx('USA', x, y + .3, .34, liso((1, 1, 1), .5), 'Arial Bold.ttf', 'CENTER').location.z = z + .02; tx('★ ★ ★', x, y - .2, .22, liso((1, 1, 1), .5), 'Arial Unicode.ttf', 'CENTER').location.z = z + .02
    ne = liso((.05, .05, .06), .6)
    for k in (.55, .7): tubo([(1.75 + k * math.cos(i * tau / 40), 1.5 + k * math.sin(i * tau / 40), z) for i in range(40)], .018, ne, 3, True)
    for k in range(5): tubo([(1.9 + i * .18 - 0 * k, 1.9 - k * .18 + .05 * math.sin(i * 1.1), z) for i in range(12)], .014, ne, 3)
    M.encuadrar([Vector((x, y, 0)) for x in (-1.7, 3.4) for y in (-2.4, 2.0)], (.1, -.75, 1), .93); foco((2, -1.7, .1), 3.5)
def coccix(M):
    s = next(o for o in bpy.data.objects if o.name.startswith('sacrum')); P = [(s.matrix_world @ v.co).z for v in s.data.vertices]; lo, hi = min(P), max(P); s.data.materials.append(M.T['huesoroj']()); print('SACRO', lo, hi)
    corte = lo + (hi - lo) * .24
    for p in s.data.polygons: p.material_index = 1 if (s.matrix_world @ p.center).z < corte else 0

def yugular(M):
    # el atlas corta la vena a media altura del cuello: se prolonga hasta la base del cráneo
    m = next(o for o in bpy.data.objects if o.name.endswith('internal jugular vein')).data.materials[0]; bpy.context.view_layer.update(); man = M.puntos([o for o in bpy.data.objects if o.name.startswith('mandible')]); alto = max(p.z for p in man); fondo = max(p.y for p in man)
    for o in [x for x in bpy.data.objects if x.name.endswith('internal jugular vein')]:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply()
        P = M.puntos([o]); z1 = max(p.z for p in P); a = franja(M, [o], z1 - .12, .04); b = franja(M, [o], z1 - .02, .03); l = 1 if b.x > sum(p.x for p in man) / len(man) else -1; r = max((p - b).length for p in P if abs(p.z - z1) < .04) * .8; X = sum(p.x for p in man) / len(man); fin_ = Vector((X + l * .32, fondo + .04, alto - .06)); t = tubo([a, b, b + (fin_ - b) * .35 + Vector((l * .015, 0, .03)), b + (fin_ - b) * .7, fin_], lambda t: r * (1 - .25 * t), m, 16); t.name = o.name + '.9'; bpy.ops.object.select_all(action='DESELECT'); t.select_set(True); bpy.context.view_layer.objects.active = t; bpy.ops.object.convert(target='MESH')
def quiasma(M):
    q = next(o for o in bpy.data.objects if o.name.startswith('optic chiasm')); mo = q.modifiers.new('d', 'DISPLACE'); mo.strength = .7; mo.mid_level = 0
    bpy.context.view_layer.update()
    for o in [x for x in bpy.data.objects if x.name.startswith('eyeball')]:
        P = [o.matrix_world @ v.co for v in o.data.vertices]; X = (min(p.x for p in P) + max(p.x for p in P)) / 2; iris = liso((.09, .2, .28), .15, 0, 1); pup = liso((.004, .004, .005), .05, 0, 1); o.data.materials.append(iris); o.data.materials.append(pup)
        for s in (-1, 1):
            S = [p for p in P if (p.x - X) * s > 0]; y0 = min(p.y for p in S); f = [p for p in S if p.y < y0 + .012]; c = sum(f, Vector()) / len(f); R = (max(p.x for p in S) - min(p.x for p in S)) / 2
            for g in o.data.polygons:
                w = o.matrix_world @ g.center
                if (w.x - X) * s > 0 and w.y < y0 + R * .8: d = math.hypot(w.x - c.x, w.z - c.z) / R; g.material_index = 2 if d < .19 else 1 if d < .46 else 0
