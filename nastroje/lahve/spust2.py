# spouští Blender znovu, dokud není hotovo (Blender občas spadne, hotové snímky se přeskočí)
import subprocess,sys,os
B,K,log,*a=sys.argv[1:]
for n in range(20):
    od=os.path.getsize(log) if os.path.exists(log) else 0
    with open(log,'a') as f: subprocess.run([B,'-b','--factory-startup','-P',K+'/scenky2.py','--',*a]+(['pers=0'] if n%2 else []),stdout=f,stderr=subprocess.STDOUT,creationflags=0x08000000)
    with open(log,'rb') as f: f.seek(od); t=f.read()
    if b'KONEC' in t: break
open(log,'a').write('\nVSE HOTOVO pokus %d\n'%(n+1))
