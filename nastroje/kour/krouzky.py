import sys,time; from lib import *
test=len(sys.argv)>1; h=.036 if test else .029; P=Pole((-1.5,5.2),(-3.4,1.9),(.25,3.0),h); print(P.n,np.prod(P.n)/1e6,flush=True)
P.valec(.55,.55,LAH); P.valec(1.95,-.35,GLEN); P.valec(-.75,-.55,TUM)
v=(0,2048,60,1140); m=1/.6; HL=hloubka(v,m,[(.55,.55,LAH)]); dt=1/48; t0=time.time(); D=7.6
PUF=[(0.0,.40,1.80,0.,0.,5.6),(1.1,.32,1.62,.10,.01,4.2),(2.1,.48,1.92,-.12,-.012,7.0)] # čas, poloměr, výška, stranou, sklon, cirkulace
st=np.array([4.45,-2.55]); cil=np.array([.60,.45]); smer=(cil-st)/np.linalg.norm(cil-st); B=cv2.imread('/tmp/b.jpg')[v[2]:v[3]]; B=cv2.resize(B,(int(2048/m),int((v[3]-v[2])/m))); os.makedirs('kr',exist_ok=True); T=[]
for i in range(int(D*24)):
    for q in range(2):
        t=(i+q/2)/24
        for k in list(PUF):
            if t>=k[0]: tp,R,z0,bo,sk,G=k; nn=np.array([*smer,sk]); nn/=np.linalg.norm(nn); L.prstenec(float(st[0]-bo*smer[1]),float(st[1]+bo*smer[0]),z0,*map(float,nn),R,.085,G,.062,1.0); PUF.remove(k)
        P.krok(dt,0,.08+.30*max(0,min(1,(t-6)/3)),0,26)
    if test and i%9: continue
    zes=1-max(0,min(1,(t-D+1.6)/1.4)); L.svetlo_nuluj(.022,.021,.020); L.svetlo(0,.42,.88,-.12,.36,.165,.06,3.2,0); L.svetlo(0,-.55,-.2,.65,.20,.18,.125,3.2,0)
    o=kresli(v,m,14*zes,HL)
    if test: b=(B/255.)**2.2; b=b/(1-b*.99); b=b*(1-o[...,3:])+o[...,2::-1]; im=ton(b); cv2.putText(im,f'{t:.2f}',(20,60),0,2,(255,255,255),2); T.append(cv2.resize(im,None,fx=.42,fy=.42,interpolation=3))
    else: np.save(f'kr/{i:04d}.npy',o.astype(np.float16))
    if i%24==0: print(i,round(time.time()-t0),float(P.d.max()),flush=True)
if test: n=4; T+=[T[0]*0]*(-len(T)%n); cv2.imwrite('kr.jpg',np.vstack([np.hstack(T[k:k+n]) for k in range(0,len(T),n)]))
