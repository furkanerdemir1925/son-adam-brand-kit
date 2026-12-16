"""son adam sahnesi.
blender -b --factory-startup --python sahne.py -- <mod> <cikti> [ornek] [olcek%]
mod: hero | hero-dolu | dikey | dikey-dolu | sevinc | sevinc-dikey | yakin | ikon"""
import bpy, math, random, sys, os
from mathutils import Vector, Matrix
A=sys.argv[sys.argv.index('--')+1:]
MOD,OUT=A[0],os.path.abspath(A[1]); SPP=int(A[2]) if len(A)>2 else 64; PCT=int(A[3]) if len(A)>3 else 100
HERE=os.path.dirname(os.path.abspath(__file__)); DIK=MOD.startswith('dikey') or MOD=='sevinc-dikey'
RING=Vector((4.9850,2.2100,0)) if DIK else Vector((1.7591,-1.7600,0)); RR=1.05 if DIK else 1.28
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; COL=S.collection
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,h,rough=.6,sheen=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    return m
SARI=mat('yelek','#FFDC1C',.6,.2); BEYAZ=mat('beyaz','#F6F4EA',.6); YESIL=mat('yesil','#0E3B26',.7,.1)
KRAMPON=mat('krampon','#F4F6F1',.35); SIYAH=mat('siyah','#12161C',.4)
TEN=[mat('ten%d'%i,h,.5) for i,h in enumerate(['#F0BE9A','#DDA07A','#B97850','#7A4A30'])]
SAC=[mat('sac%d'%i,h,.75) for i,h in enumerate(['#1C1512','#3A251A','#6B4325','#A8A49C'])]

# ---------- cim ----------
def cim_mat():
    m=bpy.data.materials.new('cim'); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sx.inputs[0])
    mp=N.new('ShaderNodeMapping'); mp.vector_type='POINT'; mp.inputs['Scale'].default_value=(1/40,1/30,0); mp.inputs['Location'].default_value=(.5,.5,0)
    L.new(g.outputs['Position'],mp.inputs[0])
    im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.join(HERE,'mask-dikey.png' if DIK else 'mask.png')); im.image.colorspace_settings.name='Non-Color'; im.extension='CLIP'
    L.new(mp.outputs[0],im.inputs[0]); sc=N.new('ShaderNodeSeparateColor'); L.new(im.outputs[0],sc.inputs[0])
    # bicme seritleri
    w=N.new('ShaderNodeMath'); w.operation='MULTIPLY'; w.inputs[1].default_value=math.pi/4.0; L.new(sx.outputs['X'],w.inputs[0])
    s=N.new('ShaderNodeMath'); s.operation='SINE'; L.new(w.outputs[0],s.inputs[0])
    r=N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=-.12; r.inputs['From Max'].default_value=.12; L.new(s.outputs[0],r.inputs[0])
    a=N.new('ShaderNodeMix'); a.data_type='RGBA'; a.inputs[6].default_value=lin('#27A05A'); a.inputs[7].default_value=lin('#35BC6C'); L.new(r.outputs[0],a.inputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=22; L.new(g.outputs['Position'],n.inputs['Vector'])
    nr=N.new('ShaderNodeMapRange'); nr.inputs['From Min'].default_value=.3; nr.inputs['From Max'].default_value=.7; nr.inputs['To Min'].default_value=.62; nr.inputs['To Max'].default_value=1.2; L.new(n.outputs[0],nr.inputs[0])
    v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; L.new(a.outputs[2],v.inputs[0]); L.new(nr.outputs[0],v.inputs['Scale'])
    p=N.new('ShaderNodeMix'); p.data_type='RGBA'; p.inputs[7].default_value=lin('#F7F9F4'); L.new(sc.outputs['Green'],p.inputs[0]); L.new(v.outputs[0],p.inputs[6])
    d=N.new('ShaderNodeMath'); d.operation='SUBTRACT'; d.use_clamp=True; L.new(sc.outputs['Red'],d.inputs[0]); L.new(sc.outputs['Green'],d.inputs[1])
    q=N.new('ShaderNodeMix'); q.data_type='RGBA'; q.inputs[7].default_value=lin('#FFDA00'); L.new(d.outputs[0],q.inputs[0]); L.new(p.outputs[2],q.inputs[6])
    b.inputs['Emission Color'].default_value=lin('#FFDA00'); e=N.new('ShaderNodeMath'); e.operation='MULTIPLY'; e.inputs[1].default_value=.3; L.new(d.outputs[0],e.inputs[0]); L.new(e.outputs[0],b.inputs['Emission Strength'])
    L.new(q.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.25
    return m
CIM=cim_mat()
def mesh(n,v,f,m):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m); me.update(); return me
def yama(i,k=2600):
    v=[];f=[]
    for _ in range(k):
        x,y=random.uniform(-1,1),random.uniform(-1,1); a=random.uniform(0,math.tau); h=random.uniform(.1,.19); w=random.uniform(.013,.022)
        dx,dy=math.cos(a)*w,math.sin(a)*w; le=random.uniform(.01,.07); b=random.uniform(0,math.tau); lx,ly=math.cos(b)*le,math.sin(b)*le; o=len(v)
        v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x-dx*.8+lx*.4,y-dy*.8+ly*.4,h*.6),(x+dx*.8+lx*.4,y+dy*.8+ly*.4,h*.6),(x+lx,y+ly,h)]
        f+=[(o,o+1,o+3,o+2),(o+2,o+3,o+4)]
    return mesh('yama%d'%i,v,f,CIM)
Y=[yama(i) for i in range(6)]
for i in range(-11,12):
    for j in range(-9 if not DIK else -10,9 if not DIK else 13):
        o=bpy.data.objects.new('c',random.choice(Y)); o.location=(i*2,j*2,0); o.rotation_euler[2]=random.choice([0,1,2,3])*math.pi/2; COL.objects.link(o)
z=bpy.data.objects.new('zemin',mesh('zemin',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],CIM)); COL.objects.link(z)

# ---------- oyuncu ----------
def kapsul(parts,p,q,r1,r2,m,sx=1):
    p,q=Vector(p),Vector(q); d=q-p; L=d.length; R=d.to_track_quat('Z','Y').to_matrix().to_4x4(); v=[];f=[]; n=20; rings=[]
    for k in range(7): a=-math.pi/2+k*math.pi/12; rings.append((r1*math.sin(a),r1*math.cos(a)))
    for k in range(7): a=k*math.pi/12; rings.append((L+r2*math.sin(a),r2*math.cos(a)))
    for zz,r in rings:
        for s in range(n): a=math.tau*s/n; v.append(R@Vector((math.cos(a)*max(r,1e-4),math.sin(a)*max(r,1e-4),zz))+p)
    if sx!=1: v=[Vector((c.x*sx,c.y,c.z)) for c in v]
    for k in range(len(rings)-1):
        for s in range(n): f.append((k*n+s,k*n+(s+1)%n,(k+1)*n+(s+1)%n,(k+1)*n+s))
    parts.append((v,f,m))
def kure(parts,c,r,m,sc=(1,1,1),n=28,kes=None):
    v=[];f=[];k2=18
    for k in range(k2+1):
        a=-math.pi/2+math.pi*k/k2
        for s in range(n):
            b=math.tau*s/n; v.append(Vector((math.cos(a)*math.cos(b)*r*sc[0],math.cos(a)*math.sin(b)*r*sc[1],math.sin(a)*r*sc[2]))+Vector(c))
    for k in range(k2):
        for s in range(n): f.append((k*n+s,k*n+(s+1)%n,(k+1)*n+(s+1)%n,(k+1)*n+s))
    if kes: f=[q for q in f if kes(sum((v[i] for i in q),Vector())/4-Vector(c))]
    parts.append((v,f,m))
POZ={ # (dirsek, el) sag kol, x>0; sol kol ayna ya da ayri. -Y on taraf
 'yan':((.52,.02,1.42),(.56,-.1,1.06)),'bel':((.74,.1,1.42),(.4,-.12,1.16)),'kavus':((.5,-.2,1.42),(-.12,-.4,1.46)),
 'el':((.74,-.06,1.98),(.7,-.14,2.46)),'goster':((.56,-.36,1.62),(.6,-.84,1.6)),'omuz':((.6,-.1,1.42),(.84,-.36,1.6)),'sevinc':((.7,0,2.05),(.86,-.05,2.55))}
def oyuncu(x,y,yon,renk,ten,sac,sag='yan',sol='yan',stil=0,ac=.17,bas=0,boy=1,kalk=0,nes=None,tohum=0):
    rg=random.Random(tohum)
    P=[];T=TEN[ten];H=SAC[sac];ust=SARI if renk=='p' else BEYAZ; sort=BEYAZ if renk=='p' else YESIL; cor=SARI if renk=='p' else YESIL
    for s in (1,-1):
        kure(P,(s*(ac+.02),-.08,.09),.13,KRAMPON if renk=='p' else SIYAH,(.85,1.6,.75))
        kapsul(P,(s*(ac+.01),0,.16),(s*(ac),.0,.52),.095,.125,cor); kapsul(P,(s*ac,0,.5),(s*.15,0,.86),.115,.14,T)
        kapsul(P,(s*(ac-.005),0,.74),(s*.14,0,1.04),.19,.2,sort)
    kure(P,(0,0,1.06),.3,sort,(1.08,.8,.7))
    kapsul(P,(0,0,1.14),(0,0,1.68),.26,.27,ust,1.25)
    for s,pz in ((1,sag),(-1,sol)):
        e,h=[tuple(u+(v-u)*kalk for u,v in zip(A_,B_)) for A_,B_ in zip(POZ[pz],POZ['sevinc'])]; om=Vector((s*.36,0,1.76)); e=Vector((s*e[0],e[1],e[2])); h=Vector((s*h[0],h[1],h[2]))
        kol=BEYAZ
        kapsul(P,om,om.lerp(e,.68),.145,.135,kol); kapsul(P,om.lerp(e,.5),e,.088,.08,T); kapsul(P,e,h,.08,.065,T); kure(P,h,.095,T)
    kapsul(P,(0,0,1.85),(0,0,2.08),.11,.11,T)
    nb=len(P); c=(0,-.02,2.3); kure(P,c,.33,T,(.95,1,1.06))
    for s in (1,-1): kure(P,(s*.32,0,2.28),.075,T,(.5,1,1.2)); kure(P,(s*.12,-.318,2.33),.036,SIYAH,(1,.5,1.25))
    kure(P,(0,-.35,2.25),.05,T)
    for k in range(25): # gulumseme, yuzun egrisine oturur
        a=math.radians(-155+k*130/24); mx=.12*math.cos(a); mz=2.215+.075*math.sin(a)
        my=-.02-.33*math.sqrt(1-(mx/.3135)**2-((mz-2.3)/.35)**2); kure(P,(mx,my,mz),.0135,SIYAH,n=10)
    if stil==0: kure(P,(0,.02,2.335),.355,H,(.97,1,1.05),kes=lambda d:d.z>.05-d.y*-.9 if d.y<0 else d.z>-.2)
    elif stil==1:
        kure(P,(0,.03,2.34),.37,H,(.98,1,1.05),kes=lambda d:d.z>.05-d.y*-.9 if d.y<0 else d.z>-.26); kure(P,(0,.3,2.58),.15,H)
    elif stil==2:
        kure(P,(0,.02,2.335),.35,H,(.97,1,1.05),kes=lambda d:d.z>.05-d.y*-.9 if d.y<0 else d.z>-.2)
        n=0
        while n<74:
            a=rg.uniform(0,math.tau); zz=rg.uniform(-.5,1); w=math.sqrt(1-zz*zz); d=Vector((w*math.cos(a),w*math.sin(a),zz))
            if zz<.1-d.y*1.1: continue
            n+=1; kure(P,Vector((0,.03,2.33))+d*.33,.1,H,n=10)
    elif stil==3: kure(P,(0,.02,2.335),.345,H,(.97,1,1.02),kes=lambda d:d.z<.02 and d.y>-.08 and d.z>-.2) # kel
    if stil==3: kure(P,(0,-.05,2.2),.325,H,(.95,1,1),kes=lambda d:d.y<-.1 and d.z<-.08)
    R=Matrix.Translation(Vector(c))@Matrix.Rotation(bas,4,'Z')@Matrix.Rotation(math.radians(12),4,'X')@Matrix.Translation(-Vector(c))
    V=[];F=[];MI=[];ms=[]
    for i,(v,f,m) in enumerate(P):
        if m not in ms: ms.append(m)
        o=len(V); V+=[R@a for a in v] if i>=nb else v; F+=[tuple(k+o for k in q) for q in f]; MI+=[ms.index(m)]*len(f)
    me=bpy.data.meshes.new('oyuncu'); me.from_pydata([tuple(a) for a in V],[],F)
    for m in ms: me.materials.append(m)
    me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update()
    if nes: eski=nes.data; nes.data=me; bpy.data.meshes.remove(eski); return nes
    o=bpy.data.objects.new('oyuncu',me); o.location=(x,y,.05); o.rotation_euler[2]=yon; o.scale=(boy*(1.42 if DIK else 1.66),)*3; COL.objects.link(o); return o
def bak(x,y,sapma=0):  # halkaya don; on taraf -Y
    d=RING-Vector((x,y,0)); return math.atan2(d.y,d.x)+math.pi/2+sapma
def top(x,y,r=.3):
    import bmesh
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r); o=bpy.context.object; bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bevel(bm,geom=bm.verts[:],offset_type='PERCENT',offset=33.33,segments=1,affect='VERTICES'); bm.faces.ensure_lookup_table()
    o.data.materials.append(BEYAZ); o.data.materials.append(SIYAH)
    for f in bm.faces: f.material_index=1 if len(f.verts)==5 else 0
    ins=bmesh.ops.inset_individual(bm,faces=bm.faces[:],thickness=r*.03,depth=0)
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True)
    for v in bm.verts: v.co=v.co.normalized()*r
    for f in bm.faces: f.smooth=True
    bm.to_mesh(o.data); o.location=(x,y,r+.08); o.rotation_euler=(.5,.35,.2); return o

# x,y,renk,ten,sac,sag,sol,stil,ac
GENIS=[(6.2,-1.0,'k',1,0,'omuz','omuz',0,.18),(5.2,-4.7,'p',0,1,'bel','bel',1,.2),(2.9,-6.9,'k',2,0,'yan','bel',2,.19),(-2.8,-7.5,'p',1,1,'goster','bel',0,.19),
 (.2,-9.0,'k',0,2,'yan','yan',0,.17),(8.7,-3.2,'p',3,0,'kavus','kavus',2,.17),(9.0,-7.2,'k',0,3,'bel','yan',3,.2),(6.1,-8.9,'p',1,0,'yan','yan',0,.17),(7.5,2.5,'p',2,0,'el','yan',0,.2),
 (10.2,.8,'k',0,2,'yan','bel',0,.18),(9.2,5.9,'k',1,1,'kavus','kavus',1,.17),(12.3,3.6,'p',0,2,'bel','yan',0,.19),(12.6,-4.9,'k',3,0,'el','yan',2,.2)]
DIKEY=[(2.5,-1.0,'k',1,0,'omuz','omuz',0,.18),(6.0,-.9,'p',0,1,'bel','bel',1,.2),(-.3,-1.6,'k',2,0,'yan','bel',2,.19),(-3.1,-1.0,'p',3,0,'kavus','kavus',2,.17),
 (-5.9,-1.5,'k',0,3,'bel','yan',3,.2),(-6.9,-4.3,'p',1,0,'yan','yan',0,.17),(3.7,-4.0,'p',2,0,'el','yan',0,.2),(6.6,-4.0,'k',0,2,'yan','bel',0,.18),
 (1.1,-4.9,'k',1,1,'kavus','kavus',1,.17),(-1.7,-4.6,'p',0,2,'bel','yan',0,.19),(-4.4,-5.2,'p',1,1,'goster','bel',0,.19),(-6.0,-7.2,'k',3,0,'el','yan',2,.2),(4.7,-7.0,'k',1,0,'yan','yan',1,.17)]
TAKIM=[]
if MOD not in('yakin','ikon'):
    for i,(x,y,r,t,s,a,b,st,ac) in enumerate(DIKEY if DIK else GENIS):
        k=dict(x=x,y=y,yon=bak(x,y,random.uniform(-.22,.22)),renk=r,ten=t,sac=s,sag=a,sol=b,stil=st,ac=ac,bas=random.uniform(-.15,.15),boy=random.uniform(.95,1.06),tohum=i)
        TAKIM.append((oyuncu(**k,kalk=1 if 'dolu' in MOD else 0),k))
    top(*((RING.x-.4,RING.y-1.7) if DIK else (RING.x+2.1,RING.y-1.0)))
SON=None
if MOD in('hero-dolu','dikey-dolu','sevinc','sevinc-dikey','yakin'):
    SON=oyuncu(RING.x,RING.y,math.radians(12),'p',1,0,'sevinc','sevinc',0,.22)
if MOD=='yakin':
    top(RING.x+1.0,RING.y-.5)

# ---------- isik ----------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.35,.55,.75,1); W.node_tree.nodes['Background'].inputs[1].default_value=.28
hed=Vector((0,-1,0)) if not DIK else Vector((0,0,0))
for (x,y,h,g) in ((-27,17,19,.8),(27,19,19,1.5),(-25,-20,24,.45),(25,-20,24,.6)):
    l=bpy.data.lights.new('projektor','SPOT'); l.energy=62000*g; l.spot_size=math.radians(50); l.spot_blend=.9; l.shadow_soft_size=.22; l.color=(1,.97,.9)
    o=bpy.data.objects.new('projektor',l); o.location=(x,y,h); o.rotation_euler=(hed-o.location).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o)

# ---------- kamera ----------
cam=bpy.data.cameras.new('k'); C=bpy.data.objects.new('k',cam); COL.objects.link(C); S.camera=C
def kam(hedef,yuk,uzak,gen,az=0):
    h=Vector(hedef); e=math.radians(yuk); a=math.radians(az); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    C.location=h+d*uzak; C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.sensor_width=36; cam.lens=36*uzak/gen; cam.clip_end=500
R=S.render; R.resolution_x,R.resolution_y=2048,1152; S.frame_set(1)
if DIK: R.resolution_x,R.resolution_y=1170,2080; cam.sensor_fit='HORIZONTAL'; kam((.2,-1.9,0),60,70,18.4)
elif MOD=='yakin': R.resolution_x,R.resolution_y=1400,1400; kam((RING.x+.1,RING.y,2.1),15,18,6.8,12); cam.dof.use_dof=True; cam.dof.focus_distance=18; cam.dof.aperture_fstop=.35
elif MOD=='ikon': R.resolution_x,R.resolution_y=1024,1024; kam((RING.x,RING.y,.05),89,40,4.6)
else: kam((0,-.6,0),60,70,32)
R.resolution_percentage=PCT; R.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.use_adaptive_sampling=True; S.cycles.max_bounces=5; R.use_persistent_data=False
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=d.type=='METAL'
S.cycles.device='GPU'; S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=float(os.environ.get('POZLAMA','0'))
R.image_settings.file_format='PNG'
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update(); p=wc(S,C,RING); q=wc(S,C,RING+Vector((RR,0,0))); print('HALKA',round(p.x,5),round(1-p.y,5),'yaricap',round(q.x-p.x,5))
R.image_settings.file_format='JPEG'; R.image_settings.quality=95
def yer():
    import shutil
    if shutil.disk_usage(HERE).free<70e6: sys.exit('DUR: diskte yer kalmadi')
if MOD.startswith('sevinc'):
    # 42 kare, 30 fps: son adam duser, takim halkadan disa dogru sirayla ziplar
    if DIK: R.resolution_x,R.resolution_y=864,1536
    else: R.resolution_x,R.resolution_y=1920,1080
    R.image_settings.quality=93; by=1.42 if DIK else 1.66
    yum=lambda u:max(0,min(1,u))**2*(3-2*max(0,min(1,u)))
    for k in range(int(os.environ.get('BAS','0')),int(os.environ.get('SON','42'))):
        t=k/30
        if t<.33: q=t/.33; z=22*(1-.35*q-.65*q*q) if k else 60; s=1.1
        else: u=t-.33; z=0; s=1-.3*math.exp(-u*9)*math.cos(u*24)
        SON.location.z=.05+z; SON.scale=(by*(2-s)**.6,by*(2-s)**.6,by*s)
        for o,kw in TAKIM:
            m=math.hypot(kw['x']-RING.x,kw['y']-RING.y); u=t-.38-m*.022; h=0; e=1
            if 0<u<.4: h=1.15*4*(u/.4)*(1-u/.4); e=1+.1*math.cos(u/.4*math.tau)*-1
            elif .4<=u<.68: w=(u-.4)/.28; h=.4*4*w*(1-w); e=1-.1*math.cos(w*math.pi/2)
            b=kw['boy']*by; o.location.z=.05+h; o.scale=(b*(2-e)**.5,b*(2-e)**.5,b*e)
            if 0<u<.5 or k==41 or k==int(os.environ.get('BAS','0')): oyuncu(**kw,kalk=yum((u+.02)/.2),nes=o)
        R.filepath=os.path.join(OUT,'s%02d.jpg'%k); yer(); bpy.ops.render.render(write_still=True)
else: R.filepath=OUT; yer(); bpy.ops.render.render(write_still=True)
