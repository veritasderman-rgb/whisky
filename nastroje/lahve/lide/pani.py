import sys; from telo import *; from dily import *
FPS=24; DEL=10.0; N=int(DEL*FPS); H=9.0; k=H/1.75; Y0=9.2; ZF=4.95-1.72*k; C=Clovek('Female_Adult_15'); I=pohyb('f_idle_breathe_01'); KAM=np.array([.35,-13,2.35])
dr=lambda v:np.asarray(v,float)/np.linalg.norm(v)
D_=[m=='f018_opacity' for m in np.array(C.mat)[C.mi]]
hor=np.array([min(C.V[i][2] for i in f)>1.02 or abs(np.mean([C.V[i][0] for i in f]))>.30 for f in C.F]); ZAC=np.cumsum([0]+[len(f) for f in C.F]); FB=[f for f,q in zip(C.F,hor) if q]; UVB=np.concatenate([C.uv[ZAC[i]:ZAC[i+1]] for i in range(len(C.F)) if hor[i]]); MB=[C.mat[C.mi[i]] for i in range(len(C.F)) if hor[i]]
ns,rs=160,44; b_=np.arange(ns)*2*math.pi/ns
def sukne(t,vl): # dlouhá sukně: záhyby od pasu, dole se vlní a zaostává za pohybem (vl = směr vlečky v osách těla)
    R=[]
    for s in np.linspace(0,1,rs):
        z=1.125-1.36*s; k1=sm(s*1.6); f_=(.055*np.cos(17*b_+1.3*np.sin(2*b_)+1.2*s*math.sin(t*.7))+.030*np.cos(9*b_-2*s+t*.9)+.020*np.cos(29*b_))*k1; a=(.146+.036*sm(s*8)+.33*s**1.25)*(1+f_); c=(.114+.052*sm(s*8)+.33*s**1.25)*(1+f_)
        w1=.075*s**1.6*np.sin(3*b_+5.5*s-t*2.1)+.045*s**2*np.sin(5*b_-7*s-t*2.9+1); q=np.stack([(a+w1)*np.sin(b_),.008-(c+w1)*np.cos(b_),z+.05*s*s*np.sin(2*b_-t*1.7)],1); q[:,:2]+=vl[:2]*(.50*s**1.9)+np.array([-vl[1],vl[0]])*.05*s*s*math.sin(t*1.5-3*s); R.append(q)
    return np.array(R)
nz,rz=61,56
def zavoj(t,vl): # závoj z temene, za zády vlaje
    u=np.linspace(-1,1,nz); R=[]; cx,cy,cz=0,.028,1.612
    for s in np.linspace(0,1,rz):
        if s<.30: # přes temeno k týlu, po stranách splývá na ramena
            q=s/.30; fi_=-.62+q*2.35; ry,rz_=.128,.152; y0=cy+ry*math.sin(fi_); z0=cz+rz_*math.cos(fi_); sir=.114*(.86+.22*math.sin(q*3)); an=u*1.45; x=sir*np.sin(an)/math.sin(1.45)*(1+.16*np.maximum(0,np.abs(u)-.55)); pok=np.abs(u)**2.6*(.23+.06*q); R.append(np.stack([x,y0+.02*np.abs(u)**3+.006*np.sin(u*14)*np.abs(u),z0-pok],1)); konc=R[-1]
        else:
            q=(s-.30)/.70; l=1.25*q; smer=np.array([vl[0]*.9*q**.8,.35*q*.4+vl[1]*.9*q**.8,-1.05*(1-.45*q)]); smer/=np.linalg.norm(smer); w=1.05+2.7*q**.8; vln=(.085*q**1.1*np.sin(6.3*q-t*2.6+u*1.6)+.035*q*np.sin(11*q-t*3.7+u*4)); za_=.028*np.cos(u*11+2*q)*min(1,q*4)
            p_=konc*[w,1,1]+smer*l; p_[:,2]+=(np.abs(u)**2.6*.29)*sm(q*3); p_[:,1]+=vln+za_+.03*sm(q*4); p_[:,0]+=.05*q*np.sin(5*q-t*1.9); p_[:,2]+=.05*q*np.sin(5*q-t*2.2+u); R.append(p_)
    return np.array(R)
def poza(t):
    x=-9.4+18.9*(t/DEL)+.45*math.sin(t*.9); y=.30*math.sin(t*.55); zv=.10*math.sin(t*1.35)+.05*math.sin(t*2.1+1); psi=62+7*math.sin(t*.6+.5)
    C.mix([(I,t*22,1)]); C.pridej('Spine',rot((1,0,0),math.radians(5))); C.pridej('Spine2',rot((0,0,1),math.radians(5*math.sin(t*.8)))); C.otoc(math.radians(psi)); r=rot((0,0,1),math.radians(psi)); org=np.array([x,Y0+y,ZF+zv])
    TS=C.ram('Spine2'); rr=TS[:3,:3]; p=lambda q:rr@np.asarray(q,float)+TS[:3,3]
    oc=C.P[C.i['Head']]+[0,0,.09]; g=us(t,2.6,4.0)*(1-us(t,6.4,7.8)); C.hlava(dr((KAM-org)/k-oc),g,60); C.hlava(r@dr([.1,-1,-.16]),.5*(1-g),30)
    n=us(t,1.6,4.2)-.55*us(t,7,9); f=dr(r@np.array([-.10,-1,.18+.10*math.sin(t*1.1)])); b=dr(np.cross(f,np.cross([0,0,1.],f))*.35+np.cross([0,0,1.],f)*-1.0); b=dr(b-f*(b@f)); C.ruka('R',p((-.17-.03*math.sin(t*.9),-.20-.24*n,1.02+.29*n+.02*math.sin(t*1.3))),np.stack([f,-b if np.cross(b,f)[2]>0 else b,np.cross(-b if np.cross(b,f)[2]>0 else b,f)],1),rr@np.array([-.8,.3,-1])); C.prsty('R',[(8+5*math.sin(t*1.2+i),14+4*math.sin(t*.9+i*.6),10,2-1.5*i) for i in range(4)],(14,4,8,8))
    f=dr(r@np.array([-.25,-.75,-.75])); b=r@np.array([-.6,-.5,.5]); b=dr(b-f*(b@f)); C.ruka('L',p((.235,-.13,.965+.012*math.sin(t*1.1))),np.stack([f,b,np.cross(f,b)],1),rr@np.array([.8,.5,-.8])); C.prsty('L',[(16+4*math.sin(t+i*.5),20,12,0) for i in range(4)],(16,4,8,8))
    C.mrk(next((1-abs(t-q)/.13 for q in (1.2,4.9,8.0) if abs(t-q)<.13),0)); return org
ORG=[]
def main(casy=None):
    vse=[i/FPS for i in range(N)]; S=Snimky(); pv=None
    for t in (casy or vse):
        o=poza(t); ORG.append(o); o2=poza(t+.05); rych=(o2-o)/.05/k; o=poza(t); S.zacni(); S._f=[tuple(f) for f in FB] if S.F is None else []; S._m=list(MB) if S.F is None else []; S._u=list(UVB) if S.F is None else []; S._v=[C.kuze().astype(np.float32)]; S.n=len(C.V)
        M=C.ram('Spine'); vl=-M[:3,:3].T@rych/.38; vl=vl*min(1,1.2/max(1e-6,np.linalg.norm(vl))); S.dil('satna',mrizka(sukne(t,vl)@M[:3,:3].T+M[:3,3],vic=(4,3))); Hh=C.ram('Head'); vh=-Hh[:3,:3].T@rych/.38; S.dil('zavoj',mrizka(zavoj(t,vh)@Hh[:3,:3].T+Hh[:3,3],False,vic=(1,3)))
        for Q in 'LR':
            E,Z=C.P[C.i[Q+' Forearm']],C.P[C.i[Q+' Hand']]; d=dr(Z-E); g=np.array([0,0,-1.]); g=dr(g-d*(g@d)); s_=np.cross(d,g); w=np.arange(32)*2*math.pi/32; R=[]
            for u in np.linspace(-.10,1.02,14): u1=max(0,u); rr=.046+.022*u1; vis=.24*u1**2.0*np.clip(np.cos(w),0,1)**1.5; kyv=.035*u1**2*math.sin(t*1.9+(Q=='L')*1.7); R.append(E+d*np.linalg.norm(Z-E)*u+g*(np.cos(w)*rr+vis)[:,None]+s_*(np.sin(w)*rr*(1-.35*u1*np.clip(np.cos(w),0,1))+kyv*np.clip(np.cos(w),0,1))[:,None])
            S.dil('satna',mrizka(np.array(R)))
        S.konec()
    if casy: return S
    S.V=[v*k+s for v,s in zip(S.V,ORG)]; S.zapis('pani.npz'); print('pani',os.path.getsize('pani.npz')//1024)
if len(sys.argv)>1:
    import pickle; S=main([float(x) for x in sys.argv[1].split(',')]); np.save('/tmp/d.npy',np.array(S.V)); pickle.dump((S.F,S.M,S.U),open('/tmp/d.pkl','wb'))
else: main()
