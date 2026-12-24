# Zátiší do pozadí podle Josefova baru: blender -b --factory-startup -P zatisi.py -- [sc= spp= ven=]
import os
K=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(K,'render.py'),encoding='utf-8').read()
exec(src[:src.index('# ---- scéna')]); exec(src[src.index('def drevo():'):src.index("mesh('stul'")]); exec(src[src.index('def zakoduj('):src.index('VYREZ=')])
W,H=2048,1152; S.render.resolution_x=int(W*SC); S.render.resolution_y=int(H*SC)
import random; rnd=random.Random(11)
SK={k:[] for k in ('lampy','zaklad','f1','f2','f3','maska','a1','a2','a3','a4','a5')}
def plocha(sk,loc,cil,sx,sy,en,barva):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=en; l.color=lin(barva); o=bpy.data.objects.new('l',l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(cil)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_transmission=not sk.startswith('f'); SK[sk].append(o); return o
def bod(sk,loc,en,barva,r=.15):
    l=bpy.data.lights.new('b','POINT'); l.energy=en; l.color=lin(barva); l.shadow_soft_size=r; o=bpy.data.objects.new('b',l); col.objects.link(o); o.location=loc; o.visible_camera=False; SK[sk].append(o); return o
def emise(b,s):
    m,t,o=mat('em'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(b),1); e.inputs[1].default_value=s; t.links.new(e.outputs[0],o.inputs[0]); return m
def kvadr(n,a,b,m,bev=.0):
    (x0,y0,z0),(x1,y1,z1)=a,b; v=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    o=mesh(n,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False)
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=3
    return o
def trubka(body,r,m,n=20):
    c=bpy.data.curves.new('tr','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; s=c.splines.new('POLY'); P=[Vector(p) for p in body]; Q=[P[0]]
    for a,b,d in zip(P,P[1:],P[2:]): # zaoblené koleno
        k=.28; u=b+(a-b).normalized()*k; v=b+(d-b).normalized()*k
        for i in range(9): t=i/8; Q.append(u*(1-t)**2+b*2*t*(1-t)+v*t*t)
    Q.append(P[-1]); s.points.add(len(Q)-1)
    for p,q in zip(s.points,Q): p.co=(*q,1)
    o=bpy.data.objects.new('tr',c); col.objects.link(o); c.materials.append(m); return o
def rotace(pr,m,loc=(0,0,0),osa=None):
    v,f=plast(dict(TV['klasik'],sec='round',dy=1,z1=90,z2=91),pr); o=mesh('r',v,f,m); o.location=loc
    if osa: o.rotation_euler=osa
    return o

YS=12.0 # stěna
# --- stěna, stůl
zel,t,b=bsdf('zelena',Base_Color=(*lin('#33472f'),1),Roughness=.72); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=8; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
mesh('stena',[(-20,YS,-8),(20,YS,-8),(20,YS,14),(-20,YS,14)],[(0,1,2,3)],zel,False)
ST=drevo(); ST.node_tree.nodes
for nd in ST.node_tree.nodes:
    if nd.type=='VALTORGB': nd.color_ramp.elements[0].color=(*lin('#2a160d'),1); nd.color_ramp.elements[1].color=(*lin('#74452a'),1)
kvadr('stul',(-9,-7,-.35),(9,4.2,0),ST,.05)
POL=drevo(); 
for nd in POL.node_tree.nodes:
    if nd.type=='VALTORGB': nd.color_ramp.elements[0].color=(*lin('#24130b'),1); nd.color_ramp.elements[1].color=(*lin('#5e3821'),1)
# --- krb z kamene pod policí jako v místnosti
KX0,KX1,OX0,OX1,OZ0,OZ1=3.0,9.6,4.15,8.45,-3.2,1.75; KZ1=2.75; KY=YS-1.7
kam=[]
for i in range(5):
    m,t,b=bsdf('kamen',Base_Color=(*lin(rnd.choice(['#bdb29b','#a89d88','#cdc1a9','#978e7d','#b3a68e'])),1),Roughness=.9); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; n.inputs['Detail'].default_value=10; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.12; tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],n.inputs[0]); t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal']); kam.append(m)
z=-3.6
while z<KZ1-.05:
    v=min(rnd.uniform(.26,.44),KZ1-z); x=KX0
    while x<KX1-.02:
        s=min(rnd.uniform(.5,1.35),KX1-x); usek_=[(x,x+s)]
        if z+v>OZ0 and z<OZ1:
            usek_=[(a,b_) for a,b_ in ((x,min(x+s,OX0)),(max(x,OX1),x+s)) if b_-a>.05]
        for a,b_ in usek_: kvadr('kamen',(a+.012,KY-rnd.uniform(0,.13),z+.012),(b_-.012,YS,z+v-.012),rnd.choice(kam),.035)
        x+=s
    z+=v
cer,_,_=bsdf('cerna',Base_Color=(.012,.010,.009,1),Roughness=.6); kov,_,_=bsdf('ram',Base_Color=(.02,.018,.016,1),Roughness=.35,Metallic=.8)
kvadr('komora',(OX0-.05,YS-.12,OZ0),(OX1+.05,YS-.02,OZ1+.1),cer)
for a,b_ in (((OX0-.02,KY-.02,OZ0),(OX0+.13,KY+.12,OZ1)),((OX1-.13,KY-.02,OZ0),(OX1+.02,KY+.12,OZ1)),((OX0-.02,KY-.02,OZ1-.13),(OX1+.02,KY+.12,OZ1+.02))): kvadr('ram',a,b_,kov,.02)
kvadr('rimsa',(KX0-.35,KY-.45,KZ1),(KX1+.35,YS,KZ1+.3),POL,.04)
m=emise('#ffffff',1); x=mesh('maska',[(OX0+.13,YS-.6,OZ0),(OX1-.13,YS-.6,OZ0),(OX1-.13,YS-.6,OZ1-.13),(OX0+.13,YS-.6,OZ1-.13)],[(0,1,2,3)],m,False); SK['maska'].append(x)
# polena se žhavými prasklinami, tři varianty žáru
def poleno(sk,seed,sila):
    m,t,o=mat('zhave'); N=t.nodes; b=N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.02,.012,.008,1); b.inputs['Roughness'].default_value=.9
    tc=N.new('ShaderNodeTexCoord'); ma=N.new('ShaderNodeMapping'); ma.inputs['Location'].default_value=(seed*3.7,seed*1.9,0); t.links.new(tc.outputs['Object'],ma.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.6; n.inputs['Detail'].default_value=7; n.inputs['Distortion'].default_value=.8; t.links.new(ma.outputs[0],n.inputs[0])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.46; r.color_ramp.elements[0].color=(0,0,0,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(*lin('#ffb04a'),1); e=r.color_ramp.elements.new(.56); e.color=(*lin('#c93208'),1); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=sila; t.links.new(b.outputs[0],o.inputs[0]); return m
rn2=random.Random(5); LOGS=[]
for i in range(9):
    d=rn2.uniform(1.5,2.9); r=rn2.uniform(.17,.27); xx=rn2.uniform(OX0+1,OX1-1); zz=-1.05+(i//4)*.36+rn2.uniform(-.1,.1); LOGS.append((d,r,(xx,YS-1.05+rn2.uniform(-.25,.25),zz),(rn2.uniform(-.5,.5),math.pi/2+rn2.uniform(-.32,.32),rn2.uniform(-.6,.6))))
for k,sk in enumerate(('f1','f2','f3')):
    m=poleno(sk,k+1,2.3)
    for d,r,l,e in LOGS: SK[sk].append(rotace([(r*.8,-d/2),(r,-d/2+.05),(r*1.05,0),(r*.95,d/2-.05),(r*.75,d/2)],m,l,e))
    fx=(OX0+1.0,(OX0+OX1)/2,OX1-1.0)[k]; bod(sk,(fx,YS-1.25,-.35),75,'#ff6a1c',.35); bod(sk,((OX0+OX1)/2,YS-1.2,.1),38,'#ff7c28',.4)
    plocha(sk,(fx,KY-.15,-.2),(fx*.55,0,.6),2.4,2.2,150,'#ff7a2a')
for d,r,l,e in LOGS: # tmavá kopie do ostatních světel
    pass
# --- police s lahvemi z domácí sbírky
kvadr('police',(.3,YS-2.1,3.22),(11,YS,3.44),POL,.03)
vyb=['laphroaig-10','talisker-10','the-macallan-12-double-cask','lagavulin-16','monkey-shoulder-original','glenfiddich-15-solera','ardbeg-an-oa','nikka-from-the-barrel','glengoyne','tomintoul-16','connemara-peated','bunnahabhain-cruach-mhona','johnnie-walker-black-label-12','caol-ila-moch','kavalan-king-car-conductor','highland-park-12','jameson-black-barrel','stouted-czech-single-malt','kilkerran-12','aberlour-casg-annamh','bivrost-seidr-2026','the-english-sherry-cask']
x=.85; i=0
while x<10.4 and i<len(vyb):
    id=vyb[i]; tv,sk,uz,bu=L[id]; q=dict(TV[tv]); ob,h_=lahev(q,sk,D[id]['tint']); ob+=uzaver(q,uz,bu,'#c9a15a'); ob.append(etiketa(q,id)); s=.74; rz=rnd.uniform(-.25,.25)
    for o in ob: o.location=(x,YS-.75-(i%2)*.55,3.441); o.scale=(s,)*3; o.rotation_euler=(0,0,rz)
    x+=q['R']*s+.40+rnd.uniform(0,.06); i+=1
# --- knihovnička vlevo
PZ=.50; DP=PZ-2.35   # knihovnička níž, nad ní je okno
kvadr('police2',(-9.5,YS-1.5,PZ),(-3.1,YS,PZ+.2),POL,.03)
x=-8.9
while x<-4.7:
    w=rnd.uniform(.13,.34); h=rnd.uniform(1.25,1.9); m,_,_=bsdf('kniha',Base_Color=(*lin(rnd.choice(['#6e2a22','#2f4a4a','#b9a37c','#3a2a20','#8a6a3a','#40402e','#d8cbb0','#23303f','#7a4a2a'])),1),Roughness=.6); y=YS-1.15-rnd.uniform(0,.12)
    o=kvadr('kniha',(-w/2,0,0),(w/2,1.0,h),m,.015); o.location=(x+w/2,y,PZ+.201); 
    if rnd.random()<.12: o.rotation_euler=(0,.13,0); x+=.12
    x+=w+.012
# --- měděné trubky a žárovky s vláknem
med,t,b=bsdf('med',Base_Color=(*lin('#c9763f'),1),Metallic=1,Roughness=.27)
trubka([(-20,YS-.35,5.55),(-1.55,YS-.35,5.55),(-1.55,YS-.35,-6)],.10,med); trubka([(-20,YS-.35,6.05),(20,YS-.35,6.05)],.085,med)
trubka([(-1.55,YS-.35,4.55),(-2.35,YS-.35,4.55),(-2.35,YS-.35,4.95)],.07,med)
trubka([(-6.3,YS-.9,PZ+.2),(-6.3,YS-.9,PZ+.25)],.01,med)
mos,_,_=bsdf('mosaz',Base_Color=(*lin('#b98a45'),1),Metallic=1,Roughness=.3)
def zarovka(x,y,z,s=1,vl=1):
    P=[(.10,0),(.12,.06),(.13,.30),(.17,.42),(.30,.66),(.36,.92),(.33,1.14),(.2,1.3),(.05,1.36)]; P=[(r*s,h*s) for r,h in P]; g=sklo('banka',1.45); 
    P2=[(r-.012*s,h) for r,h in P[2:-1]]; v,f=plast(dict(TV['klasik'],sec='round',dy=1,z1=90,z2=91),P[2:]+[(.03*s,1.345*s)]+P2[::-1]); o=mesh('banka',v,f,g); o.location=(x,y,z); o.visible_shadow=False
    rotace([(.09*s,-.12*s),(.15*s,-.1*s),(.15*s,.3*s),(.10*s,.36*s)],mos,(x,y,z))
    fm=emise('#ff9a3a',70*vl)
    for k in range(6):
        a=k/6*2*math.pi; r1,r2=.05*s,.15*s; c=trubka([(x+r1*math.cos(a),y+r1*math.sin(a),z+.42*s),(x+r2*math.cos(a+.3),y+r2*math.sin(a+.3),z+1.02*s)],.0085*s,fm); SK['lampy'].append(c)
    bod('lampy',(x,y-.02,z+.75*s),62*vl,'#ffa65a',.12*s)
zarovka(-2.35,YS-.35,5.0-.0,.0001) if False else None
trubka([(-2.35,YS-.35,4.2),(-2.35,YS-.35,4.6)],.12,mos); 
zarovka(-2.35,YS-.35,3.0+1.0,.82)          # na trubce
kvadr('patka',(-4.35,YS-1.3,PZ+.201),(-3.55,YS-.5,PZ+.4),POL,.03); zarovka(-3.95,YS-.9,PZ+.51,.95,.9)   # lampička na knihovně
bod('lampy',(9.9,YS-1.0,7.4),130,'#ffb56e',.3)
# --- popředí: lahev, sklenky, staré knihy
id='vecer'; D[id]=dict(tint='#b8660f'); q=dict(TV['sirokaramena']); ob,hlad=lahev(q,'ciré','#b0600f'); ob+=uzaver(q,'korek','#2b1a10','#c9a15a'); ob.append(etiketa(q,id))
for o in ob: o.location=(.55,.55,.001); o.scale=(1.06,)*3; o.rotation_euler=(0,0,-.10)
XG,YG=1.95,-.35; g1=sklenka('#b8660f'); 
XG,YG=2.95,1.35; g2=sklenka('#b8660f')
def tumbler(x,y,hl_=.34):
    R=.38; P=[(.05,.0),(R-.05,.004),(R-.01,.03),(R,.09),(R+.015,.8),(R+.012,.86),(R-.012,.866),(R-.024,.84),(R-.036,.2),(R-.09,.15),(.02,.14)]; v,f=plast(dict(TV['klasik'],sec='round',dy=1,z1=90,z2=91),P); a=mesh('tumb',v,f,sklo('tumb',1.5)); T=[min(.95,x_**.75*k) for x_,k in zip(lin('#b8660f'),(1.2,1,.75))]
    v,f=plast(dict(TV['klasik'],sec='round',dy=1,z1=90,z2=91),[(.03,.1385),(R-.09,.1475),(R-.034,.2),(R-.030,hl_+.006),(R-.05,hl_)]); b=mesh('tw',v,f,sklo('tw',1.36,T,.6)); 
    for o in (a,b): o.location=(x,y,0)
    return a,b
TU=tumbler(-.75,-.55)
KN={}
for j,(bb,bw,bh,rz) in enumerate((('#4a231b',2.1,.34,.22),('#2c3d33',1.8,.27,.05))):
    m,_,_=bsdf('stara',Base_Color=(*lin(bb),1),Roughness=.5); pa,_,_=bsdf('papir',Base_Color=(*lin('#cdb98f'),1),Roughness=.85); z0=j*.345
    for a,b_,mm in (((-bw/2,-.7,z0),(bw/2,.7,z0+.035),m),((-bw/2,-.7,z0+bh-.035),(bw/2,.7,z0+bh),m),((-bw/2,-.7,z0),(-bw/2+.05,.7,z0+bh),m),((-bw/2+.04,-.65,z0+.03),(bw/2-.05,.65,z0+bh-.03),pa)):
        o=kvadr('stara',a,b_,mm,.012); KN.setdefault(j,[]).append(o); o.location=(-3.0,1.5,.002); o.rotation_euler=(0,0,rz)
kor,_,_=bsdf('korek2',Base_Color=(*lin('#b98a58'),1),Roughness=.85); rotace([(.10,-.17),(.11,-.16),(.11,.16),(.10,.17)],kor,(1.35,-1.15,.111),(math.pi/2,0,.7))
# --- světla auta, která okénkem přejedou po stěně
for i,xx in enumerate((-8,-4,0,4,8)):
    o=plocha(f'a{i+1}',(-xx*.25,-9,5.4),(xx,YS,3.4),1.5,.6,900,'#dfe4f2'); o.data.spread=math.radians(38)
# --- základní světla
plocha('zaklad',(-6.5,-5.5,6.5),(0,1,.8),3.5,3.5,270,'#ffd2a0'); plocha('zaklad',(0,6.5,8.5),(1,3,0),7,2,130,'#ffc489'); plocha('zaklad',(4,3,8.2),(4,YS,2.5),8,2,230,'#ffd9ae'); plocha('zaklad',(-6,3,8),(-6,YS,2),6,2,130,'#ffe2bd')
def karta(n,sila,loc,sc):
    i=src.index('def karta(n,sila):'); ns=dict(globals()); exec(src[i:src.index("z=karta('prosvit'")],ns); x=ns['karta'](n,sila); x.location=loc; x.scale=sc; return x
karta('k1',2.3,(.62,2.0,.85),(1.35,1,2.1)); K2=karta('k2',1.9,(2.05,1.0,.42),(.85,1,.5)); K3=karta('k3',1.2,(-.8,.8,.3),(.9,1,.36))
karta('k4',.75,(5.7,YS-.12,4.25),(11.6,1,2.3)); plocha('zaklad',(3.2,-8,3.2),(.5,.5,1),2,2,190,'#ffd6a6')
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; S.world.node_tree.nodes['Background'].inputs[0].default_value=(.0035,.0032,.003,1)
cam=bpy.data.cameras.new('k'); co=bpy.data.objects.new('k',cam); col.objects.link(co); S.camera=co; cam.sensor_width=36; cam.lens=50.5; co.location=(.35,-13,2.35); mi=Vector((.35,0,1.76)); co.rotation_euler=(mi-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.use_dof=True; cam.dof.focus_distance=(Vector((1.4,0,1))-co.location).length; cam.dof.aperture_fstop=float(opt.get('f',.21)); cam.dof.aperture_blades=0
C.sample_clamp_indirect=4
for n in SK: 
    if 'jen' not in opt or n in opt['jen'].split(','): 
        if n=='maska': S.world.node_tree.nodes['Background'].inputs[1].default_value=0
        t0=time.time(); render(os.path.join(VEN,n),n) if n not in ('f1','f2','f3') else render(os.path.join(VEN,n),n); print('HOTOVO',n,round(time.time()-t0,1),flush=True)
# stejný výřez s prázdnou přední sklenkou, kvůli dolévání
if 'prazdna' in opt.get('jen','prazdna'):
    g1[1].hide_render=True; K2.location.z=-9; S.world.node_tree.nodes['Background'].inputs[1].default_value=1
    for n in ('lampy','zaklad','f1','f2','f3'): render(os.path.join(VEN,'p_'+n),n,(1290/2048,1486/2048,(1152-1080)/1152,(1152-660)/1152))
    print('HOTOVO prazdna',flush=True)
# pohyby: sklenka se posune, vrchní kniha odjede ze stolu (40 snímků, stálá světla a oheň zvlášť)
if 'pohyb' in opt.get('jen','pohyb'):
    S.world.node_tree.nodes['Background'].inputs[1].default_value=1; g1[1].hide_render=False; SK['stale']=SK['lampy']+SK['zaklad']; SK['ohne']=SK['f1']+SK['f2']+SK['f3']; N_=40
    def rend(ven,sk,v):
        for os_ in SK.values():
            for o in os_: o.hide_render=True
        ven_=SK.copy(); jen=SK[sk]
        for o in jen: o.hide_render=False
        S.render.use_border=S.render.use_crop_to_border=True; x0,x1,y0,y1=v; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0/2048,x1/2048,(1152-y1)/1152,(1152-y0)/1152
        S.render.filepath=ven+'.exr'; bpy.ops.render.render(write_still=True); zakoduj(ven+'.exr',ven+'.webp')
    C.samples=int(opt.get('spp2',200)); em=lambda t:t*t*t*(t*(6*t-15)+10)
    k3x=K3.location.x
    for i in range(N_):
        e=em(i/(N_-1)); 
        for o in TU: o.location.x=-.75-.70*e; o.rotation_euler.z=.5*e
        K3.location.x=k3x-.70*e
        for sk in ('stale','ohne'): rend(os.path.join(VEN,f's_{sk}_{i:02d}'),sk,(490,890,760,1100))
    for o in TU: o.location.x=-.75; o.rotation_euler.z=0
    K3.location.x=k3x
    for i in range(N_):
        t=i/(N_-1); e=t*t*(1.6-.6*t)
        for o in KN[1]: o.location.x=-3.0-3.5*e; o.location.z=.002+.10*min(1,t*7)*(1 if t<.97 else 1); o.rotation_euler.z=.05+.35*e
        for sk in ('stale','ohne'): rend(os.path.join(VEN,f'k_{sk}_{i:02d}'),sk,(0,600,720,1040))
    print('HOTOVO pohyb',flush=True)
# hloubka pro jemný posun kamery
if 'jen' not in opt or 'hloubka' in opt['jen']:
    m,t,o=mat('hl'); N=t.nodes; cd=N.new('ShaderNodeCameraData'); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=9; mr.inputs['From Max'].default_value=25.5; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0; e=N.new('ShaderNodeEmission'); t.links.new(cd.outputs['View Z Depth'],mr.inputs[0]); t.links.new(mr.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0]); S.view_layers[0].material_override=m; C.samples=48; render(os.path.join(VEN,'hloubka'),'maska')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K,'zatisi.blend'))
print('KONEC',flush=True)
