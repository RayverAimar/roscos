"""Anatomía para el rosco: mallas de BodyParts3D (DBCLS, CC BY-SA) con materiales de tejido, en Cycles.
blender -b --factory-startup -P cuerpo.py -- facil/c medio/h …"""
import bpy, sys, os, re, json, math, random
from mathutils import Vector
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from escenas import *
N = json.load(open(D + '/nombres.json')); Z = .01
que = sys.argv[sys.argv.index('--') + 1:]; RAPIDO = 'rapido' in que; que = [q for q in que if q != 'rapido']

def nueva():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.samples = 48 if RAPIDO else 160; c.use_denoising = True; c.transparent_max_bounces = 24; c.max_bounces = 10
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = True
    c.device = 'GPU'; s.render.resolution_x, s.render.resolution_y = (700, 525) if RAPIDO else (1400, 1050); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = next(x for x in t.nodes if x.type == 'BACKGROUND'); L = t.links.new
    # fondo de estudio: degradado azul petróleo solo para la cámara; luz tenue para el resto
    co = t.nodes.new('ShaderNodeTexCoord'); m = t.nodes.new('ShaderNodeVectorMath'); m.operation = 'DISTANCE'; m.inputs[1].default_value = (.5, .52, 0); r = t.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (.045, .1, .16, 1); r.color_ramp.elements[1].color = (.004, .008, .018, 1); r.color_ramp.elements[1].position = .72
    b2 = t.nodes.new('ShaderNodeBackground'); mx = t.nodes.new('ShaderNodeMixShader'); lp = t.nodes.new('ShaderNodeLightPath'); out = next(x for x in t.nodes if x.type == 'OUTPUT_WORLD')
    L(co.outputs['Window'], m.inputs[0]); L(m.outputs['Value'], r.inputs[0]); L(r.outputs[0], b2.inputs[0]); bg.inputs[0].default_value = (.5, .65, .9, 1); bg.inputs[1].default_value = .22
    L(lp.outputs['Is Camera Ray'], mx.inputs[0]); L(bg.outputs[0], mx.inputs[1]); L(b2.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])

def tejido(c1, c2, rug=.38, brillo=.5, sss=.12, esc=1.6, rel=.25, venas=None, fibra=None, fino=9):
    m = bpy.data.materials.new('t'); m.use_nodes = True; t = m.node_tree; A = t.nodes.new; L = t.links.new; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
    co = A('ShaderNodeTexCoord'); mp = A('ShaderNodeMapping'); L(co.outputs['Object'], mp.inputs[0])
    if fibra: mp.inputs['Scale'].default_value = fibra
    n = A('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .62; L(mp.outputs[0], n.inputs['Vector'])
    r = A('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .33; r.color_ramp.elements[1].position = .67; r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1); L(n.outputs[0], r.inputs[0]); col = r.outputs[0]
    f = A('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = fino; f.inputs['Detail'].default_value = 6; L(mp.outputs[0], f.inputs['Vector']); alt = f.outputs[0]
    if venas:
        # red de capilares: bordes de celdas deformadas por ruido
        ad = A('ShaderNodeVectorMath'); sc = A('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = .55; L(n.outputs['Color'], sc.inputs[0]); L(co.outputs['Object'], ad.inputs[0]); L(sc.outputs[0], ad.inputs[1])
        v = A('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = venas[1]; L(ad.outputs[0], v.inputs['Vector'])
        q = A('ShaderNodeValToRGB'); q.color_ramp.elements[0].color = (venas[2],) * 3 + (1,); q.color_ramp.elements[1].color = (0, 0, 0, 1); q.color_ramp.elements[1].position = .045; L(v.outputs[0], q.inputs[0])
        x = A('ShaderNodeMix'); x.data_type = 'RGBA'; L(q.outputs[0], x.inputs[0]); L(col, x.inputs[6]); x.inputs[7].default_value = (*venas[0], 1); col = x.outputs[2]
    L(col, p.inputs['Base Color']); b = A('ShaderNodeBump'); b.inputs['Strength'].default_value = rel; b.inputs['Distance'].default_value = .05; L(alt, b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = rug; p.inputs['Coat Weight'].default_value = brillo; p.inputs['Coat Roughness'].default_value = .16; p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.3, .1, .06); p.inputs['Subsurface Scale'].default_value = .35
    return m

def velo(col, borde=1.0, fondo=.02, exp=2.6):
    """Cuerpo translúcido tipo cristal: solo se encienden los bordes."""
    m = bpy.data.materials.new('v'); m.use_nodes = True; t = m.node_tree; A = t.nodes.new; L = t.links.new; out = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL')
    g = A('ShaderNodeNewGeometry'); d = A('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(g.outputs['Incoming'], d.inputs[0]); L(g.outputs['Normal'], d.inputs[1])
    a = A('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L(d.outputs['Value'], a.inputs[0]); s = A('ShaderNodeMath'); s.operation = 'SUBTRACT'; s.inputs[0].default_value = 1; L(a.outputs[0], s.inputs[1])
    w = A('ShaderNodeMath'); w.operation = 'POWER'; L(s.outputs[0], w.inputs[0]); w.inputs[1].default_value = exp
    k = A('ShaderNodeMapRange'); L(w.outputs[0], k.inputs[0]); k.inputs[3].default_value = fondo; k.inputs[4].default_value = min(borde, 1)
    e = A('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = .55; tr = A('ShaderNodeBsdfTransparent'); mx = A('ShaderNodeMixShader')
    L(k.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); return m

VENA = (.25, .02, .04)
T = {
    'hueso': lambda: tejido((.5, .37, .2), (.82, .72, .52), .55, .12, .15, 1.3, .35),
    'huesof': lambda: velo((.72, .8, .9), .4, .012, 2.4),
    'mandibula': lambda: tejido((.72, .3, .05), (.98, .58, .16), .45, .25, .12, 1.3, .3),
    'diente': lambda: tejido((.85, .8, .68), (.95, .92, .84), .22, .6, .1, 2, .05),
    'cartilago': lambda: tejido((.6, .62, .6), (.86, .84, .78), .35, .5, .2, 2, .2),
    'corazon': lambda: tejido((.28, .025, .02), (.6, .1, .06), .3, .7, .12, .9, .3, ((.75, .5, .2), .5, .0)),
    'arteria': lambda: tejido((.55, .03, .025), (.8, .1, .07), .3, .6, .15, 1.5, .15),
    'arteriaf': lambda: tejido((.72, .04, .03), (.85, .12, .06), .25, .7),
    'azul': lambda: tejido((.06, .09, .33), (.15, .2, .5), .3, .6, .12, 1.5, .15),
    'rosa': lambda: tejido((.55, .14, .14), (.75, .28, .24), .3, .6),
    'estomago': lambda: tejido((.6, .18, .13), (.86, .42, .32), .3, .75, .2, .8, .3, (VENA, 1.1, .55)),
    'esofago': lambda: tejido((.55, .2, .15), (.78, .38, .3), .35, .6, .18, 1.2, .25, None, (3, 3, .5)),
    'intestino': lambda: tejido((.68, .27, .2), (.92, .52, .42), .26, .85, .2, 1.1, .3, (VENA, 1.6, .5)),
    'colon': lambda: tejido((.46, .17, .11), (.68, .32, .22), .32, .7, .18, .9, .35, (VENA, 1.1, .5)),
    'pulmon': lambda: tejido((.62, .22, .2), (.9, .5, .46), .42, .45, .25, .9, .45, ((.35, .1, .12), 1.9, .55), None, 14),
    'tenue': lambda: velo((.95, .55, .45), .75, .08, 1.7),
    'piel': lambda: velo((.3, .6, .95), .8, .004, 4.2),
    'cerebrof': lambda: velo((.75, .6, .75), .22, .004, 3),
    'cerebelof': lambda: velo((.7, .55, .85), .3, .006, 2.6),
    'troncof': lambda: velo((.85, .75, .6), .4, .02, 2),
    'foco': lambda: tejido((.9, .26, .02), (1, .5, .08), .3, .7, .12, 1.5, .18),
    'foco2': lambda: tejido((.86, .24, .04), (1, .46, .16), .28, .8, .15, 1.1, .3, (VENA, 1.6, .4)),
    'vejiga': lambda: tejido((.75, .3, .16), (.95, .55, .32), .25, .85, .25, 1.2, .2, (VENA, 1.8, .55)),
    'rinon': lambda: tejido((.36, .07, .05), (.6, .17, .11), .28, .8, .14, 1.1, .2),
    'rinonf': lambda: velo((.9, .4, .35), .6, .06, 1.8),
    'uretero': lambda: tejido((.95, .55, .08), (1, .74, .22), .3, .7, .15, 1.6, .15),
    'musculo': lambda: tejido((.42, .04, .03), (.75, .14, .1), .36, .6, .12, 2.2, .5, None, (5, 5, .35), 10),
    'musculof': lambda: velo((.9, .45, .4), .45, .05, 1.8),
    'cerebro': lambda: tejido((.68, .4, .34), (.88, .64, .55), .33, .65, .2, 1.2, .25, ((.5, .06, .07), 1.7, .5)),
    'cerebelo': lambda: tejido((.6, .34, .3), (.8, .54, .47), .35, .6, .2, 1.4, .3),
    'tronco': lambda: tejido((.75, .6, .45), (.92, .8, .64), .35, .6, .2, 1.4, .2),
    'talamo': lambda: velo((.9, .7, .65), .55, .08, 1.6),
    'pulmonf': lambda: velo((.95, .55, .55), .5, .03, 2),
    'corazonf': lambda: velo((.95, .25, .2), .7, .08, 1.7),
    'higado': lambda: tejido((.28, .05, .03), (.5, .12, .07), .22, .9, .1, .8, .15),
    'vesicula': lambda: tejido((.12, .3, .08), (.3, .5, .14), .22, .9),
    'pancreas': lambda: tejido((.8, .45, .2), (.98, .72, .42), .36, .65, .2, 3.2, .7),
    'bazo': lambda: tejido((.3, .04, .08), (.5, .1, .15), .26, .85, .12, 1.2, .2),
    'bazof': lambda: velo((.7, .3, .5), .7, .1, 1.6),
    'yugular': lambda: tejido((.05, .12, .55), (.12, .25, .8), .25, .8, .12, 1.4, .12),
    'azulf': lambda: velo((.35, .5, 1), .7, .1, 1.6),
    'huesoroj': lambda: tejido((.72, .24, .03), (1, .5, .12), .45, .25, .12, 1.6, .3),
    'nervio': lambda: tejido((.88, .72, .3), (.98, .88, .55), .32, .65, .18, 2, .15),
    'ojo': lambda: tejido((.85, .82, .78), (.95, .93, .9), .1, 1, .2, 1.5, .03, ((.75, .12, .1), 3.5, .35)),
    'estomagof': lambda: velo((.95, .55, .45), .7, .06, 1.8),
    'colonf': lambda: velo((.8, .55, .5), .45, .03, 2),
    'timo': lambda: tejido((.82, .4, .32), (.98, .68, .5), .34, .7, .22, 2.6, .5),

    'hipocampo': lambda: tejido((.9, .28, .03), (1, .55, .1), .3, .7, .15, 1.5, .2),
}

def pieza(k, m):
    bpy.ops.wm.stl_import(filepath=f'{D}/stl/{k}.stl', global_scale=Z); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if len(o.data.polygons) < 60000:
        w = o.modifiers.new('s', 'SMOOTH'); w.factor = .5; w.iterations = 3
        if len(o.data.polygons) < 25000: o.modifiers.new('u', 'SUBSURF').render_levels = 1
    o.name = N[k]; return o
def buscar(r): return [k for k, a in N.items() if re.search(r, a) and os.path.exists(f'{D}/stl/{k}.stl')]
def luz(loc, mira, e, tam, col):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = tam; l.color = col; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def puntos(os_): return [o.matrix_world @ v.co for o in os_ for v in list(o.data.vertices)[::max(1, len(o.data.vertices) // 1500)]]
def encuadrar(pts, vista, zoom, lente=70):
    """Cámara a la distancia justa para que los puntos quepan en el círculo central; las luces la siguen."""
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); c = (lo + hi) / 2; v = Vector(vista).normalized(); q = (-v).to_track_quat('-Z', 'Y'); inv = q.to_matrix().inverted()
    loc = [inv @ (p - c) for p in pts]; cx = (min(p.x for p in loc) + max(p.x for p in loc)) / 2; cy = (min(p.y for p in loc) + max(p.y for p in loc)) / 2; c = c + q @ Vector((cx, cy, 0)); r = max(math.hypot(p.x - cx, p.y - cy) for p in loc)
    d = r / zoom / (12 / lente) ; cd = bpy.data.cameras.new('c'); cd.lens = lente; cd.sensor_width = 32; o = bpy.data.objects.new('c', cd); bpy.context.scene.collection.objects.link(o); o.location = c + v * d; o.rotation_euler = q.to_euler(); bpy.context.scene.camera = o; cd.clip_end = 1000
    X, Y = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); k = (r * 1.0) ** 2
    luz(c + (v * 2.2 - X * 2 + Y * 2.2) * r, c, 95 * k, r * 1.6, (1, .95, .88)); luz(c + (v * 1.5 + X * 2.8 + Y * .3) * r, c, 28 * k, r * 2, (.75, .87, 1)); luz(c + (-v * 2.2 + X * 1.2 + Y * 2) * r, c, 120 * k, r * 1.2, (.6, .8, 1)); return c, r
def borra(o, f):
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if f(o.matrix_world @ v.co)], context='VERTS'); b.to_mesh(o.data); b.free()
def recorta(pts, r, factor):
    c = sum(pts, Vector()) / len(pts); R = max((p - c).length for p in pts) * factor
    for o in bpy.data.objects:
        if o.type == 'MESH' and re.search(r, re.sub(r'\.\d+$', '', o.name)): borra(o, lambda p: (p - c).length > R)
def cortar(s):
    # corte por la mitad: se quita el lado que mira a la cámara, menos la pieza de la pregunta
    import bmesh
    foco = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('vomer')); x = sum((p.x for p in puntos([foco])), 0) / len(puntos([foco]))
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o is foco: continue
        b = bmesh.new(); b.from_mesh(o.data); g = b.verts[:] + b.edges[:] + b.faces[:]; bmesh.ops.bisect_plane(b, geom=g, plane_co=(x + .03, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
        e = [q for q in b.edges if q.is_boundary]
        if e: bmesh.ops.holes_fill(b, edges=e, sides=0)
        b.to_mesh(o.data); b.free()
def plano(pts):
    import numpy as np
    a = np.array([tuple(p) for p in pts]); a = a - a.mean(0); w, v = np.linalg.eigh(a.T @ a); n = Vector(v[:, 0]); return n if n.y < 0 else -n
def fin(k):
    s = bpy.context.scene; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 93; s.render.filepath = f"{D}/sal/{k.replace('/', '_')}.jpg"; bpy.ops.render.render(write_still=True); print('HECHO', k, flush=True)

if __name__ == '__main__':
    import propias
    for k in que:
        try:
            nueva(); random.seed(3)
            if k in E:
                s = E[k]; pr = []; mats = {}; ya = set()
                for i, (t, r) in enumerate(s['capas']):
                    mats.setdefault(t, T[t]())
                    ob = [pieza(x, mats[t]) for x in buscar(r) if i == 0 or x not in ya]; ya |= set(buscar(r))
                    if i == 0: pr = ob
                if s.get('foco2'): ids = {N[x] for x in buscar(s['foco2'])}; pr = [o for o in bpy.data.objects if o.type == 'MESH' and re.sub(r'\.\d+$', '', o.name) in ids]
                if s.get('extra'): getattr(propias, s['extra'])(sys.modules['__main__'])
                bpy.context.view_layer.update()
                if s.get('recorta'): recorta(puntos(pr), *s['recorta'])
                if s.get('corta'): cortar(s)
                pts = puntos(pr)
                if s.get('corre'): pts = [p for p in pts if p.z > max(q.z for q in pts) - 9]
                v = Vector(s.get('vista', (0, -1, 0)))
                if s.get('vista_auto'): v = plano(pts)
                encuadrar(pts, v, s.get('zoom', .8))
            else: getattr(propias, k.replace('/', '_'))(sys.modules['__main__'])
            fin(k)
        except Exception as x:
            import traceback; traceback.print_exc(); print('FALLO', k, x, flush=True)
