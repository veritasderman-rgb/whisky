# řádky fronta3.txt: "klíč ven [cas=.. proc=..]"; bere vždy první řádek, který ještě neběžel; čeká, až doběhne jiný blender -b
import subprocess,sys,time,os
K='C:/KronikaVideo/whisky-lahve'; B='C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe'; F=K+'/fronta3.txt'; H=K+'/fronta3_hotovo.txt'
def bezi(): return 'ven=' in subprocess.run(['powershell','-NoProfile','-Command',"(Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\").CommandLine"],capture_output=True,text=True,creationflags=0x08000000).stdout
while True:
    hot=open(H,encoding='utf-8').read().splitlines() if os.path.exists(H) else []
    r=[x.strip() for x in open(F,encoding='utf-8').read().splitlines() if x.strip() and x.strip() not in hot] if os.path.exists(F) else []
    if r and r[0]=='KONEC': break
    if not r or bezi(): time.sleep(4); continue
    p=r[0].split()
    with open(K+'/logF3.txt','a') as f:
        f.write('\nSTART '+r[0]+'\n'); f.flush(); subprocess.run([B,'-b','--factory-startup','-P',K+'/scenky2.py','--','ven='+p[1],'jen='+p[0]]+p[2:],stdout=f,stderr=subprocess.STDOUT,creationflags=0x08000000); f.write('\nZKDONE '+r[0]+'\n')
    open(H,'a',encoding='utf-8').write(r[0]+'\n')
