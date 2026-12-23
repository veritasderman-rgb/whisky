# blender -b --factory-startup -P render.py -- [id ...]   Lahve pro whisky portál: každé světlo zvlášť, míchá se až v prohlížeči.
import bpy, sys, os, json, math, time, numpy as np
from mathutils import Vector
K=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,K)
from spec import TV,L
D={d['id']:d for d in json.load(open(os.path.join(K,'etikety.json'),encoding='utf-8'))}
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
opt={a.split('=')[0]:a.split('=')[1] for a in arg if '=' in a}; ids=[a for a in arg if '=' not in a] or list(L)
W,H=2400,1080; SC=float(opt.get('sc',1)); SPP=int(opt.get('spp',160)); VEN=os.path.join(K,opt.get('ven','ven')); os.makedirs(VEN,exist_ok=True)
SV=['zaklad','ohen','pozadi','s1','s2','s3','s4']
if 'sv' in opt: SV=opt['sv'].split(',')
XL,XG,YG=-1.25,-.02,-.30

bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; col=S.collection
S.render.engine='CYCLES'; C=S.cycles
p=bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX','CUDA'):
    try:
        p.compute_device_type=typ; p.get_devices()
        for d in p.devices: d.use=(d.type==typ)
        if any(d.use for d in p.devices): C.device='GPU'; break
    except Exception as e: print(typ,e)
print('ZARIZENI',C.device,p.compute_device_type)
C.samples=SPP; C.use_adaptive_sampling=True; C.adaptive_threshold=.012; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'
try: C.denoising_use_gpu=True
except: pass
C.max_bounces=24; C.transmission_bounces=20; C.glossy_bounces=8; C.transparent_max_bounces=16; C.volume_bounces=0
C.caustics_reflective=False; C.caustics_refractive=True; C.blur_glossy=.6; C.sample_clamp_indirect=5; C.sample_clamp_direct=0
S.render.resolution_x=int(W*SC); S.render.resolution_y=int(H*SC); S.render.use_persistent_data=True
S.view_settings.view_transform='Raw' if 'Raw' in [v.identifier for v in S.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='32'

lin=lambda h:tuple(((v/12.92) if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2],16)/255 for i in (1,3,5)))
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); return m,t,o
def bsdf(n,**k):
    m,t,o=mat(n); b=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0],o.inputs[0])
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,t,b
def absorb(t,o,T,d):
    s=[-math.log(max(1e-4,x))/d for x in T]; r=max(s); v=t.nodes.new('ShaderNodeVolumeAbsorption'); v.inputs['Color'].default_value=(*[1-x/r for x in s],1); v.inputs['Density'].default_value=r; t.links.new(v.outputs[0],o.inputs['Volume'])
def sklo(n,ior,T=None,d=1,rough=0):
    m,t,o=mat(n); b=t.nodes.new('ShaderNodeBsdfGlass'); b.inputs['IOR'].default_value=ior; b.inputs['Roughness'].default_value=rough; t.links.new(b.outputs[0],o.inputs[0])
    if T: absorb(t,o,T,d)
    return m

def mesh(n,v,f,m,smooth=True,uv=None,c=None):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv:
        u=me.uv_layers.new(name='UV'); 
        for l in me.loops: u.data[l.index].uv=uv[l.vertex_index]
    ob=bpy.data.objects.new(n,me); col.objects.link(ob); me.materials.append(m); return ob

def prurez(sec,th,k):   # poloměr průřezu pro úhel, k = jak moc je hranatý
    if sec=='round' or k<=0: return 1
    if sec=='sq':
        n=2+5.5*k; return (abs(math.cos(th))**n+abs(math.sin(th))**n)**(-1/n)
    s=sum(max(0,math.cos(th-a))**11 for a in (-math.pi/2,math.pi/6,5*math.pi/6)); r=.86*s**(-1/11); return 1+(min(r,1.22)-1)*k
hl=lambda t:0 if t<0 else 1 if t>1 else t*t*(3-2*t)
def kk(q,z): return 1-hl((z-q['z1']*.985)/(q['z2']-q['z1'])/.9)
NT=160
def plast(q,prof,cap0=True,cap1=True,dr=0):
    v=[];f=[]
    for r,z in prof:
        for i in range(NT):
            th=2*math.pi*i/NT; k=kk(q,z); s=r*prurez(q['sec'],th,k); dy=1+(q['dy']-1)*k; v.append((s*math.cos(th),s*math.sin(th)*dy,z))
    for j in range(len(prof)-1):
        for i in range(NT): a=j*NT+i;b=j*NT+(i+1)%NT; f.append((a,b,b+NT,a+NT))
    if cap0: f.append(tuple(range(NT-1,-1,-1)))
    if cap1: n=(len(prof)-1)*NT; f.append(tuple(range(n,n+NT)))
    return v,f
def bez(P,n):
    return [tuple((1-t)**3*P[0][i]+3*(1-t)**2*t*P[1][i]+3*(1-t)*t*t*P[2][i]+t**3*P[3][i] for i in (0,1)) for t in (j/n for j in range(1,n+1))]
def obrys(q):
    R,Rb,z1,z2,rn,z3=(q[k] for k in ('R','Rb','z1','z2','rn','z3')); h=z2-z1; e=.045; o=[]
    for j in range(9): a=-math.pi/2+j/8*math.pi/2; o.append((Rb-e+e*math.cos(a),e+e*math.sin(a)))
    n=26
    for j in range(1,n+1): t=j/n; o.append((Rb+(R-Rb)*t,e+(z1-e)*t))
    o+=bez(((R,z1),(R,z1+q['a']*h),(rn,z2-q['b']*h),(rn,z2)),34)
    for j in range(1,21): t=j/20; o.append((rn+q['boule']*math.sin(math.pi*min(1,t*1.15))**2*(t<.87),z2+(z3-z2)*t))
    return o
def zaves(v): return v
def lahev(q,barva,tint):
    ob=[]; o=obrys(q); w=.036; dn=q['dno']; z3=q['z3']
    lem=[(q['rn']+.004,z3),(q['rn']+.026,z3+.012),(q['rn']+.03,z3+.04),(q['rn']+.026,z3+.085),(q['rn']+.008,z3+.1),(q['rn']-.03,z3+.1)]
    vni=[(max(.004,r-w-(.02 if r<q['rn']+.03 else 0)*0),z) for r,z in o if z>dn+.09]
    r0=vni[0][0]; dno=[(r0*.12,dn+.045),(r0*.45,dn+.032),(r0*.72,dn+.006),(r0*.88,dn+.004),(r0*.965,dn+.035)]
    dut=dno+vni
    spod=[(q['Rb']*.1,.05),(q['Rb']*.5,.042),(q['Rb']*.78,.012),(q['Rb']-.045-.01,.001)]
    prof=spod+o[1:]+lem+[(q['rn']-w,z3+.09)]+dut[::-1]
    v,f=plast(q,prof); sk={'ciré':((.985,.99,.982),.1),'zelené':((.10,.30,.13),.075),'olivové':((.20,.25,.08),.075),'hnědé':((.30,.13,.035),.075)}[barva]
    ob.append(mesh('sklo',v,f,sklo('sklo',1.5,*sk)))
    hlad=q['z1']+(q['z2']-q['z1'])*.62
    liq=[(r+.0035,z-(.0035 if j<3 else 0)) for j,(r,z) in enumerate(dut) if z<hlad]; rh=np.interp(hlad,[z for r,z in vni],[r for r,z in vni]); liq+=[(rh+.004,hlad+.006),(rh-.012,hlad)]
    v,f=plast(q,liq); T=[min(.93,x**.86*k) for x,k in zip(lin(tint),(1.2,1.0,.7))]
    ob.append(mesh('whisky',v,f,sklo('whisky',1.36,T,.62)))
    return ob,hlad
def uzaver(q,typ,barva,akc):
    ob=[]; z3=q['z3']; rn=q['rn']; zz=[]
    Q=dict(q,sec='round',dy=1)
    def rot(n,pr,m): v,f=plast(Q,pr); x=mesh(n,v,f,m); ob.append(x); return x
    def zaobl(r,z0,z1,e=.018): return [(r-e,z0),(r-e*.3,z0+e*.3),(r,z0+e),(r,z1-e),(r-e*.3,z1-e*.3),(r-e,z1),(.004,z1)]
    zlato,_,_=bsdf('kov',Base_Color=(*lin('#c9a15a'),1),Metallic=1,Roughness=.24)
    b=(*lin(barva),1); T=z3+.1
    if typ=='kapsle':
        m,t,s=bsdf('folie',Base_Color=b,Metallic=.55,Roughness=.36,Coat_Weight=.5,Coat_Roughness=.2)
        n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],s.inputs['Normal'])
        z0=q['z2']+(z3-q['z2'])*.18; rm=rn+q['boule']+.008
        rot('kapsle',[(rm-.004,z0),(rm+.002,z0+.004),(rm,z3-.03),(rn+.034,z3+.01),(rn+.038,z3+.05),(rn+.036,T+.03),(rn+.02,T+.055),(.004,T+.057)],m)
        for z in (z0+.04,z0+.058): rot('prouzek',[(rm-.01,z),(rm+.0045,z),(rm+.0045,z+.008),(rm-.01,z+.008)],zlato)
    elif typ=='sroub':
        m,t,s=bsdf('vicko',Base_Color=b,Metallic=.7,Roughness=.3,Coat_Weight=.6,Coat_Roughness=.15)
        z0=z3-.24; r=rn+.036
        rot('vicko',[(rn+.004,z0)]+zaobl(r,z0,T+.03,.014),m); rot('prouzek',[(r-.01,z0+.07),(r+.003,z0+.07),(r+.003,z0+.082),(r-.01,z0+.082)],zlato)
    else:
        kr,t,s=bsdf('korek',Base_Color=(*lin('#b98a58'),1),Roughness=.85); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=30; r_=t.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].color=(*lin('#7d5530'),1); r_.color_ramp.elements[1].color=(*lin('#d0a673'),1); r_.color_ramp.elements[0].position=.35; r_.color_ramp.elements[1].position=.6; t.links.new(n.outputs[0],r_.inputs[0]); t.links.new(r_.outputs[0],s.inputs['Base Color'])
        rot('korek',[(rn-.045,z3-.22),(rn-.0355,z3-.21),(rn-.0355,T),(.004,T)],kr)
        m,t,s=bsdf('hlava',Base_Color=b,Roughness=.34,Coat_Weight=.55,Coat_Roughness=.12)
        rot('hlava',[(.01,T)]+zaobl(rn+.055,T+.002,T+.21,.026),m); rot('prouzek',[(rn+.03,T+.03),(rn+.058,T+.03),(rn+.058,T+.05),(rn+.03,T+.05)],zlato)
    return ob
def etiketa(q,id):
    zs=q['z1']; R=q['R']; ah=1440/1200
    dost=zs-.16; h=min(dost*.80,1.06); s=h/ah; mx=(R*1.62 if q['sec']=='sq' else R*(1.7 if q['sec']=='tri' else 2.1))
    if s>mx: s=mx; h=s*ah
    zc=.10+dost*.5; zc=min(zc,zs-h/2-.03); nu,nv=70,30; v=[];uv=[];f=[]
    # délka oblouku podél průřezu
    ths=np.linspace(-math.pi/2-1.5,-math.pi/2+1.5,1201); Rz=np.interp(zc,[0,zs],[q['Rb'],R]); P=np.array([[Rz*prurez(q['sec'],t,1)*math.cos(t),Rz*prurez(q['sec'],t,1)*math.sin(t)*q['dy']] for t in ths]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; d-=d[600]
    for j in range(nv+1):
        z=zc-h/2+h*j/nv; Rj=np.interp(z,[0,zs],[q['Rb'],R])+.0045
        for i in range(nu+1):
            th=np.interp(-s/2+s*i/nu,d,ths); r=Rj*prurez(q['sec'],th,1); v.append((r*math.cos(th),r*math.sin(th)*q['dy'],z)); uv.append((i/nu,j/nv))
    for j in range(nv):
        for i in range(nu): a=j*(nu+1)+i; f.append((a,a+1,a+nu+2,a+nu+1))
    m,t,o=mat('etiketa'); N=t.nodes; b=N.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.62
    im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.join(K,'et',id+'.webp')); fo=N.new('ShaderNodeTexImage'); fo.image=bpy.data.images.load(os.path.join(K,'et',id+'_f.webp')); fo.image.colorspace_settings.name='Non-Color'
    t.links.new(im.outputs[0],b.inputs['Base Color']); t.links.new(fo.outputs[0],b.inputs['Metallic'])
    ro=N.new('ShaderNodeMapRange'); ro.inputs['To Min'].default_value=.62; ro.inputs['To Max'].default_value=.27; t.links.new(fo.outputs[0],ro.inputs[0]); t.links.new(ro.outputs[0],b.inputs['Roughness'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.004; t.links.new(fo.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    tr=N.new('ShaderNodeBsdfTransparent'); mx_=N.new('ShaderNodeMixShader'); zad=N.new('ShaderNodeBsdfDiffuse'); zad.inputs[0].default_value=(.30,.2,.11,1); ge=N.new('ShaderNodeNewGeometry'); m2=N.new('ShaderNodeMixShader')
    t.links.new(ge.outputs['Backfacing'],m2.inputs[0]); t.links.new(b.outputs[0],m2.inputs[1]); t.links.new(zad.outputs[0],m2.inputs[2]); t.links.new(im.outputs[1],mx_.inputs[0]); t.links.new(tr.outputs[0],mx_.inputs[1]); t.links.new(m2.outputs[0],mx_.inputs[2]); t.links.new(mx_.outputs[0],o.inputs[0])
    return mesh('etiketa',v,f,m,uv=uv)
def sklenka(tint):
    ven=[(.24,0),(.262,.008),(.268,.022),(.255,.04),(.16,.085),(.095,.135),(.075,.19),(.082,.235),(.13,.275),(.21,.33),(.285,.42),(.328,.53),(.337,.63),(.318,.76),(.285,.89),(.255,1.02),(.236,1.14),(.232,1.22),(.238,1.28)]
    pts=[Vector((r,z)) for r,z in ven]
    def cr(P,n=7):
        o=[]
        for i in range(len(P)-1):
            a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for j in range(n): t=j/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        return o+[P[-1]]
    o=[(p.x,p.y) for p in cr(pts)]; w=.014
    vn=[(r-w,z) for r,z in o if z>.40]; dno=[(.01,.318),(.08,.322),(.15,.342),(.205,.372)]; dut=dno+vn[:-1]
    Q=dict(TV['klasik']); 
    v,f=plast(Q,[(.02,.012),(.2,.006)]+o+[(.236,1.288),(.228,1.288)]+dut[::-1]); a=mesh('sklenka',v,f,sklo('sklenka',1.5))
    hl_=.66; li=[(r+.002,z-(.002 if j<4 else 0)) for j,(r,z) in enumerate(dut) if z<hl_]; rr=np.interp(hl_,[z for r,z in vn],[r for r,z in vn]); li+=[(rr+.0025,hl_+.006),(rr-.012,hl_)]
    T=[min(.95,x**.7*k) for x,k in zip(lin(tint),(1.2,1.0,.75))]; v,f=plast(Q,li); b=mesh('dram',v,f,sklo('dram',1.36,T,.55))
    for x in (a,b): x.location=(XG,YG,0)
    return a,b

# ---- scéna
def drevo():
    m,t,b=bsdf('drevo',Roughness=.3,Coat_Weight=.35,Coat_Roughness=.12); N=t.nodes
    co=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,5.5,5.5); t.links.new(co.outputs['Object'],mp.inputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=9; n.inputs['Distortion'].default_value=.7; t.links.new(mp.outputs[0],n.inputs[0])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(*lin('#1a0d08'),1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(*lin('#5a3019'),1); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    rr=N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=.24; rr.inputs['To Max'].default_value=.44; t.links.new(n.outputs[0],rr.inputs[0]); t.links.new(rr.outputs[0],b.inputs['Roughness'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.02; t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal']); return m
mesh('stul',[(-14,-6,0),(14,-6,0),(14,4.5,0),(-14,4.5,0)],[(0,1,2,3)],drevo(),False)
zed,_,_=bsdf('zed',Base_Color=(*lin('#33221a'),1),Roughness=.9); mesh('zed',[(-22,24,-9),(22,24,-9),(22,24,14),(-22,24,14)],[(0,1,2,3)],zed,False)
SK={k:[] for k in ('zaklad','ohen','pozadi','s1','s2','s3','s4')}
def plocha(sk,n,loc,cil,sx,sy,en,barva,kam=False,spread=math.pi):
    l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=en; l.color=lin(barva); l.spread=spread; o=bpy.data.objects.new(n,l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(cil)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=kam; SK[sk].append(o); return o
CIL=(-.7,0,1.2)
k=plocha('zaklad','mekke',(2.6,-6.5,5.2),CIL,3.2,3.2,300,'#ffe3bd')
k=plocha('zaklad','shora',(-1,1.2,6.5),(-.8,.2,0),3.5,1.6,150,'#ffcf96')
def karta(n,sila):   # měkká světelná karta za lahví, vidí ji jen lom ve skle
    m,t,o=mat(n); N=t.nodes; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,1); g=N.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='EASE'; r.color_ramp.elements[0].color=(0,0,0,1); r.color_ramp.elements[1].color=(*lin('#ffcf94'),1); r.color_ramp.elements[1].position=.85
    e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=sila; t.links.new(tc.outputs['UV'],mp.inputs[0]); t.links.new(mp.outputs[0],g.inputs[0]); t.links.new(g.outputs['Fac'],r.inputs[0]); t.links.new(r.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0])
    x=mesh(n,[(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)],[(0,1,2,3)],m,False,uv=[(0,0),(1,0),(1,1),(0,1)]); x.visible_camera=x.visible_glossy=x.visible_diffuse=x.visible_shadow=False; SK['zaklad'].append(x); return x
z=karta('prosvit',3.4); z2=karta('prosvit2',2.6)
plocha('ohen','krb',(-6.5,2.5,1.6),(-1,0,1.0),2.2,2.6,520,'#ff7a26'); plocha('ohen','krb2',(-5,-2.5,.9),(-1,0,.9),1.6,1.2,70,'#ff8a3a')
for i,(x,y) in enumerate(((-5.4,-2.6),(-3.9,-4.9),(1.3,-5.4),(3.6,-3.2))): plocha(f's{i+1}',f'pruh{i}',(x,y,2.5),(-.8,0,1.4),.42,4.6,185,'#fff1dc')
import random; rnd=random.Random(7)
def zar(b,s):
    m,t,o=mat('zar'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(b),1); e.inputs[1].default_value=s; t.links.new(e.outputs[0],o.inputs[0]); return m
bm=bpy.data.meshes.new('kul'); import bmesh; x=bmesh.new(); bmesh.ops.create_icosphere(x,subdivisions=2,radius=1); x.to_mesh(bm); x.free()
for i in range(34):
    px=rnd.uniform(-13,13); 
    prav=max(0,min(1,(px-1.5)/5)); 
    if rnd.random()<prav*.75: continue
    me=bm.copy(); me.materials.append(zar(rnd.choice(['#ff8c32','#ffa348','#ff7a2a','#ffb35c']),rnd.uniform(1.2,5)*(1-.8*prav))); o=bpy.data.objects.new('svetylko',me); col.objects.link(o); o.location=(px,rnd.uniform(16,23),rnd.choice([.6,2.1,3.6,5.1])+rnd.uniform(-.35,.5)); o.scale=(rnd.uniform(.05,.13),)*3; SK['pozadi'].append(o)
a=plocha('pozadi','zadni zar',(-7,17,5),(-5,24,2),5,3,420,'#ffa05a'); 
def lahvicka(x,y,z0,h,w,b,s):
    m,t,o=mat('zl'); N=t.nodes; e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(b),1); g=N.new('ShaderNodeLayerWeight'); g.inputs[0].default_value=.35; rr=N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=s; rr.inputs['To Max'].default_value=s*.1; t.links.new(g.outputs['Facing'],rr.inputs[0]); t.links.new(rr.outputs[0],e.inputs[1]); t.links.new(e.outputs[0],o.inputs[0])
    v,f=plast(dict(TV['klasik'],z1=9,z2=10),[(w,0),(w,h*.62),(w*.35,h*.78),(w*.33,h)]); a=mesh('zl',v,f,m); a.location=(x,y,z0); SK['pozadi'].append(a)
pol,_,_=bsdf('police',Base_Color=(*lin('#4a2a18'),1),Roughness=.5)
for pz in (-.2,2.55,5.3):
    mesh('police',[(-18,19,pz),(5,19,pz),(5,22,pz),(-18,22,pz),(-18,19,pz-.16),(5,19,pz-.16),(5,22,pz-.16),(-18,22,pz-.16)],[(0,1,2,3),(0,4,5,1),(4,7,6,5),(1,5,6,2)],pol,False)
    x=-14
    while x<4.6:
        w=rnd.uniform(.26,.42); x+=w*2+rnd.uniform(.03,.35)
        if rnd.random()<.13: x+=.6; continue
        ut=max(.12,min(1,(6-x)/7)); lahvicka(x,rnd.uniform(19.6,20.6),pz,rnd.uniform(1.7,2.3),w,rnd.choice(['#c8761e','#a8500f','#d89030','#7a3410','#3c4a22','#c4781a','#5a2410']),rnd.uniform(.05,.42)*ut)
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; S.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
cam=bpy.data.cameras.new('k'); co=bpy.data.objects.new('k',cam); col.objects.link(co); S.camera=co; cam.sensor_width=36; cam.lens=85; co.location=(0,-19.2,2.7); mi=Vector((0,0,1.42)); co.rotation_euler=(mi-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.use_dof=True; cam.dof.focus_distance=(Vector((0,-.36,1.2))-co.location).length; cam.dof.aperture_fstop=.17

def zakoduj(exr,ven,q=88):
    im=bpy.data.images.load(exr); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); bpy.data.images.remove(im)
    x=np.maximum(a[...,:3],0)*float(opt.get('zes',1)); a[...,:3]=(x/(1+x))**(1/2.2); a[...,3]=1
    o=bpy.data.images.new('o',w,h,alpha=False); o.colorspace_settings.name='sRGB'; o.pixels.foreach_set(a.ravel()); o.file_format='WEBP'; o.filepath_raw=ven; o.save(quality=q); bpy.data.images.remove(o); os.remove(exr)
def render(ven,sk,vyrez=None):
    for n,os_ in SK.items():
        for o in os_: o.hide_render=(n!=sk)
    S.render.use_border=bool(vyrez); S.render.use_crop_to_border=bool(vyrez)
    if vyrez: S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=vyrez
    S.render.filepath=ven+'.exr'; bpy.ops.render.render(write_still=True); zakoduj(ven+'.exr',ven+'.webp')
VYREZ=(1050/2400,1340/2400,40/1080,560/1080)
for id in ids:
    t0=time.time(); tv,sk,uz,bu=L[id]; q=dict(TV[tv]); d=D[id]; slozka=os.path.join(VEN,id); os.makedirs(slozka,exist_ok=True)
    if os.path.exists(os.path.join(slozka,'hotovo')) and 'znovu' not in opt: continue
    ob,hlad=lahev(q,sk,d['tint']); ob+=uzaver(q,uz,bu,d['p'][2]); ob.append(etiketa(q,id))
    m=float(opt.get('mer',1)); m=1.18 if q['z3']<2.2 else min(1,3.02/(q['z3']+(.31 if uz=='korek' else .157)))
    for o in ob: o.location=(XL,0,.001); o.scale=(m,)*3
    z.location=(XL,1.5,hlad*.5*m); z.scale=(q['R']*2.9*m,1,hlad*1.25*m); z2.location=(XG,1.2,.40); z2.scale=(.8,1,.46)
    gs=list(sklenka(d['tint']))
    for sv in SV: render(os.path.join(slozka,sv),sv)
    if 'bezprazdne' not in opt:
        gs[1].hide_render=True; z2.location.z=-9
        for sv in SV: render(os.path.join(slozka,'p_'+sv),sv,VYREZ)
    if opt.get('blend'): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K,opt['blend']))
    open(os.path.join(slozka,'hotovo'),'w').write(str(time.time()-t0))
    for o in ob+gs: bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
    for c_ in (bpy.data.meshes,bpy.data.materials,bpy.data.images):
        for x in list(c_):
            if x.users==0: c_.remove(x)
    print('HOTOVO',id,round(time.time()-t0,1),flush=True)
