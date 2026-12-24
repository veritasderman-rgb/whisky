import sys; from telo import *; from dily import *
FPS=24; TT=11.5; N=int(TT*FPS); C=Clovek('Male_Adult_21'); W=pohyb('m_walk_slow_01'); dl,nf=cyklus(W); RYCH=.76; PSI=84
dr=lambda v:np.asarray(v,float)/np.linalg.norm(v)
keff=np.array([C.mat[m]=='m251_keffiyeh' for m in C.mi]); FB=[f for f,q in zip(C.F,keff) if not q]; ZAC=np.cumsum([0]+[len(f) for f in C.F]); UVB=np.concatenate([C.uv[ZAC[i]:ZAC[i+1]] for i in range(len(C.F)) if not keff[i]]); MB=[C.mat[C.mi[i]] for i in range(len(C.F)) if not keff[i]]
a_=np.arange(56)*2*math.pi/56
def kapuce():
    R=[]
    for v in np.linspace(0,1,22): # zepředu dozadu, vzadu měkká splývající špička
        y=-.150+.275*v; q=(1-max(0,(v-.42)/.58)**2.2)**.5 if v<1 else .02; x=np.sin(a_)*.113*q; z=np.cos(a_); up=.012*(1-v)**2
        r_=1+.030*np.sin(5*a_+7*v)*v*(1-v)*4*(np.abs(np.sin(a_))**.5)+.022*np.sin(3*a_-11*v)*min(1,3*v)
        zz=1.685-.035*v*v+np.where(z>0,z*(.128+up),z*.146)*q*r_; yy=y-.022*np.maximum(0,z)*(1-v)+.055*np.maximum(0,-z)*(1-v)+.030*v**3*np.maximum(0,-z); R.append(np.stack([x*r_*(1-.12*np.maximum(0,z)**2),yy,zz],1))
    return np.array(R)
KAP=kapuce(); nm,rm=128,24; b_=np.arange(nm)*2*math.pi/nm
def plast(t,kr,paze=None): # pláštěnka přes ramena se záhyby, dole se lehce houpe
    P=[]
    for s in np.linspace(0,1,rm):
        h=min(1,s/.42); d_=max(0,(s-.42)/.58); a=.100+(.262-.100)*math.sin(h*math.pi/2)**.9+.030*d_; b=.098+(.158-.098)*math.sin(h*math.pi/2)**.9+.046*d_; z=1.585-.095*h**1.9-.27*d_-.012*h
        fo=(np.cos(13*b_+.8*np.sin(3*b_))*.011+np.cos(21*b_+1)*.004)*sm(d_*1.4+.12*h); vl=.007*d_*np.sin(4*b_-t*4.7); P.append(np.stack([(a+fo+vl)*np.sin(b_)+.006*d_*kr,.004-(b+fo+vl)*np.cos(b_),z-.030*d_*np.cos(b_)**2+.010*d_*np.cos(2*b_+t*2.3)],1))
    P=np.array(P)
    if paze is not None: # vyboulí se přes paže
        from scipy.ndimage import gaussian_filter
        c0=np.array([0,.004]); fu=np.stack([np.sin(b_),-np.cos(b_)],1); r0=np.hypot(P[...,0],P[...,1]-.004); R_=np.zeros(r0.shape)
        for A,B in paze:
            for u in np.linspace(0,1.12,16):
                q=A+(B-A)*u; ro=.082-.016*u; e=fu@(q[:2]-c0); kr=fu[:,0]*(q[1]-c0[1])-fu[:,1]*(q[0]-c0[0])
                for i in range(6,rm):
                    dz=P[i,:,2]-q[2]; D=ro*ro-kr*kr-np.minimum(dz*dz,1); m=D>0; R_[i][m]=np.maximum(R_[i][m],(e+np.sqrt(np.maximum(D,0)))[m])
        v=np.maximum(0,R_+.010-r0); v=np.maximum.accumulate(v,0); v=gaussian_filter(v,(1.8,4.5),mode=('nearest','wrap'))*1.25; P[...,0]+=fu[:,0]*v; P[...,1]+=fu[:,1]*v
    return P
def poza(t,v):
    C.mix([(W,RYCH*t/dl*nf,1)]); C.otoc(math.radians(PSI)); TS=C.ram('Spine2'); r=TS[:3,:3]; p=lambda q:r@np.asarray(q,float)+TS[:3,3]
    C.pridej('Neck',rot(r[:,0],math.radians(5))); C.pridej('Head',rot(C.R[C.i['Head']]@C.R0[C.i['Head']].T@np.array([1.,0,0]),math.radians(3)))
    kr=math.sin(2*math.pi*RYCH*t/dl*2); PO=None
    if v==0: # pochodeň v pravé ruce před ramenem
        g=p((-.235,-.36,1.245+.006*kr)); os_=dr(r@np.array([-.05,-.16,1])+[0,0,.0]); f=dr(r@np.array([.55,-.80,.12])); f=dr(f-os_*(f@os_)); nn=np.cross(os_,f); P=g-f*.085-nn*.035; C.ruka('R',P,np.stack([f,os_,nn],1),r@np.array([-.6,.25,-1])); C.prsty('R',[(58,62,38,1),(60,64,38,0),(62,64,38,-1),(66,64,38,-3)],(46,26,30,28)); PO=(g,os_)
        l=[('L',(.10,-.30,1.03),(-.75,-.60,.1),(.1,.05,1))]
    else: l=[('L',(.115,-.275,1.10),(-.80,-.45,.30),(-.1,-.2,1)),('R',(-.115,-.285,1.085),(.80,-.45,.30),(.1,-.2,1))]
    for S,P,f,b in l: z=1 if S=='L' else -1; f=dr(r@np.array(f)); b=r@np.array(b,float); b=dr(b-f*(b@f)); C.ruka(S,p(P)+[0,0,.005*kr],np.stack([f,b,np.cross(f,b)*z],1),r@np.array([z*.8,.3,-1])); C.prsty(S,[(28,30,18,0)]*4,(24,10,14,12))
    return p,r,PO
def main(v,casy=None):
    vse=[i/FPS for i in range(N)]; tel=[];pl=[];ST=[]
    for t in vse:
        p,r,PO=poza(t,v); tel.append(C.kuze()); ST.append((PO,r,C.R.copy(),C.P.copy()))
    S=Snimky()
    for t in (casy or vse):
        i=min(N-1,int(round(t*FPS))); PO,r,C.R,C.P=ST[i]; S.zacni()
        S._f=[tuple(f) for f in FB] if S.F is None else []; S._m=list(MB) if S.F is None else []; S._u=list(UVB) if S.F is None else []; S._v=[tel[i].astype(np.float32)]; S.n=len(C.V)
        H=C.ram('Head'); T=C.ram('Spine2'); iT=lambda q:T[:3,:3].T@(q-T[:3,3]); PQ=plast(t,math.sin(2*math.pi*RYCH*t/dl*2-1),[(iT(C.P[C.i[Q+' UpperArm']]),iT(C.P[C.i[Q+' Forearm']])) for Q in 'LR']); S.dil('plast',mrizka(PQ@T[:3,:3].T+T[:3,3],vic=(5,1)))
        def ob(P): # kapuce: vpředu a nahoře s hlavou, dole vzadu s krkem
            P=P.reshape(-1,3); w=np.clip((P[:,2]-1.52)/.13,0,1)[:,None]; w=w*w*(3-2*w); return (P@H[:3,:3].T+H[:3,3])*w+(P@T[:3,:3].T+T[:3,3])*(1-w)
        K=ob(KAP).reshape(KAP.shape); S.dil('kap',mrizka(K,vic=(3,1))); K2=ob(KAP[:2]*[.94,1,1]+[0,.02,0]).reshape(2,-1,3); lem=np.stack([K[0],(K[0]*.5+K2[0]*.5)+r[:,1]*-.008,K2[0]]); S.dil('kap',mrizka(lem,vic=(3,.1)))
        for Q in 'LR': # rukávy
            E,Z=C.P[C.i[Q+' Forearm']],C.P[C.i[Q+' Hand']]; d=dr(Z-E); g=np.array([0,0,-1.]); g=dr(g-d*(g@d)); s_=np.cross(d,g); w=np.arange(32)*2*math.pi/32; R=[]
            for u in np.linspace(-.05,1.0,12): rr=.058+.030*max(0,u)**1.3; vis=.085*max(0,u)**2.2*(1+.12*math.sin(t*4.7+(Q=='L')))*np.clip(np.cos(w),0,1)**1.3; R.append(E+d*np.linalg.norm(Z-E)*u+g*(np.cos(w)*rr+vis)[:,None]+s_*(np.sin(w)*rr*(1-.10*u))[:,None])
            S.dil('plast',mrizka(np.array(R),vic=(1.4,1)))
            S.dil('plast',mrizka(np.array([R[-1],R[-1]*.97+R[-1].mean(0)*.03-d*.004,R[-3]*.90+R[-3].mean(0)*.10]),vic=(1.4,.3)))
        M=C.ram('Spine'); w=np.arange(48)*2*math.pi/48; pas=lambda e,z:np.stack([(.186+e)*np.sin(w),-.010-(.165+e)*np.cos(w),np.full(48,z)],1)@M[:3,:3].T+M[:3,3]
        for z in (1.055,1.075): S.dil('provaz',mrizka(np.array([pas(.002,z-.010),pas(.012,z-.006),pas(.012,z+.006),pas(.002,z+.010)]),vic=(14,1)))
        ky=.05*math.sin(2*math.pi*RYCH*t/dl*2-.8)
        for q in (-.02,.025): z0=M[:3,:3]@np.array([q-.05,-.188,1.06])+M[:3,3]; S.dil('provaz',hadice([z0,z0+[ky*.15,-.004,-.10],z0+[ky*.45,-.004,-.22],z0+[ky,0,-.36-q]],.0085,8))
        if v==0:
            g,o=PO; S.dil('drevo',roura(g-o*.42,g+o*.40,[(0,.010),(.05,.016),(.5,.0155),(.9,.019),(1,.021)],14)); S.dil('hadr',roura(g+o*.36,g+o*.52,[(0,.020),(.08,.034),(.25,.038),(.4,.036),(.55,.041),(.75,.038),(.93,.030),(1,.004)],18)); S.dil('zelezo',roura(g+o*.385,g+o*.405,[(0,.037),(1,.038)],18)); S.dil('zelezo',roura(g+o*.455,g+o*.470,[(0,.041),(1,.041)],18))
        S.konec()
    if casy: return S
    k={} if v else dict(ohen=np.array([s[0][0]+s[0][1]*.50 for s in ST])); S.zapis(f'pruvod{v}.npz',**k); print('pruvod',v,os.path.getsize(f'pruvod{v}.npz')//1024,'kB')
if len(sys.argv)>1:
    import pickle; S=main(int(sys.argv[2]),[float(x) for x in sys.argv[1].split(',')]); np.save('/tmp/d.npy',np.array(S.V)); pickle.dump((S.F,S.M,S.U),open('/tmp/d.pkl','wb'))
else: main(0); main(1)
