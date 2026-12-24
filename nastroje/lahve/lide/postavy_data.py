# tvary (body, plochy, uv) postav pro vykreslení
import numpy as np; from telo import nacti
for a in ('Business_Male_04','Male_Adult_03','Male_Adult_21','Female_Adult_15'):
    d=nacti(a); np.savez_compressed(f'/home/claude/lahve/modely/lide/{a}.npz',F=np.concatenate(d['F']),n=np.array([len(f) for f in d['F']]),mi=np.array(d['mi']),uv=d['uv'].astype(np.float32),mat=np.array(d['mat']),nv=len(d['V']))
