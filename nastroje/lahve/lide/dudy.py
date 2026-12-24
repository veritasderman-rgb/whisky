# Dudácká melodie (Scotland the Brave, lidová) – syntéza zvuku a prstoklad pro animaci
import numpy as np, json, subprocess, wave, scipy.signal as ss
sr=44100; DEL=12.6; A=470.
P=dict(g=7/8,a=1,b=9/8,c=5/4,d=4/3,e=3/2,f=5/3,G=7/4,A=2)   # ladění skotských dud
BEAT=.60; T0=1.05
takty="a:1 a:.75 b:.25 c:.75 a:.25 c:.75 e:.25 A:1 A:.75 G:.25 A:.75 e:.25 c:.75 a:.25 d:1 f:.75 d:.25 c:.75 e:.25 c:.75 a:.25 b:1 a:.75 b:.25 a:2.1".split()
N=[]; t=T0; dob=0
for x in takty:
    n,d=x.split(':'); d=float(d); g=[]
    if abs(dob%1)<1e-6: g=['G'] if n not in 'GA' else (['a'] if n=='A' and N and N[-1][1]=='A' else [])
    if abs(dob%4)<1e-6 and n in 'abcd': g=['G',n,'d' if n!='d' else 'e']           # zdvojená ozdoba na první dobu
    for q in g: N.append((t,q,.042)); t+=.042
    k=(T0+(dob+d)*BEAT)-t; N.append((t,n,k)); t+=k; dob+=d
KON=t
json.dump(dict(noty=N,delka=DEL),open('dudy.json','w'))
n=int(DEL*sr); tt=np.arange(n)/sr; f=np.full(n,A)
for t,q,d in N: f[int(t*sr):int((t+d)*sr)]=A*P[q]
f=ss.lfilter([1-.985],[1,-.985],f,zi=[A*.985])[0]                # rychlý, ale ne skokový přechod
f*=1+.0012*np.sin(2*np.pi*5.1*tt)+.0008*np.cumsum(np.random.default_rng(1).normal(0,1,n))/np.sqrt(np.arange(1,n+1))
def pistala(f,ha,sm=0):
    ph=2*np.pi*np.cumsum(f)/sr; o=np.zeros(n)
    for k,a in enumerate(ha,1): o+=a*np.sin(k*ph+k*k*.7+sm)*(f*k<17000)
    return o
obal=lambda fr:(1/(1+((fr-1450)/900)**2)+.75/(1+((fr-3100)/800)**2)+.22/(1+((fr-5200)/1500)**2))
ch=np.zeros(n); ph=2*np.pi*np.cumsum(f)/sr
for k in range(1,24): ch+=(obal(f*k)*(1.0 if k>1 else 1.6)/k**.25)*np.sin(k*ph+k*k*.61)*(f*k<16000)
def bor(fr,s,sila): # bručák: válcový vrt, silné liché i sudé složky
    r=np.random.default_rng(s); q=fr*(1+.0006*np.sin(2*np.pi*(.31+.1*s)*tt+s)); return sila*pistala(q,[1/(k**.85)*(1.25 if k%2 else .8) for k in range(1,34)],s)
b=bor(A/2*1.0008,1,.33)+bor(A/2*.9994,2,.33)+bor(A/4,3,.55)
su=np.random.default_rng(5).normal(0,1,n); su=ss.sosfilt(ss.butter(2,[1500,6000],'bp',fs=sr,output='sos'),su)*.05
us=lambda a,b_:np.clip((tt-a)/(b_-a),0,1)**2*(3-2*np.clip((tt-a)/(b_-a),0,1))
nab=us(.15,.75); vyp=1-us(DEL-1.7,DEL-.15)
# rozjezd: bručáky se „nafouknou“ (výška lehce stoupne)
zv=(b*.55*nab+ch*.62*us(.72,.80)*(1-us(KON-.02,KON+.05))+su*nab)*vyp
ir=np.random.default_rng(9).normal(0,1,int(sr*1.1))*np.exp(-np.arange(int(sr*1.1))/sr/.20); ir=ss.sosfilt(ss.butter(1,[250,4200],'bp',fs=sr,output='sos'),ir); ir/=np.sqrt((ir**2).sum())
L=ss.fftconvolve(zv,ir)[:n]; R=ss.fftconvolve(zv,np.roll(ir[::-1]*0+ir,307))[:n]
o=np.stack([zv+.42*L,zv+.42*R],1); o=ss.sosfilt(ss.butter(2,90,'hp',fs=sr,output='sos'),o,axis=0); o=np.tanh(o/np.abs(o).max()*1.15)*.80
w=wave.open('dudy.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o*32767).astype('<i2').tobytes()); w.close()
subprocess.run('ffmpeg -y -loglevel error -i dudy.wav -c:a aac -b:a 128k -movflags +faststart dudy.m4a',shell=True); print(KON,len(N))
