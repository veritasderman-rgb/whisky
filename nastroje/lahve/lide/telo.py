# Lidské postavy (Microsoft Rocketbox, MIT): kostra a kůže v numpy, chůze z nahraných pohybů, ruce přes IK. Vše v metrech, z nahoru, postava čelem k -Y.
import bpy, numpy as np, os, pickle, math
B='/home/claude/rb/s/Assets/'
from mathutils import Matrix as Mx, Quaternion as Qt
def nacti(av):
    c=f'cache_{av}.pkl'
    if os.path.exists(c): return pickle.load(open(c,'rb'))
    import glob
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=glob.glob(B+f'Avatars/*/{av}/Export/{av}.fbx')[0])
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); me=next(o for o in bpy.data.objects if o.type=='MESH'); bpy.context.view_layer.update()
    J=['Bip01']+[b.name for b in arm.data.bones]; par=[-1]+[J.index(b.parent.name) if b.parent else 0 for b in arm.data.bones]
    G=[np.array(arm.matrix_world.normalized())]+[np.array((arm.matrix_world@b.matrix_local).normalized()) for b in arm.data.bones]; G=np.array(G)
    m=np.array(me.matrix_world); V=np.array([v.co[:] for v in me.data.vertices])@m[:3,:3].T+m[:3,3]; W=np.zeros((len(V),len(J)),np.float32)
    gi={g.index:J.index(g.name) for g in me.vertex_groups if g.name in J}
    for v in me.data.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index,gi[g.group]]=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-6); F=[tuple(p.vertices) for p in me.data.polygons]; mi=[p.material_index for p in me.data.polygons]; uv=np.array([l.uv[:] for l in me.data.uv_layers[0].data])
    d=dict(J=J,par=par,G=G,V=V,W=W,F=F,mi=mi,uv=uv,mat=[x.name for x in me.data.materials]); pickle.dump(d,open(c,'wb')); return d
def pohyb(jm):
    c=f'cache_{jm}.pkl'
    if os.path.exists(c): return pickle.load(open(c,'rb'))
    import glob
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=glob.glob(B+f'Animations/*/{jm}.max.fbx')[0])
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); he=next((o for o in bpy.data.objects if o.name.startswith('MotionEx')),None); a,b=map(int,arm.animation_data.action.frame_range); J=['Bip01']+[x.name for x in arm.data.bones]; R=[];T=[];H=[]
    for f in range(a,b+1):
        bpy.context.scene.frame_set(f); g=[arm.matrix_world]+[arm.matrix_world@arm.pose.bones[n].matrix for n in J[1:]]; R.append([q.to_quaternion()[:] for q in g]); T.append(g[0].translation[:]); H.append((he.matrix_world.translation[:] if he else (0,0,0)))
    d=dict(J=J,R=np.array(R),T=np.array(T),H=np.array(H)); pickle.dump(d,open(c,'wb')); return d
def q2m(q):
    q=q/np.linalg.norm(q,axis=-1,keepdims=True); w,x,y,z=np.moveaxis(q,-1,0)
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
def rot(axis,ang): a=np.asarray(axis,float); a=a/np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(ang)*K+(1-math.cos(ang))*K@K
def svih(a,b): # nejkratší otočení a -> b
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=np.cross(a,b); s=np.linalg.norm(c); d=a@b
    return np.eye(3) if s<1e-8 else rot(c,math.atan2(s,d))
def mslerp(A,Bm,w): q=Mx(A.tolist()).to_quaternion().slerp(Mx(Bm.tolist()).to_quaternion(),float(w)); return np.array(q.to_matrix())
sm=lambda x:0. if x<=0 else 1. if x>=1 else x*x*(3-2*x)
us=lambda t,a,b:sm((t-a)/(b-a))
class Clovek:
    def __init__(s,av):
        d=nacti(av); s.__dict__.update(d); s.i={n.replace('Bip01 ',''):k for k,n in enumerate(s.J)}; s.R0=s.G[:,:3,:3]; s.P0=s.G[:,:3,3]; n=len(s.J)
        s.off=np.array([s.R0[s.par[k]].T@(s.P0[k]-s.P0[s.par[k]]) if k else s.P0[0] for k in range(n)]); s.deti=[[j for j in range(n) if s.par[j]==k] for k in range(n)]; s.Vh=[]
        s.osy={}
        for S in 'LR':
            h=s.i[S+' Hand']; f=s.P0[s.i[S+' Finger2']]-s.P0[h]; f/=np.linalg.norm(f); b=s.P0[s.i[S+' Finger1']]-s.P0[s.i[S+' Finger4']]; b-=f*(b@f); b/=np.linalg.norm(b); nn=np.cross(f,b); nn*=np.sign(-nn[2]) # b k ukazováku, nn z dlaně ven
            s.osy[S]=s.R0[h].T@np.stack([f,b,nn],1)
    def mix(s,casti): # [(pohyb, fáze ve snímcích, váha)] -> místní otočení kostí
        Q=0;T=0;w0=sum(c[2] for c in casti)
        for a,f,w in casti:
            if w<=0: continue
            if 'ix' not in a: a['ix']=[a['J'].index(x) for x in s.J]; a['R']=a['R'][:,a['ix']]
            n=len(a['R'])-1; f%=n; i=int(f); u=f-i; r=a['R']; q=r[i]*(1-u)+r[i+1]*u*np.sign((r[i]*r[i+1]).sum(-1,keepdims=True)); q/=np.linalg.norm(q,axis=-1,keepdims=True)
            m=q2m(q); L=np.array([m[k] if k==0 else m[s.par[k]].T@m[k] for k in range(len(m))]); q=np.array([Mx(x.tolist()).to_quaternion()[:] for x in L]); sg=np.sign((q*(Q if isinstance(Q,np.ndarray) else q)).sum(-1,keepdims=True)); sg[sg==0]=1; Q=Q+q*sg*w/w0; T=T+(a['T'][i]*(1-u)+a['T'][i+1]*u)*w/w0
        s.L=q2m(Q); s.root=np.array([0,0,T[2]]); s.sway=T; s.fk()
    def fk(s,od=0):
        if od==0: s.R=s.R0.copy(); s.P=s.P0.copy(); s.R[0]=s.L[0]; s.P[0]=s.root
        for k in range(1,len(s.J)):
            p=s.par[k]; s.R[k]=s.R[p]@s.L[k]; s.P[k]=s.P[p]+s.R[p]@s.off[k]
    def globalne(s,k,R): # nastaví světové otočení kosti
        if isinstance(k,str): k=s.i[k]
        s.L[k]=s.R[s.par[k]].T@R; s.fk()
    def pridej(s,k,M): k=s.i[k]; s.globalne(k,M@s.R[k])
    def ram(s,k): M=np.eye(4); k=s.i[k]; M[:3,:3]=s.R[k]@s.R0[k].T; M[:3,3]=s.P[k]-M[:3,:3]@s.P0[k]; return M # posun z klidové polohy
    def otoc(s,rz,posun=(0,0,0)): r=rot((0,0,1),rz); s.L[0]=r@s.L[0]; s.root=r@s.root+np.asarray(posun); s.fk()
    def ruka(s,S,cil,Rh,loket,vaha=1): # cil = poloha zápěstí, Rh = [směr prstů, k ukazováku, z dlaně ven] ve sloupcích, loket = směr, kam ukazuje loket
        u,f,h=s.i[S+' UpperArm'],s.i[S+' Forearm'],s.i[S+' Hand']; cil=np.asarray(cil,float); L0=s.L.copy()
        a=np.linalg.norm(s.off[f]); b=np.linalg.norm(s.off[h]); A=s.P[u]; d=cil-A; D=np.linalg.norm(d)
        if D>(a+b)*.985: # rameno pomůže natažením
            s.P; k=s.i[S+' Clavicle']; c=s.P[k]; s.pridej(S+' Clavicle',mslerp(np.eye(3),svih(A-c,cil-c),.28)); A=s.P[u]; d=cil-A; D=np.linalg.norm(d)
        D=min(D,(a+b)*.992); e=d/np.linalg.norm(d); x=(a*a-b*b+D*D)/(2*D); y=math.sqrt(max(a*a-x*x,0)); l=np.asarray(loket,float); l=l-e*(l@e); l/=np.linalg.norm(l); E=A+e*x+l*y; C=A+e*D
        s.globalne(u,svih(s.P[f]-A,E-A)@s.R[u]); s.globalne(f,svih(s.P[h]-s.P[f],C-s.P[f])@s.R[f])
        Rw=np.asarray(Rh)@s.osy[S].T # světové otočení ruky
        osa=(C-E)/np.linalg.norm(C-E); r0=s.R[f]@s.L[h]; q=Mx((Rw@r0.T).tolist()).to_quaternion(); tw=2*math.atan2(np.dot(q[1:],osa),q[0]); tw=(tw+math.pi)%(2*math.pi)-math.pi
        s.globalne(f,rot(osa,tw*.55)@s.R[f]); s.globalne(u,rot((E-A)/np.linalg.norm(E-A),tw*.12)@s.R[u]) if 0 else None
        s.globalne(h,Rw)
        if vaha<1: s.L=np.array([mslerp(x,y,vaha) if np.abs(x-y).max()>1e-9 else x for x,y in zip(L0,s.L)]); s.fk()
    def prsty(s,S,uhly,palec=None): # uhly: 4×(kořen, střed, konec, roztažení) ve stupních; palec: (k dlani, ohnutí kořene, střed, konec)
        O=s.R0[s.i[S+' Hand']]@s.osy[S]; f,b,nn=O.T
        for i,u in enumerate(uhly,1):
            for n,k in enumerate((f'{S} Finger{i}',f'{S} Finger{i}1',f'{S} Finger{i}2')):
                j=s.i[k]; p=s.par[j]; L=s.R0[p].T@s.R0[j]; ax=s.R0[p].T@np.cross(f,nn); s.L[j]=rot(ax,math.radians(u[n]))@L
                if n==0 and len(u)>3: s.L[j]=rot(s.R0[p].T@nn,math.radians(u[3])*(1 if np.cross(nn,f)@b>0 else -1))@s.L[j]
        if palec:
            a,c,d,e=palec
            for n,k in enumerate((f'{S} Finger0',f'{S} Finger01',f'{S} Finger02')):
                j=s.i[k]; p=s.par[j]; L=s.R0[p].T@s.R0[j]
                if n==0: s.L[j]=rot(s.R0[p].T@np.cross(b,nn),math.radians(a))@rot(s.R0[p].T@f*(1 if np.cross(f,b)@nn>0 else -1),math.radians(c))@L # opozice pod dlaň
                else: s.L[j]=rot(s.R0[p].T@np.cross(-b,nn)*1.0,math.radians((d,e)[n-1]))@L
        s.fk()
    def kuze(s,V=None,W=None):
        V=s.V if V is None else V; W=s.W if W is None else W; A=s.R@s.R0.transpose(0,2,1); t=s.P-np.einsum('kij,kj->ki',A,s.P0); return np.einsum('vk,kij,vj->vi',W,A,V,optimize=True)+W@t
def hlava(s,smer,vaha=1,mez=70): # otočí hlavu (a trochu krk a hrudník) za směrem pohledu
    if vaha<=0: return
    k=s.i['Head']; a=s.R[k]@s.R0[k].T@np.array([0,-1.,0]); q=Mx(svih(a,np.asarray(smer,float)).tolist()).to_quaternion(); u=min(q.angle,math.radians(mez)); ax=np.array(q.axis[:])
    for n,p in (('Spine2',.14),('Neck',.36),('Head',.50)): s.pridej(n,rot(ax,u*p*vaha))
def mrk(s,z): # mrknutí 0..1
    if z<=0: return
    h=s.R[s.i['Head']]@s.R0[s.i['Head']].T
    for S in 'LR': s.pridej(S+'EyeBlinkTop',rot(h@np.array([1.,0,0]),math.radians(MRK[0]*z))); s.pridej(S+'EyeBlinkBottom',rot(h@np.array([1.,0,0]),math.radians(MRK[1]*z)))
MRK=[28,-8]
def oci(s,smer):
    for S in 'LR': k=s.i[S+'Eye']; a=s.R[k]@s.R0[k].T@np.array([0,-1.,0]); q=Mx(svih(a,np.asarray(smer,float)).tolist()).to_quaternion(); s.pridej(S+'Eye',rot(np.array(q.axis[:]),min(q.angle,.42)) if q.angle>1e-3 else np.eye(3))
Clovek.hlava,Clovek.mrk,Clovek.oci=hlava,mrk,oci
def cyklus(a): return -(a['T'][-1][1]-a['T'][0][1]),len(a['R'])-1 # délka dvojkroku v m, počet snímků
def uloz(ven,V): # V[snímek,bod,3] -> int16
    V=np.asarray(V,np.float32); lo,hi=V.reshape(-1,3).min(0),V.reshape(-1,3).max(0); q=np.round((V-lo)/np.maximum(hi-lo,1e-6)*65535-32768).astype(np.int16); return dict(lo=lo,hi=hi,d=np.concatenate([q[:1],np.diff(q,axis=0)]).transpose(0,2,1)) # rozdíly mezi snímky (int16 přetéká záměrně)
