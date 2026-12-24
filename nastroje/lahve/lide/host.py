import sys; from telo import *
H=11.3; k=H/1.8; Y0=9.25; ZF=5.05-H; FPS=24
C=Clovek('Business_Male_04'); W=pohyb('m_walk_slow_01'); I=pohyb('m_idle_neutral_01'); dl,nf=cyklus(W); print('krok',dl,nf)
LAH=np.array([3.05,10.7,3.44]); R_=float(sys.argv[2]) if len(sys.argv)>2 else .40; UCH=.98 # místo úchopu nad dnem lahve
KAM=np.array([.35,-13,2.35])
def dr(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def ruka_L(f,b): f=dr(f); b=np.asarray(b,float); b=dr(b-f*(b@f)); return np.stack([f,b,np.cross(f,b)],1)
OTV=[(8,14,8,2),(6,14,8,0),(8,16,10,-2),(12,18,12,-5)]; UCHOP=[(34,38,22,3),(36,40,24,0),(38,42,24,-3),(42,44,26,-7)]
def mixp(a,b,w): return [tuple(x*(1-w)+y*w for x,y in zip(p,q)) for p,q in zip(a,b)]
def postava(t,zpet):
    # dráha: přijde zleva, zastaví se u police, otočí se přes kameru a odejde doleva
    tz=2.55 if not zpet else 2.9; od=4.30 if not zpet else 4.95; kon=7.6 if not zpet else 8.3; xs=.42
    dobeh=lambda t:-10.3+(xs+10.3)*(lambda u:1-(1-u)**1.55)(min(1,max(0,t/tz))); a=max(0,t-od); D=kon-.15-od
    x=dobeh(t) if t<od else xs-11.2*(lambda u:u**1.45)(min(1,a/D)); x2=dobeh(t+.05) if t+.05<od else xs-11.2*(min(1,max(0,t+.05-od)/D))**1.45; v=abs(x2-x)/.05/k
    draha=(dobeh(min(t,od))+10.3 + (max(0,xs-x) if t>=od else 0))/k
    psi=90+32*us(t,tz-.75,tz+.35)-212*us(t,od-.55,od+1.25)
    w=min(1,v/.45); C.mix([(W,draha/dl*nf+6,w),(I,60+t*30,1-w)]); C.otoc(math.radians(psi)); r=lambda a: rot((0,0,1),math.radians(psi))@np.asarray(a,float)
    org=np.array([x,Y0,ZF]); m=lambda p:(np.asarray(p,float)-org)/k
    # pohled
    L=m(LAH+[0,0,UCH+.3]); oc=C.P[C.i['Head']]+[0,0,.09]; kam=dr(m(KAM+np.array([-1.5 if t>od else 0,0,1.4]))-oc); lh=dr(L-oc)
    g1=us(t,tz-1.1,tz-.3)*(1-us(t,od-.55,od-.05)); g2=us(t,od-.1,od+.45)*(1-us(t,od+1.5,od+2.3)); C.hlava(lh,g1,50); C.hlava(kam,g2,72)
    # levá ruka
    h=C.i['L Hand']; pk,Rk=C.P[h].copy(),C.R[h]@C.osy['L']; f=dr((.93,.36,.02)); Rg=ruka_L(f,(0,0,1)); gr=m(LAH+[0,0,UCH])-Rg[:,2]*(R_/k+.026)-f*.078
    dych=.006*math.sin(t*1.7); fn=r((-.42,-.90,.10)); Rn=ruka_L(fn,r((.10,-.12,1))); nes=C.P[C.i['Spine2']]+r((.13,-.33,-.27+dych))+np.array([0,0,.012*math.sin(t*5.2)*w]); lok=r((.75,.55,-1))
    if not zpet:
        s=us(t,2.35,3.38); z=us(t,3.62,4.55); drz=t>=3.45; sv=us(t,3.05,3.44); ot=us(t,2.3,2.9)
        ob=gr+np.array([0,0,.10])*math.sin(math.pi*s)*(1-z)-f*.05*(1-us(t,3.0,3.38)); P_=pk*(1-s)+ob*s; R=mslerp(Rk,Rg,s)
        if z>0: P_=gr*(1-z)+nes*z+np.array([0,0,.055])*math.sin(math.pi*min(1,z*1.6) if z<.625 else 0)-f*.05*math.sin(math.pi*z); R=mslerp(Rg,Rn,z)
        vaha=1 if z>0 else (1 if s>0 else 0)
    else:
        s=us(t,2.75,4.08); z=us(t,4.45,5.3); drz=t<4.15; sv=1-us(t,4.18,4.5); ot=1
        P_=nes*(1-s)+gr*s+np.array([0,0,.05])*math.sin(math.pi*s); R=mslerp(Rn,Rg,s)
        if z>0: P_=gr*(1-z)+pk*z-f*.10*math.sin(math.pi*z); R=mslerp(Rg,Rk,z); ot=1-z
        vaha=1 if z<1 else 0
    if vaha: C.ruka('L',P_,R,lok)
    if vaha: C.prsty('L',mixp(mixp([(12,16,10,0)]*4,OTV,ot),UCHOP,sv),tuple(a*(1-sv)+b*sv for a,b in zip((18,0,6,6),PAL)))
    b_=next((1-abs(t-q)/.09 for q in (.9,2.2,od+.75,od+2.2) if abs(t-q)<.09),0); C.mrk(b_); 
    if g2>.05: C.oci(dr(m(KAM)-oc))
    # lahev v ruce: stejná poloha vůči dlani jako při úchopu
    Rh=C.R[h]@C.osy['L']; Q=Rh@Rg.T; st=C.P[h]+Q@(m(LAH+[0,0,UCH])-gr); dno=st-Q@np.array([0,0,UCH/k]); M=np.eye(4); M[:3,:3]=Q; M[:3,3]=dno*k+org
    return C.kuze()*k+org,M,drz
PAL=(48,18,20,22)
if __name__=='__main__':
    for z,jm,N in ((0,'postava',182),(1,'postava_zpet',199)):
        if len(sys.argv)>3: # náhled
            P=[(postava(t,z)[0]) for t in map(float,sys.argv[3].split(','))]; np.save(f'/tmp/h{z}.npy',[(p-[p[:,0].mean(),0,ZF])/k for p in P]); continue
        R=[postava(i/FPS,z) for i in range(N)]; np.savez_compressed(f'{jm}.npz',**{'t_'+a:b for a,b in uloz('',[r[0] for r in R]).items()},M=np.array([r[1] for r in R]),drz=np.array([r[2] for r in R])); print(jm,os.path.getsize(jm+'.npz')//1024)
