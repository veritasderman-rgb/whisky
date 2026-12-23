import sys,numpy as np
from PIL import Image
def lo(p): a=np.asarray(Image.open(p).convert('RGB'),np.float32)/255; a=np.minimum(a**2.2,.985); return a/(1-a)
def aces(x): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def ton(x): return (np.clip(aces(x),0,1)**(1/2.2)*255).astype('uint8')
if __name__=='__main__':
    d,o=sys.argv[1:3]; N=['zaklad','ohen','pozadi','s1','s2','s3','s4']; X={n:lo(f'{d}/{n}.webp') for n in N}
    for n in N: print(n,X[n].mean().round(4),np.percentile(X[n],99).round(3))
    s=X['zaklad']+X['ohen']+X['pozadi']+.7*X['s1']+.5*X['s4']; Image.fromarray(ton(s)).save(o)
    t=[Image.fromarray(ton(X[n])).resize((600,270)) for n in N]; m=Image.new('RGB',(1800,810)); [m.paste(i,(k%3*600,k//3*270)) for k,i in enumerate(t)]; m.save(o.replace('.','_v.'))
