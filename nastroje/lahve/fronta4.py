# řádky fronta4.txt: "skript.py argumenty"; po jednom, čeká na konec jiného blenderu na pozadí; KONEC = skončit
import subprocess,time,os
K='C:/KronikaVideo/whisky-lahve'; B='C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe'; F=K+'/fronta4.txt'; H=K+'/fronta4_hotovo.txt'
def bezi(): return 'ven=' in subprocess.run(['powershell','-NoProfile','-Command',"(Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\").CommandLine"],capture_output=True,text=True,creationflags=0x08000000).stdout
while True:
    hot=open(H,encoding='utf-8').read().splitlines() if os.path.exists(H) else []
    r=[x.strip() for x in open(F,encoding='utf-8').read().splitlines() if x.strip() and x.strip() not in hot]
    if r and r[0]=='KONEC': break
    if not r or bezi(): time.sleep(4); continue
    p=r[0].split(); t=time.time()
    with open(K+'/logF4.txt','a') as f:
        f.write('\nSTART '+r[0]+'\n'); f.flush(); c=subprocess.run([B,'-b','--factory-startup','-P',K+'/'+p[0],'--']+p[1:],stdout=f,stderr=subprocess.STDOUT,creationflags=0x08000000).returncode; f.write('\nZKDONE %s kod=%s %.0f s\n'%(r[0],c,time.time()-t))
    open(H,'a',encoding='utf-8').write(r[0]+'\n')
