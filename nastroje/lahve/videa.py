# Složí vykreslené snímky do mp4: průhledné klipy (barva | průhlednost), plné klipy (stálá světla | oheň) srovnané na základní obraz
import sys,glob,os,re,subprocess,cv2
from slozit import *
IN=sys.argv[1]; OUT='/home/claude/whisky/zatisi/klipy/'; os.makedirs(OUT,exist_ok=True); os.makedirs('/home/claude/whisky/zatisi/lahve',exist_ok=True)
enc=lambda x:((np.maximum(x,0)/(1+np.maximum(x,0)))**(1/2.2)*255+.5).clip(0,255).astype('uint8')
def ff(jm,w,h,fps,snimky,crf=20,zpet=False):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf',str(crf),'-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',OUT+jm+'.mp4'],stdin=subprocess.PIPE)
    for s in snimky: p.stdin.write(s.tobytes())
    p.stdin.close(); assert p.wait()==0; print(jm,w,h,os.path.getsize(OUT+jm+'.mp4')//1024,'kB',flush=True)
def sude(a): return a[:a.shape[0]//2*2,:a.shape[1]//4*4]
def pul(a): h,w=a.shape[0]//2*2,a.shape[1]//2; v=w//2*2; return np.concatenate([a[:h,:v],a[:h,w:w+v]],1)
S0=lo('zat/lampy.webp')+lo('zat/zaklad.webp'); F0=sum(lo(f'zat/f{i}.webp') for i in(1,2,3)); R={'nalev':(620,1520,90,1110),'sklenka':(480,900,740,1110),'kniha':(0,620,700,1060),'lochneska':(600,940,560,1110)}
def zaklad(j):
    s,f=S0.copy(),F0.copy()
    if j.startswith('nalev_'):
        id=j[6:]; g=(slice(660,1080),slice(1290,1486)); s[g]=lo('zat/p_lampy.webp')+lo('zat/p_zaklad.webp'); f[g]=sum(lo(f'zat/p_f{i}.webp') for i in(1,2,3))
        if id!='vecer': b=(slice(200,1120),slice(900,1240)); s[b]=lo(f'sczk/l_{id}_stale.webp'); f[b]=lo(f'sczk/l_{id}_ohne.webp')
    if j=='nalev_lagavulin-16': b=(slice(0,330),slice(1230,1470)); s[b]=lo('sczk/mez_stale.webp'); f[b]=lo('sczk/mez_ohne.webp')
    return s,f
for j in sys.argv[2].split(','):
    if j=='lahve':
        for f in sorted(glob.glob('sczk/l_*_stale.webp')):
            id=f[7:-11]; m=Image.new('RGB',(1020,920)); [m.paste(Image.open(f'sczk/l_{id}_{n}.webp').convert('RGB'),(i*340,0)) for i,n in enumerate(('stale','ohne','maska'))]; m.save(f'/home/claude/whisky/zatisi/lahve/{id}.webp',quality=92,method=6)
        m=Image.new('RGB',(2048,1482)); m.paste(Image.open('sczk/popredi.webp').convert('RGB'),(0,0)); [m.paste(Image.open(f'sczk/mez_{n}.webp').convert('RGB'),(i*240,1152)) for i,n in enumerate(('stale','ohne'))]; m.save('/home/claude/whisky/zatisi/popredi.webp',quality=90,method=6); continue
    if j.split('_')[0] in R:
        x0,x1,y0,y1=R[j.split('_')[0]]; s,f=[x[y0:y1,x0:x1] for x in zaklad(j)]; F=sorted(glob.glob(f'{IN}/{j}/*_s.webp')); r0,r1=lo(F[0]),lo(F[0].replace('_s.','_o.')); e=.004
        # nezměněná místa převezmou přesně základní obraz, změněná jen plynulou (rozmazanou) opravu jasu, jinak by po lahvi zůstal duch
        bl=lambda a,k: cv2.resize(cv2.GaussianBlur(cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),k),(a.shape[1],a.shape[0]))
        # oprava jen na desce stolu (odlesky lamp) a stejná pro všechny barvy, etiketa by jinak chytala duhu
        pod=np.clip((np.arange(y0,y1)-800)/60,0,1)[:,None,None].astype(np.float32)
        G=lambda B,r: 1+pod*(np.clip((bl(B,7).mean(2,keepdims=True)+.004)/(bl(r,7).mean(2,keepdims=True)+.004),.5,2.2)-1)
        s,f,r0,r1=[np.ascontiguousarray(x,np.float32) for x in (s,f,r0,r1)]; g0,g1=G(s,r0),G(f,r1); en=lambda x:(x/(1+x))**.4545
        e0,e1=en(np.maximum(r0,0)),en(np.maximum(r1,0))
        def g():
            for p in F:
                n0,n1=lo(p).astype(np.float32),lo(p.replace('_s.','_o.')).astype(np.float32); i=int(os.path.basename(p)[:4]); h=f"{IN}/{j.replace('nalev_','nalevh_')}/{i:04d}_s.webp"
                if j.startswith('nalev_') and os.path.exists(h): # nad hladinou obraz bez pomocného světla
                    u=min(1,max(0,(i/30-2.83)/2.35)); hl=.375+.285*u**.62; ly=576+2873*(-(.584+(hl-2.35)*.999)/(12.887+(2.35-hl)*.0453)); k=np.clip((ly-np.arange(660,900))/3+.5,0,1)[:,None,None].astype(np.float32)
                    b=(slice(570,810),slice(670,866)); n0[b]=n0[b]*(1-k)+lo(h)*k; n1[b]=n1[b]*(1-k)+lo(h.replace('_s.','_o.'))*k
                d=np.maximum(np.abs(en(n0)-e0).max(2),np.abs(en(n1)-e1).max(2)); d=cv2.GaussianBlur(d,(0,0),1.6); w=np.clip((d-.022)/.03,0,1); w=cv2.GaussianBlur(cv2.dilate(w,np.ones((9,9),np.uint8)),(0,0),3)[...,None]
                yield np.ascontiguousarray(np.concatenate([enc(s*(1-w)+n0*g0*w),enc(f*(1-w)+n1*g1*w)],1))
        ff(j,(x1-x0)*2,y1-y0,30,g(),19)
    else:
        F=sorted(glob.glob(f'{IN}/{j}/[0-9]*.webp')); im=lambda p:pul(np.asarray(Image.open(p).convert('RGB'))); h,w=im(F[0]).shape[:2]; ff(j,w,h,24,(np.ascontiguousarray(im(p)) for p in F),19)
        if j=='postava': ff('postava_zpet',w,h,24,(np.ascontiguousarray(im(p)) for p in F[::-1]),19)
