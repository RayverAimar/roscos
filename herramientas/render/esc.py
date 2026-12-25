import bpy,sys,math,random,os
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__)); que=sys.argv[sys.argv.index('--')+1:]
def nueva(fondo=(0,0,0),fuerza=1,cielo=False,muestras=160):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=muestras; c.use_denoising=True
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; c.device='GPU'
    except Exception as e: print('CPU',e)
    s.render.resolution_x,s.render.resolution_y=1400,1050; s.view_settings.view_transform='AgX'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; n=w.node_tree; bg=next(x for x in n.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(*fondo,1); bg.inputs[1].default_value=fuerza
    if cielo:
        t=n.nodes.new('ShaderNodeTexSky'); t.sun_elevation=math.radians(38); t.sun_rotation=math.radians(-140 if cielo is True else cielo); t.sun_intensity=.6; n.links.new(t.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=fuerza
    return s
def mat(col=(.8,.8,.8),rug=.5,metal=0,em=0,**k):
    m=bpy.data.materials.new('m'); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rug; p.inputs['Metallic'].default_value=metal
    if em: p.inputs['Emission Color'].default_value=(*col,1); p.inputs['Emission Strength'].default_value=em
    for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
    return m
def P(m): return next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def ruido(m,c1,c2,esc=4,relieve=0,dest='Base Color',estira=None,det=10):
    t=m.node_tree; N=t.nodes; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=estira or (1,1,1); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=esc; n.inputs['Detail'].default_value=det; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1)
    L=t.links.new; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],P(m).inputs[dest])
    if relieve: b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=relieve; L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],P(m).inputs['Normal'])
    return m
def esf(r,loc,m,seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def cam(loc,mira,lente=50,f=None,foco=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(mira)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lente; bpy.context.scene.camera=o
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(Vector(foco or mira)-Vector(loc)).length
def luz(tipo,loc,mira,e,tam=2,col=(1,1,1)):
    l=bpy.data.lights.new('l',tipo); l.energy=e; l.color=col
    if tipo=='AREA': l.size=tam
    elif tipo!='SUN': l.shadow_soft_size=tam
    else: l.angle=tam
    o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(mira)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def aro(rx,ry,g,m,loc=(0,0,0),rot=(0,0,0)):
    cu=bpy.data.curves.new('a','CURVE'); cu.dimensions='3D'; cu.bevel_depth=g; sp=cu.splines.new('POLY'); sp.points.add(255)
    for i,p in enumerate(sp.points): a=i*math.tau/256; p.co=(rx*math.cos(a),ry*math.sin(a),0,1)
    sp.use_cyclic_u=True; o=bpy.data.objects.new('a',cu); o.location=loc; o.rotation_euler=rot; cu.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def estrellas(n=1500,R=140):
    random.seed(4); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); b=bpy.context.object; me=b.data; bpy.data.objects.remove(b); ms=[mat(c,em=e) for c,e in (((1,1,1),6),((.7,.8,1),4),((1,.85,.65),3))]
    cop=[me.copy() for _ in ms]
    for c,m in zip(cop,ms): c.materials.append(m)
    for _ in range(n):
        v=Vector([random.gauss(0,1) for _ in range(3)]).normalized()*R; o=bpy.data.objects.new('s',random.choice(cop)); o.location=v; o.scale=[random.choice([.05,.07,.09,.16])]*3; bpy.context.scene.collection.objects.link(o)
def tierra(r,loc,rot=0,incl=23.4,nubes=True,extra=1):
    m=mat(rug=.6); t=m.node_tree; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(D+'/tierra.jpg',check_existing=True); t.links.new(i.outputs[0],P(m).inputs['Base Color'])
    o=esf(r,loc,m); o.rotation_euler=(0,math.radians(incl),0); o.rotation_euler.rotate_axis('Z',math.radians(rot))
    if nubes:
        n=mat((1,1,1),rug=.9); t=n.node_tree; tc=t.nodes.new('ShaderNodeTexCoord'); i=t.nodes.new('ShaderNodeTexNoise'); i.inputs['Scale'].default_value=2.6/r; i.inputs['Detail'].default_value=12; i.inputs['Distortion'].default_value=1.1; ra=t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.52; ra.color_ramp.elements[1].position=.74; ra.color_ramp.elements[1].color=(.85,.85,.85,1); t.links.new(tc.outputs['Object'],i.inputs['Vector']); t.links.new(i.outputs[0],ra.inputs[0]); t.links.new(ra.outputs[0],P(n).inputs['Alpha']); q=esf(r*1.008,loc,n); q.rotation_euler=o.rotation_euler
    return o
def sol(r,loc=(0,0,0),f=1.5):
    m=mat((1,.5,.08),em=f); ruido(m,(.9,.1,.0),(1,.42,.03),3.5/r,dest='Emission Color'); o=esf(r,loc,m); luz('POINT',loc,(0,0,-1),0,.1); return o
def fin(n):
    s=bpy.context.scene; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=93; s.render.filepath=f'{D}/{n}.jpg'; bpy.ops.render.render(write_still=True); print('HECHO',n)

def orbita():
    nueva((.002,.003,.008)); estrellas(); sol(1.15); luz('POINT',(0,0,2.6),(0,0,0),500,.8); luz('POINT',(0,-2.2,.5),(0,0,0),500,.8); luz('AREA',(0,-14,9),(0,0,0),500,8)
    li=mat((.45,.7,1),em=1.6)
    d=[(2.2,.2,200,ruido(mat(rug=.8),(.22,.18,.15),(.5,.45,.4),5,.4)),(3.1,.32,310,ruido(mat(rug=.6),(.75,.5,.22),(.95,.8,.5),2)),(4.3,.42,235,None),(5.6,.3,20,ruido(mat(rug=.8),(.4,.12,.05),(.8,.35,.15),3,.3)),(7.3,.85,128,ruido(mat(rug=.6),(.45,.25,.13),(.9,.78,.6),2.2,estira=(.25,.25,5)))]
    for r,t,a,m in d:
        aro(r,r*.93,.012,li); a=math.radians(a); p=(r*math.cos(a),r*.93*math.sin(a),0)
        if m: esf(t,p,m)
        else: tierra(t,p,120)
    cam((0,-13.5,7.5),(0,-.2,0),44); fin('orbita')
def traslacion():
    nueva((.002,.003,.008)); estrellas(); sol(1.0); luz('POINT',(0,0,0),(0,0,0),0,.1); luz('AREA',(0,-12,10),(0,0,0),700,8)
    R=4.6
    for a in (0,90,180,270):
        a=math.radians(a+28); p=Vector((R*math.cos(a),R*math.sin(a),0)); tierra(.95,p,60+math.degrees(a)); luz('POINT',p*.62,p,160,.3,(1,.93,.8))
    fl=mat((.3,.65,1),em=2.2); aro(R,R,.022,fl)
    for a in (73,163,253,343):
        a=math.radians(a); bpy.ops.mesh.primitive_cone_add(radius1=.17,depth=.45,location=(R*math.cos(a),R*math.sin(a),0),rotation=(math.pi/2,0,a+math.pi)); bpy.context.object.data.materials.append(fl)
    cam((0,-12.6,8.8),(0,-.3,0),42); fin('traslacion')
def atomo():
    nueva((.006,.012,.03),1); random.seed(2); ro=mat((.8,.03,.03),.18,Coat_Weight=.6); az=mat((.05,.16,.75),.18,Coat_Weight=.6); ps=[]
    for k in range(24):
        for _ in range(4000):
            v=Vector([random.gauss(0,1) for _ in range(3)]).normalized()*random.uniform(0,.78)
            if all((v-q).length>.4 for q in ps): ps.append(v); break
    for i,v in enumerate(ps): esf(.27,v,ro if i%2 else az,48)
    li=mat((.25,.65,1),em=1.4); el=mat((.5,.9,1),em=9)
    for i,(rx,rz) in enumerate(((78,0),(78,60),(78,120))):
        from mathutils import Euler,Matrix
        M=Matrix.Rotation(math.radians(rz),4,'Y')@Matrix.Rotation(math.radians(rx),4,'X'); o=aro(3.1,1.15,.014,li); o.rotation_euler=(Matrix.Rotation(math.radians(rz),4,'Y')@Matrix.Rotation(math.radians(90),4,'X')).to_euler(); W=o.rotation_euler.to_matrix()
        for a in (40+i*50,220+i*50): a=math.radians(a); p=W@Vector((3.1*math.cos(a),1.15*math.sin(a),0)); esf(.12,p,el,32); luz('POINT',p,(0,0,0),25,.12,(.5,.85,1))
    luz('AREA',(-4,-5,5),(0,0,0),500,3); luz('AREA',(5,-3,-2),(0,0,0),160,3,(.6,.75,1)); cam((0,-12.6,.6),(0,0,0),50,2.8,(0,-.9,0)); fin('atomo')
def piedra(r,loc,esc,c1,c2,sem=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=r,location=loc); o=bpy.context.object; o.scale=esc; bpy.ops.object.shade_smooth()
    for e,f in ((1.1,.55),(.35,.16),(.08,.035)):
        t=bpy.data.textures.new('t','VORONOI' if e==1.1 else 'CLOUDS'); t.noise_scale=e*r; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=f*r; d.mid_level=.5; em=bpy.data.objects.new('e',None); em.location=(sem*3,sem,0); bpy.context.scene.collection.objects.link(em); d.texture_coords='OBJECT'; d.texture_coords_object=em
    o.data.materials.append(ruido(mat(rug=.9),c1,c2,5,.6)); return o
def palanca():
    nueva(cielo=-60,fuerza=.16); bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; g.data.materials.append(ruido(mat(rug=1),(.12,.085,.045),(.3,.22,.12),2.2,.9,det=14))
    an=math.radians(9); px=-1.15; pos=lambda d,h:(px+d*math.cos(an)+h*math.sin(an),0,1.02-d*math.sin(an)+h*math.cos(an))
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos(1.0,0),rotation=(0,an,0)); t=bpy.context.object; t.scale=(6.2,.62,.12); b=t.modifiers.new('b','BEVEL'); b.width=.02; b.segments=3; t.data.materials.append(ruido(mat(rug=.65),(.2,.09,.035),(.55,.32,.15),3,.25,estira=(1.2,9,30)))
    piedra(.62,(px,0,.38),(1.0,1.15,1.0),(.2,.17,.14),(.36,.32,.27),1); piedra(.8,pos(-1.45,.66),(1.1,.95,.85),(.17,.145,.12),(.33,.29,.24),4)
    m=mat((.6,.6,.62),.33,1); bpy.ops.mesh.primitive_cylinder_add(radius=.27,depth=.42,location=pos(3.6,.27),vertices=96,rotation=(0,an,0)); c=bpy.context.object; [setattr(p,'use_smooth',len(p.vertices)==4) for p in c.data.polygons]; b=c.modifiers.new('b','BEVEL'); b.width=.03; b.segments=4; c.data.materials.append(m)
    random.seed(5)
    for _ in range(140): x,y=random.uniform(-6,6),random.uniform(-3,9); r=random.uniform(.02,.09); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(x,y,r*.3)); o=bpy.context.object; o.scale=(1.3,1,.7); o.data.materials.append(mat((.25,.23,.2),.95))
    cam((.5,-15.5,3.2),(-.35,0,1.15),50,4); fin('palanca')
def litosfera():
    nueva((.002,.003,.008)); estrellas(900); 
    capas=[(2.0,None),(1.9,ruido(mat(rug=.8),(.22,.05,.02),(.5,.13,.04),4,.5)),(1.45,ruido(mat((.9,.25,.03),em=.5),(.7,.1,.01),(1,.3,.03),4,dest='Emission Color')),(1.02,ruido(mat((1,.5,.06),em=1.6),(1,.3,.02),(1,.55,.08),4,dest='Emission Color')),(.52,mat((1,.85,.45),em=3.2))]
    corte=ruido(mat(rug=.9),(.2,.13,.08),(.45,.32,.2),9,.6)
    for i,(r,m) in enumerate(capas):
        if m is None: o=tierra(r,(0,0,0),205,0,False)
        else: o=esf(r,(0,0,0),m,128)
        k=.012*i; bpy.ops.mesh.primitive_cube_add(size=6,location=(3+k,-3-k,3+k)); q=bpy.context.object; q.hide_render=True; q.data.materials.append(corte if i==0 else m); b=o.modifiers.new('b','BOOLEAN'); b.operation='DIFFERENCE'; b.object=q; b.solver='EXACT'
        try: b.material_mode='TRANSFER'
        except Exception as e: print(e)
    luz('SUN',(-3,-6,4),(0,0,0),3.2,.02); luz('AREA',(6,-6,6),(0,0,0),260,3); cam((4.3,-6.6,3.9),(0,0,0),50); fin('litosfera')
def txt(s,loc,tam,m,fuente=None,al='CENTER',rz=0):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=tam; c.align_x=al; c.align_y='CENTER'; c.materials.append(m)
    if fuente and os.path.exists(fuente): c.font=bpy.data.fonts.load(fuente,check_existing=True)
    o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=(0,0,rz); bpy.context.scene.collection.objects.link(o)
def trazo(pts,z,g,m):
    c=bpy.data.curves.new('r','CURVE'); c.dimensions='3D'; c.bevel_depth=g; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True
    for p,(x,y) in zip(s.points,pts): p.co=(x,y,0,1)
    c.materials.append(m); o=bpy.data.objects.new('r',c); o.location=(0,0,z); o.scale=(1,1,.12); bpy.context.scene.collection.objects.link(o)
def ayer():
    nueva((.75,.85,1),.35); H='/System/Library/Fonts/Supplemental/'; bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(ruido(mat(rug=.45),(.16,.07,.03),(.38,.2,.09),2.2,.12,estira=(.6,7,1)))
    for i in range(5): bpy.ops.mesh.primitive_cube_add(size=1,location=(.01*i,-.008*i,.012+.018*i),rotation=(0,0,.004*i)); o=bpy.context.object; o.scale=(7.4,5.9,.012); o.data.materials.append(mat((.93,.92,.89),.8))
    z=.094; ro=mat((.7,.02,.03),.6); ne=mat((.03,.03,.035),.6); gr=mat((.55,.55,.55),.7); bpy.ops.mesh.primitive_cube_add(size=1,location=(.04,2.38,z)); o=bpy.context.object; o.scale=(7.4,1.1,.006); o.data.materials.append(ro); txt('DECEMBER',(0,2.38,z+.006),.72,mat((1,1,1),.6),H+'Arial Bold.ttf')
    for k,d in enumerate('SUN MON TUE WED THU FRI SAT'.split()): txt(d,(-3.1+k*1.03,1.56,z),.24,gr,H+'Arial Bold.ttf')
    for n in range(1,32):
        c=(n+1)%7; f=(n+1)//7; txt(str(n),(-3.1+c*1.03,1.0-f*.8,z),.42,ro if c==0 else ne,H+'Arial Bold.ttf')
    for f in range(6): bpy.ops.mesh.primitive_cube_add(size=1,location=(0,1.38-f*.8,z)); o=bpy.context.object; o.scale=(7.1,.008,.002); o.data.materials.append(gr)
    pl=mat((.85,.01,.02),.35); n=30; c=(n+1)%7; f=(n+1)//7; x,y=-3.1+c*1.03,1.0-f*.8
    trazo([(x+.52*math.cos(a/10*math.tau+.6)*(1+.012*a),y+.36*math.sin(a/10*math.tau+.6)*(1+.012*a)) for a in range(12)],z+.004,.026,pl); trazo([(x-.5,y-.12),(x-.75,y-.2),(x-.95,y-.38)],z+.004,.022,pl); txt('yesterday',(x-1.75,y-.52,z+.004),.6,pl,H+'Bradley Hand Bold.ttf',rz=.05)
    a=Vector((1.7,-2.3,.26)); 
    for m,r,l,p in ((mat((.75,.01,.02),.3,Coat_Weight=.5),.15,2.0,0),(mat((.05,.05,.05),.4),.152,.9,1.42)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=l,location=a+Vector((math.cos(.5),math.sin(.5),0))*p,rotation=(math.pi/2,0,.5+math.pi/2),vertices=64); o=bpy.context.object; b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=4; o.data.materials.append(m)
    luz('AREA',(-5,4,6),(0,0,0),650,2.5,(1,.95,.88)); cam((.5,-6.6,6.2),(-.45,-1.35,0),50,4,(x,y,.1)); fin('ayer')
def bandera():
    nueva(cielo=75,fuerza=.11); N=260; M=180; W,Hh=4.2,2.8; vs=[];fs=[]
    for j in range(M+1):
        for i in range(N+1):
            u,v=i/N,j/M; k=u**.7; a=u*13+v*1.7; x=u*W*.94; y=k*(.5*math.sin(a)+.17*math.sin(u*27-v*5+1)+.07*math.sin(u*46+v*7)+.05*math.sin(u*9+v*15)); z=v*Hh-.22*u*u*W*.3+k*.07*math.sin(u*10+v*3)
            vs.append((x+.05*math.sin(v*9)*u,y,z))
    for j in range(M):
        for i in range(N): q=j*(N+1)+i; fs.append((q,q+1,q+N+2,q+N+1))
    me=bpy.data.meshes.new('b'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('b',me); bpy.context.scene.collection.objects.link(o); o.location=(-1.9,0,0); [setattr(p,'use_smooth',True) for p in me.polygons]
    m=mat((.93,.93,.92),.85,Sheen_Weight=.3); t=m.node_tree; w=t.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=260; b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; t.links.new(w.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],P(m).inputs['Normal']); tr=t.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.9,.9,.88,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.18; out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); t.links.new(P(m).outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0]); me.materials.append(m)
    bpy.ops.mesh.primitive_cylinder_add(radius=.065,depth=9,location=(-1.95,0,-1.4),vertices=48); bpy.context.object.data.materials.append(ruido(mat(rug=.6),(.25,.12,.05),(.55,.33,.16),3,.3,estira=(12,12,.7))); esf(.12,(-1.95,0,3.15),mat((.8,.6,.2),.25,1),48)
    cam((.5,-9,-1.6),(.05,0,1.05),50); fin('bandera')
def estribo():
    nueva((.02,.03,.05),1); m=ruido(mat(rug=.5,Subsurface_Weight=.25,Coat_Weight=.15),(.62,.47,.3),(.9,.8,.63),5,.35); m2=m
    mb=bpy.data.metaballs.new('h'); mb.resolution=.05; mb.render_resolution=.018; o=bpy.data.objects.new('h',mb); bpy.context.scene.collection.objects.link(o); mb.materials.append(m)
    def bola(x,y,z,r): e=mb.elements.new(); e.co=(x,y,z); e.radius=r
    for i in range(70):
        a=math.pi*i/69; x=1.02*math.cos(a)*(1+.08*math.sin(a)); z=1.75*math.sin(a)**.8; bola(x,0,z,.27+.05*math.sin(a))
    for i in range(12): bola(0,0,1.8+i*.045,.36+.012*i)
    for i in range(41):
        for y in (-.32,-.16,0,.16,.32):
            x=-1.32+2.64*i/40
            if (x/1.38)**2+(y/.46)**2<1: bola(x,y,-.08,.24)
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.27)); bpy.context.object.data.materials.append(mat((.025,.05,.09),.35))
    luz('AREA',(-4,-4,5),(0,0,1),420,2.5,(1,.95,.88)); luz('AREA',(4,3,4),(0,0,1),300,2,(.6,.75,1)); cam((2.3,-7.4,2.9),(0,0,1.02),58,5.6); fin('estribo')
for q in que: globals()[q]()
