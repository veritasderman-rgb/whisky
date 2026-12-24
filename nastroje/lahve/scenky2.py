# Nové scénky s modely ze Sketchfabu (CC BY, autoři v README): blender -b -P scenky2.py -- ven=n2 jen=teleport krok=1
import os,sys
K0=os.path.dirname(os.path.abspath(__file__)); ARG=[a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:] if '=' in a]; O2=dict(ARG)
_a=sys.argv[:]; sys.argv=[a if not a.startswith('jen=') else 'jen=nic' for a in sys.argv]; __file__=os.path.join(K0,'scenky.py'); exec(open(__file__,encoding='utf-8').read()); sys.argv=_a
JEN=O2.get('jen','').split(','); PROC=float(O2.get('proc',1)); import numpy as np
# ---- modely
class Model:
    def __init__(s,jm,vyska,pred=0,akce=None,f0=0,osa=2,bez=(),leva=False):
        p=set(bpy.data.objects); pa=set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=os.path.join(K0,'modely',jm+'.glb'),guess_original_bind_pose=False,bone_heuristic='BLENDER'); s.ob=[o for o in bpy.data.objects if o not in p]
        for o in s.ob[:]:
            if o.name.startswith('Icosphere') or any(b in o.name for b in bez): s.ob.remove(o); bpy.data.objects.remove(o)
        s.akce={}
        for a in [a for a in bpy.data.actions if a not in pa]:
            a.use_fake_user=True; sl={x.handle:x.identifier[2:] for x in a.slots}; L_=[]
            for cb in a.layers[0].strips[0].channelbags:
                o=next((x for x in s.ob if x.name==sl[cb.slot_handle]),None); g={}
                if o is None: continue
                for fc in cb.fcurves: g.setdefault(fc.data_path,[]).append(fc)
                L_.append((o,g))
            s.akce[a.name.split('|')[-1].split('.0')[0]]=(L_,a.frame_range[1])
        for o in s.ob:
            if o.animation_data: o.animation_data_clear()
            if o.type=='ARMATURE':
                for b in o.pose.bones: b.rotation_mode='QUATERNION'
                o.hide_render=True
        s.E=bpy.data.objects.new('E_'+jm,None); S.collection.objects.link(s.E)
        for o in s.ob:
            if o.parent is None: o.parent=s.E
        s.ms=[o for o in s.ob if o.type=='MESH']
        s.zakl=[(b,b.location.copy(),b.rotation_quaternion.copy(),b.scale.copy()) for o in s.ob if o.type=='ARMATURE' for b in o.pose.bones]
        if akce: s.poza(akce,f0)
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[]
        for o in s.ms: e=o.evaluated_get(dg); m=np.array(e.matrix_world); q=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',q); P.append(q.reshape(-1,3)@m[:3,:3].T+m[:3,3])
        P=np.concatenate(P); lo_,hi=P.min(0),P.max(0); k=vyska/(hi-lo_)[osa]; c=(lo_+hi)/2; s.N=Matrix.Rotation(pred,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation((-c[0],-c[1],-lo_[2])); s.k=k; s.skryj()
        for m in {x.material for o in s.ms for x in o.material_slots if x.material}: s.uprav(m)
        print('MODEL',jm,len(P),list(s.akce.items())[:0],[(n,round(v[1])) for n,v in s.akce.items()][:12],flush=True)
    def uprav(s,m): pass
    def skryj(s):
        for o in s.ms: o.hide_render=True; o.visible_camera=False
    def poza(s,a,f,b=None,g=0,w=0):
        def vz(a,f): return {(o.name,p):[c.evaluate(f) for c in sorted(cs,key=lambda c:c.array_index)] for o,g_ in s.akce[a][0] for p,cs in g_.items()}
        for q,l_,r_,m_ in s.zakl: q.location,q.rotation_quaternion,q.scale=l_,r_,m_
        A=vz(a,f); B=vz(b,g) if b and w>0 else {}
        for o,_ in s.akce[a][0]:
            for (n,p),x in A.items():
                if n!=o.name: continue
                y=B.get((n,p))
                if y:
                    if 'quat' in p and sum(i*j for i,j in zip(x,y))<0: y=[-i for i in y]
                    x=[i*(1-w)+j*w for i,j in zip(x,y)]
                if p.startswith('pose'): b_,pr=p[12:].split('"]'); t=o.pose.bones.get(b_); pr=pr[1:]
                else: t,pr=o,p
                if t is None or 'key_blocks' in p: continue
                if pr=='rotation_quaternion' and not p.startswith('pose'): t.rotation_mode='QUATERNION'
                try: setattr(t,pr,x)
                except Exception: pass
    def smycka(s,a,cas,fps=30): return (cas*fps)%s.akce[a][1]
    def ukaz(s,M):
        for o in s.ms: o.hide_render=False
        s.E.matrix_world=M@s.N; AKT.append(s)
def zbran(m,delka,jilec):
    '''meč do svislé polohy podle hlavní osy: jilec=True jílec v počátku a čepel nahoru, jinak hrot v počátku a jílec nahoře'''
    P=np.concatenate([np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]) for o in m.ms]); c=P.mean(0); w_,V=np.linalg.eigh(np.cov((P-c).T)); a=V[:,2]; s_=(P-c)@a; lo_,hi=s_.min(),s_.max(); sir=lambda u:(lambda q:np.ptp(q,axis=0).max() if len(q) else 0)(((P-c)@V[:,:2])[(s_>=lo_+(hi-lo_)*u)&(s_<=lo_+(hi-lo_)*(u+.22))]); hrot=sir(0)<sir(.78) # hrot tam, kde je meč užší
    if not hrot: a=-a; lo_,hi=-hi,-lo_
    za=Vector(-a if jilec else a); no=Vector(V[:,0]); q=Matrix((no.cross(za),no,za)).to_4x4(); k=delka/(hi-lo_); print('ZBRAN',hrot,round(sir(0),2),round(sir(.78),2),flush=True)
    return Matrix.Translation((0,0,k*hi-.14*delka if jilec else -k*lo_))@q@Matrix.Scale(k,4)@Matrix.Translation(-Vector(c))
AKT=[]
def T(x,y,z=0,rz=0,rx=0,ry=0): return Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y')
def rozpust(model,barva='#8fd0ff',sila=12,mer=9):
    """materiály se rozpadají šumem, na hraně žhnou; vrací funkci (0 = celé, 1 = pryč)"""
    uz=[]
    for m in {x.material for o in model.ms for x in o.material_slots if x.material}:
        t=m.node_tree; o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); z=o.inputs[0].links[0].from_socket; g=t.nodes.new('ShaderNodeNewGeometry'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=mer; n.inputs['Detail'].default_value=3; t.links.new(g.outputs['Position'],n.inputs['Vector'])
        def ma(op,a,b): q=t.nodes.new('ShaderNodeMath'); q.operation=op; [t.links.new(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b))]; return q
        pr=t.nodes.new('ShaderNodeValue'); uz.append(pr.outputs[0]); d=ma('SUBTRACT',n.outputs[0],pr.outputs[0]); kr=ma('GREATER_THAN',d.outputs[0],0); hr=ma('LESS_THAN',d.outputs[0],.035)
        e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(barva),1); e.inputs[1].default_value=sila; tr=t.nodes.new('ShaderNodeBsdfTransparent'); a=t.nodes.new('ShaderNodeMixShader'); b=t.nodes.new('ShaderNodeMixShader')
        t.links.new(hr.outputs[0],a.inputs[0]); t.links.new(z,a.inputs[1]); t.links.new(e.outputs[0],a.inputs[2]); t.links.new(kr.outputs[0],b.inputs[0]); t.links.new(tr.outputs[0],b.inputs[1]); t.links.new(a.outputs[0],b.inputs[2]); t.links.new(b.outputs[0],o.inputs[0])
    def nast(v):
        for u in uz: u.default_value=.22+.56*v if 0<v<1 else (-1 if v<=0 else 2)
    nast(0); return nast
# ---- světla scénky
SV={}
def svetlo(jm,loc,barva,en,r=.08):
    if jm not in SV: l=bpy.data.lights.new(jm,'POINT'); o=bpy.data.objects.new(jm,l); S.collection.objects.link(o); o.visible_camera=False; o.visible_glossy=False; o.visible_transmission=False; SV[jm]=o
    o=SV[jm]; o.hide_render=en<=.01; o.location=loc; o.data.energy=en; o.data.color=lin(barva); o.data.shadow_soft_size=r; return o
def zarivy(jm,barva,sum_=0,mer=3,koule_=False):
    """svítící objem (paprsek, plamen): vrací materiál a funkci síly; hustota mizí k okraji válce/kužele podle objektových souřadnic (poloměr 1, výška 0..1)"""
    m=bpy.data.materials.new(jm); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(barva),1); c=t.nodes.new('ShaderNodeTexCoord'); s_=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Object'],s_.inputs[0])
    def ma(op,a,b=0.,c_=0.): q=t.nodes.new('ShaderNodeMath'); q.operation=op; [t.links.new(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b,c_))]; return q.outputs[0]
    r2=ma('ADD',ma('MULTIPLY',s_.outputs[0],s_.outputs[0]),ma('MULTIPLY',s_.outputs[1],s_.outputs[1])); hu=ma('POWER',ma('MAXIMUM',ma('SUBTRACT',1,r2),0),1.6); z=s_.outputs[2]
    if koule_: r2=ma('ADD',r2,ma('MULTIPLY',z,z)); hu=ma('POWER',ma('MAXIMUM',ma('SUBTRACT',1,r2),0),2.4)
    ko=1 if koule_ else ma('MULTIPLY',ma('MINIMUM',ma('MULTIPLY',z,14),1),ma('POWER',ma('MAXIMUM',ma('SUBTRACT',1,z),0),.9)); v=ma('MULTIPLY',hu,ko)
    if sum_:
        n=t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=mer; n.inputs['Detail'].default_value=3; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.35); t.links.new(c.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs['Vector']); v=ma('MULTIPLY',v,ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',n.outputs[0],.5-.5*(1-sum_)*.6),0),4))
    si=t.nodes.new('ShaderNodeMath'); si.operation='MULTIPLY'; t.links.new(v,si.inputs[0]); t.links.new(si.outputs[0],e.inputs[1]); t.links.new(e.outputs[0],o.inputs['Volume']); m.cycles.volume_step_rate=.6 if hasattr(m.cycles,'volume_step_rate') else 1
    def nast(sila,cas=0,posun=0):
        si.inputs[1].default_value=sila
        if sum_: n.inputs['W'].default_value=cas; mp.inputs['Location'].default_value=(0,0,posun)
    return m,nast
def valec_(m,loc,r0,r1,h,rot=None):
    """komolý kužel, vnitřní souřadnice poloměr 1 a výška 0..1"""
    n=40; v=[(math.cos(a*2*math.pi/n)*q,math.sin(a*2*math.pi/n)*q,z) for z,q in ((0,1.),(1,r1/r0)) for a in range(n)]; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))]
    o=plocha_(v,f,m); o.matrix_world=(Matrix.Translation(loc)@(rot or Matrix())@Matrix.Diagonal((r0,r0,h,1))); MEK.append(o); return o
MEK=[]
def mek(o): MEK.append(o); return o
def jiskry_(t,n,zdroj,m,r=.012,seed=1,ziv=1.2,g=-1.2,od=0,do=99,v=(1,1,1.6)):
    rn=random.Random(seed)
    for i in range(n):
        z=od+(do-od)*i/n; s_=t-z
        a,b,c,q,p=[rn.uniform(-1,1) for _ in range(5)]
        if 0<s_<ziv: x,y,zz=zdroj(z); k=(1-s_/ziv); mek(koule((x+a*v[0]*s_+.05*math.sin(s_*9+i),y+b*v[1]*s_,max(.012,zz+(1.1+c)*.5*v[2]*s_+.5*g*s_*s_)),r*(.5+.5*abs(q))*k**.5,m))
# ---- vykreslení: celá scéna s objekty (N) + maska pevných objektů (M); rozdíl proti prázdné scéně (O) se skládá až potom
def _cam(vse):
    for o in SCENA: o.visible_camera=vse and not (o in (K1,K2,K3) or o.name.startswith(('k1','k2','k3','k4')) or o.get('necam'))
SCENA=[o for o in bpy.data.objects if o.type in ('MESH','CURVE')]
def ulozw(exr,ven,alfa=False):
    im=bpy.data.images.load(exr); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a=a.reshape(-1,4)
    if alfa: a[:,:3]=a[:,3:4]
    else: x=np.maximum(a[:,:3],0); a[:,:3]=(x/(1+x))**(1/2.2)
    a[:,3]=1; r=bpy.data.images.new('o',w,h,alpha=False); r.colorspace_settings.name='sRGB'; r.pixels.foreach_set(a.ravel()); r.file_format='WEBP'; r.filepath_raw=ven; r.save(quality=60 if alfa else 96); bpy.data.images.remove(r)
def klipN(jm,delka,v,proc,fn,spp=56,maska=True):
    spp=max(4,int(spp*float(O2.get('sppk',1)))); sl=os.path.join(VEN,jm); os.makedirs(sl,exist_ok=True); N=int(delka*FPS); S.render.resolution_percentage=int(proc*PROC); t0=time.time(); sviti(SVETLO)
    for l in SK['f1']+SK['f2']+SK['f3']:
        if l.type=='LIGHT' and not l.get('p'): l['p']=l.data.energy; l.data.energy*=.47
    vyrez(v); st=bpy.data.objects['stul']; st.is_shadow_catcher=False
    for o in POPREDI: o.visible_shadow=o.visible_diffuse=not o.name.startswith(('k1','k2','k3')) and o not in (K1,K2,K3)
    sc=spp; exr=os.path.join(sl,'x.exr')
    if not os.path.exists(sl+'/O.webp'):
        for o in PEV: o.hide_render=True
        _cam(True); S.render.film_transparent=False; C.samples=spp*3; S.render.filepath=exr; bpy.ops.render.render(write_still=True); ulozw(exr,sl+'/O.webp')
    for o in PEV: o.hide_render=False
    cas=[float(x) for x in O2['cas'].split(',')] if 'cas' in O2 else None
    for i in ([int(c*FPS) for c in cas] if cas else range(0,N,KROK)):
        if os.path.exists(f'{sl}/{i:04d}_n.webp') and (not maska or os.path.exists(f'{sl}/{i:04d}_m.webp')): continue
        try: fn(i/FPS)
        except Exception: print('CHYBA',jm,i,traceback.format_exc()[-900:],flush=True); raise SystemExit
        for o in MEK: # svítící objemy nestíní
            if o.data.materials and o.data.materials[0] and o.data.materials[0].use_nodes and any(n.type=='OUTPUT_MATERIAL' and n.inputs['Volume'].is_linked for n in o.data.materials[0].node_tree.nodes): o.visible_shadow=False
        pev=[o for m in AKT for o in m.ms]+[o for o in TMP if o not in MEK]+PEV; bpy.context.view_layer.update()
        _cam(True); S.render.film_transparent=False; C.samples=spp
        for o in pev+MEK: o.visible_camera=True
        S.render.filepath=exr; bpy.ops.render.render(write_still=True); ulozw(exr,f'{sl}/{i:04d}_n.webp')
        if maska:
            _cam(False); S.render.film_transparent=True; C.samples=12
            for o in POPREDI:
                if o.type in ('MESH','CURVE') and not (o in (K1,K2,K3) or o.name.startswith(('k1','k2','k3','k4'))): o.visible_camera=True; o.is_holdout=True
            st.visible_camera=True; st.is_holdout=True
            for o in MEK: o.visible_camera=False
            bpy.ops.render.render(write_still=True); ulozw(exr,f'{sl}/{i:04d}_m.webp',True); st.is_holdout=False
            for o in POPREDI:
                if o.type in ('MESH','CURVE'): o.is_holdout=False
        for m in AKT: m.skryj()
        AKT.clear(); MEK.clear(); uklid()
        for o in SV.values(): o.hide_render=True
    S.render.film_transparent=True; print('HOTOVO',jm,N,round(time.time()-t0,1),flush=True)
PEV=[]
def ch(n): return n in JEN
exec(open(os.path.join(K0,O2.get('sc') or next((v for k,v in {'andel2':'sceny4.py','lektvar':'sceny4.py','skok':'sceny4.py','trpaslik':'sceny3.py','lochneska2':'sceny3.py',**dict.fromkeys(('postava','postava_zpet','dudak','pruvod','pani'),'sceny6.py'),**dict.fromkeys(('silvestr','vlacek','lod','fenix','sachy','kostlivec','kotlik','ovce','golem','velikonoce','carodejnice','leto','podzim','halloween'),'sceny5.py')}.items() if k in JEN),'sceny2.py')),encoding='utf-8').read())
print('KONEC',flush=True)
