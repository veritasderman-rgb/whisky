import ctypes as C,numpy as np,os,cv2
L=C.CDLL('/home/claude/kour/kour.so'); f=C.c_float; i=C.c_int
L.zaloz.argtypes=[i,i,i,f,f,f,f]; L.pole.argtypes=[i]; L.pole.restype=C.POINTER(f); L.pevne.restype=C.POINTER(C.c_ubyte); L.krok.argtypes=[f,f,f,f,i]; L.prstenec.argtypes=[f]*11; L.svetlo_nuluj.argtypes=[f]*3; L.svetlo.argtypes=[i]+[f]*8; L.kresli.argtypes=[C.c_void_p,i,i,f,f,f,f,C.c_void_p,f,f]
class Pole:
    def __init__(s,x,y,z,h):
        s.h=h; s.o=(x[0],y[0],z[0]); s.n=[int((b-a)/h)+1 for a,b in (x,y,z)]; L.zaloz(*s.n,h,*s.o); sh=s.n[::-1]
        s.u,s.v,s.w,s.d,s.T,s.p=[np.ctypeslib.as_array(L.pole(k),sh) for k in range(6)]; s.s=np.ctypeslib.as_array(L.pevne(),sh)
        s.x=s.o[0]+h*np.arange(s.n[0],dtype=np.float32)[None,None,:]; s.y=s.o[1]+h*np.arange(s.n[1],dtype=np.float32)[None,:,None]; s.z=s.o[2]+h*np.arange(s.n[2],dtype=np.float32)[:,None,None]
    def valec(s,cx,cy,prof):
        z=s.z[:,0,0]; r=np.interp(z,[p[1] for p in prof],[p[0] for p in prof],left=0,right=0)[:,None,None]; s.s|=((s.x-cx)**2+(s.y-cy)**2<r*r).astype(np.uint8)
    def krok(s,dt,vztlak=0,ztrata=0,vir=0,it=30): L.krok(dt,vztlak,ztrata,vir,it)
def kresli(v,m,hust,hl=None,ym=(-1e9,1e9)):
    W,H=int((v[1]-v[0])/m),int((v[3]-v[2])/m); o=np.zeros((H,W,4),np.float32); h=None if hl is None else np.ascontiguousarray(hl,np.float32); L.kresli(o.ctypes.data,W,H,v[0],v[2],m,hust,None if h is None else h.ctypes.data,*ym); return o
LAH=[(.436,0),(.436,1.85),(.40,2.0),(.28,2.13),(.17,2.22),(.17,2.55),(.215,2.56),(.215,2.99)]; GLEN=[(.265,0),(.26,.04),(.08,.15),(.08,.24),(.285,.42),(.337,.63),(.318,.76),(.255,1.02),(.236,1.28)]; TUM=[(.38,0),(.38,.85)]
def hloubka(v,m,veci,Y0=1e9):
    """pro každý bod obrazu vzdálenost y, kde paprsek narazí na lahev či sklenku"""
    W,H=int((v[1]-v[0])/m),int((v[3]-v[2])/m); px=v[0]+(np.arange(W)+.5)*m; py=v[2]+(np.arange(H)+.5)*m; V=-(py-576)/2873; dy=.99897+V*.0453; az=(V*.99897-.0453)/dy; ax=((px-1024)/2873)[None]/dy[:,None]; h=np.full((H,W),Y0,np.float32)
    for cx,cy,P in veci:
        for y in np.arange(cy+.45,cy-.46,-.02):
            t=y+13; z=2.35+az*t; r=np.interp(z,[p[1] for p in P],[p[0] for p in P],left=0,right=0); x=.35+ax*t; h=np.where((x-cx)**2+(y-cy)**2<(r*r)[:,None],y,h)
    return h
def ton(x): return (np.clip(x/(1+x),0,1)**(1/2.2)*255).astype(np.uint8)
