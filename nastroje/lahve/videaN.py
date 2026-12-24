# snímky z nn/<klíč> -> klipy_nove/<klíč>.mp4 (vlevo barva, vpravo krytí), stejné kódování jako scenky.klip_
# python3 videaN.py <sl> klíč1,klíč2 [--cast] [--out adresář] [--prah x]
import sys,os,glob,subprocess,argparse,cv2,numpy as np
import inspect,sklad
# sklad.rozdil s jedinou úpravou: eps v podílu N2/O. Původní (N2/(O+1e-3)) dává i na nezměněných tmavých místech krytí 0.1-0.7.
_src=inspect.getsource(sklad.rozdil); assert '(N2/(O+1e-3))' in _src
# + brána šumu z rozmazaného rozdílu se znaménkem (šum ve skle se vyruší, skutečná změna zůstane)
_D='d=np.abs(en(N)-en(O)).max(2); d=cv2.GaussianBlur(d,(0,0),1.5)'; assert _D in _src
_src=_src.replace('(N2/(O+1e-3))','((N2+.004)/(O+.004))').replace(_D,'df=en(N)-en(O); d=np.maximum(np.abs(cv2.GaussianBlur(df,(0,0),2.5)).max(2),cv2.GaussianBlur(np.abs(df).max(2),(0,0),1.5)-.045)')
_ns=dict(vars(sklad)); exec(_src,_ns); rozdil=_ns['rozdil']
P=argparse.ArgumentParser(); P.add_argument('sl'); P.add_argument('klice'); P.add_argument('--cast',action='store_true'); P.add_argument('--out',default='/home/claude/whisky/zatisi/klipy_nove'); P.add_argument('--prah',type=float,default=0); A=P.parse_args()
N=dict(dudak=302,pruvod=216,pani=240,teleport=196,raketa=196,andilek=216,talir=187,kostka=182,netopyr=105,drak=144,orel=124,havran=206,robot=216,kocka=235,pavouk=175,mimik=206,mec=206,demoni=374,krouzky=182,andel2=211,lektvar=201,skok=206,trpaslik=225,silvestr=225,vlacek=264,lod=261,fenix=249,sachy=242,kostlivec=249,kotlik=256,ovce=244,golem=244,velikonoce=249,carodejnice=187,leto=240,podzim=240,halloween=235)
KOUR='/home/claude/kour'
enc=lambda x:((np.maximum(x,0)/(1+np.maximum(x,0)))**(1/2.2)*255+.5).clip(0,255).astype(np.uint8)
def vycisti(c,a,p):
    # slabé zbytky šumu (nízké krytí i nízký jas) plynule potlačí
    s=np.maximum(a[...,0],enc(c).max(2).astype(np.float32)/255*.5); s=cv2.GaussianBlur(s,(0,0),2); w=np.clip((s-p)/p,0,1)
    w=cv2.GaussianBlur(cv2.dilate(w,np.ones((5,5),np.uint8)),(0,0),2)[...,None]; return c*w,a*w
def kour_ra(i):
    # kouř rakety sahá až k levé hraně výřezu (x=1100 scény), kde by byl vidět svislý řez: plynulý náběh přes 260 bodů scény
    q=np.load(f'{KOUR}/ra/{i:04d}.npy').astype(np.float32); x0,x1=sklad.OBL['raketa'][:2]
    u=np.clip((np.arange(q.shape[2])+.5)*(x1-x0)/q.shape[2]/260,0,1); return q*(u*u*(3-2*u)).astype(np.float32)[None,None,:,None]
# snímky, kde Blender nechal jen slabé ztmavení krbu a stolu (-3 až -5 úrovní) bez jakéhokoli objektu: vynulovat
PRAZDNE={'andilek':lambda i: i==0 or i>=212}
def snimek(jm,i):
    if jm=='krouzky':
        q=np.load(f'{KOUR}/kr/{i:04d}.npy').astype(np.float32); c,a=q[...,:3],q[...,3:4]
    else:
        kp=f'{KOUR}/{jm}/{i:04d}.npy'; c,a=rozdil(A.sl,jm,i,kour_ra(i) if jm=='raketa' else np.load(kp) if jm=='lektvar' and os.path.exists(kp) else None)
        if jm=='skok': # po dobu letu kryje celý obraz (oheň pod ním dál hoří), na krajích se prolne
            t=i/24; us=lambda x,p,q:(lambda y:y*y*(3-2*y))(min(1,max(0,(x-p)/(q-p)))); f=us(t,.9,1.5)*(1-us(t,7.35,8.0)); Nn=sklad.dek(f'{A.sl}/{jm}/{i:04d}_n.webp'); c,a=c*(1-f)+Nn*f,a*(1-f)+f
    if jm in PRAZDNE and PRAZDNE[jm](i): c,a=c*0,a*0
    if A.prah: c,a=vycisti(c,a,A.prah)
    h,w=a.shape[0]//2*2,a.shape[1]//2*2
    return np.ascontiguousarray(np.concatenate([enc(c[:h,:w]),np.repeat((np.clip(a[:h,:w],0,1)*255+.5).astype(np.uint8),3,2)],1))
def ma(jm,i):
    if jm=='krouzky': return os.path.exists(f'{KOUR}/kr/{i:04d}.npy')
    b=f'{A.sl}/{jm}/{i:04d}'; ok=os.path.exists(b+'_n.webp') and (os.path.exists(b+'_m.webp') or not glob.glob(f'{A.sl}/{jm}/*_m.webp'))
    return ok and (jm!='raketa' or os.path.exists(f'{KOUR}/ra/{i:04d}.npy'))
os.makedirs(A.out,exist_ok=True); chyba=0
for jm in A.klice.split(','):
    I=[i for i in range(N[jm]) if ma(jm,i)]
    if len(I)<N[jm] and not A.cast: print(jm,'ODMÍTNUTO: jen',len(I),'z',N[jm],'snímků'); chyba=1; continue
    s=snimek(jm,I[0]); h,w=s.shape[:2]; ven=f'{A.out}/{jm}.mp4'
    for crf in (22,25):
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf',str(crf),'-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',ven+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in I: p.stdin.write(snimek(jm,i).tobytes())
        p.stdin.close(); assert p.wait()==0
        if os.path.getsize(ven+'.tmp.mp4')<7e6: break
    os.replace(ven+'.tmp.mp4',ven); print(jm,w,h,len(I),'snímků crf',crf,os.path.getsize(ven)//1024,'kB',flush=True)
sys.exit(chyba)
