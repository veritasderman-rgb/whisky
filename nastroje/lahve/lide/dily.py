# stavba dílů (soustružené roury, hadice, elipsoidy, plochy) po snímcích se stálou topologií + látka přes Blender
import numpy as np, math, bpy
from telo import rot, svih, us, sm
def mrizka(P,uz_u=True,vic=(1,1)): # P[řady,sloupce,3]
    r,c,_=P.shape; F=[]; UV=[]; C=c if uz_u else c-1
    for i in range(r-1):
        for j in range(C): k=(j+1)%c; F.append((i*c+j,i*c+k,(i+1)*c+k,(i+1)*c+j)); UV+=[(j/C*vic[0],i/(r-1)*vic[1]),((j+1)/C*vic[0],i/(r-1)*vic[1]),((j+1)/C*vic[0],(i+1)/(r-1)*vic[1]),(j/C*vic[0],(i+1)/(r-1)*vic[1])]
    return P.reshape(-1,3),F,UV
def ramec(d): d=d/np.linalg.norm(d); a=np.cross(d,[0,0,1.]) if abs(d[2])<.95 else np.cross(d,[0,1.,0]); a/=np.linalg.norm(a); return a,np.cross(d,a),d
def roura(A,Bb,prof,n=20): # prof = [(podíl délky, poloměr)]
    A,Bb=np.asarray(A,float),np.asarray(Bb,float); a,b,_=ramec(Bb-A); w=np.arange(n)*2*math.pi/n; k=np.cos(w)[:,None]*a+np.sin(w)[:,None]*b; return mrizka(np.array([A+(Bb-A)*s+k*r for s,r in prof]))
def hadice(P,R,n=10):
    P=np.asarray(P,float); R=np.broadcast_to(R,len(P)); T=np.gradient(P,axis=0); a,b,_=ramec(T[0]); o=[]; w=np.arange(n)*2*math.pi/n
    for p,t,r in zip(P,T,R): t=t/np.linalg.norm(t); a=a-t*(a@t); a/=np.linalg.norm(a); b=np.cross(t,a); o.append(p+r*(np.cos(w)[:,None]*a+np.sin(w)[:,None]*b))
    return mrizka(np.array(o),vic=(1,len(P)/6))
def krivka(P,n): # Catmull–Rom
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for u in np.linspace(0,len(P)-1-1e-6,n): i=int(u); f=u-i; a,b,c,d=Q[i:i+4]; o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def koule(c,r,M=np.eye(3),n=20,m=12): t=np.linspace(.001,math.pi-.001,m); f=np.arange(n)*2*math.pi/n; P=np.stack([np.sin(t)[:,None]*np.cos(f),np.sin(t)[:,None]*np.sin(f),np.cos(t)[:,None]*np.ones(n)],-1)*np.asarray(r); return mrizka(P@np.asarray(M).T+np.asarray(c))
class Snimky:
    """sbírá díly: s.dil(materiál, (V,F,UV)) pro každý snímek; na konci uloží npz"""
    def __init__(s): s.V=[]; s.F=None
    def zacni(s): s._v=[]; s._f=[]; s._m=[]; s._u=[]; s.n=0
    def dil(s,mat,vfu,sm_=True):
        V,F,U=vfu
        if s.F is None: s._f+=[tuple(i+s.n for i in f) for f in F]; s._m+=[mat]*len(F); s._u+=list(U)
        s._v.append(np.asarray(V,np.float32)); s.n+=len(V)
    def konec(s):
        if s.F is None: s.F,s.M,s.U=s._f,s._m,np.array(s._u,np.float32)
        s.V.append(np.concatenate(s._v))
    def zapis(s,cesta,**k):
        from telo import uloz
        mn=sorted(set(s.M)); np.savez_compressed(cesta,**{'t_'+a:b for a,b in uloz('',s.V).items()},F=np.concatenate(s.F).astype(np.int32),n=np.array([len(f) for f in s.F]),mi=np.array([mn.index(m) for m in s.M]),uv=s.U,mat=np.array(mn),nv=len(s.V[0]),**k)
def latka(V0f,F,pin,prek,prekF,kvalita=6,hmota=.35,ohyb=.8,napeti=18,tlum=6,vitr=None,pred=20,vzdal=.006,sam=False,tah=None,vzduch=1.5):
    """V0f[snímek,bod,3] = cílová poloha připnutých bodů (ostatní jen výchozí tvar), pin[bod] 0..1, prek[snímek,bod,3] = těleso; vrací V[snímek,bod,3]"""
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; N=len(V0f); S.frame_start=1; S.frame_end=N+pred; S.render.fps=24
    def ob(jm,V,F): me=bpy.data.meshes.new(jm); me.from_pydata(np.asarray(V,float).tolist(),[],F); o=bpy.data.objects.new(jm,me); S.collection.objects.link(o); return o
    def pc2(jm,A):
        import struct
        with open(jm,'wb') as f: f.write(b'POINTCACHE2\0'+struct.pack('<iiffi',1,A.shape[1],0.,1.,len(A))); f.write(np.asarray(A,'<f4').tobytes())
    ex=lambda A:np.concatenate([np.repeat(A[:1],pred,0),A])
    def cache(o,jm,A): pc2(jm,ex(np.asarray(A))); m=o.modifiers.new('mc','MESH_CACHE'); m.cache_format='PC2'; m.filepath=jm; m.frame_start=1; m.interpolation='LINEAR'
    import os; t=ob('teleso',prek[0],prekF); cache(t,os.path.abspath('/tmp/t.pc2'),prek); t.modifiers.new('k','COLLISION'); t.collision.thickness_outer=vzdal; t.collision.cloth_friction=4
    l=ob('latka',V0f[0],F); cache(l,os.path.abspath('/tmp/l.pc2'),V0f); g=l.vertex_groups.new(name='pin')
    for i,p in enumerate(pin):
        if p>0: g.add([i],float(p),'REPLACE')
    c=l.modifiers.new('c','CLOTH'); q=c.settings; q.quality=kvalita; q.mass=hmota; q.vertex_group_mass='pin'; q.tension_stiffness=q.compression_stiffness=napeti; q.shear_stiffness=napeti*.6; q.bending_stiffness=ohyb; q.tension_damping=q.compression_damping=tlum; q.air_damping=vzduch; q.pin_stiffness=5
    c.collision_settings.collision_quality=4; c.collision_settings.distance_min=vzdal; c.collision_settings.use_self_collision=sam
    c.point_cache.frame_start=1; c.point_cache.frame_end=N+pred
    if vitr:
        for s_,(sm_,sila,sum_) in enumerate(vitr): e=bpy.data.objects.new('v',None); S.collection.objects.link(e); e.rotation_mode='QUATERNION'; from mathutils import Vector; e.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector(sm_)); bpy.context.view_layer.objects.active=e; e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type='WIND' if not sum_ else 'TURBULENCE'; e.field.strength=sila; e.select_set(False)
        if sum_: e.field.size=.6
    O=[]
    for f in range(1,N+pred+1):
        S.frame_set(f)
        if f>pred: e=l.evaluated_get(bpy.context.evaluated_depsgraph_get()); a=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',a); O.append(a.reshape(-1,3))
    return np.array(O)
