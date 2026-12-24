# Schované scénky do zátiší: blender -b --factory-startup -P scenky.py -- jen=kocka,kostka krok=20 (krok = jen každý n-tý snímek na zkoušku)
import os, sys, bmesh, random
K=os.path.dirname(os.path.abspath(__file__)); zs=open(os.path.join(K,'zatisi.py'),encoding='utf-8').read()
a=zs.index("vyb=['laphroaig-10'"); zs=zs[:a]+"POLICKA=[]\n"+zs[a:]
zs=zs.replace("    x+=q['R']*s+.40+rnd.uniform(0,.06); i+=1","    POLICKA.append((id,ob,x)); x+=q['R']*s+.40+rnd.uniform(0,.06); i+=1").replace("id='vecer'; D[id]","PRED=set(bpy.data.objects); id='vecer'; D[id]").replace("# --- světla auta","POPREDI=[o for o in bpy.data.objects if o not in PRED]\n# --- světla auta").replace("karta('k1',","K1=karta('k1',")
zs=zs.replace('x=.85; i=0\n','x=.85; i=0; NT0=NT; NT=56\n').replace('# --- knihovnička vlevo','NT=NT0\n# --- knihovnička vlevo')
exec(zs[:zs.index("C.sample_clamp_indirect=4\nfor n in SK")])
for im_ in bpy.data.images:
    if im_.size[0]>400 and 'vecer' not in im_.name: im_.scale(300,360)
S.render.use_persistent_data=opt.get('pers','1')=='1'; C.sample_clamp_indirect=4; KROK=int(opt.get('krok',1)); JEN=opt.get('jen','').split(',') if 'jen' in opt else None; FPS=24
LAHEV=[o for o in POPREDI if o.location.x==ob[0].location.x and abs(o.location.y-.55)<1e-6]
SVETLO=SK['lampy']+SK['zaklad']+SK['f1']+SK['f2']+SK['f3']
def sviti(sk):
    for os_ in SK.values():
        for o in os_: o.hide_render=True
    for o in sk: o.hide_render=False
def vyrez(v):
    S.render.use_border=S.render.use_crop_to_border=True; x0,x1,y0,y1=v; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0/2048,x1/2048,(1152-y1)/1152,(1152-y0)/1152
def pul(ven,v,sk): sviti(sk); vyrez(v); S.render.filepath=ven+'.exr'; bpy.ops.render.render(write_still=True); zakoduj(ven+'.exr',ven+'.webp')
def chci(n): return JEN is None or n in JEN

if 'stat' in opt:
    ST_T=[time.time()]
    def stat_(*a_):
        n=time.time(); print('STAT',round(n-ST_T[0],2),str(a_[0])[-90:] if a_ else '',flush=True); ST_T[0]=n
    bpy.app.handlers.render_stats.append(stat_)
# ---- lahve na stole + mezera v polici + masky popředí (pevné obrázky)
VL=(900,1240,200,1120)
bila=emise('#ffffff',1)
def maska(ven,obs,v):
    puv={o:(o.visible_camera,[s.material for s in o.material_slots]) for o in bpy.data.objects if o.type in('MESH','CURVE')}
    for o in puv: o.visible_camera=o in obs
    for o in obs:
        for s in o.material_slots: s.material=bila
    S.render.film_transparent=True; pul(ven,v,[]); S.render.film_transparent=False
    for o,(c,m) in puv.items():
        o.visible_camera=c
        for s,mm in zip(o.material_slots,m): s.material=mm
if chci('lahve'):
    C.samples=280; ST_,OH=SK['lampy']+SK['zaklad'],SK['f1']+SK['f2']+SK['f3']
    maska(os.path.join(VEN,'popredi'),[o for o in POPREDI if o not in LAHEV and o not in (K2,K3)],(0,2048,0,1152))
    p0=POLICKA[3]
    for o in p0[1]: o.hide_render=True
    for n,sk in (('stale',ST_),('ohne',OH)): pul(os.path.join(VEN,'mez_'+n),(1230,1470,0,330),sk)
    for o in p0[1]: o.hide_render=False
    for id in ['vecer','lagavulin-16','caol-ila-moch','talisker-10','the-macallan-12-double-cask','nikka-from-the-barrel','ardbeg-an-oa','glenfiddich-15-solera','bunnahabhain-cruach-mhona','highland-park-12','monkey-shoulder-original','kavalan-king-car-conductor','stouted-czech-single-malt']:
        if id=='vecer': ob=LAHEV
        else:
            for o in LAHEV: o.hide_render=True
            tv,sk,uz,bu=L[id]; q=dict(TV[tv]); ob,hl_=lahev(q,sk,D[id]['tint']); ob+=uzaver(q,uz,bu,'#c9a15a'); ob.append(etiketa(q,id)); m=1.2 if q['z3']<2.2 else min(1.06,3.02/(q['z3']+(.31 if uz=='korek' else .157)))
            for o in ob: o.location=(.55,.55,.001); o.scale=(m,)*3; o.rotation_euler=(0,0,-.10)
            K1.scale=(q['R']*2.9*m,1,hl_*1.25*m); K1.location.z=hl_*.5*m
        for n,sk in (('stale',ST_),('ohne',OH)): pul(os.path.join(VEN,f'l_{id}_{n}'),VL,sk)
        maska(os.path.join(VEN,f'l_{id}_maska'),ob,VL)
        if id!='vecer':
            for o in ob: bpy.data.objects.remove(o)
    for o in LAHEV: o.hide_render=False
    print('HOTOVO lahve',flush=True)

# ---- společné pro klipy
S.render.film_transparent=True
for o in bpy.data.objects:
    if o.type in ('MESH','CURVE'): o.visible_camera=False
for o in POPREDI: o.visible_shadow=False; o.visible_diffuse=False
stul=bpy.data.objects['stul']; stul.visible_camera=True; stul.is_shadow_catcher=True
sm=lambda t:0 if t<=0 else 1 if t>=1 else t*t*(3-2*t)
us=lambda t,a,b:sm((t-a)/(b-a))
TMP=[]
def mt(n,barva,r=.6,**k): return bsdf(n,Base_Color=(*lin(barva),1),Roughness=r,**k)[0]
def koule(loc,s,m,rot=(0,0,0)):
    me=bpy.data.meshes.new('ko'); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=28,v_segments=18,radius=1); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('ko',me); col.objects.link(o); me.materials.append(m); o.location=loc; o.scale=s if hasattr(s,'__len__') else (s,)*3; o.rotation_euler=rot; TMP.append(o); return o
def hadice(P,R,m,n=10):
    c=bpy.data.curves.new('ha','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=6; c.use_fill_caps=True; s=c.splines.new('NURBS'); s.points.add(len(P)-1); s.use_endpoint_u=True; s.order_u=min(4,len(P)); s.resolution_u=n
    for q_,p_,r_ in zip(s.points,P,R if hasattr(R,'__len__') else [R]*len(P)): q_.co=(*p_,1); q_.radius=r_
    o=bpy.data.objects.new('ha',c); col.objects.link(o); c.materials.append(m); TMP.append(o); return o
def loft(prof,dy,m,loc=(0,0,0),rot=(0,0,0),seg=None):
    q=dict(TV['klasik'],sec='round',dy=dy,z1=1e6,z2=1e6+1); v,f=plast(q,prof)
    if seg: v=[(x*(1+seg[1]*math.cos(seg[0]*math.atan2(y,x))*max(0,min(1,(seg[2]-z)/seg[3]))),y*(1+seg[1]*math.cos(seg[0]*math.atan2(y,x))*max(0,min(1,(seg[2]-z)/seg[3]))),z) for x,y,z in v]
    o=mesh('lo',v,f,m); o.location=loc; o.rotation_euler=rot; TMP.append(o); return o
def plocha_(v,f,m,sm_=False): o=mesh('pl',v,f,m,sm_); TMP.append(o); return o
def uklid():
    for o in TMP:
        d=o.data; t=o.type; bpy.data.objects.remove(o)
        if not d.use_fake_user: (bpy.data.meshes if t=='MESH' else bpy.data.curves).remove(d)
    TMP.clear()
import traceback
def klip(jm,*a_,**k_):
    if not chci(jm): return
    try: klip_(jm,*a_,**k_)
    except Exception: print('CHYBA',jm,traceback.format_exc()[-700:],flush=True); uklid()
def klip_(jm,delka,v,proc,fn,spp=48):
    sl=os.path.join(VEN,jm); os.makedirs(sl,exist_ok=True); N=int(delka*FPS); S.render.resolution_percentage=proc; C.samples=spp; t0=time.time(); sviti(SVETLO)
    for l in SK['f1']+SK['f2']+SK['f3']:
        if l.type=='LIGHT' and not l.get('p'): l['p']=l.data.energy; l.data.energy*=.47
    vyrez(v)
    for i in ([int(float(c)*FPS) for c in opt['cas'].split(',')] if 'cas' in opt else range(0,N,KROK)):
        if os.path.exists(os.path.join(sl,f'{i:04d}.webp')): continue
        fn(i/FPS); S.render.filepath=os.path.join(sl,'x.exr'); bpy.ops.render.render(write_still=True); uklid()
        im=bpy.data.images.load(S.render.filepath); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); bpy.data.images.remove(im)
        o=np.ones((h,w*2,4),np.float32); x=np.maximum(a[...,:3],0); o[:,:w,:3]=(x/(1+x))**(1/2.2); o[:,w:,:3]=np.clip(a[...,3:4],0,1)
        r_=bpy.data.images.new('o',w*2,h,alpha=False); r_.colorspace_settings.name='sRGB'; r_.pixels.foreach_set(o.ravel()); r_.file_format='WEBP'; r_.filepath_raw=os.path.join(sl,f'{i:04d}.webp'); r_.save(quality=95); bpy.data.images.remove(r_)
    S.render.resolution_percentage=100; print('HOTOVO',jm,N,round(time.time()-t0,1),flush=True)

from mathutils import Matrix,Quaternion
# ==== plné klipy: výřez celé scény, vlevo stálá světla, vpravo oheň (nalévání, sklenka, kniha)
def dutina_lahve(q):
    o=obrys(q); w=.036; dn=q['dno']; vni=[(max(.004,r-w),z) for r,z in o if z>dn+.09]; r0=vni[0][0]
    d=[(r0*.12,dn+.045),(r0*.45,dn+.032),(r0*.72,dn+.006),(r0*.88,dn+.004),(r0*.965,dn+.035)]+vni+[(q['rn']-w,q['z3']+.099)]
    return plast(q,[(r_+.003,z) for r_,z in d])
def kapalina_(vf,M,objem=None,rovina=None,sklon=(0,0),mt_=None,jm='kap'):
    """Tvar kapaliny: dutina oříznutá rovinou, která je vodorovná (nebo skloněná setrvačností). Buď daný objem, nebo výška."""
    zak=bmesh.new(); me=bpy.data.meshes.new(jm); me.from_pydata(*[vf[0],[],vf[1]]); zak.from_mesh(me); zak.transform(M); n=Vector((-sklon[0],-sklon[1],1)).normalized(); c=M@Vector((0,0,0)); zs_=[v.co.z for v in zak.verts]; cx=sum(v.co.x for v in zak.verts)/len(zak.verts); cy=sum(v.co.y for v in zak.verts)/len(zak.verts)
    def rez(h):
        b=zak.copy(); g=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(cx,cy,h),plane_no=n,clear_outer=True); e=[x for x in g['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]
        if e: bmesh.ops.holes_fill(b,edges=e,sides=0)
        return b
    if rovina is None:
        lo_,hi=min(zs_)-.3,max(zs_)+.3
        for _ in range(13):
            m_=(lo_+hi)/2; b=rez(m_); v_=abs(b.calc_volume()) if len(b.faces)>3 else 0; b.free()
            if v_<objem: lo_=m_
            else: hi=m_
        rovina=(lo_+hi)/2
    b=rez(rovina); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); zak.free(); hrana=[abs(p.normal.dot(n))<.999 for p in me.polygons]; me.polygons.foreach_set('use_smooth',hrana); o=bpy.data.objects.new(jm,me); col.objects.link(o); me.materials.append(mt_); TMP.append(o); return o,rovina
def objem_(vf,h):
    b=bmesh.new(); me=bpy.data.meshes.new('t'); me.from_pydata(vf[0],[],vf[1]); b.from_mesh(me); g=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,h),plane_no=(0,0,1),clear_outer=True); bmesh.ops.holes_fill(b,edges=[x for x in g['geom_cut'] if isinstance(x,bmesh.types.BMEdge)],sides=0); v=abs(b.calc_volume()); b.free(); bpy.data.meshes.remove(me); return v
def plny(jm,delka,v,fn,spp=112,po=None,od=0,vzdy=False,do=None):
    if not (vzdy or chci(jm)): return
    FPS=30
    S.render.film_transparent=False; stul=bpy.data.objects['stul']; stul.is_shadow_catcher=False; vid={}
    for o in bpy.data.objects:
        if o.type in ('MESH','CURVE'): vid[o]=o.visible_camera; o.visible_camera=not (o in (K1,K2,K3) or o.name.startswith(('k1','k2','k3','k4')) or o.get('necam'))
    for o in POPREDI: o.visible_shadow=not o.name.startswith(('k1','k2','k3')); o.visible_diffuse=o.visible_shadow
    for o in (K1,K2,K3): o.visible_shadow=o.visible_diffuse=False
    sl=os.path.join(VEN,jm); os.makedirs(sl,exist_ok=True); N=int(delka*FPS); C.samples=spp; t0=time.time(); S.render.resolution_percentage=100
    for i in range(max(od,int(opt.get('od',0))),min(N,int(opt.get('do',9999))),KROK):
        if os.path.exists(os.path.join(sl,f'{i:04d}_o.webp')): continue
        fn(i/FPS)
        for k,sk in (('s',SK['lampy']+SK['zaklad']),('o',SK['f1']+SK['f2']+SK['f3'])): pul(os.path.join(sl,f'{i:04d}_{k}'),v,sk)
        uklid()
    if po: po()
    for o,c in vid.items():
        try: o.visible_camera=c
        except ReferenceError: pass
    S.render.film_transparent=True; print('HOTOVO',jm,N,round(time.time()-t0,1),flush=True)
def skryj(obs,s): 
    for o in obs: o.location.z=o.location.z-50 if s else o.location.z+50
def pruz(t,f,tl): return math.exp(-tl*t)*math.sin(2*math.pi*f*t) if t>0 else 0

# dutiny skleniček (stejné křivky jako v render.py a zatisi.py)
vlnaT=[min(.95,x_**.7*k) for x_,k in zip(lin('#b8660f'),(1.2,1.0,.75))]; WH=sklo('wh_glen',1.36,vlnaT,.55); WHT=sklo('wh_tum',1.36,[min(.95,x_**.75*k) for x_,k in zip(lin('#b8660f'),(1.2,1,.75))],.6); PRA=sklo('pramen',1.36,[min(.97,x_**.5*k) for x_,k in zip(lin('#b8660f'),(1.15,1.0,.8))],.05)
def dut_glen():
    ven=[(.24,0),(.262,.008),(.268,.022),(.255,.04),(.16,.085),(.095,.135),(.075,.19),(.082,.235),(.13,.275),(.21,.33),(.285,.42),(.328,.53),(.337,.63),(.318,.76),(.285,.89),(.255,1.02),(.236,1.14),(.232,1.22),(.238,1.28)]; P=[Vector(p) for p in ven]; o=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for j in range(7): t=j/7; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    vn=[(p.x-.014,p.y) for p in o if p.y>.40]; return plast(dict(TV['klasik'],z1=90,z2=91),[(r_+.002,z) for r_,z in [(.01,.318),(.08,.322),(.15,.342),(.205,.372)]+vn])
def dut_tum():
    R=.38; return plast(dict(TV['klasik'],z1=90,z2=91),[(.03,.1385),(R-.09,.1475),(R-.033,.2),(R-.024,.5),(R-.021,.84)])
GV=dut_glen(); TVF=dut_tum()

NALEV={'vecer':('sirokaramena','ciré','korek','#2b1a10','#b0600f')}
def nalevani(id):
    if id=='vecer': tv,sk,uz,bu,ti=NALEV['vecer']; m=1.06; lid='vecer'
    else: tv,sk,uz,bu=L[id]; ti=D[id]['tint']; lid=id
    q=dict(TV[tv]); 
    if id!='vecer': m=1.2 if q['z3']<2.2 else min(1.06,3.02/(q['z3']+(.31 if uz=='korek' else .157)))
    ob,hlad=lahev(q,sk,ti); wm=ob[1].data.materials[0]; bpy.data.objects.remove(ob[1]); telo_=[ob[0],etiketa(q,lid)]; zat=uzaver(q,uz,bu,'#c9a15a'); DV=dutina_lahve(q); V=objem_(DV,hlad); SC_=Matrix.Scale(m,4)
    for o in LAHEV: o.hide_render=True
    g1[1].hide_render=True
    for o in POLICKA[3][1]: o.hide_render=id=='lagavulin-16' # tahle je zrovna z police na stole
    rn,z3=q['rn'],q['z3']+.10; ret=Vector((rn+.004,0,z3)); L0=Vector((.55,.55,.001)); cil=Vector((1.88,-.35,1.92))
    # náklon, při kterém hladina právě dosáhne hrdla
    a,b=math.radians(55),math.radians(125)
    def nad(th):
        M=Matrix.Rotation(th,4,'Y'); o,h=kapalina_(DV,M,objem=V*.97,mt_=wm); uklid(); return h-(M@Vector((rn-.03,0,z3))).z
    for _ in range(11):
        c=(a+b)/2
        if nad(c)>.022: b=c
        else: a=c
    TH=(a+b)/2; print('naklon',id,round(math.degrees(TH),1),flush=True)
    T0,T1,T2,T3,T4,T5=.35,1.75,2.75,5.05,5.75,7.25 # zvednutí, nad sklenkou, teče, konec, zpět, na stole
    def poloha(t):
        kam=us(t,T0,T1)-us(t,T4,T5-.12); zv=sm((t-T0)/.75)-sm((t-(T5-.95))/.83); nak=TH*(.62*us(t,T0+.45,T1+.1)+.38*us(t,T1-.05,T2))-TH*(.32*us(t,T3-.12,T3+.35)+.68*us(t,T3+.25,T5-.55))
        R=Matrix.Rotation(nak,4,'Y')@Matrix.Rotation(-.10*(1-kam),4,'Z'); stoj=L0+Vector((0,0,.95*zv)); hrd=cil-(R@SC_@ret); p=stoj*(1-kam)+hrd*kam
        dos=t-T5+.12; 
        if dos>0: p=L0+Vector((0,0,.012*abs(pruz(dos,3.2,9))))
        p.z+=1.30*sm(kam*1.4)*(1-(max(0,nak)/TH)**3)
        M=Matrix.Translation(p)@R@SC_; low=min((M@Vector((a_*q['R'],0,0))).z for a_ in (-1,1)); mez=.20*sm((t-T0)/.5)*sm((T5-.15-t)/.5)
        if low<mez: M=Matrix.Translation((0,0,mez-low))@M
        return M
    HL0,HL1=.375,.66
    def fn(t):
        M=poloha(t)
        for o in telo_: o.matrix_world=M
        # zátka se vytáhne, počká stranou a vrátí se
        zv=us(t,0,.42)-us(t,T5+.15,T5+.62); bok=us(t,.24,1.0)-us(t,T5-.45,T5+.28); Mz=(Matrix.Translation(L0+Vector((0,0,.62*zv)))@Matrix.Rotation(-.10,4,'Z')@SC_)
        st=Matrix.Translation((-.18,1.35,-(q['z3']-(.22 if uz=='korek' else .24))*m+.004))@Matrix.Rotation(.5,4,'Z')@SC_ # odložená na stole
        Q1,Q2=Mz.to_quaternion(),st.to_quaternion(); pp=Mz.translation*(1-bok)+st.translation*bok+Vector((0,.0,.55*math.sin(math.pi*bok))); 
        for o in zat: o.matrix_world=Matrix.Translation(pp)@Q1.slerp(Q2,bok).to_matrix().to_4x4()@SC_
        stz=M@Vector((0,0,hlad*.5)); K1.location=(stz.x,stz.y+1.45,stz.z); K1.scale=(q['R']*2.9*m,1,hlad*1.25*m); K1.rotation_euler=(0,M.to_euler().y if abs(M.to_euler().y)<1.57 else 1.5,0)
        # setrvačnost hladiny v lahvi
        dt=.04; p0,p1,p2=(poloha(t-dt).translation,M.translation,poloha(t+dt).translation); ac=(p2-2*p1+p0)/dt/dt; sk_=(max(-.35,min(.35,-ac.x/98)),0); V_=V*(1-.03*us(t,T2,T3))*m**3
        kapalina_(DV,M,objem=V_,sklon=sk_,mt_=wm)
        # pramen: volný pád z hrdla
        zap=T2-.02; lip=M@Vector((rn-.012,0,z3)); g_=98; doba=math.sqrt(2*max(.05,lip.z-.36)/g_)
        plni=us(t,zap+.12,T3+.14); u_=(t-zap-.1)/(T3-T2+.05); hl=HL0+(HL1-HL0)*max(0,min(1,u_))**.62; tece=zap<t<T3+doba
        fi=max(0,(hl-HL0)/(HL1-HL0)) if t>zap+.1 else 0; K2.location=(2.05,1.0,(.33+.10*fi) if fi>.02 else -9); K2.scale=(.85*(.4+.6*fi),1,.02+.48*fi)
        vlna=.007*math.sin(t*9.5)*(tece)+.022*pruz(t-T3-.1,1.5,2.4); 
        if t>zap+.10: kapalina_(GV,Matrix.Translation((1.95,-.35,0)),rovina=hl,sklon=(vlna,.6*vlna),mt_=WH)
        if tece:
            v0=Vector((1.05,0,-.75)); P=[];Rr=[]; zac=max(0,t-T3); kon=min(t-zap,1); s=zac
            while s<=kon:
                ts=t-s; pul_=1+.05*math.sin(ts*2*math.pi*1.6); z_=lip.z+v0.z*s-.5*g_*s*s
                x_=lip.x+v0.x*s+.003*math.sin(ts*5+s*20)*s*6; vy=abs(v0.z-g_*s); r_=.040*math.sqrt(1.3/(1.3+vy))*2.0*pul_
                if z_<hl: P.append((x_,lip.y,hl-.01)); Rr.append(r_*1.25); break
                P.append((x_,lip.y,z_)); Rr.append(r_*(1 if s>zac+.012 else .5)); s+=.0125
            if len(P)>=3: hadice(P,Rr,PRA,3)
            elif len(P): koule(P[0],Rr[0],PRA)
            if P and P[-1][2]<hl+.02 and t<T3+doba:
                xi=P[-1][0]; rn_=random.Random(3) # kapky a kroužky mají vlastní plynulý život, neskáčou snímek od snímku
                for i in range(5):
                    f_=rn_.random(); a_=rn_.uniform(0,6.28); rr=rn_.uniform(.04,.10); u2=(t*2.3+f_)%1; koule((xi+math.cos(a_)*rr*u2,lip.y+math.sin(a_)*rr*u2,hl+.05*4*u2*(1-u2)),.011*math.sin(math.pi*u2)+.0005,PRA)
                for i in range(6):
                    f_=rn_.random(); a_=rn_.uniform(0,6.28); u2=(t*1.4+f_)%1; rr=.03+.13*u2; koule((xi+math.cos(a_)*rr*.8,lip.y+math.sin(a_)*rr,hl+.002),(.013*math.sin(math.pi*u2)+.0005,)*2+(.005,),PRA)
        for i,(zd,xx) in enumerate(((T3+.32,.0),(T3+.62,.01))): # poslední kapky
            s=t-zd
            if s>0: 
                l2=poloha(zd)@Vector((rn+.01,0,z3)); z_=l2.z-.5*g_*s*s
                if z_>hl: koule((l2.x,l2.y,z_),(.017,.017,.024),PRA)
                elif s<.6: koule((min(max(l2.x,1.78),2.1),l2.y,hl+.03*math.exp(-s*9)),(.02,.02,.012),PRA)
    def po():
        for o in telo_+zat: bpy.data.objects.remove(o)
        for o in LAHEV: o.hide_render=False
        for o in POLICKA[3][1]: o.hide_render=False
        g1[1].hide_render=False; K1.location=(.62,2.0,.85); K1.scale=(1.35,1,2.1); K1.rotation_euler=(0,0,0); K2.location=(2.05,1.0,.42); K2.scale=(.85,1,.5)
    plny('nalev_'+id,8.1,(620,1520,90,1110),fn)
    # sklenka ještě jednou bez pomocného světla za ní; videa.py z toho vezme místo nad hladinou, aby tam nebyl bílý odraz
    def fh(t): fn(t); K2.location=(0,0,-9)
    plny('nalevh_'+id,8.1,(1290,1486,660,900),fh,po=po,od=78,vzdy=True)
for id in ('vecer','lagavulin-16','the-macallan-12-double-cask'):
    if chci('nalev_'+id) or chci('nalevh_'+id): nalevani(id)

# sklenka: šťouchnutí, tření, dojezd, whisky se zhoupne; po pauze zpátky
def cesta(t):
    # rychlý rozjezd a brzdění třením
    T=1.15; u=max(0,min(1,t/T)); a=.16
    return (u*u/(2*a) if u<a else u-a/2-(0 if u<.35 else 0)) if False else (0 if u<=0 else 1 if u>=1 else (u**2/(a*1.0) if u<a else a+2*(u-a)-((u-a)**2)/(1-a)*1.0)/(a+(1-a)))
SKL=[0.0,0.0,0.0]
def sklenka_(t):
    tam=cesta(t-.25); zp=cesta(t-3.4); f=lambda s:cesta(s-.25)-cesta(s-3.4); x=-.75-.70*f(t); rz=.55*f(t)+.05*pruz(t-1.35,2.2,5)
    # kapalina jako tlumené kyvadlo: řešení od začátku
    th=w=0; h=1/240; s=0; ax0=0
    while s<t:
        ax=-(.70)*(f(s+h)-2*f(s)+f(s-h))/h/h; th_c=-ax/98; w+=(-(2*math.pi*2.4)**2*(th-th_c)-2*3.1*w)*h; th+=w*h; s+=h
    th=max(-.42,min(.42,th)); M=Matrix.Translation((x,-.55,0))@Matrix.Rotation(rz,4,'Z'); TU[0].matrix_world=M; K3.location.x=-.8-.70*f(t); kapalina_(TVF,Matrix.Translation((x,-.55,0)),rovina=.346,sklon=(th,0),mt_=WHT)
def po_s(): TU[0].location=(-.75,-.55,0); TU[0].rotation_euler=(0,0,0); K3.location.x=-.8; TU[1].hide_render=False
if chci('sklenka'): TU[1].hide_render=True
plny('sklenka',5.2,(480,900,740,1110),sklenka_,po=po_s)
# kniha: někdo ji zleva stáhne po spodní knize a pak zas přisune
def knih_(t):
    f=lambda s:(max(0,min(1,(s-.25)/1.9)))**2.1; p=f(t) if t<2.6 else 1-(1-(1-max(0,min(1,(t-2.75)/2.0)))**2.1); p=f(t) if t<2.6 else (1-max(0,min(1,(t-2.75)/2.0)))**2.1
    for o in KN[1]: o.location=(-3.0-3.6*p,1.5-.25*p,.002-.02*max(0,p-.35)); o.rotation_euler=(.0,-.10*max(0,p-.40),.05+.30*p*(1-.4*p)+.03*math.sin(t*9)*min(1,p*8)*(p<.98))
def po_k():
    for o in KN[1]: o.location=(-3.0,1.5,.002); o.rotation_euler=(0,0,.05)
plny('kniha',5.2,(0,620,700,1060),knih_,po=po_k)

# ---- 1. postava si vezme lahev z police
kos=mt('kosile','#cfc4ae',.8); ves=mt('vesta','#3a2a22',.8); kuze=mt('kuze','#c08a68',.5); kal=mt('kalhoty','#23262c',.8); vla=mt('vlasy','#2a1c14',.7)
BOT=POLICKA[3]; bx=BOT[2]; PUV=[tuple(o.location) for o in BOT[1]]
def telo(x,y,z,nat,m1,m2,ry=0):
    loft([(.6,-6.5),(1.75,-3),(1.8,1.2),(1.72,2.6)],.68,kal,(x,y,z),(0,ry,nat)); loft([(1.72,2.4),(1.72,3.2),(1.95,5.0),(2.1,6.4),(1.85,7.2),(.7,7.7),(.55,8.4)],.60,m2,(x,y,z),(0,ry,nat))
def ruka(a,b,c,m,r=.5,dl=True): hadice([a,((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2),b,((c[0]+b[0])/2,(c[1]+b[1])/2,(c[2]+b[2])/2),c],[r*1.25,r*1.1,r*.95,r*.8,r*.62],m); dl and koule(c,(.40,.34,.36),kuze)
sys.path.insert(0,K); from ruce import ruka_sit,ruka_matice,POZY
bila_m=mt('manzeta','#cfc4ae',.9); nehet=mt('nehet','#d8a48c',.28); SITE={}
def poza(a,b=None,g=0,zved=()):
    # poloha prstů: a, nebo přechod mezi a a b (v osmi krocích), případně zvednuté prsty při hraní
    g=round(g*8)/8; kl=(a,b,g,tuple(zved))
    if kl not in SITE:
        A,B=POZY[a],POZY[b or a]; mx=lambda p,q:p*(1-g)+q*g
        POZY['_']=dict(o=[tuple(mx(p,q)-(24 if (i in zved and n==0) else 0) for n,(p,q) in enumerate(zip(x,y))) for i,(x,y) in enumerate(zip(A['o'],B['o']))],r=[mx(p,q) for p,q in zip(A['r'],B['r'])],p=(mx(A['p'][0],B['p'][0]),mx(A['p'][1],B['p'][1]),tuple(mx(p,q) for p,q in zip(A['p'][2],B['p'][2]))))
        m=ruka_sit('_',kuze,nehet); m.use_fake_user=True; SITE[kl]=m
    return SITE[kl]
def dlan(sit,M,m_rukav):
    o=bpy.data.objects.new('ruka',sit); col.objects.link(o); o.matrix_world=M; TMP.append(o)
    w=M.to_3x3()@Vector((0,0,1)); z=M.translation; hadice([tuple(z-w*.42),tuple(z-w*.20),tuple(z-w*.08)],[.33,.325,.31],m_rukav,6)
def smerQ(w,v,prava): M=ruka_matice((0,0,0),w,v,True).to_3x3(); return M.to_quaternion()
def postava(t):
    jde=us(t,0,2.6)-us(t,4.6,7.6); x=-13+13.4*jde; krok=math.sin(t*6.4)*(1 if t<2.4 or t>4.8 else .1); z=-.1+.12*abs(krok); y=8.0
    telo(x,y,z,.05*krok,kos,ves,.02*krok)
    s=Vector((x+2.0,y+.1,6.5+z)); sah=us(t,2.3,3.3)-us(t,4.0,5.0); drz=t>3.45; po_=t>3.6
    # levá ruka: svěšená -> k lahvi (dlaň za lahví, prsty ji obejmou zepředu) -> nese ji pryč
    UCH=4.65-3.441; wR,vR=Vector((1,-.05,.05)).normalized(),Vector((.05,1,0)); lah=Vector((PUV[0][0],PUV[0][1],PUV[0][2]+UCH)); cil=lah-wR*.60+vR*.50
    if po_: vych=Vector((x+2.55,y-1.75,4.15+z)); wV,vV=Vector((-.80,-.55,.06)),Vector((.55,-.80,.05))
    else: vych=Vector((x+2.45+.5*krok*.6,y-.45,2.5+z)); wV,vV=Vector((.10,-.10+.12*krok,-1)),Vector((1,-.50,0))
    h=vych*(1-sah)+cil*sah; lok=Vector(((s.x+h.x)/2+.55*(1-sah*.6)+(.25*(1-sah) if po_ else 0),(s.y+h.y)/2+(.75 if po_ else .25)*(1-sah)-.5*sah,(s.z+h.z)/2-(.95 if po_ else .55)+(.7 if po_ else .3)*sah)); zr=Matrix.Diagonal((-1,1,1)) # levá ruka je zrcadlená
    lv=lambda w,v: ruka_matice((0,0,0),Vector((-w[0],w[1],w[2])),Vector((-v[0],v[1],v[2])),True).to_3x3().to_quaternion()
    Q=lv(wV,vV).slerp(lv(wR,vR),sah).to_matrix(); ML=zr@Q; g=us(t,2.95,3.42) if t<3.6 else 1
    ruka(tuple(s),tuple(lok),tuple(h-(ML@Vector((0,0,1)))*.10),kos,dl=False); dlan(poza('visi','svira',g),Matrix.Translation(h)@ML.to_4x4(),bila_m)
    s2=(x-2.0,y+.1,6.5+z); h2=(x-2.5-.35*krok,y-.45,2.5+z); l2=(x-2.65-.15*krok,y+.20,4.4+z); wP=Vector((-.10,-.10-.12*krok,-1)); ruka(s2,l2,h2,kos,dl=False); dlan(poza('visi'),ruka_matice(h2,wP,(-1,-.50,0),True),bila_m)
    b_=h+(ML@Vector((0,0,1)))*.60-(ML@Vector((0,1,0)))*.50-Vector((0,0,UCH))
    for o,p_ in zip(BOT[1],PUV):
        o.visible_camera=drz; o.location=tuple(b_) if drz else p_
klip('postava',7.6,(0,2048,0,860),50,postava)
for o,p_ in zip(BOT[1],PUV): o.location=p_; o.visible_camera=False

# ---- 2. dudák v kiltu
tar,t_,b_=bsdf('tartan',Roughness=.85); N_=t_.nodes; tc=N_.new('ShaderNodeTexCoord'); sx=N_.new('ShaderNodeSeparateXYZ'); t_.links.new(tc.outputs['Object'],sx.inputs[0])
def pruhy(vst,f,prah):
    m1=N_.new('ShaderNodeMath'); m1.operation='MULTIPLY'; m1.inputs[1].default_value=f; t_.links.new(vst,m1.inputs[0]); m2=N_.new('ShaderNodeMath'); m2.operation='SINE'; t_.links.new(m1.outputs[0],m2.inputs[0]); m3=N_.new('ShaderNodeMath'); m3.operation='GREATER_THAN'; m3.inputs[1].default_value=prah; t_.links.new(m2.outputs[0],m3.inputs[0]); return m3.outputs[0]
def mix(f,a,b):
    m=N_.new('ShaderNodeMix'); m.data_type='RGBA'; t_.links.new(f,m.inputs[0]) if not isinstance(f,float) else None
    for k,x in ((6,a),(7,b)):
        if isinstance(x,str): m.inputs[k].default_value=(*lin(x),1)
        else: t_.links.new(x,m.inputs[k])
    return m.outputs[2]
c1=mix(pruhy(sx.outputs[0],5,.2),'#7a1f1c','#1f3a2a'); c2=mix(pruhy(sx.outputs[2],5,.2),c1,'#16291f'); c3=mix(pruhy(sx.outputs[0],5,.97),c2,'#e0c060'); c4=mix(pruhy(sx.outputs[2],5,.97),c3,'#e0c060'); t_.links.new(c4,b_.inputs['Base Color'])
vak=mt('vak','#5a1420',.55); drv=mt('ebon','#15100d',.3); slon=mt('slon','#e6dcc4',.4); spor=mt('spor','#d9d2c4',.95); sako=mt('sako','#20242a',.7)
def dudak(t):
    x=-12+25*t/9.0; kr=math.sin(t*5.6); z=.14*abs(kr); y=7.4; ry=.03*kr
    loft([(2.35,-3.4),(2.2,-1),(1.85,2.0),(1.72,3.4)],.72,tar,(x,y,z),(0,ry*1.6,0),(26,.045,2.6,4)); loft([(1.76,3.2),(1.76,3.55)],.68,drv,(x,y,z),(0,ry,0))
    loft([(1.72,3.4),(1.95,5.0),(2.1,6.4),(1.85,7.2),(.7,7.7)],.60,sako,(x,y,z),(0,ry,0)); koule((x+.1,y-1.45,1.6+z),(.62,.3,.8),spor); koule((x+.1,y-1.6,2.25+z),(.5,.2,.18),drv)
    for i in range(3): koule((x-.15+i*.25,y-1.75,1.2+z+.05*math.sin(t*5.6+i)),(.05,.05,.35),drv)
    koule((x-1.2,y-1.25,5.0+z),(1.5,.85,.95+.06*math.sin(t*2.4)),vak,(0,.25,0))
    for i in range(3): hadice([(x-1.6+i*.35,y-.9,5.6),(x-2.2+i*.55,y-.2,8.0),(x-2.6+i*.7,y,10.5)],.14,drv); koule((x-1.95+i*.45,y-.55,6.7),(.2,.2,.12),slon)
    pis=[Vector((x+.2,y-1.6,6.2+z*.5)),Vector((x+.42,y-2.0,4.8+z*.7)),Vector((x+.62,y-2.35,2.5+z))]; hadice([tuple(p) for p in pis],[.09,.10,.17],drv)
    takt=int(t*6.5); rn=random.Random(takt*7+3); zv=[tuple(i for i in range(4) if rn.random()<.38) for _ in range(2)]; zv[1]=tuple(i for i in zv[1] if i!=3)
    for prava,C,lk,rm in ((False,Vector((x+.55,y-2.22,3.45+z)),(x+3.0,y-1.2,4.2+z),(x+2.0,y,6.5+z)),(True,Vector((x+.36,y-1.95,4.75+z)),(x-2.35,y-1.5,4.15+z),(x-2.0,y,6.5+z))):
        w=Vector((1 if prava else -1,-.08,-.12 if not prava else .02)).normalized(); v=Vector((0,-1,.10)); zp=C-w*1.22+v*.33; M=ruka_matice(zp,w,v,prava); ruka(rm,lk,tuple(zp-w*.10),sako,dl=False); dlan(poza('hraje',zved=zv[prava]),M,bila_m)
klip('dudak',9,(0,2048,0,860),50,dudak)

# ---- 3. kočka za myší po zadní hraně stolu
cern=mt('kocka','#0d0b0a',.55); ocko=emise('#c8e04a',2.2); mys_=mt('mys','#5a4a40',.8); ruz=mt('ruz','#b07a70',.6)
def kocka(t):
    y=3.35; mx=5.8-12.5*t/2.1
    if mx>-8:
        hp=.05*abs(math.sin(t*26)); koule((mx,2.9,.26+hp),(.42,.24,.24),mys_); koule((mx-.42,2.9,.27+hp),(.2,.16,.16),mys_); koule((mx-.36,2.76,.46+hp),(.09,.04,.1),ruz); koule((mx-.36,3.04,.46+hp),(.09,.04,.1),ruz); hadice([(mx+.38,2.9,.2),(mx+.8,2.9,.28+.08*math.sin(t*20)),(mx+1.25,2.9,.2)],[.04,.03,.012],ruz)
    p=us(t,1.2,4.3)*.52+us(t,6.2,9.6)*.48; x=8.3-16.6*p; stoj=us(t,4.0,4.6)-us(t,6.0,6.5); f=x*2.3; am=1-stoj; zz=.05*abs(math.sin(f))*am
    if t<1.1: return
    loft_=[(x+1.35,y,1.62+zz),(x+.7,y,1.72+zz),(x-.2,y,1.60+zz),(x-1.0,y,1.72+zz),(x-1.45,y,1.95+zz)]; hadice(loft_,[.50,.60,.56,.52,.34],cern); koule((x+1.2,y,1.55+zz),(.62,.52,.62),cern); koule((x-1.0,y,1.6+zz),(.55,.45,.58),cern)
    ot=stoj; hx,hy,hz=x-1.85+.1*ot,y-.12*ot,2.28+zz+.12*ot; koule((hx,hy,hz),(.46,.44,.42),cern); 
    sx_,sy_=-math.cos(ot*1.45),-math.sin(ot*1.45); koule((hx+sx_*.36,hy+sy_*.36,hz-.1),(.2,.2,.15),cern); px_,py_=-sy_,sx_
    for s_ in (-1,1):
        ex,ey=hx+px_*.25*s_,hy+py_*.25*s_; loft([(.17,0),(.11,.2),(.01,.42)],.6,cern,(ex,ey,hz+.27),(0,0,math.atan2(py_,px_)))
        if ot>.05: koule((hx+sx_*.38+px_*.17*s_,hy+sy_*.40+py_*.17*s_,hz+.07),(.075,.05,.085*(1 if not 5.3<t<5.42 else .1)),ocko)
    for i,(lx,ly,ph) in enumerate(((1.25,.22,0),(1.25,-.22,math.pi),(-1.0,.2,math.pi*.5),(-1.0,-.2,math.pi*1.5))):
        s_=math.sin(f+ph)*am; zv=max(0,math.cos(f+ph))*.22*am; hadice([(x+lx,y+ly,1.35+zz),(x+lx+.12*(1 if lx>0 else -1)+.15*s_,y+ly,.75+zv*.6),(x+lx+.42*s_,y+ly,.14+zv)],[.27,.17,.12],cern); koule((x+lx+.42*s_-.08,y+ly,.09+zv),(.18,.13,.09),cern)
    w=math.sin(t*2.6); hadice([(x+1.7,y,1.85+zz),(x+2.3,y,2.1),(x+2.65,y,2.9),(x+2.5+.35*w,y,3.7),(x+2.2+.65*w,y,4.15)],[.17,.15,.14,.13,.08],cern)
klip('kocka',9.6,(0,2048,40,960),62,kocka)

# ---- 4. trpaslík vykoukne zpoza stolu
hel=mt('helma','#8d8f92',.32,Metallic=1); zl=mt('zlato','#c99a45',.3,Metallic=1); vous=mt('vous','#a4491c',.85); ple=mt('ple','#d09a78',.5); bi=mt('bel','#f2ede2',.3); du=mt('duh','#2a1a10',.2); hal=mt('halena','#4d5a30',.9)
def trp(t):
    v=us(t,.2,1.2)-us(t,5.4,6.0); x,y=-1.95,5.35; z=-3.25+2.85*v+.05*math.sin(t*2.2); n_=.55*(us(t,1.6,2.1)-us(t,2.6,3.1))+.75*(us(t,3.2,3.6)) ; r=(0,0,n_)
    def P(a,b,c): return (x+a*math.cos(n_)-b*math.sin(n_),y+a*math.sin(n_)+b*math.cos(n_),z+c)
    koule(P(0,0,1.6),(.72,.66,.78),ple); loft([(.78,0),(.79,.1),(.74,.42),(.5,.76),(.04,.92)],.95,hel,P(0,0,1.86)); loft([(.80,0),(.83,.03),(.83,.17),(.80,.2)],.95,zl,P(0,0,1.8)); 
    for s_ in (-1,1): hadice([P(.72*s_,0,2.1),P(1.1*s_,0,2.25),P(1.2*s_,0,2.75)],[.17,.13,.03],bi)
    koule(P(0,-.70,1.50),(.2,.22,.19),ple); koule(P(0,-.28,.75),(.78,.5,.85),vous); koule(P(.3,-.6,1.24),(.36,.14,.13),vous,(0,.35,n_)); koule(P(-.3,-.6,1.24),(.36,.14,.13),vous,(0,-.35,n_))
    mz=.08 if 2.3<t<2.42 or 4.6<t<4.72 else 1
    for s_ in (-1,1): koule(P(.27*s_,-.58,1.72),(.13,.08,.12*mz),bi); koule(P(.27*s_+.03,-.655,1.72),(.06,.03,.07*mz),du); koule(P(.28*s_,-.58,1.90+.05*us(t,3.4,3.8)),(.2,.1,.06),vous,(0,-.2*s_,n_))
    for s_ in (-1,1):
        pr=us(t,.7,1.2)-us(t,5.3,5.6); 
        M=ruka_matice((x+1.22*s_,4.95+.35*(1-pr),.17-1.0*(1-pr)),(-.10*s_,-1,-.02-.35*(1-pr)),(0,.05,1),s_<0,.92)@Matrix.Diagonal((1.18,1.15,.92,1)); dlan(poza('stul'),M,hal)
        z_=M.translation; hadice([(z_.x+.05*s_,z_.y+1.5,z_.z-1.3),(z_.x+.03*s_,z_.y+.8,z_.z-.25),(z_.x,z_.y+.12,z_.z)],[.46,.42,.34],hal)
klip('trpaslik',6.1,(420,1010,370,860),80,trp,64)

# ---- 5. stín draka
stin=emise('#000000',0)
def drak(t):
    x=-15+30*t/4.4; z=3.2+1.2*math.sin(t*1.5); y=YS-2.4; k=math.sin(t*5.2); q=lambda a,b:(x+a,y,z+b)
    hadice([q(-6.2,.6+.3*math.sin(t*4)),q(-4.4,.1),q(-2.4,-.1),q(-.6,0),q(1.0,.15),q(2.2,.7),q(3.2,.75)],[.03,.13,.32,.62,.55,.3,.2],stin); koule(q(3.6,.72),(.55,.2,.26),stin,(0,.15,0)); 
    for dz in (.0,.16): hadice([q(3.3,.9),q(2.9,1.15+dz),q(2.5,1.3+dz)],[.09,.06,.01],stin)
    plocha_([q(-6.1,.6),q(-6.9,1.0),q(-6.7,.45),q(-7.0,.0)],[(0,1,2,3)],stin)
    for s_,f_ in ((1,1),(.82,.8)):
        h=(3.4*k+.9)*f_; o_=-.5 if s_==1 else .3; w=[q(o_+1.0,.35),q(o_+.7,h*.75),q(o_-.6,h*1.15+.2),q(o_-1.6,h*.72),q(o_-2.0,h*.80-.1),q(o_-2.3,h*.40),q(o_-2.7,h*.36-.1),q(o_-1.9,.05)]; plocha_(w,[tuple(range(8))],stin)
klip('drak',4.4,(0,2048,0,960),40,drak,24)

# ---- 6. létající kniha
de=mt('desky','#7a2a22',.55); pap=mt('listy','#e2d4b4',.85)
def let(t):
    p=t/8.5; u=us(t,0,1.2); kon=us(t,7.2,8.5); a=p*2*math.pi; x=-6.6+5.2*(.5-.5*math.cos(a)); y=YS-1.2-3.2*math.sin(math.pi*p); z=3.45+DP+u*.7*(1-kon)+(1.0*math.sin(a)*.7+1.25*math.sin(math.pi*p)**1.3)*(1-kon)*u; mav=(.75*math.sin(t*9)+.2)*min(u,1-kon)+1.5*(1-min(u,1-kon)); sm_=-math.atan2(math.sin(a)*5,1)*.25
    R=Vector
    for s_ in (-1,1):
        c,si=math.cos(mav),math.sin(mav); f=lambda l,h,o_:(x+(h-.8)*.95,y-s_*(l*c-o_*si)*.95,z+(l*si+o_*c)*.95)
        for (l0,l1,h0,h1,o0,o1,m) in ((0,1.25,0,1.7,0,.05,de),(0.02,1.15,.07,1.63,.05,.17,pap)):
            v=[f(l,h,o_) for o_ in (o0,o1) for l,h in ((l0,h0),(l1,h0),(l1,h1),(l0,h1))]; plocha_(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
klip('letajici',8.5,(0,1150,0,800),55,let)

# ---- 7. kouřové kroužky
kou,t2,o2=mat('kour'); N2=t2.nodes; em_=N2.new('ShaderNodeEmission'); em_.inputs[0].default_value=(*lin('#c9ad8c'),1); em_.inputs[1].default_value=.55; tr_=N2.new('ShaderNodeBsdfTransparent'); mx2=N2.new('ShaderNodeMixShader'); lw=N2.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; ns_=N2.new('ShaderNodeTexNoise'); ns_.inputs['Scale'].default_value=2.4; ns_.inputs['Detail'].default_value=5; 
ma1=N2.new('ShaderNodeMath'); ma1.operation='SUBTRACT'; ma1.inputs[0].default_value=1; t2.links.new(lw.outputs['Facing'],ma1.inputs[1]); ma2=N2.new('ShaderNodeMath'); ma2.operation='POWER'; ma2.inputs[1].default_value=2.2; t2.links.new(ma1.outputs[0],ma2.inputs[0]); ma3=N2.new('ShaderNodeMath'); ma3.operation='MULTIPLY'; t2.links.new(ma2.outputs[0],ma3.inputs[0]); t2.links.new(ns_.outputs[0],ma3.inputs[1]); ma4=N2.new('ShaderNodeMath'); ma4.operation='MULTIPLY'; ma4.inputs[1].default_value=.6; t2.links.new(ma3.outputs[0],ma4.inputs[0]); t2.links.new(ma4.outputs[0],mx2.inputs[0]); t2.links.new(tr_.outputs[0],mx2.inputs[1]); t2.links.new(em_.outputs[0],mx2.inputs[2]); t2.links.new(mx2.outputs[0],o2.inputs[0])
def krouz(t):
    for i in range(3):
        s_=t-i*1.5
        if s_<=0 or s_>6: continue
        R=.22+.30*s_**.8; r=(.07+.05*s_)*(1); x=5.2-1.55*s_-.1*i; z=.9+.52*s_+.05*math.sin(s_*2+i); al=min(1,s_*2)*max(0,1-max(0,s_-3.4)/2.6); v=[];f=[]; n1,n2=72,18
        for a in range(n1):
            A=2*math.pi*a/n1; wob=1+.07*math.sin(3*A+s_*1.3+i)+.04*math.sin(5*A-s_)
            for b in range(n2): B=2*math.pi*b/n2; q_=R*wob+r*math.cos(B); v.append((r*math.sin(B)*.9+q_*math.cos(A)*.42,q_*math.cos(A)*.9,q_*math.sin(A)))
        for a in range(n1):
            for b in range(n2): f.append((a*n2+b,((a+1)%n1)*n2+b,((a+1)%n1)*n2+(b+1)%n2,a*n2+(b+1)%n2))
        ma4.inputs[1].default_value=1.5*al if i==0 else ma4.inputs[1].default_value; o=plocha_(v,f,kou,True); o.location=(x,-1.0,z); o.pass_index=i
klip('krouzky',9,(0,2048,0,1000),50,krouz,40)

# ---- 8. dvacetistěnka
kr,t3,b3=bsdf('d20',Base_Color=(*lin('#7a1016'),1),Roughness=.18,Coat_Weight=.8,Coat_Roughness=.05); zlt=mt('cisla','#f0c870',.35,Metallic=.6); zlt.node_tree.nodes
from mathutils import Matrix,Quaternion
bb_=bmesh.new(); bmesh.ops.create_icosphere(bb_,subdivisions=1,radius=.37); bb_.faces.ensure_lookup_table(); FA=[(f.calc_center_median().copy(),f.normal.copy(),(f.verts[0].co-f.calc_center_median()).normalized()) for f in bb_.faces]; dm=bpy.data.meshes.new('d20'); bb_.to_mesh(dm); bb_.free(); dm.materials.append(kr)
KO=bpy.data.objects.new('d20',dm); col.objects.link(KO); bv=KO.modifiers.new('b','BEVEL'); bv.width=.012; bv.segments=3; KO.visible_camera=False; KO.hide_render=True; CIS=[]
cis=[20,8,14,2,17,5,11,1,19,7,13,3,16,10,4,18,6,12,9,15]
def cislo_():
    for (c,n,u),k in zip(FA,cis):
        cu=bpy.data.curves.new('t','FONT'); cu.body=str(k)+('.' if k in (6,9) else ''); cu.size=.21; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.002; cu.materials.append(zlt); o=bpy.data.objects.new('t',cu); col.objects.link(o); M=Matrix((n.cross(u)*-1,u,n)).transposed().to_4x4(); M.translation=c+n*.0035; CIS.append((o,M)); o.hide_render=True
cislo_()
n0,u0=FA[0][1],FA[0][2]; smer=Vector((.02,-.80,.60)).normalized(); up=(Vector((0,.60,.80))-smer*Vector((0,.60,.80)).dot(smer)).normalized(); A_=Matrix((u0.cross(n0),u0,n0)).transposed(); B_=Matrix((up.cross(smer),up,smer)).transposed(); QE=(B_@A_.transposed()).to_quaternion()
def kostka(t):
    T=2.6; p=min(1,t/T); s_=1-(1-p)**2.4; x=7.2-6.75*s_; y=-1.62-.25*math.sin(s_*2.2)+.2; zb=.30+.55*abs(math.sin(min(p,.8)/.8*math.pi*2.5))*(1-p)**1.6; uh=(1-s_)*6.75/.33; od=us(t,3.2,3.7)
    q_=Quaternion((0,1,0),uh)@Quaternion((1,0,0),uh*.23)@QE; M=Matrix.Translation((x,y,zb))@q_.to_matrix().to_4x4()
    KO.hide_render=False; KO.visible_camera=True; KO.matrix_world=M
    for o,m_ in CIS: o.hide_render=False; o.visible_camera=True; o.matrix_world=M@m_
klip('kostka',3.4,(840,2048,760,1152),85,kostka,72)
KO.hide_render=True
for o,_ in CIS: o.hide_render=True

# ---- 9. lochneska ve sklence
nes=mt('nes','#86c47f',.28,Coat_Weight=.6); br=mt('bricho','#a9b87a',.35)
def lochn(t):
    v=us(t,.3,1.5)-us(t,5.0,6.2); x,y=-.75,-.55; Z0=len(TMP); n_=.9*(us(t,1.8,2.4)-us(t,3.0,3.7))-.7*(us(t,3.7,4.2)-us(t,4.8,5.2)); w=.03*math.sin(t*2.4); z=-1.02*(1-v)+.012*math.sin(t*2.2)*v
    hadice([(x+.12,y,.12+z),(x+.10,y,.38+z),(x+.02+w,y,.62+z),(x-.03+w,y-.02,.86+z),(x-.05+w,y-.06,.98+z)],[.10,.085,.062,.055,.06],nes); hx,hy,hz=x-.05+w,y-.07,1.03+z; dx_,dy_=math.sin(n_-.5),-math.cos(n_-.5)
    koule((hx,hy,hz),(.085,.085,.075),nes); koule((hx+dx_*.09,hy+dy_*.09,hz-.018),(.065,.065,.045),nes)
    for s_ in (-1,1): koule((hx+dx_*.05-dy_*.055*s_,hy+dy_*.05+dx_*.055*s_,hz+.045),.026,bi); koule((hx+dx_*.07-dy_*.056*s_,hy+dy_*.07+dx_*.056*s_,hz+.05),.0135,du); hadice([(hx-dy_*.03*s_,hy+dx_*.03*s_,hz+.06),(hx-dy_*.04*s_,hy+dx_*.04*s_,hz+.125)],[.013,.017],nes)
    koule((x-.13,y+.05,.27+z),(.07,.05,.07),nes)
    T_=Matrix.Translation((x,y,.10))@Matrix.Scale(1.32,4)@Matrix.Translation((-x,-y,-.10))
    for o in TMP[Z0:]: bpy.context.view_layer.update() if o is TMP[Z0] else None; o.matrix_world=T_@o.matrix_world
def lochn_(t):
    # tělo pod dnem sklenky se odřízne, hladina se jí uhne a po vynoření i ponoření se zhoupne
    lochn(t); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); stare=TMP[:]; TMP.clear(); nove=[]
    for o in stare:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); b_=bmesh.new(); b_.from_mesh(me); g_=bmesh.ops.bisect_plane(b_,geom=b_.verts[:]+b_.edges[:]+b_.faces[:],plane_co=(0,0,.165),plane_no=(0,0,1),clear_inner=True); ed_=[k for k in g_['geom_cut'] if isinstance(k,bmesh.types.BMEdge)]
        if ed_: bmesh.ops.holes_fill(b_,edges=ed_,sides=0)
        if len(b_.faces): b_.to_mesh(me); q=bpy.data.objects.new('nesM',me); col.objects.link(q); nove.append(q)
        else: bpy.data.meshes.remove(me)
        b_.free()
    TMP.extend(stare); uklid(); TMP.extend(nove); v=us(t,.3,1.5)-us(t,5.0,6.2)
    kapalina_(TVF,Matrix.Translation((-.75,-.55,0)),rovina=.346+.020*v,sklon=(.09*pruz(t-.75,2.0,1.9)-.09*pruz(t-5.35,2.0,1.9),.03*pruz(t-.8,1.7,1.8)),mt_=WHT)
    for zac_,sm_ in ((.62,1),(5.55,1)):
        rn=random.Random(int(zac_*100))
        for i in range(9):
            q_=t-zac_-rn.uniform(0,.25); a=rn.uniform(0,6.28); vz=rn.uniform(1.6,2.9); hz=.36+vz*q_-.5*14*q_*q_
            if 0<q_ and hz>.35: rr=.10+.22*q_*rn.uniform(.3,1); koule((-.75+rr*math.cos(a),-.55+rr*math.sin(a),hz),.016,PRA)
if chci('lochneska'): TU[1].hide_render=True
def po_l(): TU[1].hide_render=False
plny('lochneska',6.4,(600,940,560,1110),lochn_,po=po_l)
TU[1].is_holdout=False; TU[1].visible_camera=False

# ---- 10. andílek
zare=emise('#ffe2ae',1.5); kri,t4,o4=mat('kridla'); e4=t4.nodes.new('ShaderNodeEmission'); e4.inputs[0].default_value=(*lin('#fff0d0'),1); e4.inputs[1].default_value=.75; r4=t4.nodes.new('ShaderNodeBsdfTransparent'); m4=t4.nodes.new('ShaderNodeMixShader'); m4.inputs[0].default_value=.42; t4.links.new(r4.outputs[0],m4.inputs[1]); t4.links.new(e4.outputs[0],m4.inputs[2]); t4.links.new(m4.outputs[0],o4.inputs[0]); svat=emise('#ffc040',3.0); sat=mt('sat','#fff3dc',.7,Emission_Color=(*lin('#ffd9a0'),1),Emission_Strength=.45); plet=mt('plet','#e8b090',.5,Emission_Color=(*lin('#ffb890'),1),Emission_Strength=.15); vl_=mt('vl','#d9a040',.7,Emission_Color=(*lin('#d08a20'),1),Emission_Strength=.2)
def andel(t):
    d=us(t,0,2.6); o_=us(t,5.0,7.6); x=3.9-1.55*d-1.9*o_; y=-.42; z=3.9-2.55*d+3.4*o_+.05*math.sin(t*3.1); nk=.5*(us(t,2.7,3.3)-us(t,4.6,5.1)); k=math.sin(t*15)*.45+.25; x+=.10*math.sin(t*1.9)*(1-(d-o_))
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(-nk*1.25,4,'Y')@Matrix.Rotation(-.55,4,'Z')
    def P(a,b,c): return tuple(M@Vector((a,b,c)))
    pr=[(.17,-.30),(.15,-.2),(.09,.0),(.06,.12),(.03,.16)]; o=loft(pr,.8,sat); o.matrix_world=M
    koule(P(0,-.01,.25),.095,plet); koule(P(.01,.03,.29),(.105,.10,.085),vl_)
    for i in range(16): a=i/16*2*math.pi; b=(i+1)/16*2*math.pi; hadice([P(.09*math.cos(a),.09*math.sin(a),.43),P(.09*math.cos(b),.09*math.sin(b),.43)],.010,svat,3)
    for s_ in (-1,1):
        w=[P(.03*s_,.06,.10),P(s_*(.18+.05*k),.10,.32+.16*k),P(s_*.42,.14,.34+.30*k),P(s_*.46,.14,.18+.30*k),P(s_*.36,.13,.03+.20*k),P(s_*.24,.11,-.05+.1*k),P(.04*s_,.07,-.02)]; plocha_(w,[tuple(range(7))],kri)
        hadice([P(.07*s_,-.02,.11),P(.12*s_-.03,-.10,.03),P(.04*s_-.10,-.16,.02)],[.026,.022,.02],sat)
    rn=random.Random(4)
    for i in range(14):
        s_=(t*.7+rn.random())%1; koule((x+rn.uniform(-.22,.22)+.06*math.sin(t*2+i),y,z-.3-s_*.8),.011*(1-s_),svat)
klip('andilek',7.6,(1000,2048,0,900),80,andel,56)

# ---- 11. dárek od Ježíška
da=mt('darek','#8a1a1e',.45); st_=mt('stuha','#e0b050',.28,Metallic=.7); jis=emise('#ffd070',4)
def darek(t):
    rn=random.Random(9); p=t/2.6; jx=lambda q_:-7.5+12.5*q_; jz=lambda q_:4.2-2.9*math.sin(math.pi*min(1,max(0,q_)))**1.5+.4*math.sin(q_*9)
    for i in range(110):
        t_0=rn.random()*2.6; s_=t-t_0; r1,r2,r3=rn.uniform(-.25,.25),rn.uniform(-.25,.25),rn.uniform(.6,1.5)
        if 0<s_<r3: q_=t_0/2.6; koule((jx(q_)+r1*(1+s_),2.4+r2,jz(q_)+r2-.55*s_*s_+r1*.6),(.034*(1-s_/r3)*(1+.6*math.sin(t*22+i)),)*3,jis)
    if p<1.05: koule((jx(p),2.4,jz(p)),.10,jis)
    g=us(t,1.15,1.75)-us(t,3.6,4.1); 
    if 1.1<t<1.9 or t>3.5:
        for i in range(26): a=rn.random()*6.28; rr=(t-1.15 if t<2.5 else t-3.6)*1.5; ss=max(0,1-rr/1.2); koule((-1.55+math.cos(a)*rr*rn.random()*1.3,2.2,.5+math.sin(a)*rr*rn.random()),.03*ss if rr>0 else .001,jis)
    if g>.02:
        s_=g*(1+.12*math.sin(math.pi*g)); X,Y=-1.55,2.2; a=.72*s_; b=.62*s_
        def kv(x0,x1,y0,y1,z0,z1,m):
            c,si=math.cos(.35),math.sin(.35); v=[(X+x*c-y*si,Y+x*si+y*c,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; plocha_(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
        kv(-a,a,-b,b,0,.85*s_,da); kv(-a*1.04,a*1.04,-b*1.04,b*1.04,.72*s_,.92*s_,da); kv(-.10*s_,.10*s_,-b*1.06,b*1.06,-.0,.935*s_,st_); kv(-a*1.06,a*1.06,-.10*s_,.10*s_,0,.935*s_,st_)
        for u_ in (-1,1): hadice([(X,Y,.94*s_),(X+.34*u_*s_,Y-.05,1.35*s_),(X+.62*u_*s_,Y,1.12*s_),(X+.3*u_*s_,Y+.02,.96*s_),(X,Y,.95*s_)],[.05*s_,.085*s_,.09*s_,.08*s_,.05*s_],st_)
klip('darek',4.6,(0,1500,60,900),62,darek,56)

# ==== hrdinská fantasy (vlastní motivy ze severských mýtů)
zlp=mt('prsten','#e0aa3e',.12,Metallic=1)
def torus(R,r,m,M,n1=64,n2=16,pl=.75):
    v=[];f=[]
    for a in range(n1):
        for b in range(n2): A=2*math.pi*a/n1;B=2*math.pi*b/n2; q_=R+r*pl*math.cos(B); v.append((q_*math.cos(A),r*1.5*math.sin(B),q_*math.sin(A)))
    for a in range(n1):
        for b in range(n2): f.append((a*n2+b,a*n2+(b+1)%n2,((a+1)%n1)*n2+(b+1)%n2,((a+1)%n1)*n2+b))
    o=plocha_(v,f,m,True); o.matrix_world=M; return o
def prsten(t):
    R=.19; r=.032; p=min(1,t/2.3); s_=1-(1-p)**1.8; x=6.6-6.1*s_; y=-1.95; w=max(0,t-2.2); pad=us(t,3.4,4.6); toc=(w*7-w*w*.75) if w<4.4 else 0; toc=min(w,4.4)*7-min(w,4.4)**2*.75
    nk=pad*(math.pi/2-.02)+(.12*math.sin(t*17)*(pad>0)*(1-pad)); z=(R+r)*math.cos(nk)+r*1.5*math.sin(nk)+.002
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(toc,4,'Z')@Matrix.Rotation(nk,4,'X')@Matrix.Rotation(-(1-s_)*6.1/R,4,'Y'); torus(R,r,zlp,M)
klip('prsten',5,(840,2048,760,1152),100,prsten,96)
run=emise('#7fc8ff',1); RUNY=[[((0,0),(0,1)),((0,1),(.45,.7)),((0,.62),(.45,.32))],[((0,0),(0,1)),((.5,0),(.5,1)),((0,.7),(.5,.35))],[((.25,0),(.25,1)),((.25,1),(0,.7)),((.25,1),(.5,.7))],[((0,0),(0,1)),((0,1),(.5,.72)),((.5,.72),(0,.5)),((0,.5),(.5,0))],[((0,0),(.5,1)),((.5,0),(0,1))],[((.25,0),(.25,1)),((0,.62),(.5,.38))],[((0,.5),(.25,1)),((.25,1),(.5,.5)),((.5,.5),(.25,0)),((.25,0),(0,.5))],[((0,0),(0,1)),((0,.5),(.5,1)),((0,.5),(.5,0))]]
RM=[emise('#7fc8ff',0) for _ in RUNY]
def runy(t):
    for i,(rr,m) in enumerate(zip(RUNY,RM)):
        j=us(t,.3+i*.32,1.2+i*.32)*(1-us(t,5.2+i*.12,6.6+i*.12)); m.node_tree.nodes['Emission'].inputs[1].default_value=2.4*j*(1+.18*math.sin(t*5+i*2)); 
        if j<.01: continue
        x=-2.62; zr=3.05-i*.485   # svislý sloupec mezi poličkou a trubkou
        for a,b in rr: hadice([(x+a[0]*.40,YS-.2,zr+a[1]*.33),(x+b[0]*.40,YS-.2,zr+b[1]*.33)],.026,m)
klip('runy',7.6,(540,860,240,840),85,runy,48)
def orel(t):
    x=16-32*t/4.2; z=3.5-.5*math.sin(t*1.2); y=YS-2.5; k=.55*math.sin(t*2.9)+.35; q=lambda a,b:(x+a,y,z+b)
    hadice([q(-2.0,.1),q(-1.1,.12),q(0,0),q(1.2,.02)],[.22,.42,.55,.25],stin); koule(q(-2.1,.18),(.36,.2,.30),stin); hadice([q(-2.35,.2),q(-2.7,.12),q(-2.75,-.08)],[.13,.09,.02],stin); plocha_([q(1.0,.2),q(2.6,.55),q(2.8,.1),q(2.6,-.35),q(1.0,-.15)],[(0,1,2,3,4)],stin)
    for f_,d in ((1,0),(.85,.35)):
        w=[q(-.9+d,.15)]
        L_=[(-1.0,.45),(-.7,.85),(-.1,1.0)]+[c for i in range(5) for c in ((.12+i*.18,1.10-i*.10),(.12+i*.16,.86-i*.10))]+[(1.0,.0)]
        w=[q(a+d,b*4.4*k*f_+.05) for a,b in [(-.9,.02)]+L_]; plocha_(w,[tuple(range(len(w)))],stin)
klip('orel',4.2,(0,2048,0,760),40,orel,24)
kura,tk_,bk_=bsdf('kura',Roughness=.95); nk_=tk_.nodes.new('ShaderNodeTexNoise'); nk_.inputs['Scale'].default_value=1.6; nk_.inputs['Detail'].default_value=9; mk_=tk_.nodes.new('ShaderNodeMapping'); mk_.inputs['Scale'].default_value=(3.5,3.5,.45); ck_=tk_.nodes.new('ShaderNodeTexCoord'); tk_.links.new(ck_.outputs['Object'],mk_.inputs[0]); tk_.links.new(mk_.outputs[0],nk_.inputs[0]); rk_=tk_.nodes.new('ShaderNodeValToRGB'); rk_.color_ramp.elements[0].position=.4; rk_.color_ramp.elements[0].color=(*lin('#1c120b'),1); rk_.color_ramp.elements[1].position=.62; rk_.color_ramp.elements[1].color=(*lin('#75563a'),1); tk_.links.new(nk_.outputs[0],rk_.inputs[0]); tk_.links.new(rk_.outputs[0],bk_.inputs['Base Color']); uk_=tk_.nodes.new('ShaderNodeBump'); uk_.inputs['Strength'].default_value=.9; uk_.inputs['Distance'].default_value=.3; tk_.links.new(nk_.outputs[0],uk_.inputs['Height']); tk_.links.new(uk_.outputs[0],bk_.inputs['Normal']); mech=mt('mech','#4d5a26',.95)
def strom(t):
    x=13-26*t/10; f=t*2.1; y=7.6; z=.18*abs(math.sin(f)); ro=random.Random(3)
    hadice([(x+.5*math.sin(f),y,-7),(x+.2,y,-2.5+z),(x,y,1.5+z),(x-.15,y,5+z),(x-.1,y,9+z)],[1.9,1.5,1.6,1.9,2.3],kura)
    for i in range(7): a=ro.uniform(-1.1,1.1); hadice([(x+a*1.4,y-1.2,-3+z),(x+a*1.15,y-1.55,.8+z),(x+a*1.3,y-1.7,3.5+z),(x+a*1.6,y-1.6,7+z)],[.32,.22,.26,.34],kura)
    for s_ in (-1,1):
        w=.7*math.sin(f+(0 if s_>0 else math.pi)); hadice([(x+1.4*s_,y,6.4+z),(x+2.5*s_,y-.5,4.2+z),(x+2.7*s_+w,y-1.3,1.9+z)],[.65,.42,.33],kura)
        for i in range(4): hadice([(x+2.7*s_+w,y-1.3,2.0+z),(x+(2.55+.22*i-.3)*s_+w,y-1.6,1.1+z),(x+(2.5+.34*i-.4)*s_+w,y-1.5,.25+z)],[.16,.11,.03],kura)
        hadice([(x+1.6*s_,y,5.4+z),(x+2.9*s_,y+.2,6.6+z),(x+3.4*s_,y,8.4+z)],[.35,.2,.1],kura)
    for i in range(34): a=ro.uniform(-2.2,2.2); koule((x+a,y-1.2+ro.uniform(-.5,.2),ro.uniform(-1,6.8)+z),(ro.uniform(.12,.42),.16,ro.uniform(.08,.2)),mech)
    for i in range(16): s_=ro.choice((-1,1)); koule((x+s_*ro.uniform(2.4,3.7),y,ro.uniform(5.0,7.2)+z),(ro.uniform(.2,.38),.1,ro.uniform(.12,.2)),mech,(ro.random(),ro.random(),0))
klip('strom',10,(0,2048,0,860),50,strom)
poc=emise('#ff9a38',14); poc2=emise('#ff6a1c',5); drz_=mt('topor','#2a1a10',.9); plast_=mt('plast','#1a1614',.95)
def pruvod(t):
    for i in range(7):
        x=-9.5-i*2.9+t*3.9; 
        if not -11<x<11: continue
        y=8.6+.5*(i%2); b=.13*abs(math.sin(t*6+i*1.3)); hh=.2*math.sin(i*2.2)
        loft([(1.05,-4),(1.0,-1.2),(.86,.6),(.55,1.3),(.42,1.5)],.8,plast_,(x,y,b+hh)); koule((x,y,1.95+b+hh),(.52,.5,.58),plast_); loft([(.56,0),(.40,.45),(.03,1.05)],.95,plast_,(x,y,2.05+b+hh))
        hx=x+.85; hadice([(x+.6,y-.2,1.0+b+hh),(hx,y-.55,1.6+b+hh)],[.24,.18],plast_); hadice([(hx,y-.6,.5+b+hh),(hx+.06,y-.6,2.9+b+hh)],[.07,.10],drz_)
        fl=.9+.18*math.sin(t*23+i*5)+.1*math.sin(t*37+i); koule((hx+.07+.04*math.sin(t*19+i),y-.6,3.25+b+hh+.08*fl),(.17,.15,.34*fl),poc); koule((hx+.07,y-.55,3.2+b+hh),(.26,.2,.42*fl),poc2)
klip('pruvod',9,(0,2048,0,860),50,pruvod)
pav=mt('pavouk','#0c0a09',.35); vlk=mt('vlakno','#b8b0a0',.4)
def pavouk(t):
    d=us(t,.0,3.2)-us(t,5.2,7.4); x=-.95+.10*math.sin(t*1.4); y=1.9; z=5.4-3.5*d+.05*math.sin(t*5); 
    hadice([(-.95,y,7),(x,y,z+.2)],.006,vlk); koule((x,y,z),(.17,.17,.22),pav); koule((x,y-.05,z-.25),(.10,.10,.10),pav)
    for s_ in (-1,1):
        for i in range(4): k=.07*math.sin(t*8+i*1.7+s_); a=-.5+i*.38; hadice([(x+.07*s_,y,z-.18),(x+(.32+k)*s_,y-.05,z-.12+a*.55+.18),(x+(.44+k)*s_,y-.05,z-.30+a*.85)],[.024,.018,.007],pav)
klip('pavouk',7.4,(600,940,0,760),75,pavouk,56)
# ==== slovanské pověsti
blud=[emise(b,s_) for b,s_ in (('#a8ffb0',5),('#d8ffa0',4),('#90f0d8',4.5),('#c0ffb8',4))]; hal,t5,o5=mat('halo'); e5=t5.nodes.new('ShaderNodeEmission'); e5.inputs[0].default_value=(*lin('#8af0a0'),1); e5.inputs[1].default_value=.5; l5=t5.nodes.new('ShaderNodeLayerWeight'); l5.inputs[0].default_value=.5; p5=t5.nodes.new('ShaderNodeMath'); p5.operation='SUBTRACT'; p5.inputs[0].default_value=1; t5.links.new(l5.outputs['Facing'],p5.inputs[1]); p6=t5.nodes.new('ShaderNodeMath'); p6.operation='POWER'; p6.inputs[1].default_value=3.0; t5.links.new(p5.outputs[0],p6.inputs[0]); r5=t5.nodes.new('ShaderNodeBsdfTransparent'); m5=t5.nodes.new('ShaderNodeMixShader'); p7=t5.nodes.new('ShaderNodeMath'); p7.operation='MULTIPLY'; p7.inputs[1].default_value=.42; t5.links.new(p6.outputs[0],p7.inputs[0]); t5.links.new(p7.outputs[0],m5.inputs[0]); t5.links.new(r5.outputs[0],m5.inputs[1]); t5.links.new(e5.outputs[0],m5.inputs[2]); t5.links.new(m5.outputs[0],o5.inputs[0])
def bludicky(t):
    al=us(t,0,1.2)-us(t,8.0,9.4)
    for i in range(6):
        x=-4.6+i*1.75+1.1*math.sin(t*.55+i*2.1)+.25*math.sin(t*1.7+i); y=3.0+1.6*math.sin(i*1.9+t*.3); z=1.5+.75*math.sin(t*.8+i*1.3)+.35*math.sin(i*4.); p_=al*(.75+.25*math.sin(t*2.6+i*2))
        if p_>.02: koule((x,y,z),.075*p_,blud[i%4]); koule((x,y,z),.42*p_,hal)
klip('bludicky',9.4,(0,2048,180,960),50,bludicky,40)
net=mt('netopyr','#141012',.7)
def netopyr(t):
    p=t/3.6; x=-9+18*p; y=5.0-1.5*math.sin(p*3.14); z=2.9+.9*math.sin(p*7.5); k=math.sin(t*21); Z0=len(TMP); koule((x,y,z),(.24,.2,.2),net); koule((x+.24,y,z+.1),(.14,.13,.13),net)
    for s_ in (-1,1):
        loft([(.05,0),(.004,.16)],.5,net,(x+.25,y+.06*s_,z+.18)); c=[(0,.10),(-.05,.5),(.10,.95),(-.18,1.45),(-.32,1.0),(-.42,.72),(-.42,.45),(-.36,.1)]; w=[(x+a,y+s_*b*.75,z+b*(.55*k+.12)) for a,b in c]; plocha_(w,[tuple(range(8))],net)
    bpy.context.view_layer.update(); T_=Matrix.Translation((x,y,z))@Matrix.Scale(1.7,4)@Matrix.Rotation(.55,4,'Z')@Matrix.Translation((-x,-y,-z))
    for o in TMP[Z0:]: o.matrix_world=T_@o.matrix_world
klip('netopyr',3.6,(0,2048,120,960),50,netopyr,40)
bank=sklo('bankal',1.45); tek,_t,tb=bsdf('tk',Base_Color=(*lin('#1c7a3a'),1),Roughness=.15,Emission_Color=(*lin('#35d070'),1)); tek2,_t2,tb2=bsdf('tk2',Base_Color=(*lin('#4a1c8a'),1),Roughness=.15,Emission_Color=(*lin('#9a50ff'),1)); pari,t7,o7=mat('para'); kork=mt('korek3','#a87a48',.85)
def lektvar(t):
    x,y=1.05,-1.75; g=us(t,0,.8)-us(t,6.4,7.2); 
    if g<.02: return
    s_=.92*g*(1+.10*math.sin(math.pi*g)); z=0
    zm=us(t,3.0,3.6); tm=tek2 if zm>.5 else tek; sv=(.9 if zm<=.5 else 1.0)*(1+1.8*math.exp(-((t-3.3)/.25)**2)); (tb2 if zm>.5 else tb).inputs['Emission Strength'].default_value=.30*sv
    loft([(.06,.0),(.20,.012),(.245,.08),(.25,.2),(.20,.34),(.09,.43),(.075,.62),(.095,.64),(.095,.665),(.06,.665)],1,mt('sk7','#cfe0d8',.05,Transmission_Weight=1.0,IOR=1.12),(x,y,z)).scale=(s_,)*3
    loft([(.05,.03),(.19,.035),(.228,.09),(.232,.2),(.20,.29),(.02,.292)],1,tm,(x,y,z)).scale=(s_,)*3; loft([(.055,.58),(.065,.7),(.05,.76),(.01,.765)],1,kork,(x+.0,y,z+.35*max(0,math.sin((t-3.3)*2.2)) *(3.3<t<4.72)*s_)).scale=(s_,)*3
    rn=random.Random(2)
    for i in range(16): q_=(t*(.5+rn.random()*.6)+rn.random())%1; koule((x+rn.uniform(-.13,.13)*s_,y-.16*s_,(.05+.22*q_)*s_),.016*s_,blud[0] if zm<=.5 else blud[1])
    if 3.2<t<6.2:
        for i in range(12): q_=((t-3.2)*.55+i/12)%1; koule((x+.10*math.sin(q_*7+i)*(q_+.2),y,.75*s_+q_*1.3),(.05+.13*q_)*(1-q_)*1.6,hal)
klip('lektvar',7.2,(1100,1360,440,1100),100,lektvar,96)
vod=mt('vodnik','#9cc884',.25,Coat_Weight=.8); neht=mt('neht','#c8d0a0',.25); kap=mt('kapka','#cfe8e0',.02,Transmission_Weight=1.0,IOR=1.3)
def vodnik(t):
    v=us(t,.2,1.2)-us(t,5.6,6.4); x,y=4.35,4.25; dz=-1.6*(1-v); po=.55*(us(t,2.0,2.6)-us(t,4.6,5.2))
    hadice([(x+.1,y+1.0,-1.6+dz),(x,y+.35,-.25+dz),(x,y-.10-po,.17+dz)],[.34,.25,.24],vod); koule((x,y-.25-po,.26+dz),(.44,.44,.13),vod)
    for i in range(4):
        a=(i-1.5)*.24; kl=max(0,math.sin((t-2.7)*9-i*.9))*.22*(2.7<t<4.6); b=(x+a*1.15,y-.6-po,.24+dz); c=(x+a*1.5,y-1.0-po,.33+kl+dz); d=(x+a*1.7,y-1.42-po,.07+kl*1.3+dz); hadice([b,c,d],[.13,.115,.085],vod); koule((d[0],d[1]-.03,d[2]+.05),(.07,.09,.04),neht)
        if i<3: plocha_([b,c,(x+(a+.24)*1.5,y-1.0-po,.31+dz),(x+(a+.24)*1.15,y-.6-po,.24+dz)],[(0,1,2,3)],vod,True)
    hadice([(x+.38,y-.2-po,.22+dz),(x+.72,y-.5-po,.28+dz),(x+.80,y-.85-po,.09+dz)],[.13,.115,.085],vod)
    bpy.context.view_layer.update(); T_=Matrix.Translation((x,y,0))@Matrix.Scale(1.5,4)@Matrix.Translation((-x,-y,0))
    for o in TMP: o.matrix_world=T_@o.matrix_world
    rn=random.Random(8)
    if v>.6:
        for i in range(9): koule((x+rn.uniform(-.8,.9),y-.5-po*.5-rn.uniform(0,1.0),.01),(.07*rn.uniform(.5,1.3),.06,.018),kap)
klip('vodnik',6.6,(1380,2048,480,1010),80,vodnik,72)
zav,t8,o8=mat('zavoj'); e8=t8.nodes.new('ShaderNodeEmission'); e8.inputs[0].default_value=(*lin('#cfe0ea'),1); e8.inputs[1].default_value=.42; l8=t8.nodes.new('ShaderNodeLayerWeight'); l8.inputs[0].default_value=.4; n8=t8.nodes.new('ShaderNodeTexNoise'); n8.inputs['Scale'].default_value=1.3; q8=t8.nodes.new('ShaderNodeMath'); q8.operation='MULTIPLY_ADD'; q8.inputs[1].default_value=.42; q8.inputs[2].default_value=.05; t8.links.new(l8.outputs['Facing'],q8.inputs[0]); w8=t8.nodes.new('ShaderNodeMath'); w8.operation='MULTIPLY'; t8.links.new(q8.outputs[0],w8.inputs[0]); w8.inputs[1].default_value=1; r8=t8.nodes.new('ShaderNodeBsdfTransparent'); m8=t8.nodes.new('ShaderNodeMixShader'); t8.links.new(w8.outputs[0],m8.inputs[0]); t8.links.new(r8.outputs[0],m8.inputs[1]); t8.links.new(e8.outputs[0],m8.inputs[2]); t8.links.new(m8.outputs[0],o8.inputs[0])
def pani(t):
    x=-9.5+19*t/10; y=8.2; al=(us(t,.3,2.5)-us(t,7.5,9.6))*(1+.15*math.sin(t*2)); w8.inputs[1].default_value=max(0,al); z=-1.6+.18*math.sin(t*1.3)
    P_=[(2.3,-3),(1.9,-1),(1.25,1.2),(.82,2.7),(1.05,3.7),(.98,4.3),(.42,4.75),(.36,5.0),(.56,5.4),(.60,5.8),(.42,6.25),(.04,6.4)]; loft(P_,.7,zav,(x,y,z),(0,-.05,0),(9,.10*math.sin(t*.7)+.10,1.5,3.5)); loft([(1.5,1.2),(1.2,3.6),(.80,5.2),(.74,5.9),(.5,6.42),(.04,6.55)],.8,zav,(x-.1,y,z),(0,-.09,0),(7,.09,4,3))
    for s_ in (-1,1): hadice([(x+.9*s_,y-.2,z+4.0),(x+1.2*s_+.3,y-.9,z+3.0),(x+.7+.3*s_,y-1.6,z+2.9)],[.24,.2,.1],zav)
    for i in range(2): hadice([(x-.6,y+.1,z+4.2-i*1.9),(x-2.2,y,z+4.5-i*.9+.4*math.sin(t*1.7+i)),(x-3.8-.3*i,y,z+4.4-i*.8+.7*math.sin(t*1.4+i+1))],[.34,.24,.03],zav)
klip('pani',10,(0,2048,0,860),45,pani,48)
hav=mt('havran','#15161f',.5); zob=mt('zobak','#1c1a18',.25); ocH=emise('#e8a040',.8)
def havran(t):
    pr=us(t,0,1.7); od=us(t,6.6,8.6); x=-2.0+(1-pr)*7.5-od*7.5; y=3.2; z=.55+(1-pr)*3.6+od*3.8; let_=1-min(us(t,1.4,2.0),1-us(t,6.4,6.8)); s0=1.0; n_=0 if t<6.4 else 0; sk_=.10*abs(math.sin((t-3.6)*9))*(3.6<t<4.3); z+=sk_
    hl_=.45*math.sin(t*3.1)*(1-let_); klov=us(t,4.6,4.9)-us(t,5.1,5.4); vpr=-1
    P=lambda a,b,c:(x+a*vpr*-1,y+b,z+c); P=lambda a,b,c:(x-a,y+b,z+c)
    koule(P(0,0,.0),(.62,.34,.36),hav,(0,.38*(1-let_*.7),0)); hadice([P(-.35,0,-.08),P(-.9,0,-.26),P(-1.35,0,-.40)],[.2,.17,.12],hav); hx,hz=.58-.12*klov*0+.15*klov,.42-.55*klov; hadice([P(.3,0,.12),P(.48,0,.28-.3*klov),P(hx,0,hz)],[.27,.23,.2],hav); koule(P(hx,0,hz),(.24,.21,.215),hav)
    dx_=math.cos(hl_*1.2); dy_=-abs(math.sin(hl_*1.2)); hadice([P(hx+.12*dx_,.12*dy_,hz-.01),P(hx+.34*dx_,.34*dy_,hz-.03-.12*klov),P(hx+.50*dx_,.5*dy_,hz-.10-.2*klov)],[.10,.07,.012],zob); koule(P(hx+.10,-.185,hz+.05),.030,ocH)
    if let_<.7:
        for b_ in (-.11,.11): hadice([P(.02,b_,-.28),P(.05,b_,-.53+sk_*0)],[.05,.028],zob); [hadice([P(.05,b_,-.52),P(.05+.2*math.cos(a),b_+.12*math.sin(a),-.535)],[.022,.012],zob) for a in (0,.7,-.7,3.14)]
    if let_>.02:
        k=math.sin(t*12)*.85+.15
        for b_ in (-1,1): c=[(.35,.1),(.32,.8),(.10,1.5),(-.15,2.0),(-.30,1.75),(-.38,1.5),(-.52,1.3),(-.55,1.0),(-.62,.7),(-.5,.1)]; w=[P(a,b_*(b*(.35+.65*let_)),b*k*1.15*let_+.1) for a,b in c]; plocha_(w,[tuple(range(10))],hav)
    if let_<.98: koule(P(-.12,-.25,.02),(.62,.13,.28),hav,(0,.42,0))
klip('havran',8.6,(0,1700,120,960),62,havran,60)

# ==== z vesmíru (vlastní motivy, žádný konkrétní seriál)
def prusv(n,barva,sila,kryt,z0=None,z1=None):
    # průsvitné světlo: vrací materiál a funkci (síla, krytí) pro animaci
    m,t_,o_=mat(n); e=t_.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(barva),1); e.inputs[1].default_value=sila; r_=t_.nodes.new('ShaderNodeBsdfTransparent'); x_=t_.nodes.new('ShaderNodeMixShader'); x_.inputs[0].default_value=kryt
    t_.links.new(r_.outputs[0],x_.inputs[1]); t_.links.new(e.outputs[0],x_.inputs[2]); t_.links.new(x_.outputs[0],o_.inputs[0]); kr=x_.inputs[0]
    if z0 is not None: # krytí směrem k výšce z1 mizí
        gm=t_.nodes.new('ShaderNodeNewGeometry'); sp=t_.nodes.new('ShaderNodeSeparateXYZ'); mr=t_.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=z0; mr.inputs['From Max'].default_value=z1; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0
        nb=t_.nodes.new('ShaderNodeMath'); nb.operation='MULTIPLY'; t_.links.new(gm.outputs['Position'],sp.inputs[0]); t_.links.new(sp.outputs[2],mr.inputs['Value']); t_.links.new(mr.outputs[0],nb.inputs[0]); nb.inputs[1].default_value=kryt; t_.links.new(nb.outputs[0],x_.inputs[0]); kr=nb.inputs[1]
    def nast(a,b): e.inputs[1].default_value=a; kr.default_value=max(0,min(1,b))
    return m,nast
ocel=mt('ocel','#c6cbd0',.38,Metallic=.7); bilk=mt('bilk','#e9e6de',.45); medV=mt('medV','#c8743c',.28,Metallic=1); tmav=mt('tmav','#15181d',.25); cervV=mt('cervV','#a32b22',.35); zlatV=mt('zlatV','#d9a441',.12,Metallic=1); sedV=mt('sedV','#7d838a',.6)
svC,svZ,svB,svO=emise('#ff5a3a',3),emise('#6dff8a',3),emise('#7fc8ff',3),emise('#ffc766',3)
def koule_M(M,loc,s_,m,rot=(0,0,0)): o=koule((0,0,0),1,m); s_=s_ if hasattr(s_,'__len__') else (s_,)*3; o.scale=(1,1,1); o.matrix_world=M@Matrix.Translation(loc)@Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X')@Matrix.Diagonal((*s_,1)); return o
def loft_M(M,prof,dy,m,**k): o=loft(prof,dy,m,**k); o.matrix_world=M; return o
def had_M(M,P,R,m,n=8): return hadice([tuple(M@Vector(p)) for p in P],R,m,n)

# ---- teleport s kosmonautem
slp,slpN=prusv('sloup','#a8d8ff',1.2,.0,.25,2.25)
def teleport(t):
    x,y=3.25,-.45; a1=us(t,0,.9)-us(t,1.6,2.5); a2=us(t,5.7,6.5)-us(t,7.1,7.9); sv=max(a1,a2); je=1.25<t<6.85
    if sv>.01:
        slpN(1.15*sv,.24*sv); loft([(.44,0),(.46,.02),(.45,1.2),(.40,1.9),(.30,2.5)],1,slp,(x,y,.004)); loft([(.24,0),(.25,.02),(.24,1.3),(.18,2.2)],1,slp,(x,y,.004))
        rn=random.Random(5)
        for i in range(90):
            p=(rn.random()+t*(.35+.5*rn.random()))%1; a=rn.uniform(0,6.28)+t*rn.uniform(-1,1); r_=.40*math.sqrt(rn.random()); f=sv*(.4+.6*abs(math.sin(t*9+i)))*math.sin(math.pi*p); koule((x+r_*math.cos(a),y+r_*math.sin(a),.03+1.9*p),(.011*f+.001,.011*f+.001,.024*f+.001),(svB,svO)[i%2])
    if je:
        ot=.55*math.sin((t-2.2)*1.5)*(us(t,2.2,2.6)-us(t,5.0,5.5)); mav=us(t,3.0,3.5)-us(t,5.0,5.5); dy_=.012*math.sin(t*4); M=Matrix.Translation((x,y,.0))@Matrix.Rotation(-.18+.35*ot,4,'Z')
        for s_ in (-1,1): had_M(M,[(.10*s_,0,.44),(.115*s_,-.01,.25),(.12*s_,0,.08)],[.10,.085,.08],bilk); koule_M(M,(.12*s_,-.04,.055),(.085,.13,.055),sedV); had_M(M,[(.115*s_,0,.17),(.115*s_,0,.20)],[.092,.092],medV,3)
        loft_M(M@Matrix.Translation((0,0,dy_)),[(.13,.40),(.185,.46),(.20,.60),(.205,.74),(.16,.84),(.09,.88)],.78,bilk); koule_M(M,(0,.17,.66+dy_),(.15,.09,.20),sedV)
        koule_M(M,(0,-.155,.66+dy_),(.085,.03,.055),tmav); [koule_M(M,(-.045+.045*i,-.185,.665+dy_),.012*(1+.4*math.sin(t*7+i*2)),(svC,svZ,svO)[i]) for i in range(3)]
        H=M@Matrix.Translation((0,0,1.02+dy_))@Matrix.Rotation(.6*ot,4,'Z')@Matrix.Rotation(-.06,4,'X'); koule_M(H,(0,0,0),(.195,.19,.19),bilk); koule_M(H,(0,-.075,.0),(.155,.13,.128),zlatV); had_M(H,[(.17,.02,.05),(.21,.02,.10),(.21,.02,.24)],[.012,.010,.008],sedV); koule_M(H,(.21,.02,.25),.017,svC)
        loft_M(M@Matrix.Translation((0,0,.855+dy_)),[(.125,0),(.135,.02),(.13,.05)],1,medV)
        k=math.sin(t*8.5)*.10; L=[(-.19,0,.78),(-.29,-.03,.62),(-.27,-.08,.45)]; P_=[(.19,0,.78),(.29+.05*mav,-.03,.62+.10*mav),(.27+(.10+k)*mav,-.08,.45+.62*mav)]
        for R_ in (L,P_): had_M(M,[(a,b,c+dy_) for a,b,c in R_],[.075,.065,.056],bilk); koule_M(M,(R_[2][0],R_[2][1],R_[2][2]+dy_),(.068,.06,.072),sedV)
klip('teleport',8,(1420,2048,360,1152),90,teleport,72)

# ---- létající talíř ochutná whisky
papr,paprN=prusv('paprsek','#8dffb0',1.0,0); kopu=sklo('kopule',1.12); mimo=mt('mimo','#78b86a',.45)
def talir(t):
    d=us(t,0,2.2); o_=us(t,5.9,7.4); x=6.4-4.45*d+(-6.5*o_*o_); z=4.4-1.95*d+2.4*o_*o_+.045*math.sin(t*3.3); y=-.35; nk=.38*(1-d)*math.sin(min(1,t/2.2)*math.pi)-.45*(us(t,5.7,6.3)); M=Matrix.Translation((x,y,z))@Matrix.Rotation(nk+.05*math.sin(t*2.6),4,'Y')@Matrix.Rotation(-.09,4,'X')
    loft_M(M,[(.10,-.13),(.22,-.12),(.44,-.045),(.60,.0),(.605,.018),(.45,.07),(.25,.115),(.22,.12)],1,ocel); loft_M(M,[(.225,.105),(.235,.12),(.225,.14)],1,medV); loft_M(M,[(.12,-.15),(.13,-.14),(.10,-.12)],1,svZ)
    loft_M(M,[(.215,.125),(.205,.20),(.16,.285),(.08,.33),(.01,.34)],1,kopu)
    oh=.25*math.sin(t*1.8); koule_M(M,(0,0,.205),(.085,.08,.095),mimo); koule_M(M,(0,0,.14),(.07,.06,.06),mimo)
    for s_ in (-1,1): koule_M(M@Matrix.Rotation(oh,4,'Z'),(.036*s_,-.070,.215),(.024,.016,.034*(.1 if 3.0<t<3.12 or 4.4<t<4.5 else 1)),tmav,(0,.3*s_,0)); had_M(M,[(.03*s_,0,.28),(.05*s_,0,.32)],[.008,.006],mimo,3); koule_M(M,(.052*s_,0,.322),.012,svO)
    for i in range(14): a=i/14*6.283+t*.9; koule_M(M,(.53*math.cos(a),.53*math.sin(a),-.012),.026,(svC,svO,svB)[(i+int(t*5))%3])
    b=us(t,2.5,3.1)-us(t,5.1,5.6)
    if b>.01:
        paprN(.9*b*(1+.12*math.sin(t*22)),.26*b); h_=z-.13; zd=.55; loft([(.20,0),(.205,.02),(.12,h_-zd)],1,papr,(x,y,zd)); rn=random.Random(6)
        for i in range(26): p=(rn.random()+t*(.5+.4*rn.random()))%1; a=rn.uniform(0,6.28)+t*3; r_=(.19-.08*p)*rn.random()**.5; koule((x+r_*math.cos(a),y+r_*math.sin(a),zd+.1+(h_-zd-.15)*p),(.013*b,.013*b,.018*b),svO)
klip('talir',7.4,(900,2048,0,960),80,talir,72)

# ---- raketa přistane na stole
plam,plamN=prusv('plamen','#ffb14a',5,.8); jadr=emise('#fff0c8',9); prac,pracN=prusv('prachR','#c9b8a0',.35,.2)
def raketa(t):
    x,y=3.3,-.25; d=min(1,t/2.6); h=4.6*(1-d)**2.2; v=us(t,5.0,7.6); h+=5.6*(max(0,(t-5.0)/2.6))**2.4 if t>5 else 0; tah=(1-us(t,2.5,2.8))+us(t,4.5,4.95); ot=.03*math.sin(t*5)*(h>.02); M=Matrix.Translation((x,y,h))@Matrix.Rotation(ot,4,'Y')@Matrix.Rotation(.35,4,'Z')
    loft_M(M,[(.13,.30),(.20,.38),(.27,.62),(.285,.85),(.25,1.12),(.17,1.36)],1,bilk); loft_M(M,[(.172,1.355),(.12,1.48),(.05,1.60),(.012,1.68)],1,medV); loft_M(M,[(.285,.72),(.292,.735),(.292,.78),(.286,.795)],1,medV); loft_M(M,[(.10,.20),(.135,.22),(.12,.31)],1,sedV); had_M(M,[(0,0,1.66),(0,0,1.84)],[.010,.006],ocel,3); koule_M(M,(0,0,1.85),.02,svC)
    for i in range(3): # stabilizátory jako nohy
        F=M@Matrix.Rotation(i*2.094-.5,4,'Z'); had_M(F,[(.22,0,.62),(.40,0,.45),(.47,0,.22),(.50,0,.03)],[.050,.052,.040,.030],medV); koule_M(F,(.50,0,.022),(.06,.06,.022),sedV); plocha_([tuple(F@Vector(p)) for p in ((.24,0,.58),(.41,0,.42),(.475,0,.2),(.30,0,.34),(.17,0,.36))],[(0,1,2,3,4)],cervV)
    W=M@Matrix.Rotation(-.35,4,'Z'); koule_M(W,(0,-.262,.98),(.095,.035,.095),medV); koule_M(W,(0,-.285,.98),(.07,.02,.07),svO if t%1.7>.12 else tmav)
    if tah>.02:
        fl=tah*(1+.15*math.sin(t*41)+.1*math.sin(t*67)); l=.75*fl if h>.8 else max(.02,min(.75*fl,h+.18)); plamN(5*tah,.75*tah); loft_M(M,[(.005,.24-l),(.05,.24-l*.75),(.095,.24-l*.35),(.085,.24)],1,plam); loft_M(M,[(.003,.24-l*.6),(.03,.24-l*.4),(.045,.24)],1,jadr)
    pr=max(us(t,1.9,2.5)*(1-us(t,2.6,4.2)),us(t,4.6,5.1)*(1-us(t,5.4,7.0)))
    if pr>.01:
        pracN(.45,.16*pr); rn=random.Random(8); st=max(0,t-1.9) if t<4.5 else max(0,t-4.6)
        for i in range(22): a=i/22*6.283+rn.uniform(-.1,.1); r_=.30+(.55+.4*rn.random())*(1-math.exp(-st*1.6)); koule((x+r_*math.cos(a),y+r_*.8*math.sin(a),.07+.05*st*rn.random()),(.17+.08*st,.17+.08*st,.10+.05*st),prac)
klip('raketa',7.6,(1380,2048,0,1152),80,raketa,64)

# ---- robot připije
whR=mt('whR','#c0701c',.12,Emission_Color=(*lin('#c0701c'),1),Emission_Strength=.25)
def robot(t):
    x=-6.6+5.0*us(t,0,2.8)+8.6*us(t,6.0,9.0); y=2.7; jede=us(t,0,.4)-us(t,2.4,2.8)+us(t,6.0,6.4); pri=us(t,3.3,3.9)-us(t,5.2,5.8); hl_=.45*(us(t,2.8,3.2)-us(t,5.4,5.9)); poh=.012*math.sin(t*26)*jede; M=Matrix.Translation((x,y,poh))@Matrix.Rotation(-.55*jede+.05,4,'Z')@Matrix.Rotation(-.05*(us(t,0,.5)-us(t,.5,1.1))+.09*(us(t,2.2,2.6)-us(t,2.6,3.1)),4,'Y')
    for s_ in (-1,1): # pásy
        had_M(M,[(-.30,.26*s_,.16),(.30,.26*s_,.16)],[.155,.155],tmav,4)
        for i in range(3): koule_M(M@Matrix.Translation(((i-1)*.25,.26*s_-.13*(s_<0)+.0,.16))@Matrix.Rotation(x/.12,4,'Y'),(0,0,0),(.085,.05,.085),medV)
    loft_M(M,[(.30,.26),(.36,.32),(.38,.60),(.36,.95),(.30,1.03),(.16,1.06)],.82,medV); loft_M(M,[(.385,.52),(.39,.53),(.39,.57),(.385,.58)],.82,ocel); koule_M(M,(0,-.30,.80),(.17,.05,.11),tmav)
    for i in range(4): koule_M(M,(-.10+.067*i,-.345,.80),(.017,.01,.017+.05*abs(math.sin(t*6+i*1.4))),svO)
    H=M@Matrix.Translation((0,0,1.10))@Matrix.Rotation(hl_*.5,4,'Z')@Matrix.Rotation(-.10*pri,4,'X'); had_M(H,[(0,0,-.08),(0,0,.08)],[.09,.09],ocel,3); loft_M(H,[(.24,.06),(.30,.10),(.31,.26),(.28,.42),(.18,.50),(.02,.52)],.85,ocel)
    mr=.12 if 1.5<t<1.62 or 4.5<t<4.62 or 7.2<t<7.3 else 1
    for s_ in (-1,1): koule_M(H,(.115*s_,-.245,.29),(.082,.05,.082),tmav); koule_M(H,(.115*s_,-.285,.29),(.05,.025,.05*mr),svB); koule_M(H,(.31*s_,0,.27),(.05,.09,.09),medV)
    had_M(H,[(-.09,-.265,.155),(0,-.275,.14+.0-.02*pri),(.09,-.265,.155)],[.012,.012,.012],tmav,4); had_M(H,[(0,0,.50),(.01,0,.62),(.03*math.sin(t*9)*jede,0,.74)],[.014,.011,.009],ocel,4); koule_M(H,(.03*math.sin(t*9)*jede,0,.76),.035,svC if t%.9<.5 else cervV)
    L=[(-.36,-.05,.88),(-.55,-.12,.66),(-.50,-.30,.50)]; P_=[(.36,-.05,.88),(.60-.02*pri,-.16,.70+.10*pri),(.56,-.38,.72+.62*pri)]
    for R_ in (L,P_): had_M(M,R_,[.05,.045,.045],ocel); koule_M(M,R_[0],.085,medV); koule_M(M,R_[1],.062,medV); koule_M(M,R_[2],(.07,.07,.06),medV)
    G=M@Matrix.Translation(Vector(P_[2])+Vector((0,-.06,.03)))@Matrix.Rotation(.16*math.sin((t-3.9)*5)*(pri>.9),4,'Y'); loft_M(G,[(.09,0),(.10,.01),(.108,.20),(.10,.20),(.092,.025),(.01,.025)],1,mt('skR','#dfe8ea',.05,Transmission_Weight=1.0,IOR=1.12)) if 'skR' not in bpy.data.materials else loft_M(G,[(.09,0),(.10,.01),(.108,.20),(.10,.20),(.092,.025),(.01,.025)],1,bpy.data.materials['skR']); loft_M(G,[(.02,.028),(.088,.03),(.095,.11),(.01,.111)],1,whR)
    for s_ in (-1,1): had_M(M,[(P_[2][0]+.02*s_,P_[2][1]-.02,P_[2][2]+.03),(P_[2][0]+.12*s_,P_[2][1]-.05,P_[2][2]+.08),(P_[2][0]+.09*s_,P_[2][1]-.16,P_[2][2]+.10)],[.022,.022,.018],ocel,5)
klip('robot',9,(0,2048,330,900),65,robot,64)

# ---- hologram planety
hol,holN=prusv('holo','#58c8ff',1.1,.16); hoc,hocN=prusv('holoC','#8fe0ff',2.0,.8); hok,hokN=prusv('holoK','#4ab0ff',.6,.06,.0,1.9); hor,horN=prusv('holoR','#ffb870',1.5,.6)
def planeta(t):
    j=(us(t,.5,1.7)-us(t,7.8,8.8)); bl=1 if not (1.1<t<1.2 or 5.3<t<5.36 or 8.1<t<8.2) else .35; pd=us(t,0,.5)-us(t,8.6,9.2); x,y,z=-1.25,1.6,2.15+.04*math.sin(t*1.3); Z_=(x,y,0)
    if pd>.02: loft([(.26*pd,0),(.28*pd,.012),(.24*pd,.05),(.17*pd,.06)],1,tmav,Z_); loft([(.15*pd,.058),(.16*pd,.064),(.01,.066)],1,svB,Z_)
    if j<.02: return
    k=j*bl; holN(1.0*k,.17*k); hocN(1.9*k,.75*k); hokN(.55*k,.09*k); horN(1.5*k,.55*k); r_=.60*(.55+.45*j); loft([(.13,0),(.14,.02),(r_*1.55,z-.05)],1,hok,(x,y,.07))
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(.38,4,'Y')@Matrix.Rotation(.28,4,'X')@Matrix.Rotation(t*.55,4,'Z'); koule_M(M,(0,0,0),r_,hol); koule_M(M,(0,0,0),r_*.86,hol)
    def kruh(M_,R_,zz,w,m,n=40,a0=0,a1=6.2832,osa=None): had_M(M_,[(R_*math.cos(a0+(a1-a0)*i/n),R_*math.sin(a0+(a1-a0)*i/n),zz) for i in range(n+1)],[w]*(n+1),m,2)
    for f in (-60,-30,0,30,60): fr=math.radians(f); kruh(M,r_*math.cos(fr),r_*math.sin(fr),.006,hoc)
    for i in range(6): kruh(M@Matrix.Rotation(i*math.pi/6,4,'Z')@Matrix.Rotation(math.pi/2,4,'X'),r_,0,.005,hoc)
    rn=random.Random(12) # kontinenty z teček
    for i in range(90):
        a,b=rn.gauss((i%4)*1.6,.30),rn.gauss((-.4,.5,.1,-.1)[i%4],.24); koule_M(M,(r_*1.01*math.cos(b)*math.cos(a),r_*1.01*math.cos(b)*math.sin(a),r_*1.01*math.sin(b)),.026,hor)
    R0=Matrix.Translation((x,y,z))@Matrix.Rotation(.38,4,'Y')@Matrix.Rotation(.28,4,'X')
    for i,q_ in enumerate((1.42,1.52,1.60,1.74,1.80)): kruh(R0,r_*q_,0,.012 if i in(1,3) else .006,hoc if i%2 else hor,56)
    for i,(q_,rych,rr) in enumerate(((2.05,1.1,.075),(1.95,-.7,.05))): a=t*rych+i*2; koule_M(R0,(r_*q_*math.cos(a),r_*q_*math.sin(a),0),rr,hoc)
klip('planeta',9.2,(150,1090,180,1000),85,planeta,72)

# ---- skok nadsvětelnou rychlostí: stěna zmizí a za barem je vesmír
tma,tmaN=prusv('vesmir','#03050c',1.0,0); hvM=[prusv('hv%d'%i,b,6,1) for i,b in enumerate(('#ffffff','#a8ccff','#ffe0b8'))]; mlh,mlhN=prusv('mlhV','#3a4a9a',.25,.1); zab,zabN=prusv('zablesk','#dfeaff',3,0)
def skok(t):
    v=us(t,0,1.4)-us(t,6.4,7.8); 
    if v<.004: return
    sx,sz=.35,3.05; tmaN(1.0,.96*v); plocha_([(-14,11.2,-4),(14,11.2,-4),(14,11.2,12),(-14,11.2,12)],[(0,1,2,3)],tma)
    rych=us(t,2.0,3.6)-us(t,4.6,5.4); ujeto=.10*t+ (0 if t<2 else 1)*(1.9*max(0,min(t,5.4)-2.0)*.8); rn=random.Random(77)
    for i,(m_,f) in enumerate(hvM): f(5.5*v*(1+.6*rych),v)
    for i in range(230):
        a=rn.uniform(0,6.283); f=(rn.random()+ujeto*(.45+.55*rn.random()))%1; r_=.25+9.5*f*f; vel=(.007+.020*rn.random()**3)*(.45+.8*f); l=(.02+2.6*f*rych*(.5+.5*rn.random())); ca,sa=math.cos(a),math.sin(a)*.8; k=min(1,f*6)*min(1,(1-f)*8)
        if k<.03: continue
        A=(sx+ca*r_,11.0,sz+sa*r_); m_=hvM[i%3][0]
        if rych<.03: koule(A,vel*1.5*k,m_)
        else: hadice([A,(A[0]+ca*l*.5,11.0,A[2]+sa*l*.5),(A[0]+ca*l,11.0,A[2]+sa*l)],[vel*.4*k,vel*k,vel*1.1*k],m_,3)
    zb=math.exp(-((t-5.15)/.16)**2)
    if zb>.02: zabN(.9*zb,.16*zb); plocha_([(-14,10.6,-4),(14,10.6,-4),(14,10.6,12),(-14,10.6,12)],[(0,1,2,3)],zab)
klip('skok',7.8,(0,2048,0,860),50,skok,40)

print('KONEC',flush=True)
