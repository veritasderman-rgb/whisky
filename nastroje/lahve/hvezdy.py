# obrazové pozadí pro nadsvětelný skok: hvězdy s délkou podle rychlosti, tunel, cizí planeta (vlastní motivy)
import numpy as np,cv2,os
W,H=1408,790; CX,CY=.508*W,.46*H; os.makedirs('hvezdy',exist_ok=True); rn=np.random.default_rng(5); N=1500; P=np.c_[rn.uniform(-9,9,N),rn.uniform(-6,6,N),rn.uniform(.4,14,N)]; BA=np.array([[1,.93,.82],[.80,.90,1],[1,1,1],[.72,.84,1],[1,.80,.62]])[rn.integers(0,5,N)]*rn.uniform(.35,1,N)[:,None]
us=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a)))); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dx,dy=(xx-CX)/H,(yy-CY)/H; R=np.sqrt(dx*dx+dy*dy)+1e-4; A=np.arctan2(dy,dx)
def sum_(seed,sx,sy): # hladký šum, navazuje dokola v obou směrech
    g=np.random.default_rng(seed).random((sy,sx)).astype(np.float32); g=np.pad(g,3,mode='wrap'); fx,fy=1024/sx,2048/sy; g=cv2.resize(g,(int(round((sx+6)*fx)),int(round((sy+6)*fy))),interpolation=cv2.INTER_CUBIC); x,y=int(round(3*fx)),int(round(3*fy)); return g[y:y+2048,x:x+1024]
S1,S2,S3=sum_(1,64,10),sum_(2,170,16),sum_(3,24,8)
def vz(S,u,v): return cv2.remap(S,((u%1)*1023).astype(np.float32),((v%1)*2047).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def neb(s): 
    o=np.zeros((H,W),np.float32); g=np.random.default_rng(s)
    for k,am in ((3,1),(6,.55),(12,.3),(24,.17),(48,.09)): o+=am*cv2.resize(g.random((k,int(k*1.8))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    return np.clip((o-o.mean())/o.std()*.5+.5,0,2)
N1,N2=neb(11),neb(12)
def planeta(t):
    px,py,r=.79*W-14*(t-5.6),.385*H,.18*H; X,Y=(xx-px)/r,(yy-py)/r; q=X*X+Y*Y; Z=np.sqrt(np.clip(1-q,0,1)); m=np.clip((1-np.sqrt(q))*r+.5,0,1)[...,None]; sv=np.clip(-.72*X-.35*Y+.58*Z,0,1)[...,None]**.8; la=Y+.16*X; pr=.5+.5*np.sin(la*13+2.2*cv2.remap(N1,(xx*.6+t*6).astype(np.float32),(yy*1.0).astype(np.float32),1,borderMode=cv2.BORDER_REFLECT)+3*np.sin(la*4)); bar=(np.array([.95,.62,.34])*pr[...,None]+np.array([.45,.20,.26])*(1-pr[...,None])); o=bar*sv*.95+np.array([.25,.5,1.])*(1-Z[...,None])**2.5*sv*1.4; at=np.exp(-np.clip(np.sqrt(q)-1,0,None)*9)[...,None]*(np.sqrt(q)[...,None]>1)*np.clip(-.72*X-.35*Y+.35,0,1)[...,None]*np.array([.22,.42,.9])*.5
    e=np.sqrt((X*.96+Y*.27)**2+((-X*.27+Y*.96)/.20)**2); pk=((e>1.35)&(e<2.25)).astype(np.float32)*(.45+.55*np.sin(e*34)*np.sin(e*11))*np.clip((e-1.35)*9,0,1)*np.clip((2.25-e)*9,0,1); pk=cv2.GaussianBlur(pk,(0,0),.9); za=((-X*.27+Y*.96)<0)&(q<1); st=1-.75*((X>.15)&(np.abs(Y)<.75)&(X<2.4)); return o,m,at,(np.clip(pk,0,1)*(1-za)*st)[...,None]*np.array([.95,.82,.66])*.6
pos=0.; FPS=24
for i in range(int(8.6*FPS)):
    t=i/FPS; v=.25+5.5*us(t,2.0,3.35)**3 if t<3.42 else 5.5*(1-us(t,5.62,6.0))**2+.12; dl=v*.42*us(t,1.9,3.3) if t<3.42 else v*.42; pos+=v/FPS; z=(P[:,2]-pos)%14+.35; f=.62*H; S=2; I=np.zeros((H*S,W*S,3),np.uint8)
    a=np.c_[CX+f*P[:,0]/z,CY+f*P[:,1]/z]; z2=z+dl; b=np.c_[CX+f*P[:,0]/z2,CY+f*P[:,1]/z2]; ja=np.clip(1.5-z/14,0,1.3)*np.clip((z-.35)*4,0,1)
    for k in np.argsort(-z):
        if not(-200<a[k,0]<W+200 and -200<a[k,1]<H+200): continue
        w_=max(1,int(round(S*(.75+1.35/z[k])))); L=np.hypot(*(a[k]-b[k])); c=BA[k]*ja[k]; n=max(1,min(14,int(L/9)))
        for j in range(n): # stopa slábne ke středu
            p,q=a[k]+(b[k]-a[k])*j/n,a[k]+(b[k]-a[k])*(j+1)/n; g=(1-j/n)**1.3 if n>1 else 1; cv2.line(I,tuple(int(x*S*8) for x in p),tuple(int(x*S*8) for x in q),tuple(int(x) for x in np.clip(c[::-1]*g*255*(1+.2*v/5),0,255)),w_,cv2.LINE_AA,3)
    I=cv2.resize(I,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; I=I+.8*cv2.GaussianBlur(I,(0,0),2.2)+.6*cv2.GaussianBlur(I,(0,0),9)
    n=np.clip(N1-.62,0,1)[...,None]*np.array([.42,.10,.16])+np.clip(N2-.68,0,1)[...,None]*np.array([.30,.17,.05]); I+=n*.33*(1-us(t,2.4,3.2)) if t<3.42 else np.clip(N2-.55,0,1)[...,None]*np.array([.36,.14,.30])*.45*us(t,5.62,6.0)
    tu=us(t,3.36,3.48)*(1-us(t,5.55,5.66)); 
    if tu>0:
        u=A/(2*np.pi)+.10*np.log(R)+t*.045; l=-np.log(R)*.16; s=.55*vz(S1,u,l+t*.95)+.35*vz(S2,-u*1+.2*np.log(R)*.1,l*1.3+t*1.45)+.35*vz(S3,u*1.,l*.6+t*.5); s=np.clip(s-.47,0,1)*2.3; g=np.clip(R*1.5,0,1)**.6; T=s[...,None]**1.5*np.array([1.0,.62,.20])*g[...,None]*1.5+(s[...,None]**4)*1.1+np.exp(-(R/.075)**2)[...,None]*np.array([1.5,1.4,1.2])+np.exp(-R*5.5)[...,None]*np.array([.9,.55,.22])*.7; I=I*(1-tu)*.6+I*.22*tu+T.astype(np.float32)*tu
    if t>5.5: w=us(t,5.62,5.95); o,m,at,pk=planeta(t); o,at,pk=[q[...,::-1] for q in (o,at,pk)]; I=I*(1-m*w)+o*m*w+at*w; pa=np.clip(pk.max(2,keepdims=True)*1.7,0,1); I=I*(1-pa*w)+pk*w*1.25
    I+=.9*np.exp(-((t-3.42)/.08)**2)+.75*np.exp(-((t-5.62)/.09)**2)
    cv2.imwrite(f'hvezdy/{i:04d}.jpg',(np.clip(1-np.exp(-1.5*I),0,1)*255).astype(np.uint8),[1,86])
