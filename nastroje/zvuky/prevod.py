# srovná hlasitost, odřízne ticho na začátku, uloží do zatisi/zvuky
import subprocess,glob,os,numpy as np,sys
O='/home/claude/whisky/zatisi/zvuky/'; os.makedirs(O,exist_ok=True)
for f in sorted(glob.glob('/home/claude/zvuk/in/*.mp3')):
    a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout,np.float32).copy(); n=2205; e=np.sqrt(np.convolve(a**2,np.ones(n)/n,'same')); mx=e.max(); i0=max(0,int(np.argmax(e>mx*.03))-1500); i1=len(a)-int(np.argmax(e[::-1]>mx*.012)); a=a[i0:i1+4000]; a*=min(.16/mx,8); a=np.tanh(a*1.1)/1.1; k=min(300,len(a)//4); a[:k]*=np.linspace(0,1,k); k=min(9000,len(a)//3); a[-k:]*=np.linspace(1,0,k)
    n_=os.path.basename(f)[:-4]; subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ac','1','-ar','44100','-i','-','-c:a','aac','-b:a','96k','-movflags','+faststart',O+n_+'.m4a'],input=a.astype(np.float32).tobytes()); print(n_,round(len(a)/44100,2),end='; ')
