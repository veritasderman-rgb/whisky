import sys,json; from telo import *; from dily import *
H=8.0; k=H/1.8; Y0=9.0; ZF=4.98-1.86*k; FPS=24; XS=-1.75; DEL=12.6; N=int(DEL*FPS)
D=json.load(open('dudy.json')); NOTY=D['noty']; BEAT=.60; T0=1.05; KON=NOTY[-1][0]+NOTY[-1][2]
C=Clovek('Male_Adult_03'); W=pohyb('m_walk_neutral'); I=pohyb('m_idle_neutral_01'); dl,nf=cyklus(W)
KAM=np.array([.35,-13,2.35]); dr=lambda v:np.asarray(v,float)/np.linalg.norm(v)
# prstoklad: 1 = díra zakrytá; palec, L ukazovák, L prostředník, L prsteník, P ukazovák, P prostředník, P prsteník, P malík
PRSTY=dict(g='11111111',a='11111110',b='11111100',c='11111001',d='11110001',e='11101110',f='11001110',G='10001110',A='00011110')
def kryti(t):
    def st(t): return np.array([float(q) for q in PRSTY[next((n for a,n,d in NOTY if a<=t<a+d),'a')]])
    return np.mean([st(t+u) for u in (-.035,-.02,-.007,.007,.02,.035)],0)
def cesta(t):
    if t<3.3: x=-9.6+(XS+9.6)*(1-(1-t/3.3)**1.35)
    elif t<9.35: x=XS
    else: u=(t-9.35)/(DEL-9.35-.05); x=XS+12.2*u**1.42
    psi=90-(90-6)*us(t,2.35,3.9)+84*us(t,9.15,10.5); return x,psi
def poza(t):
    x,psi=cesta(t); x2,_=cesta(min(DEL,t+.04)); v=(x2-x)/.04/k; w=min(1,abs(v)/.38); faze=(t-T0)/(2*BEAT)*nf+4
    b=(t-T0)/BEAT; takt=math.cos(2*math.pi*b); C.mix([(W,faze,w),(I,40+t*30,1-w)]); C.root=C.root+np.array([0,0,-.007*(1-w)*(.5+.5*takt)])
    C.pridej('Spine1',rot((0,0,1),math.radians(3.2)*math.sin(math.pi*b)*(1-.5*w))); C.pridej('Spine',rot((0,1,0),math.radians(1.6)*math.sin(math.pi*b)*(1-.6*w)))
    C.otoc(math.radians(psi)); TS=C.ram('Spine2'); r=TS[:3,:3]; p=lambda q:r@np.asarray(q,float)+TS[:3,3]
    # hlava drží s hrudníkem (náustek), jen lehce kývá do taktu
    C.globalne('Neck',r@C.R0[C.i['Neck']]); hl=r@rot((1,0,0),math.radians(3+2.2*takt))@rot((0,0,1),math.radians(-3+4*math.sin(t*.7))); C.globalne('Head',hl@C.R0[C.i['Head']])
    dech=.5+.5*math.sin(2*math.pi*t/2.4); foukne=max(0,math.sin(2*math.pi*t/2.4+1.2)) # fouká do měchu, pak mačká loktem
    for S,z in (('L',1),('R',-1)): j=C.i[S+'Cheek']; C.P; C.off[j]=OFF0[j]+C.R0[C.par[j]].T@np.array([.010*z,-.004,0])*foukne
    C.fk()
    HR=C.ram('Head'); hp=lambda q:HR[:3,:3]@np.asarray(q,float)+HR[:3,3]; HRr=HR[:3,:3]
    mr=next((1-abs(t-q)/.09 for q in (1.6,4.4,5.2,7.7,8.9,11) if abs(t-q)<.09),0); C.mrk(mr)
    # píšťala
    CH=p((.050,-.235,1.285)); CD=p((.030,-.330,.930)); cd=dr(CD-CH); X,Y_=r[:,0],r[:,1]
    def ruce(S,s_,vys,kol):
        z=1 if S=='L' else -1; f=dr(-z*X-.10*Y_*0+.12*cd*(1 if S=='L' else .4)); b_=-cd; b_=dr(b_-f*(b_@f)); nn=np.cross(f,b_)*z; hole=CH+(CD-CH)*s_; P=hole-f*.118-nn*(.024); C.ruka(S,P,np.stack([f,b_,nn],1),kol)
        C.prsty(S,[(20-34*(1-q),16-8*(1-q),12,sp) for q,sp in zip(vys[1:],(3,1,-1,-4))],(26-16*(1-vys[0]),14,14,8))
    q=kryti(t); stisk=.5-.5*math.cos(2*math.pi*t/2.4+.9)
    ruce('L',.30,[q[0],q[1],q[2],q[3],1],r@np.array([1,.25,-.55+.20*stisk])); ruce('R',.66,[1,q[4],q[5],q[6],q[7]],r@np.array([-1,.2,-.75]))
    return dict(p=p,hp=hp,r=r,HRr=HRr,CH=CH,CD=CD,stisk=stisk,dech=dech,x=x,t=t)
OFF0=C.off.copy()
B=C.V; hor=np.array([min(B[i][2] for i in f)>.905 or abs(np.mean([B[i][0] for i in f]))>.33 for f in C.F]); FB=[f for f,h in zip(C.F,hor) if h]; ZAC=np.cumsum([0]+[len(f) for f in C.F]); UVB=np.concatenate([C.uv[ZAC[i]:ZAC[i+1]] for i in range(len(C.F)) if hor[i]]); MB=[C.mat[C.mi[i]] for i in range(len(C.F)) if hor[i]]
# kilt: přední díl hladký, zbytek skládaný
nk,rk=264,24; fi=np.arange(nk)*2*math.pi/nk; pr_=np.minimum(np.abs((fi+math.pi)%(2*math.pi)-math.pi),9) # úhel od předku
def kilt0():
    P=np.zeros((rk,nk,3)); PL=np.clip((pr_-.85)/.25,0,1); sk=((fi*30/(2*math.pi))%1); pil=(sk-.5)*2
    for i in range(rk): s=i/(rk-1); z=.985-.455*s; a=.206+.050*s**.8; c_=.166+.055*s**.8; am=.0035+.013*s**.7; q=1+0*fi; rr=am*pil*PL; P[i]=np.stack([(a+rr)*np.sin(fi),-.012-(c_+rr)*np.cos(fi),np.full(nk,z)],1)
    return P
K0_=kilt0(); K0v,FK,UK=mrizka(K0_,vic=(1,1)); UK=np.array(UK)
def kilt(ST):
    # sukno: pevné v pase, dole se houpe se zpožděním za boky (tlumené kyvadlo) a stehna ho při kroku vytlačují
    from scipy.ndimage import gaussian_filter1d
    sr=np.linspace(0,1,rk)[:,None]; pod=8; dt=1/FPS/pod; w0=2*math.pi*1.25; zt=.24; px=pv=None; O=[]; Mp=None
    fu=np.stack([np.sin(fi),-np.cos(fi)],1)
    for d,R,P in ST:
        k_=C.i['Pelvis']; A=R[k_]@C.R0[k_].T; T=P[k_]-A@C.P0[k_]+np.array([d['x']/k,0,0]); M=(A,T)
        def dole(A,T): return A@np.array([0,-.012,.55])+T, math.atan2(A[1,0],A[0,0])
        c1,y1=dole(*M)
        if px is None: px,pv,c0,y0=np.r_[c1,y1],np.zeros(4),c1,y1
        y1=y0+(y1-y0+math.pi)%(2*math.pi)-math.pi
        for u in range(1,pod+1): cil=np.r_[c0+(c1-c0)*u/pod,y0+(y1-y0)*u/pod]; pv=pv+dt*(w0*w0*(cil-px)-2*zt*w0*(pv-np.r_[(c1-c0)*FPS*.55,(y1-y0)*FPS*.5])); px=px+dt*pv
        dl=A.T@(px[:3]-c1); tw=px[3]-y1; c0,y0=c1,y1; q=K0_.copy(); lim=.075; h=np.hypot(dl[0],dl[1]); dl=dl*min(1,lim/max(h,1e-6)); tw=max(-.35,min(.35,tw))
        # stehna
        r_=np.zeros((rk,nk))
        for S in 'LR':
            a,b=[A.T@(P[C.i[S+n]]+np.array([d['x']/k,0,0])-T) for n in (' Thigh',' Calf')]
            for i in range(4,rk): z=K0_[i,0,2]; u=max(0,min(1.25,(a[2]-z)/max(.05,a[2]-b[2]))); cc=(a+(b-a)*u)[:2]+[0,.012]; e=fu@cc; kr=fu[:,0]*cc[1]-fu[:,1]*cc[0]; ro=.098-.018*u; D=ro*ro-kr*kr; r_[i]=np.maximum(r_[i],np.where(D>0,e+np.sqrt(np.maximum(D,0)),0))
        r0=np.hypot(q[...,0],q[...,1]+.012); vyt=np.maximum(0,r_+.014-r0); vyt=gaussian_filter1d(gaussian_filter1d(vyt,9,axis=1,mode='wrap'),1.6,axis=0)*1.35
        n=np.concatenate([q[...,:1],q[...,1:2]+.012,0*q[...,:1]],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); q=q+n*vyt[...,None]
        s_=sr[:,0]**1.35; an=tw*s_; ca,sa=np.cos(an)[:,None],np.sin(an)[:,None]; x,y=q[...,0],q[...,1]+.012; q=np.stack([x*ca-y*sa+dl[0]*s_[:,None],x*sa+y*ca-.012+dl[1]*s_[:,None],q[...,2]],-1)
        # drobné vlnění spodního okraje
        q=q+n*(.006*sr[...,None]**2*np.sin(5*fi+d['t']*5.2)[None,:,None])*min(1,.3+h*8); O.append((q.reshape(-1,3)@A.T)+T)
    return np.array(O)
def main(casy=None):
    cs=casy or [i/FPS for i in range(N)]; ST=[]; tel=[]; kl=[]
    vse=[i/FPS for i in range(N)]
    for t in vse:
        d=poza(t); o=np.array([d['x']/k,0,0]); tel.append(C.kuze()+o); M=C.ram('Pelvis'); kl.append(K0v@M[:3,:3].T+M[:3,3]+o); ST.append((d,C.R.copy(),C.P.copy()))
    tel=np.array(tel); KI=kilt(ST)
    S=Snimky()
    for t in cs:
        i=min(N-1,int(round(t*FPS))); d,R,P=ST[i]; o=np.array([d['x']/k,0,0]); p=d['p']; r=d['r']; hp=d['hp']; C.R,C.P=R,P; S.zacni(); kv=KI[i]-o; ki=kv.reshape(rk,nk,3)
        # tělo
        S._f=[tuple(f) for f in FB] if S.F is None else []; S._m=list(MB) if S.F is None else []; S._u=list(UVB) if S.F is None else []; S._v=[(tel[i]-o).astype(np.float32)]; S.n=len(B)
        S.dil('kilt',(kv,FK,UK*[4.2,1.45])); 
        # opasek a přezka
        M=C.ram('Pelvis'); m_=lambda q:np.asarray(q)@M[:3,:3].T+M[:3,3]; a=np.arange(64)*2*math.pi/64; S.dil('kuze',mrizka(np.array([m_(np.stack([(.206+e)*np.sin(a),-.012-(.167+e)*np.cos(a),np.full(64,z)],1)) for z,e in ((.925,.006),(.927,.013),(.983,.012),(.986,.004))]),vic=(8,1)))
        S.dil('stribro',koule(m_((0,-.198,.955)),(.034,.007,.027),M[:3,:3],16,8))
        # sporran visí na předku kiltu
        j=slice(-6,7); s1=ki[6][np.r_[-6:7]].mean(0); s2=ki[14][np.r_[-6:7]].mean(0); dv=dr(s2-s1); ven=dr(np.cross(np.cross(dv,-r[:,1]),dv)); bok=np.cross(ven,dv); Ms=np.stack([bok,ven,-dv],1); c0=s1+dv*.085+ven*.035
        S.dil('srst',koule(c0,(.078,.032,.092),Ms,28,16)); S.dil('stribro',koule(c0-dv*.072+ven*.006,(.060,.033,.028),Ms,24,10)); S.dil('kuze',koule(c0-dv*.052+ven*.004,(.071,.032,.022),Ms,24,10))
        for q in (-1,0,1): z0=c0+bok*.036*q+ven*(.036-.004*abs(q))-dv*.022; kyv=dr(-np.array([0,0,1.])*1.0+bok*.10*math.sin(t*5.2+q)); S.dil('stribro',roura(z0,z0+kyv*.022,[(0,.002),(.1,.008),(.8,.011),(1,.009)],12)); S.dil('kune',roura(z0+kyv*.02,z0+kyv*.105,[(0,.006),(.3,.012),(.8,.013),(1,.004)],12))
        for z in (-1,1): S.dil('stribro',hadice(krivka([c0-dv*.08+bok*.05*z,ki[4][(z*28)%nk]+ven*.006,ki[2][(z*52)%nk]*1.0+(ki[2][(z*52)%nk]-m_((0,-.012,.95)))*.04],14),.0032,6))
        # měch
        st=d['stisk']; MA,MZ=p((.085,-.175,1.245)),p((.245,.175,1.115)); ax=dr(MZ-MA); bo=dr(np.cross(ax,r[:,2])); up=np.cross(bo,ax); L_=np.linalg.norm(MZ-MA); rows=[]; w=np.arange(36)*2*math.pi/36
        for s in np.linspace(0,1,22): rr=.022+(.098+.010*(1-st))*math.sin(math.pi*min(1,s**.72*1.0))**.62*(1-.12*s) if 0<s<1 else (.022 if s==0 else .004); c1=MA+ax*L_*s+up*(-.030*math.sin(math.pi*s)); q=(1-.16*st*math.sin(math.pi*s)); rows.append(c1+np.cos(w)[:,None]*bo*rr*q*.86+np.sin(w)[:,None]*up*rr*(1.10+.05*st))
        S.dil('mech',mrizka(np.array(rows),vic=(2.2,1.6)))
        # píšťala
        CH,CD=d['CH'],d['CD']; S.dil('drevo',roura(MA+ax*.02,CH+(CH-CD)*.10,[(0,.019),(.6,.018),(1,.015)])); cc=CH+(CH-CD)*.12
        S.dil('drevo',roura(cc,CD,[(0,.013),(.03,.0165),(.09,.0165),(.11,.0095),(.5,.0105),(.86,.0125),(.92,.014)])); S.dil('slon',roura(CH+(CD-CH)*.90,CD+(CD-CH)*.02,[(0,.014),(.1,.024),(.75,.026),(1,.020)])); S.dil('stribro',roura(cc+(CD-cc)*.085,cc+(CD-cc)*.115,[(0,.0175),(1,.0175)]))
        # náustek
        rty=hp((0,-.134,1.6135)); spd=p((.105,-.155,1.335)); dn_=dr(rty-spd); S.dil('drevo',roura(p((.115,-.13,1.27)),spd,[(0,.018),(.8,.018),(1,.016)])); S.dil('slon',roura(spd-dn_*.012,spd+dn_*.012,[(0,.018),(.5,.022),(1,.018)])); S.dil('drevo',roura(spd,rty-dn_*.035,[(0,.012),(.7,.0095),(1,.0085)])); S.dil('stribro',roura(rty-dn_*.075,rty-dn_*.035,[(0,.0105),(1,.0105)])); S.dil('slon',roura(rty-dn_*.036,rty+dn_*.016,[(0,.0095),(.5,.0075),(1,.006)]))
        # bručáky přes levé rameno
        KO=[]
        for A_,E_,Ld in (((.150,-.105,1.315),(.165,.150,2.300),3),((.190,-.085,1.300),(.290,.130,1.960),2),((.225,-.060,1.280),(.400,.105,1.930),2)):
            A=p(A_); E=p(E_)+r[:,0]*.006*math.sin(2*math.pi*t/1.2+Ld); e=dr(E-A); L2=np.linalg.norm(E-A); g=lambda u:A+e*u
            S.dil('drevo',roura(g(0),g(.10),[(0,.017),(.7,.019),(1,.021)],18)); S.dil('slon',roura(g(.095),g(.112),[(0,.021),(.5,.025),(1,.020)],18)); u=.112
            for n_ in range(Ld):
                u2=.112+(L2-.112)*(n_+1)/Ld; h_=u2-u
                S.dil('drevo',roura(g(u),g(u+h_*.45),[(0,.012),(1,.012)],16)); S.dil('stribro',roura(g(u+h_*.40),g(u+h_*.47),[(0,.0195),(.5,.021),(1,.0195)],18)); pro=[(0,.017)]
                for z in range(7): pro+=[(.06+z*.09,.0195),(.085+z*.09,.0165),(.13+z*.09,.0165)]
                S.dil('drevo',roura(g(u+h_*.46),g(u2-.012),pro+[(.75,.0165),(1,.0185)],18)); S.dil('slon',roura(g(u2-.018),g(u2+.006),[(0,.0195),(.25,.026),(.7,.027),(1,.020)],18)); u=u2+.004
            S.dil('drevo',roura(g(L2),g(L2+.045),[(0,.016),(.4,.021),(.85,.024),(1,.018)],18)); S.dil('slon',roura(g(L2+.043),g(L2+.052),[(0,.021),(.5,.025),(1,.012)],18)); KO.append((g(.112+(L2-.112)*.46),e))
        kv2=math.sin(2*math.pi*t/1.2)*.012
        for (a_,_),(b_,_) in ((KO[0],KO[1]),(KO[1],KO[2])):
            for q in (0,.02): mm=(a_+b_)/2+np.array([0,0,-.085-q])+r[:,1]*(-.012+kv2); S.dil('snura',hadice(krivka([a_,(a_*.6+mm*.4)+[0,0,-.02],mm,(b_*.6+mm*.4)+[0,0,-.02],b_],16),.0048,7))
        z0=KO[0][0]-r[:,1]*.022; kk=dr(np.array([0,0,-1.])+r[:,0]*kv2*6-r[:,1]*.12); S.dil('snura',hadice([z0,z0+kk*.07,z0+kk*.14],.0045,7)); S.dil('snura',roura(z0+kk*.14,z0+kk*.235,[(0,.006),(.12,.013),(.25,.011),(.9,.019),(1,.010)],16))
        # čepice (balmoral)
        Hr=d['HRr']; nakl=rot((0,1,0),math.radians(-9))@rot((1,0,0),math.radians(-7)); q_=lambda v:np.asarray([hp(nakl@(x-np.array([0,0,1.735]))+np.array([0,0,1.735])) for x in v]); a=np.arange(48)*2*math.pi/48; kr=lambda rx,ry,z,cy=-.018:np.stack([rx*np.sin(a),cy-ry*np.cos(a),np.full(48,z)],1)
        S.dil('kostky',mrizka(np.array([q_(kr(.098,.119,1.712)),q_(kr(.1025,.1235,1.716)),q_(kr(.1025,.1235,1.746)),q_(kr(.099,.12,1.75))]),vic=(1,1)))
        S.dil('cepice',mrizka(np.array([q_(kr(.099,.12,1.747)),q_(kr(.121,.138,1.760)),q_(kr(.134,.150,1.778)),q_(kr(.130,.146,1.796)),q_(kr(.105,.118,1.810)),q_(kr(.06,.068,1.818)),q_(kr(.002,.002,1.822))]))); S.dil('bambule',koule(q_([(0,-.018,1.834)])[0],(.024,.024,.019),Hr,16,10)); S.dil('stribro',koule(q_([(.099,-.062,1.742)])[0],(.006,.018,.021),Hr@rot((0,0,1),.6),12,8))
        for z in (-1,1): zz=q_([(.018*z,.103,1.728)])[0]; S.dil('kune',(lambda P:mrizka(P,False))(np.array([[zz+Hr@np.array([(-.011)*1+.022*u,.012*s*8*.2+.006*math.sin(t*4+s*3),-.022*s*5]) for u in (0,1)] for s in np.linspace(0,1,6)])))
        # manžety
        S.konec()
    org=np.array([[ST[min(N-1,int(round(t*FPS)))][0]['x'],Y0,ZF] for t in cs])
    if casy: np.save('/tmp/d.npy',np.array(S.V)); import pickle; pickle.dump((S.F,S.M,S.U),open('/tmp/d.pkl','wb')); return
    S.V=[v*k+o for v,o in zip(S.V,org)]; S.zapis('dudak.npz'); print('dudak',os.path.getsize('dudak.npz')//1024,'kB',len(S.V[0]))
main([float(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 and sys.argv[1]!='-' else None)
