"""son adam sahnesi: aksam gunesinde hali saha, cime boyali yazi, santrada top.
blender -b --factory-startup --python sahne.py -- <mod> <cikti> [ornek] [olcek%]
mod: hero | hero-dolu | dikey | dikey-dolu | top | top-dikey | ikon   (top*: 42 kare, BAS/SON ile aralik)"""
import bpy, bmesh, math, random, sys, os, shutil
from mathutils import Vector, Quaternion
A=sys.argv[sys.argv.index('--')+1:]
MOD,OUT=A[0],os.path.abspath(A[1]); SPP=int(A[2]) if len(A)>2 else 64; PCT=int(A[3]) if len(A)>3 else 100
HERE=os.path.dirname(os.path.abspath(__file__)); DIK='dikey' in MOD
RING=Vector((4.9850,2.2100,0)) if DIK else Vector((1.7591,-1.7600,0)); RR=1.05 if DIK else 1.28
SANTRA=Vector((1.4,-7.5,0)) if DIK else Vector((9.8,-3.2,0)); TR=.64 if DIK else .78
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; COL=S.collection
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,h,rough=.6):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough; return m

# ---------- cim ----------
def cim_mat(zemin=False):
    m=bpy.data.materials.new('zemin' if zemin else 'cim'); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']
    def nd(k,**kw):
        n=N.new(k)
        for a,v in kw.items(): setattr(n,a,v)
        return n
    def aralik(src,a,b_,c,d):
        r=nd('ShaderNodeMapRange'); L.new(src,r.inputs[0])
        for i,v in zip(('From Min','From Max','To Min','To Max'),(a,b_,c,d)): r.inputs[i].default_value=v
        return r.outputs[0]
    def mat2(op,x,y):
        n=nd('ShaderNodeMath',operation=op,use_clamp=True)
        for i,v in enumerate((x,y)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def kar(f,x,y):
        n=nd('ShaderNodeMix',data_type='RGBA'); L.new(f,n.inputs[0])
        for i,v in ((6,x),(7,y)):
            if isinstance(v,str): n.inputs[i].default_value=lin(v)
            else: L.new(v,n.inputs[i])
        return n.outputs[2]
    g=nd('ShaderNodeNewGeometry'); P=g.outputs['Position']; sx=nd('ShaderNodeSeparateXYZ'); L.new(P,sx.inputs[0])
    def gur(sc,det=2):
        n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; L.new(P,n.inputs['Vector']); return n.outputs[0]
    mp=nd('ShaderNodeMapping',vector_type='POINT'); mp.inputs['Scale'].default_value=(1/40,1/30,0); mp.inputs['Location'].default_value=(.5,.5,0); L.new(P,mp.inputs[0])
    im=nd('ShaderNodeTexImage',extension='CLIP'); im.image=bpy.data.images.load(os.path.join(HERE,'mask-dikey.png' if DIK else 'mask.png')); im.image.colorspace_settings.name='Non-Color'
    L.new(mp.outputs[0],im.inputs[0]); sc=nd('ShaderNodeSeparateColor'); L.new(im.outputs[0],sc.inputs[0]); G=sc.outputs['Green']; K=mat2('SUBTRACT',sc.outputs['Red'],G)
    # rulo rulo serilmis hali: seritler arasi ton farki cok hafif
    w=nd('ShaderNodeMath',operation='MULTIPLY'); w.inputs[1].default_value=math.pi/4; L.new(sx.outputs['X'],w.inputs[0]); s=nd('ShaderNodeMath',operation='SINE'); L.new(w.outputs[0],s.inputs[0])
    c=kar(aralik(s.outputs[0],-.06,.06,0,1),'#4C9046','#569C4C')
    c=kar(aralik(gur(1.1,4),.35,.7,0,.55),c,'#6E9A4C')                    # genis renk dalgasi
    c=kar(aralik(gur(26),.35,.72,0,.75),c,'#2F6431')                      # tel tel fark
    asin=mat2('MULTIPLY',aralik(gur(1.7,5),.52,.72,0,.42),1.0)             # boya yer yer asinmis
    tel=aralik(gur(30,1),.6,.72,0,.55)
    boya=mat2('SUBTRACT',mat2('SUBTRACT',G,mat2('MULTIPLY',G,asin)),mat2('MULTIPLY',G,tel))
    c=kar(boya,c,'#F3F2EC'); c=kar(mat2('SUBTRACT',K,mat2('MULTIPLY',K,tel)),c,'#FFE845')
    if zemin: c=kar(aralik(gur(55,1),.42,.55,.25,1),c,'#15170F')           # aradaki kaucuk granul
    L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.5 if not zemin else .95; b.inputs['Specular IOR Level'].default_value=.35 if not zemin else .1
    return m
CIM=cim_mat(); ZEM=cim_mat(True)
def mesh(n,v,f,m):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m); me.update(); return me
def yama(i,k=3000):
    v=[];f=[]
    for _ in range(k):
        x,y=random.uniform(-1,1),random.uniform(-1,1); a=random.uniform(0,math.tau); h=random.uniform(.08,.17); w=random.uniform(.010,.018)
        dx,dy=math.cos(a)*w,math.sin(a)*w; le=random.uniform(.02,.11); b=random.uniform(0,math.tau); lx,ly=math.cos(b)*le,math.sin(b)*le; o=len(v)
        v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x-dx*.8+lx*.4,y-dy*.8+ly*.4,h*.6),(x+dx*.8+lx*.4,y+dy*.8+ly*.4,h*.6),(x+lx,y+ly,h)]
        f+=[(o,o+1,o+3,o+2),(o+2,o+3,o+4)]
    return mesh('yama%d'%i,v,f,CIM)
Y=[yama(i) for i in range(6)]
for i in range(-11,12):
    for j in range(-9 if not DIK else -10,9 if not DIK else 13):
        o=bpy.data.objects.new('c',random.choice(Y)); o.location=(i*2,j*2,0); o.rotation_euler[2]=random.choice([0,1,2,3])*math.pi/2; COL.objects.link(o)
COL.objects.link(bpy.data.objects.new('zemin',mesh('zemin',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],ZEM)))

# ---------- top ----------
def topyap(r):
    m=[mat('top-beyaz','#EDECE6',.38),mat('top-siyah','#17181A',.42),mat('dikis','#8C8B85',.8)]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); o=bpy.context.object; bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bevel(bm,geom=bm.verts[:],offset_type='PERCENT',offset=33.33,segments=1,affect='VERTICES')
    for a in m: o.data.materials.append(a)
    for f in bm.faces: f.material_index=1 if len(f.verts)==5 else 0
    ana=bm.faces[:]; ic=bmesh.ops.inset_individual(bm,faces=ana,thickness=.016,depth=0)['faces']
    for f in ic: f.material_index=2
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True)
    dik={v for f in bm.faces if f.material_index==2 for v in f.verts}; pan={v for f in bm.faces if f.material_index!=2 for v in f.verts}
    for v in bm.verts: v.co=v.co.normalized()*r*(.982 if v in dik and v not in pan else 1)
    for f in bm.faces: f.smooth=True
    bm.to_mesh(o.data); o.rotation_mode='QUATERNION'; return o
TOP=topyap(TR); Q0=Quaternion((.5,.35,.2),.9); ZT=TR+.06
def topkoy(u):  # u: 0 santra, 1 halka. yol hafif kavisli, donus alinan yola esit
    d=RING-SANTRA; n=Vector((-d.y,d.x,0)).normalized(); kav=(-.9 if DIK else .9)
    yol=lambda q:SANTRA+d*q+n*kav*math.sin(math.pi*q)*(1-q)
    q=Q0.copy(); p=yol(0); k=max(1,int(abs(u)*160))
    for i in range(1,k+1):
        y=yol(u*i/k); a=y-p; L=a.length
        if L>1e-9: q=Quaternion(Vector((0,0,1)).cross(a).normalized(),L/TR)@q
        p=y
    TOP.location=(p.x,p.y,ZT); TOP.rotation_quaternion=q
topkoy(1 if 'dolu' in MOD else 0)
if MOD=='ikon': TOP.hide_render=True

# ---------- isik: alcak gunes, kadrajin disindaki tel orgunun golgesi ----------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.46,.62,.86,1); W.node_tree.nodes['Background'].inputs[1].default_value=.55
YUK,AZ=math.radians(27),math.radians(33)
l=bpy.data.lights.new('gunes','SUN'); l.energy=6.5; l.angle=math.radians(.3); l.color=(1,.87,.68); o=bpy.data.objects.new('gunes',l)
o.rotation_euler=(-Vector((math.cos(AZ)*math.cos(YUK),math.sin(AZ)*math.cos(YUK),math.sin(YUK)))).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o)
def telorgu(x,y0,y1,h,goz=1.0,k=.05):
    c=bpy.data.curves.new('tel','CURVE'); c.dimensions='3D'; c.bevel_depth=k; c.bevel_resolution=0
    def cizgi(a,b):
        s=c.splines.new('POLY'); s.points.add(1); s.points[0].co=(*a,1); s.points[1].co=(*b,1)
    t=y0-h
    while t<y1:
        for yon in (1,-1):
            a,b=(t,0),(t+h,h)
            if yon<0: a,b=(t+h,0),(t,h)
            cizgi((x,a[0],a[1]),(x,b[0],b[1]))
        t+=goz
    d=bpy.data.curves.new('direk','CURVE'); d.dimensions='3D'; d.bevel_depth=.11
    ek=[((x,y0,h),(x,y1,h)),((x,y0,h*.5),(x,y1,h*.5))]; y=y0
    while y<=y1+.1: ek.append(((x,y,0),(x,y,h))); y+=7
    for a,b in ek:
        s=d.splines.new('POLY'); s.points.add(1); s.points[0].co=(*a,1); s.points[1].co=(*b,1)
    for e in (c,d): ob=bpy.data.objects.new('tel',e); ob.visible_camera=False; COL.objects.link(ob)
if MOD!='ikon': telorgu(*((12.5,-26,-1.5,8.5) if DIK else (19,-12,24,9)))

# ---------- kamera ----------
cam=bpy.data.cameras.new('k'); C=bpy.data.objects.new('k',cam); COL.objects.link(C); S.camera=C
def kam(hedef,yuk,uzak,gen):
    h=Vector(hedef); e=math.radians(yuk); d=Vector((0,-math.cos(e),math.sin(e)))
    C.location=h+d*uzak; C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.sensor_width=36; cam.lens=36*uzak/gen; cam.clip_end=500
R=S.render; R.resolution_x,R.resolution_y=2048,1152
if DIK: R.resolution_x,R.resolution_y=1170,2080; cam.sensor_fit='HORIZONTAL'; kam((.2,-1.9,0),60,70,18.4)
elif MOD=='ikon': R.resolution_x,R.resolution_y=1024,1024; kam((RING.x,RING.y,.05),89,40,4.6)
else: kam((0,-.6,0),60,70,32)
R.resolution_percentage=PCT; R.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.use_adaptive_sampling=True; S.cycles.max_bounces=5; R.use_persistent_data=False
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=d.type=='METAL'
S.cycles.device='GPU'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=float(os.environ.get('POZLAMA','1.15'))
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update(); p=wc(S,C,RING); q=wc(S,C,RING+Vector((RR,0,0))); print('HALKA',round(p.x,5),round(1-p.y,5),'yaricap',round(q.x-p.x,5))
R.image_settings.file_format='JPEG'; R.image_settings.quality=95
def yer():
    if shutil.disk_usage(HERE).free<300e6: sys.exit('DUR: diskte yer kalmadi')
if MOD.startswith('top'):
    if DIK: R.resolution_x,R.resolution_y=864,1536
    else: R.resolution_x,R.resolution_y=1920,1080
    R.image_settings.quality=94
    def konum(t):  # vurus: hemen hizlanir, cimde yavaslar, halkada durur
        x=min(1,t/1.3); return 1-(1-x)**2.5
    R.use_motion_blur=True; R.motion_blur_shutter=.5; R.fps=30
    for k in range(42):
        topkoy(konum(k/30))
        for a in('location','rotation_quaternion'): TOP.keyframe_insert(a,frame=k)
    for k in range(int(os.environ.get('BAS','0')),int(os.environ.get('SON','42'))):
        S.frame_set(k); R.filepath=os.path.join(OUT,'s%02d.jpg'%k); yer(); bpy.ops.render.render(write_still=True)
else: R.filepath=OUT; yer(); bpy.ops.render.render(write_still=True)
