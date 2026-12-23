# těžká mlha z lektvaru: vře ve sklence, přetéká přes okraj a teče po stole
import sys,time; from lib import *
test=len(sys.argv)>1; h=.045 if test else .029; P=Pole((.55,3.75),(-2.3,1.3),(-.03,2.0),h); print(P.n,flush=True)
P.s[P.z[:,0,0]<0]=1; P.valec(2.95,1.35,GLEN); P.valec(.55,.55,LAH); GX,GY=1.95,-.35; r=np.sqrt((P.x-GX)**2+(P.y-GY)**2); Q=[p[1] for p in GLEN]; R=np.interp(P.z[:,0,0],Q,[p[0] for p in GLEN],left=0,right=0)[:,None,None]
P.s|=((r<R)&((r>R-1.7*h)|(P.z<.67))).astype(np.uint8) # stěna sklenky a kapalina; nahoře je otevřená
g_=lambda a,lo,hi,q:np.clip(np.minimum(a-lo,hi-a)/q,0,1); HO=np.minimum(np.minimum(g_(P.x,.55,3.75,.6),g_(P.y,-2.3,1.3,.6)),np.clip((1.97-P.z)/.3,0,1)); HO=1-(1-HO)**2*.18
sm=lambda t:0 if t<=0 else 1 if t>=1 else t*t*(3-2*t); us=lambda t,a,b:sm((t-a)/(b-a)); an=np.arctan2(P.y-GY,P.x-GX); rng=np.random.default_rng(3); v=(1000,2048,300,1152); m=2.; D=8.4; SUB=3; dt=1/(24*SUB); T=[]; t0=time.time(); os.makedirs('lektvar',exist_ok=True); HL=hloubka(v,m,[(.55,.55,LAH)])
B=cv2.imread('/tmp/b.jpg')[v[2]:v[3],v[0]:v[1]]; B=cv2.resize(B,(int((v[1]-v[0])/m),int((v[3]-v[2])/m)))
lin=lambda s:np.array([int(s[k:k+2],16)/255 for k in (1,3,5)])**2.2
for i in range(int(D*24)):
    for q in range(SUB):
        t=(i+q/SUB)/24; a=us(t,.9,1.7)*(1-us(t,5.9,7.0)); puf=np.exp(-((t-3.35)/.16)**2)
        if a>.01:
            f=rng.uniform(-1,1,6); k=np.clip((.225-r)/.05,0,1)*np.exp(-((P.z-.80)/.10)**2)*(P.s==0); mod=1+.5*np.sin(3*an+7*t+f[0])+.3*np.sin(5*an-9*t)
            P.d[:]+=dt*k*7*a*(1+2*puf)*mod; np.clip(P.d,0,1,P.d); P.w[:]=np.where(k>.05,np.maximum(P.w,k*(.7+2.6*puf)*a),P.w); hr=np.clip((.20-r)/.05,0,1)*np.exp(-((P.z-1.15)/.10)**2)*(P.s==0); P.w[:]=np.where(hr*puf>.05,np.maximum(P.w,hr*2.6*puf*a),P.w); P.u[:]+=k*.25*f[1]; P.v[:]+=k*.25*f[2]; ok=np.exp(-((r-.30)/.06)**2)*np.exp(-((P.z-1.27)/.07)**2)*us(t,1.3,2.2)*a; P.d[:]=np.maximum(P.d,ok*(.95+.5*puf)*np.clip(mod,.25,1.3)); P.u[:]+=ok*np.cos(an)*(.025+.22*puf); P.v[:]+=ok*np.sin(an)*(.025+.22*puf)
        P.T[:]=P.d*(r>R); P.krok(dt,-2.4,.11+.5*us(t,6.2,8.0),.35,24); P.d[:]*=HO; P.d[P.d<.0008]=0
    if test and i%10: continue
    fi=us(t,3.3,4.6); b=lin('#22ff66')*(1-fi)+lin('#a23cff')*fi; pu=a*(1+.22*np.sin(t*5.1)+.12*np.sin(t*8.7)); L.svetlo_nuluj(.012,.0105,.0095); L.svetlo(0,.12,.95,-.02,.30,.12,.035,2.6,0); L.svetlo(0,-.6,-.1,.6,.13,.12,.09,2.6,0)
    if a>.01: L.svetlo(1,GX,GY,.62,*[float(x) for x in b*3.2*pu],1.1,.22); L.svetlo(1,GX-.1,GY-.75,.75,*[float(x) for x in b*.55*pu],.9,.35); L.svetlo(1,GX,GY+.1,1.45,*[float(x) for x in b*.35*pu],.9,.25)
    zes=1-us(t,D-1.3,D-.15); z=kresli(v,m,8.0*zes,HL,(GY,1e9)); p=kresli(v,m,8.0*zes,HL,(-1e9,GY))
    if test:
        c=(B/255.)**2.2; c=c/(1-c*.99)
        for o in (z,p): c=c*(1-o[...,3:])+o[...,2::-1]
        im=ton(c); cv2.putText(im,f'{t:.2f}',(10,40),0,1.2,(255,255,255),2); T.append(im)
    else: np.save(f'lektvar/{i:04d}.npy',np.stack([z,p]).astype(np.float16))
    if i%24==0: print(P.w.min(),i,round(time.time()-t0),float(P.d.max()),flush=True)
if test: n=5; T+=[T[0]*0]*(-len(T)%n); cv2.imwrite('/tmp/le.jpg',cv2.resize(np.vstack([np.hstack(T[k:k+n]) for k in range(0,len(T),n)]),None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA))
