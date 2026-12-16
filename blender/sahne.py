"""son adam sahnesi: aksam gunesinde hali saha, cime boyali yazi, bekleyen on uc kisi.
Insan modelleri: Microsoft Rocketbox (MIT). INSAN ortam degiskeni indirilen klasoru gosterir, forma.py dokulari uretir.
blender -b --factory-startup --python sahne.py -- <mod> <cikti> [ornek] [olcek%]
mod: hero | hero-dolu | dikey | dikey-dolu | kos | kos-dikey | ikon   (kos*: KARE kare, BAS/SON ile aralik)"""
import bpy, bmesh, math, random, sys, os, shutil
from mathutils import Matrix, Vector, Quaternion
A=sys.argv[sys.argv.index('--')+1:]
MOD,OUT=A[0],os.path.abspath(A[1]); SPP=int(A[2]) if len(A)>2 else 64; PCT=int(A[3]) if len(A)>3 else 100
HERE=os.path.dirname(os.path.abspath(__file__)); DIK='dikey' in MOD
RING=Vector((4.9850,2.2100,0)) if DIK else Vector((1.7591,-1.7600,0)); RR=1.05 if DIK else 1.28
SANTRA=Vector((1.4,-7.5,0)) if DIK else Vector((9.8,-3.2,0)); TR=.22 if DIK else .25; KARE=72 if DIK else 84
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
def yama(i,k=6500):
    v=[];f=[]
    for _ in range(k):
        x,y=random.uniform(-1,1),random.uniform(-1,1); a=random.uniform(0,math.tau); h=random.uniform(.05,.11); w=random.uniform(.007,.012)
        dx,dy=math.cos(a)*w,math.sin(a)*w; le=random.uniform(.01,.07); b=random.uniform(0,math.tau); lx,ly=math.cos(b)*le,math.sin(b)*le; o=len(v)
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
TOP=topyap(TR); TOP.location=(*((2.9,-1.2) if DIK else (4.9,-4.2)),TR+.04); TOP.rotation_quaternion=Quaternion((.5,.35,.2),.9)

# ---------- insanlar ----------
IN=os.environ.get('INSAN',''); BOY=(3.3 if DIK else 3.9)/1.82
def ice(f):
    o=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(IN,f)); return [x for x in bpy.data.objects if x not in o]
HAR={}; ISKELET=[]
class Ornek:   # kare kare deger dizisi, f-egri gibi okunur
    def __init__(s,d): s.d=d
    def evaluate(s,f):
        f=min(max(f-1,0),len(s.d)-1); i=int(f); j=min(i+1,len(s.d)-1); return s.d[i]*(1-f+i)+s.d[j]*(f-i)
def hareket(n):   # her dosyanin dinlenme durusu farkli: egriler ilk iskeletin durusuna cevrilir
    if n in HAR: return HAR[n]
    y=ice('m_%s.fbx'%n); ar=next(x for x in y if x.type=='ARMATURE'); act=ar.animation_data.action; N=min(330,int(act.frame_range[1])); E={(f.data_path,f.array_index):f for f in egri(act)}; C={}
    yerel=lambda b:(b.parent.matrix_local.inverted()@b.matrix_local) if b.parent else b.matrix_local.copy()
    if not ISKELET: ar.data.use_fake_user=True; ISKELET.extend([ar.data,ar.scale.copy()])
    for k,f in E.items():
        if not k[0].startswith('pose'): C[k]=Ornek([f.evaluate(t) for t in range(1,N+1)])
    for b in ar.data.bones:
        o='pose.bones["%s"].'%b.name; h=ISKELET[0].bones.get(b.name)
        if h is None: continue
        D=yerel(h).inverted()@yerel(b); L=[[] for _ in range(3)]; Q=[[] for _ in range(4)]; once=None
        al=lambda ad,i,t,v:(E[(o+ad,i)].evaluate(t) if (o+ad,i) in E else v)
        for t in range(1,N+1):
            m=D@Matrix.LocRotScale(Vector([al('location',i,t,0) for i in range(3)]),Quaternion([al('rotation_quaternion',i,t,float(i==0)) for i in range(4)]).normalized(),None); l,q,_=m.decompose()
            if once and once.dot(q)<0: q=-q
            once=q
            for i in range(3): L[i].append(l[i])
            for i in range(4): Q[i].append(q[i])
        for i in range(3): C[(o+'location',i)]=Ornek(L[i])
        for i in range(4): C[(o+'rotation_quaternion',i)]=Ornek(Q[i])
    assert not any('euler' in k[0] and k[0].startswith('pose') for k in E),n
    for x in y: bpy.data.objects.remove(x)
    HAR[n]=C; return C
def egri(act): return [f for l in act.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves]
MODEL={'m301':'Sports_Male_02','m300':'Sports_Male_03','m026':'Sports_Male_04'}; KAYNAK={}
KIT=dict(a='m301',b='m300',c='m301',d='m026',e='m300',f='m026',g='m301',h='m026')
def resim(n,renk=True):
    i=bpy.data.images.load(os.path.join(IN,'doku',n),check_existing=True)
    if not renk: i.colorspace_settings.name='Non-Color'
    return i
def doku(k,m,par):
    ad=k+par
    if ad in bpy.data.materials: return bpy.data.materials[ad]
    q=mat(ad,'#808080',.72); t=q.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); b.inputs['Specular IOR Level'].default_value=.3
    if par=='sac':
        i.image=resim('m300_sac.png'); t.links.new(i.outputs[1],b.inputs['Alpha']); h=t.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[0].default_value=.55; h.inputs[7].default_value=lin('#1A1310'); t.links.new(i.outputs[0],h.inputs[6]); t.links.new(h.outputs[2],b.inputs['Base Color'])
    else:
        i.image=resim(k+('_govde' if par=='body' else '_kafa')+'.jpg'); t.links.new(i.outputs[0],b.inputs['Base Color'])
        n=t.nodes.new('ShaderNodeTexImage'); n.image=resim('%s_%s_n.jpg'%(m,par),False); u=t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs[0],u.inputs['Color']); t.links.new(u.outputs[0],b.inputs['Normal'])
    return q
YELEK=mat('yelek','#FFE11E',.75)
def yelek(mo,arm):   # govde yuzeyini disa kaydirip kolsuz antrenman yelegi yapar
    bpy.context.view_layer.update(); me=mo.data; g={v.name:v.index for v in mo.vertex_groups}; ic=[g[n] for n in('Bip01 Spine','Bip01 Spine1','Bip01 Spine2','Bip01 Pelvis') if n in g]; kol=[g[n] for n in g if 'UpperArm' in n or 'Forearm' in n or 'Thigh' in n or 'Neck' in n or 'Head' in n]
    bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.verify(); M=mo.matrix_world
    zs=sorted((M@v.co).z for v in bm.verts); H=zs[-1]
    def icte(v):
        d=v[dl]; z=(M@v.co).z; return sum(d.get(i,0) for i in kol)<.42 and .5*H<z<.845*H and (sum(d.get(i,0) for i in ic)>.15 or z>.7*H)
    tut={v for v in bm.verts if v.link_faces and v.link_faces[0].material_index==0 and icte(v)}
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not all(v in tut for v in f.verts)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    o=1/M.to_scale().x; I=M.inverted(); d=(I.to_3x3()@Vector((0,0,1))).normalized()
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=I@Vector((0,0,.55*H)),plane_no=d,clear_inner=True)
    for _ in range(4):   # kesik kenarlar yumusatilir
        yeni_={v:sum((k.other_vert(v).co for k in v.link_edges if k.is_boundary),Vector())/max(1,sum(k.is_boundary for k in v.link_edges)) for v in bm.verts if v.is_boundary}
        for v,c in yeni_.items(): v.co=v.co.lerp(c,.5)
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*.012*o
    y=me.copy(); bm.to_mesh(y); bm.free(); y.materials.clear(); y.materials.append(YELEK)
    for p in y.polygons: p.material_index=0; p.use_smooth=True
    ob=mo.copy(); ob.data=y; COL.objects.link(ob); ob.parent=mo.parent; ob.matrix_parent_inverse=mo.matrix_parent_inverse
    for m in ob.modifiers:
        if m.type=='ARMATURE': m.object=arm
    k=ob.modifiers.new('kalin','SOLIDIFY'); k.thickness=.004*o; return ob
def kisi(x,y,yon,kit,bib,seg,boy=1):  # seg: [(hareket, ilk kare, son kare, hiz)]
    m=KIT[kit]; yeni=ice(MODEL[m]+'.fbx'); arm=next(o for o in yeni if o.type=='ARMATURE'); mo=next(o for o in yeni if o.type=='MESH')
    for o in yeni:
        if o.type=='EMPTY': bpy.data.objects.remove(o)
    for s_ in mo.material_slots: s_.material=doku(kit,m,'sac' if 'opacity' in s_.material.name else 'head' if 'head' in s_.material.name else 'body')
    if bib: yelek(mo,arm)
    e=bpy.data.objects.new('kisi',None); COL.objects.link(e); hareket(seg[0][0]); kay=bpy.data.objects.new('kaynak',ISKELET[0]); COL.objects.link(kay); kay.hide_render=True; kay.parent=e; kay.scale=ISKELET[1]; arm.parent=e
    arm.animation_data_clear()
    for b in arm.pose.bones:   # modelin durusu harekettekinden farkli: kemikler dunya uzayinda kopyalanir
        if b.name in ISKELET[0].bones: c=b.constraints.new('COPY_TRANSFORMS'); c.target=kay; c.subtarget=b.name
    e.location=(x,y,.03); e.rotation_euler[2]=yon; e.scale=(BOY*boy,)*3
    yol,sure=pisir(kay,seg); return e,yol,sure
def pisir(kay,seg,GECIS=6):   # parcalari kare kare ornekleyip tek harekette birlestirir, gecisleri yumusatir
    P=[]; bas=0.; yol=0.
    for (h,f0,f1,hiz) in seg:
        E=hareket(h); y=E[('location',1)]; kos='run' in h; tur=22 if h.startswith('run_neutral') else 0; adim=y.evaluate(23)-y.evaluate(1) if tur else 0
        def deg(k,f,E=E,tur=tur,adim=adim,kos=kos,y=y,f0=f0,yol=yol):
            n=0
            if tur: n=(f-1)//tur; f=(f-1)%tur+1
            v=E[k].evaluate(f) if k in E else None
            if k==('location',1) and kos:
                m=(f0-1)//tur if tur else 0; b0=y.evaluate((f0-1)%tur+1)+m*adim if tur else y.evaluate(f0); v=v+n*adim-b0+yol
            elif k==('location',1): v=v-y.evaluate(f0)+yol
            return v
        P.append((bas,f0,f1,hiz,deg,E)); son_=deg(('location',1),f1); bas+=(f1-f0)/hiz; yol=son_ if kos else yol
    act=bpy.data.actions.new('pismis'); sl=act.slots.new('OBJECT','k'); cb=act.layers.new('L').strips.new(type='KEYFRAME').channelbag(sl,ensure=True)
    N=max(KARE+2,int(bas)+2)
    yollar=sorted({k[0] for k in P[0][5]})
    for dp in yollar:
        ix=[k[1] for k in P[0][5] if k[0]==dp]; KF={i:[] for i in ix}; once=None
        for t in range(-1,N):
            j=max(q for q in range(len(P)) if P[q][0]<=max(t,0)); b0,f0,f1,hz,deg,_=P[j]; v=[deg((dp,i),min(f1,f0+max(t,0-1)*hz-b0*hz) if j==len(P)-1 or not P[j][5] else f0+(t-b0)*hz) for i in ix]
            if j and t-b0<GECIS:
                B0,F0,F1,HZ,D,_=P[j-1]; w=(t-b0)/GECIS; w=w*w*(3-2*w); u=[D((dp,i),F0+(t-B0)*HZ) for i in ix]; u=[a if a is not None else c for a,c in zip(u,v)]; v=[c if c is not None else a for a,c in zip(u,v)]
                if 'quaternion' in dp and sum(a*c for a,c in zip(u,v))<0: u=[-a for a in u]
                v=[a*(1-w)+c*w for a,c in zip(u,v)]
            v=[c if c is not None else (1. if 'scale' in dp else 0.) for c in v]
            if 'quaternion' in dp:
                l=math.sqrt(sum(c*c for c in v)) or 1; v=[c/l for c in v]
                if once and sum(a*c for a,c in zip(once,v))<0: v=[-c for c in v]
                once=v
            for i,c in zip(ix,v): KF[i].append((t,c))
        for i in ix:
            f=cb.fcurves.new(dp,index=i); f.keyframe_points.add(len(KF[i])); f.keyframe_points.foreach_set('co',[c for q in KF[i] for c in q])
            for q in f.keyframe_points: q.interpolation='LINEAR'
            f.update()
    ad=kay.animation_data_create(); ad.action=act; ad.action_slot=sl; return yol,bas
def uyan(h,f,h2):   # h2'nin basina en cok benzeyen kosu karesi
    A=hareket(h); B=hareket(h2)
    K=[k for k in A if k in B and 'rotation' in k[0] and any(n in k[0] for n in('Thigh','Calf','UpperArm','Foot'))]
    return min(range(1,23),key=lambda g:sum((A[k].evaluate(g)-B[k].evaluate(f))**2 for k in K))
def bak(x,y,sapma=0):
    d=RING-Vector((x,y,0)); return math.atan2(d.y,d.x)+math.pi/2+sapma
G=math.radians
#   x, y, sapma, kit, yelek, hareket, kare, boy
GENIS=[(5.6,-3.6,0,'a',0,'idle_neutral_01',40,1),(7.9,-1.0,10,'b',1,'idle_look_around_01',30,1.02),(4.3,-7.2,-8,'d',1,'idle_neutral_02',120,.98),(-.9,-7.9,5,'c',0,'idle_shake_leg_01',35,1),
 (9.3,-5.6,60,'e',0,'idle_nervous_03',60,1.01),(10.7,-4.5,-75,'h',1,'idle_neutral_01',210,.97),(7.2,-9.2,0,'g',0,'idle_breathe_01',20,1),(12.2,-8.6,15,'f',1,'idle_stretch_arms_01',48,1.02),
 (11.9,.7,40,'a',1,'idle_neutral_02',30,.98),(13.3,-.5,-60,'b',0,'idle_look_around_03',60,1),(13.6,-5.6,5,'d',0,'idle_shake_leg_01',20,1.01),(10.9,5.6,0,'h',0,'idle_neutral_01',120,1),(13.9,4.6,20,'c',1,'idle_breathe_01',30,.99)]
DIKEY=[(2.2,-1.6,0,'a',0,'idle_neutral_01',40,1),(7.6,-1.4,10,'b',1,'idle_look_around_01',30,1.02),(-.6,-2.6,-8,'d',1,'idle_neutral_02',120,.98),(-4.6,-1.9,5,'c',0,'idle_shake_leg_01',35,1),
 (-6.6,-2.9,50,'e',0,'idle_nervous_03',60,1.01),(4.6,-4.4,-20,'h',1,'idle_neutral_01',210,.97),(-3.2,-5.2,0,'g',0,'idle_breathe_01',20,1),(1.2,-5.7,15,'f',1,'idle_stretch_arms_01',48,1.02),
 (-6.9,-6.2,40,'a',1,'idle_neutral_02',30,.98),(-5.3,-7.4,-60,'b',0,'idle_look_around_03',60,1),(7.4,-6.0,5,'d',0,'idle_shake_leg_01',20,1.01),(-1.3,-8.4,0,'h',0,'idle_neutral_01',120,1),(3.6,-8.0,20,'c',1,'idle_breathe_01',30,.99)]
if MOD!='ikon':
    # son adam: once golgesi gelir, sonra kendisi; halkada durur
    son_kare=uyan('run_neutral_01',1,'run_stop'); HIZ=1.6; tur=2 if DIK else 3
    SEG=[('run_neutral_01',1,tur*22+son_kare,HIZ),('run_stop',1,39,1.3)]; VARIS=(tur*22+son_kare-1)/HIZ+14
    yon=G(-62) if DIK else G(-21)
    for x,y,sp,kit,bib,h,f,b in (DIKEY if DIK else GENIS):
        sg=[(h,f,f+200,1)]
        if (x,y) in ((5.6,-3.6),(4.3,-7.2),(2.2,-1.6),(7.6,-1.4)): sg=[(h,f,f+VARIS-(4 if x<5 else 0),1),('claphands_01',14 if x<5 else 20,110,1)]
        kisi(x,y,bak(x,y,G(sp)),kit,bib,sg,b)
    son,yol,SURE=kisi(0,0,yon,'g',1,SEG); ileri=Vector((math.sin(yon),-math.cos(yon),0)); son.location=RING-ileri*abs(yol)*BOY+Vector((0,0,.03)); print('SON yol',round(abs(yol)*BOY,2),'sure',round(SURE,1),'uyan',son_kare,'baslangic',tuple(round(v,2) for v in son.location))
    S.render.fps=30; S.frame_set(KARE-1 if 'dolu' in MOD else 0)

# ---------- isik: alcak gunes, kadrajin disindaki tel orgunun golgesi ----------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.46,.62,.86,1); W.node_tree.nodes['Background'].inputs[1].default_value=.55
YUK,AZ=math.radians(27),math.radians(33)
l=bpy.data.lights.new('gunes','SUN'); l.energy=6.5; l.angle=math.radians(.3); l.color=(1,.87,.68); o=bpy.data.objects.new('gunes',l)
o.rotation_euler=(-Vector((math.cos(AZ)*math.cos(YUK),math.sin(AZ)*math.cos(YUK),math.sin(YUK)))).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o)
def telorgu(x,y0,y1,h,goz=.5,k=.028):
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
    d=bpy.data.curves.new('direk','CURVE'); d.dimensions='3D'; d.bevel_depth=.07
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
if MOD.startswith('kos'):
    if DIK: R.resolution_x,R.resolution_y=864,1536
    else: R.resolution_x,R.resolution_y=1920,1080
    R.image_settings.quality=94; R.use_motion_blur=True; R.motion_blur_shutter=.4
    for k in range(int(os.environ.get('BAS','0')),min(KARE,int(os.environ.get('SON','999')))):
        S.frame_set(k); R.filepath=os.path.join(OUT,'s%02d.jpg'%k); yer(); bpy.ops.render.render(write_still=True)
else: R.filepath=OUT; yer(); bpy.ops.render.render(write_still=True)
