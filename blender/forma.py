"""Rocketbox dokularindan (MIT, github.com/microsoft/Microsoft-Rocketbox) forma ve ten cesitleri uretir:
blender -b --factory-startup --python forma.py -- <klasor>"""
import bpy, sys
import numpy as np
D=sys.argv[-1]
def ac(n,b=1024,alfa=False):
    i=bpy.data.images.load(f'{D}/{n}.tga'); w,h=i.size; a=np.empty(w*h*4,'f'); i.pixels.foreach_get(a); bpy.data.images.remove(i); a=a.reshape(h,w,4).astype(float)
    k=max(1,w//b); a=a[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k,4).mean((1,3)); return a if alfa else a[...,:3]
def hsv(a):
    mx,mn=a.max(2),a.min(2); s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0); return s,mx,(a[...,0]>=a[...,1])&(a[...,1]>=a[...,2])
def yum(x,a,b): t=np.clip((x-a)/(b-a),0,1); return (t*t*(3-2*t))[...,None]
def hexs(h): return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def ten(a,k,kafa=False):
    s,v,sic=hsv(a); m=yum(s,.16,.3)*(1-yum(s,.72,.85))*sic[...,None]; return a*(1-m)+np.clip(a*np.maximum(a.max(2,keepdims=True),.02)**(k[0]-1)*np.array(k[1]),0,1)*m
TEN={'acik':(.95,(1,1,1)),'orta':(1.2,(.92,.93,.94)),'esmer':(1.6,(.78,.79,.8)),'koyu':(2.1,(.5,.52,.55))}
def cizgili(a,koyu,acik):   # siyah ve beyaz seritleri baska iki renge tasir
    s,v,_=hsv(a); m=1-yum(s,.14,.3); l=yum(v,.12,.8); r=hexs(koyu)*(.55+.9*v[...,None])*(1-l)+hexs(acik)*(v[...,None]/.85)*l
    t=yum(s,.74,.86); a=a*(1-t)+a.mean(2,keepdims=True)*hexs(acik)*1.4*t
    return np.clip(a*(1-m)+r*m,0,1)
def duz(a,renk,sort):        # mavi atlet -> baska renk
    s,v,_=hsv(a); m=((a[...,2]>a[...,0]*1.25))[...,None].astype(float); a=a*(1-m)+np.clip(hexs(renk)*(v[...,None]/.5),0,1)*m
    b=1-yum(s,.1,.2); b=b*yum(v,.35,.5); return np.clip(a*(1-b)+hexs(sort)*(v[...,None]/.85)*b,0,1)
def yaz(a,n,bicim='JPEG',son='jpg'):
    h,w=a.shape[:2]; p=np.ones((h,w,4),'f'); p[...,:a.shape[2]]=np.clip(a,0,1); i=bpy.data.images.new(n,w,h,alpha=a.shape[2]==4); i.pixels.foreach_set(p.ravel())
    i.filepath_raw=f'{D}/doku/{n}.{son}'; i.file_format=bicim; i.save(); bpy.data.images.remove(i)
B={k:ac(k+'_body_color') for k in('m300','m301','m026')}
for k in('m300','m301'):     # sirttaki yazi silinir
    h=B[k].shape[0]; r=B[k][int(h*(1-.415)):int(h*(1-.36)),int(h*.41):int(h*.58)]; r[r.max(2)>.2]=.1; K={k:ac(k+'_head_color') for k in B}
#        ad  model  ten     renk
for n,m,t,f in [('a','m301','acik',lambda a:a),('b','m300','koyu',lambda a:cizgili(a,'#7A1E22','#E9E6DF')),('c','m301','esmer',lambda a:cizgili(a,'#E7E4DC','#EDEBE4')),
 ('d','m026','orta',lambda a:duz(a,'#8E2426','#26282B')),('e','m300','esmer',lambda a:cizgili(a,'#2B2D30','#8B8E90')),('f','m026','acik',lambda a:duz(a,'#E4E2DA','#1E2022')),
 ('g','m301','orta',lambda a:cizgili(a,'#1C5B3A','#E8E6DE')),('h','m026','koyu',lambda a:duz(a,'#3B3E42','#D9D8D2'))]:
    yaz(ten(f(B[m]),TEN[t]),n+'_govde'); yaz(ten(K[m],TEN[t]),n+'_kafa')
for k in B:
    for p in('body','head'): yaz(ac(f'{k}_{p}_normal'),f'{k}_{p}_n')
yaz(ac('m300_opacity_color',alfa=True),'m300_sac','PNG','png')
