# spouští Blender znovu, dokud není hotovo (Blender občas spadne, hotové snímky se přeskočí)
import subprocess,sys,time
B,K,log,*a=sys.argv[1:]
for n in range(12):
    with open(log,'a') as f: subprocess.run([B,'-b','--factory-startup','-P',K+'/scenky.py','--',*a]+(['pers=0'] if n%2 else []),stdout=f,stderr=subprocess.STDOUT,creationflags=0x08000000)
    if 'KONEC' in open(log,errors='ignore').read().rsplit('ZARIZENI',1)[-1]: break
open(log,'a').write('\nVSE HOTOVO pokus %d\n'%(n+1))
