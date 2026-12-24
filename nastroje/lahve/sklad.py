# skládá klipN: rozdíl proti prázdné scéně -> barva + průhlednost; umí náhled i mp4
import sys,glob,os,cv2,numpy as np
from slozit import lo,ton
from PIL import Image
OBL={'dudak':(0,2048,0,1152),'pruvod':(0,2048,0,1152),'pani':(0,2048,0,1152),'silvestr':(0,2048,0,1152),'vlacek':(0,2048,0,1152),'lod':(0,2048,0,1152),'fenix':(0,2048,0,1152),'sachy':(0,2048,480,1152),'kostlivec':(0,2048,300,1152),'kotlik':(1000,2048,300,1152),'ovce':(0,2048,560,1152),'golem':(960,2048,0,1152),'velikonoce':(0,2048,200,1152),'carodejnice':(0,2048,0,1152),'leto':(0,2048,0,1152),'podzim':(0,2048,0,1152),'halloween':(700,2048,0,1152),'andel2':(0,2048,0,1152),'lektvar':(1000,2048,300,1152),'skok':(0,2048,0,1152),'trpaslik':(0,2048,520,1152),'teleport':(960,2048,120,1152),'andilek':(960,2048,0,1152),'kostka':(560,2048,260,1152),'raketa':(1100,2048,0,1152),'talir':(760,2048,0,1152),'robot':(1100,2048,420,1152),'netopyr':(0,2048,0,1060),'drak':(0,2048,0,1152),'kocka':(0,2048,60,1152),'orel':(0,2048,0,1000),'havran':(900,2048,280,1152),'pavouk':(0,2048,640,1152),'mec':(1240,2048,0,1152),'mimik':(1000,2048,120,1152),'demoni':(520,2048,0,1152)}; ZARE={'pruvod':(.35,14),'silvestr':(.22,12),'vlacek':(.4,14),'lod':(.4,16),'fenix':(.5,20),'kotlik':(.3,14),'velikonoce':(.35,14),'leto':(.45,12),'halloween':(.4,16),'andel2':(.4,16),'lektvar':(.45,14),'skok':(.2,12),'teleport':(.55,18),'andilek':(.5,20),'kostka':(.5,16),'raketa':(.5,22),'talir':(.5,16),'drak':(.4,16),'mec':(.5,16),'mimik':(.3,14),'demoni':(.45,16)}
dek=lambda p:(lambda e:np.clip(e/(1-np.minimum(e,.985)),0,60))((cv2.imread(p)[...,::-1].astype(np.float32)/255)**2.2)
def rozdil(sl,jm,i,kour=None):
    N=dek(f'{sl}/{jm}/{i:04d}_n.webp'); O=dek(f'{sl}/{jm}/O.webp'); mp=f'{sl}/{jm}/{i:04d}_m.webp'; M=cv2.imread(mp)[...,:1].astype(np.float32)/255 if os.path.exists(mp) else np.zeros(N.shape[:2]+(1,),np.float32)
    en=lambda x:(x/(1+x))**.4545; d=np.abs(en(N)-en(O)).max(2); d=cv2.GaussianBlur(d,(0,0),1.5); w=np.clip((d-.007)/.012,0,1); w=cv2.GaussianBlur(cv2.dilate(w,np.ones((7,7),np.uint8)),(0,0),3)[...,None]; N2=O+(N-O)*np.maximum(w,M)
    x0,x1,y0,y1=OBL[jm]; h_,w_=N.shape[:2]; m_=(x1-x0)/w_; X_=np.arange(w_)*m_; Y_=np.arange(h_)*m_; R=lambda q:np.clip(q/70,0,1)**2*(3-2*np.clip(q/70,0,1)); fx=(R(X_) if x0>0 else 1)*(R(x1-x0-X_) if x1<2048 else 1); fy=(R(Y_) if y0>40 else 1)*(R(y1-y0-Y_) if y1<1130 else 1); PER=(np.ones((h_,w_),np.float32)*fx*np.reshape(fy*np.ones(h_),(h_,1)))[...,None].astype(np.float32); N2=O+(N2-O)*np.maximum(PER,M)
    a=np.clip(1-(N2/(O+1e-3)).min(2,keepdims=True),0,1); a=np.where(N2.max(2,keepdims=True)>O.max(2,keepdims=True),np.minimum(a,0),a); c2=np.maximum(N2-O*(1-a),0)
    if kour is not None: z,p=[cv2.resize(q.astype(np.float32),(w_,h_)) for q in kour]; c2=c2*(1-z[...,3:])+z[...,:3]; a=1-(1-a)*(1-z[...,3:])
    a=M+(1-M)*a; c=M*N2+(1-M)*c2
    if kour is not None: c=c*(1-p[...,3:])+p[...,:3]; a=1-(1-a)*(1-p[...,3:])
    # u pevných objektů je krytí maska, mimo ni platí N = O*(1-a)+c přesně
    if jm in ZARE:
        k,s=ZARE[jm]; h=np.maximum(np.maximum(N2-O,0)-1.0,0); h=np.minimum(h,8); m=cv2.resize(h,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); g=sum(cv2.GaussianBlur(m,(0,0),s*q/4) for q in (.35,1,2.6))/3; c=c+k*PER*cv2.resize(g,(N.shape[1],N.shape[0]))
    return c,a
if __name__=='__main__':
    sl,jm,n=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 4; B=lo('zat/lampy.webp')+lo('zat/zaklad.webp')+.47*sum(lo(f'zat/f{i}.webp') for i in(1,2,3)); p=lo('zat/p_lampy.webp')+lo('zat/p_zaklad.webp')+.47*sum(lo(f'zat/p_f{i}.webp') for i in(1,2,3)); B[660:1080,1290:1486]=p
    x0,x1,y0,y1=OBL[jm]; F=sorted(glob.glob(f'{sl}/{jm}/*_n.webp')); F=F[::max(1,len(F)//int(sys.argv[4]))] if len(sys.argv)>4 else F; T=[]
    for f in F:
        i=int(os.path.basename(f)[:4]); kp=f'/home/claude/kour/ra/{i:04d}.npy'; c,a=rozdil(sl,jm,i,np.load(kp) if jm=='raketa' and os.path.exists(kp) else None); X=B.copy().astype(np.float32); r=lambda q:cv2.resize(q,(x1-x0,y1-y0)); X[y0:y1,x0:x1]=X[y0:y1,x0:x1]*(1-r(a)[...,None])+r(c); T.append(ton(X)[36:1116,max(0,x0-250):])
    w=1900//n; T=[cv2.resize(t,(w,int(t.shape[0]*w/t.shape[1])),interpolation=cv2.INTER_AREA) for t in T]; T+=[T[0]*0]*(-len(T)%n); cv2.imwrite('/tmp/x.jpg',np.vstack([np.hstack(T[k:k+n]) for k in range(0,len(T),n)])[...,::-1])
