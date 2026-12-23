# kostra pro sochu anděla (model je bez kostí): váhy, póza v čase a křídla, která mávají se zpožděním ke špičkám
import numpy as np,math
V=lambda *a:np.array(a,np.float32)
# kost: (rodič, kloub, konec, poloměr)
K=[('panev',None,(-.02,.06,.40),(-.02,.06,.46),.075),('hrud','panev',(-.02,.065,.46),(-.02,.075,.60),.085),('hlava','hrud',(-.022,.05,.655),(-.022,.035,.75),.045),
('pazeP','hrud',(-.125,.075,.605),(-.185,.075,.49),.042),('predP','pazeP',(-.185,.075,.49),(-.232,.03,.375),.032),('rukaP','predP',(-.232,.03,.375),(-.215,-.01,.32),.030),
('pazeL','hrud',(.085,.075,.605),(.135,.075,.485),.042),('predL','pazeL',(.135,.075,.485),(.168,.035,.39),.032),('rukaL','predL',(.168,.035,.39),(.168,.01,.33),.028),
('stehP','panev',(-.075,.05,.385),(-.112,.035,.225),.05),('holP','stehP',(-.112,.035,.225),(-.135,.065,.055),.040),('chodP','holP',(-.135,.065,.055),(-.150,.0,.012),.032),
('stehL','panev',(.035,.06,.385),(.062,.085,.225),.05),('holL','stehL',(.062,.085,.225),(.082,.125,.055),.040),('chodL','holL',(.082,.125,.055),(.095,.07,.012),.032),
('sukne','panev',(-.02,.06,.43),(-.02,.06,.30),.10),('kridP','hrud',(-.075,.135,.62),(-.17,.16,.74),.05),('kridL','hrud',(.055,.135,.62),(.15,.16,.74),.05)]
JM=[k[0] for k in K]; IX={n:i for i,n in enumerate(JM)}
def usek(q,a,b):
    a,b=V(*a),V(*b); d=b-a; t=np.clip(((q-a)@d)/(d@d),0,1); return np.linalg.norm(q-a-t[:,None]*d,axis=1),t
# mezi těmito díly je síť srostlá, ale hýbou se nezávisle: tam se rozřízne
ZAKAZ=np.zeros((len(K),)*2,bool)
for A_,B_ in (('predP rukaP pazeP','sukne stehP stehL holP holL chodL chodP panev kridP kridL hlava'),('predL rukaL pazeL','sukne stehL stehP panev kridL kridP hlava rukaP'),('hlava','kridP kridL'),('kridP','kridL sukne panev'),('kridL','sukne panev'),('stehP holP chodP','stehL holL chodL'),('rukaP','hrud')):
    for a_ in A_.split():
        for b_ in B_.split(): ZAKAZ[IX[a_],IX[b_]]=ZAKAZ[IX[b_],IX[a_]]=True
def vahy(u,E):
    """u: svařené body, E: hrany mezi nimi"""
    x,y,z=u.T; D=np.stack([usek(u,k[2],k[3])[0]/k[4] for k in K],1)
    # meč se drží ruky
    dm,_=usek(u,(-.30,-.015,.39),(.215,-.262,.018)); mec=(dm<.062)&np.where(x>-.13,y<-.032,y<.035)&(z<.42)
    ax=np.abs(x+.012); kr=((y>.128)&(z>.36))|((ax>.235)&(z>.37)&(y>.09))|((ax>.10)&(z>.665)&(y>.055))|((ax>.17)&(z>.60)&(y>.105)); kr&=~mec
    lab=D.argmin(1); lab[kr&(x<-.012)]=IX['kridP']; lab[kr&(x>=-.012)]=IX['kridL']; ne=~kr&np.isin(lab,(IX['kridP'],IX['kridL'])); D2=D.copy(); D2[:,-2:]=9; lab[ne]=D2[ne].argmin(1)
    # suknice: plechy a látka vně stehen
    ds=np.minimum(usek(u,K[9][2],K[9][3])[0],usek(u,K[12][2],K[12][3])[0]); su=(z>.225)&(z<.41)&(ds>.050)&~mec&~kr&(ax<.135)&(y>-.045); lab[su]=IX['sukne']
    lab[(z>.655)&(ax<.075)&~kr]=IX['hlava']; lab[mec]=IX['rukaP']; lab[(x<-.178)&(z<.405)&(z>.25)&~kr]=IX['rukaP']; lab[(x>.128)&(z<.39)&(z>.29)&~kr&~mec]=IX['rukaL']
    zak=ZAKAZ[lab[E[:,0]],lab[E[:,1]]]; E=E[~zak]
    W=np.zeros((len(u),len(K)),np.float32); W[np.arange(len(u)),lab]=1; st=np.bincount(E.ravel(),minlength=len(u))[:,None]+1.; n=len(u)
    for i in range(70): # vyhlazení po povrchu
        S=W.copy()
        for k in range(len(K)): S[:,k]+=np.bincount(E[:,0],W[E[:,1],k],n)+np.bincount(E[:,1],W[E[:,0],k],n)
        W=(S/st).astype(np.float32); W[mec]=0; W[mec,IX['rukaP']]=1
    W[:,IX['sukne']]*=1; return W/W.sum(1,keepdims=True),lab
us=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def R3(rx=0,ry=0,rz=0):
    c,s=math.cos,math.sin; X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]); Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]); Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]); return Z@Y@X
def faze(t): # úhel máchnutí: klidný let, rychlé brzdění, dosednutí
    f=0; T=0; h=.01
    while T<t: f+=h*(6.6+5.4*(us(T,2.6,3.1)-us(T,4.1,4.7))-5.0*us(T,4.4,5.2)); T+=h
    return f
def poza(t):
    """natočení kostí; x+ = předklon trupu, u visících kostí pohyb dozadu"""
    let=1-us(t,2.5,3.4); br=us(t,2.7,3.4)-us(t,3.95,4.25); dr=us(t,4.12,4.36)*(1-us(t,4.5,5.35)); st=us(t,4.4,5.3); f=faze(t); m=math.sin(f); m2=math.sin(f-.9); d=math.sin(t*1.9); poz=us(t,5.15,5.95); hl=us(t,4.7,5.3)*(1-.75*us(t,5.6,6.1))
    P={n:(0,0,0) for n in JM}
    P['panev']=(.05*m*let+.10*m*br+.10*dr,.02*st*math.sin(t*.95),0); P['hrud']=(-.16*let+.07*m2*let-.10*br+.12*m2*br+.42*dr+.022*d*st-.07*poz,.06*math.sin(t*2.1)*let-.02*st*math.sin(t*.95),.05*math.sin(t*2.6)*let-.10*hl+.10*poz)
    P['hlava']=(-.62*let-.05*m2*let+.28*br-.22*dr+.16*hl*st-.06*poz-.01*d*st,.10*hl,.10*math.sin(t*1.7)*let-.62*hl-.12*poz)
    P['pazeP']=(.50*let+.10*m2*let+.30*br+.10*m2*br-.35*dr+.03*d*st-.62*poz,.12*let+.42*br+.16*dr+.10*poz,0); P['predP']=(-.18*let-.45*br+.06*m2*br-.40*dr-.92*poz,0,-.28*poz); P['rukaP']=(.55*let+.10*m*let+.10*br+.18*dr-.30*poz,0,-.68*poz)
    P['pazeL']=(.62*let+.12*m2*let-.12*br+.14*m2*br-.10*dr+.03*d*st,-.16*let-.72*br-.42*dr-.03*st,0); P['predL']=(-.25*let-.55*br-.60*dr-.12*st-.02*d*st,0,0); P['rukaL']=(-.15*let-.30*br-.25*dr-.10*st,0,0)
    k=.10*math.sin(t*3.3)
    P['stehP']=(.30*let+k*let+.06*m2*let-.62*br+.05*m2*br-.80*dr,.05*dr,0); P['holP']=(.42*let-.10*k*let+.95*br+1.35*dr,0,0); P['chodP']=(.55*let-.10*br-.50*dr,0,0)
    P['stehL']=(.12*let-k*let+.06*m2*let-.30*br+.05*m2*br-.62*dr,-.05*dr,0); P['holL']=(.62*let+.10*k*let+.55*br+1.15*dr,0,0); P['chodL']=(.55*let+.12*br-.50*dr,0,0)
    P['sukne']=(.20*let+.09*m2*let-.12*br+.14*math.sin(f-1.5)*br-.42*dr+.03*math.sin(t*2.2)*st,.02*math.sin(t*1.6),0); return P
def kridla(q,t,s):
    """mávání: natočení kolem podélné osy těla, špičky se opožďují, při zdvihu se pera skládají"""
    let=1-us(t,2.5,3.4); br=us(t,2.6,3.2)-us(t,4.15,4.8); st=us(t,4.35,5.6); f=faze(t); x0,y0,z0=(-.075 if s<0 else .055),.135,.625
    X=(q[:,0]-x0)*s; Y=q[:,1]-y0; Z=q[:,2]-z0; r=np.sqrt(X*X+Z*Z); fi=np.arctan2(Z,np.maximum(X,-.02)+1e-4); rn=np.clip(r/.42,0,1.2); A=.62*let+.78*br+.035*st; lag=1.25*rn+.35*np.clip((.35-fi)/1.4,0,1)
    zdv=.5-.5*math.cos(f+.25); roz=1-.30*(let*.8+br)*(1-zdv)*1-.24*st+.03*st*math.sin(t*1.9); fi2=.42+(fi-.42)*(roz+.0*rn)-.10*(1-roz); vyt=1-.10*(let+br)*(1-zdv)
    X2=r*np.cos(fi2)*vyt; Z2=r*np.sin(fi2); X2=np.where(r<.05,X+(X2-X)*(r/.05)**2,X2); Z2=np.where(r<.05,Z+(Z2-Z)*(r/.05)**2,Z2)
    th=A*np.sin(f-lag)*(.45+.62*rn)+.10*let-.10*br-.42*st*(.35+.65*rn)+.02*st*np.sin(t*1.9-1.4*rn) # + = dopředu (dolů při letu vleže)
    wx=np.clip(X2/.05,0,1); th=th*wx; c,sn=np.cos(th),np.sin(th); Xn=X2*c+Y*sn; Yn=-X2*sn+Y*c
    kr=.16*(let+br)*np.cos(f-lag)*np.clip(-(Z2-.10)/.30,0,1)*rn; Yn+=kr*.35 # odtoková hrana se prohýbá
    return np.stack([x0+s*Xn,y0+Yn,z0+Z2],1).astype(np.float32)
def tvar(u,W,t):
    P=poza(t); T={}; o=np.zeros_like(u)
    for n,rod,a,b,_ in K:
        A=np.eye(4); A[:3,:3]=R3(*P[n]); a=np.array(a); A[:3,3]=a-A[:3,:3]@a; T[n]=(T[rod] if rod else np.eye(4))@A
    for i,n in enumerate(JM):
        w=W[:,i]; m=np.nonzero(w>.002)[0]; q=u[m]; q=kridla(q,t,-1 if n=='kridP' else 1) if n[:4]=='krid' else q; A=T[n].astype(np.float32); o[m]+=w[m,None]*(q@A[:3,:3].T+A[:3,3])
    return o
