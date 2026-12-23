import sys,time; from lib import *
test=len(sys.argv)>1; h=.055 if test else .036; P=Pole((-.2,6.6),(-3.3,2.6),(-.04,2.9),h); print(P.n,flush=True); P.s[P.z[:,0,0]<0]=1; P.valec(1.95,-.35,GLEN); P.valec(2.95,1.35,GLEN)
X0,Y0=3.45,-.35; g_=lambda a,lo,hi,q:np.clip(np.minimum(a-lo,hi-a)/q,0,1); HOUBA=np.minimum(np.minimum(g_(P.x,-.2,6.6,.8),g_(P.y,-3.3,2.6,.7)),np.clip((2.86-P.z)/.6,0,1)); HOUBA=1-(1-HOUBA)**2*.16; sm=lambda t:0 if t<=0 else 1 if t>=1 else t*t*(3-2*t); us=lambda t,a,b:sm((t-a)/(b-a))
hh=lambda t: 4.6*(1-t/2.9)**2.1 if t<2.9 else 5.4*max(0,(t-5.4)/2.5)**2.3
tah=lambda t:(1-us(t,2.75,3.0))+us(t,4.6,5.2)
v=(1100,2048,0,1152); m=2.0; dt=1/72; t0=time.time(); os.makedirs('ra',exist_ok=True); r=np.sqrt((P.x-X0)**2+(P.y-Y0)**2); an=np.arctan2(P.y-Y0,P.x-X0); rng=np.random.default_rng(2); T=[]
B=cv2.imread('/tmp/b.jpg')[v[2]:v[3],v[0]:v[1]]; B=cv2.resize(B,(int((v[1]-v[0])/m),int((v[3]-v[2])/m))); D=8.2; HL=hloubka(v,m,[])
for i in range(int(D*24)):
    for q in range(3):
        t=(i+q/3)/24; zn=hh(t)+.13; th=tah(t)
        if th>.02 and zn<2.8:
            f=rng.uniform(-1,1,6); k=(np.clip((.13-r)/.04+.5,0,1)*(P.z<zn)*(P.z>max(.0,zn-.85))*(P.s==0)); U=7.5*th
            P.w[:]=P.w*(1-k)-k*U; P.u[:]+=k*.8*f[0]; P.v[:]+=k*.8*f[1]; P.T[:]=np.maximum(P.T,k*1.6*th)
            na=np.exp(-max(0,zn-.1)/.75)*th; mod=1+.35*np.sin(5*an+f[2]*3)+.25*np.sin(9*an+f[3]*3)
            P.d[:]+=dt*na*3.0*np.exp(-(r/.40)**2)*np.exp(-P.z/.09)*(P.z>0)*mod; P.d[:]=np.maximum(P.d,k*.16*th*(P.z<zn-.35)); np.clip(P.d,0,1.1,P.d)
        P.krok(dt,.9,.34+.45*us(t,6.4,8.2),.25,22); P.d[:]*=HOUBA; P.d[P.d<.0008]=0
    if test and i%9: continue
    fl=th*(1+.16*np.sin(t*47)); L.svetlo_nuluj(.020,.017,.014); L.svetlo(0,.12,.95,-.02,.42,.17,.05,2.6,0); L.svetlo(0,-.6,-.1,.6,.20,.18,.13,2.6,0)
    if fl>.02 and zn<3.2: L.svetlo(1,X0,Y0,max(.08,zn-.30),15*fl,6.2*fl,1.9*fl,1.3,.5)
    zes=1-us(t,D-1.2,D-.1); z=kresli(v,m,5.5*zes,HL,(Y0,1e9)); p=kresli(v,m,5.5*zes,HL,(-1e9,Y0))
    if test:
        b=(B/255.)**2.2; b=b/(1-b*.99)
        for o in (z,p): b=b*(1-o[...,3:])+o[...,2::-1]
        im=ton(b); cv2.putText(im,f'{t:.2f}',(10,40),0,1.2,(255,255,255),2); T.append(im)
    else: np.save(f'ra/{i:04d}.npy',np.stack([z,p]).astype(np.float16))
    if i%24==0: print(i,round(time.time()-t0),float(P.d.max()),flush=True)
if test: n=6; T+=[T[0]*0]*(-len(T)%n); cv2.imwrite('ra.jpg',np.vstack([np.hstack(T[k:k+n]) for k in range(0,len(T),n)]))
