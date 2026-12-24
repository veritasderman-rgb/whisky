# Lidé v zátiší: host, dudák, průvod, bílá paní. Postavy Microsoft Rocketbox (MIT), pohyb předpočítaný v lide/*.py (npz: body v každém snímku)
KL=os.path.join(K0,'modely','lide')
def rozbal(d,p='t_'):
    lo_,hi=d[p+'lo'],d[p+'hi']; q=np.cumsum(d[p+'d'],0,dtype=np.int16).transpose(0,2,1); return lambda i: lo_+(q[min(i,len(q)-1)].astype(np.float32)+32768)/65535*(hi-lo_)
FST=S.camera.data.dof.aperture_fstop
def ostrost(k): S.camera.data.dof.aperture_fstop=FST*k # postava o kus ostřejší než pozadí, ať je vidět do tváře
LC=bpy.data.collections.new('lide')
def jenlidi(jm,*a):
    o=svetlo(jm,*a)
    if o.light_linking.receiver_collection is None: o.light_linking.receiver_collection=LC
    return o
def tkm(n,rough=.75,norm=.8,spec=.25,barva=None,sub=0):
    m,t,b=bsdf('tk_'+n,Roughness=rough); b.inputs['Specular IOR Level'].default_value=spec; f=os.path.join(KL,n+'_color'); p='opacity' in n
    x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(f+('.png' if p else '.jpg')); c=x.outputs[0]
    if barva: # přebarvení látky: jas textury × barva
        g=t.nodes.new('ShaderNodeRGBToBW'); t.links.new(c,g.inputs[0]); q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=barva[1]; t.links.new(g.outputs[0],q.inputs[0]); h=t.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[6].default_value=(0,0,0,1); h.inputs[7].default_value=(*lin(barva[0]),1); t.links.new(q.outputs[0],h.inputs[0]); c=h.outputs[2]
    t.links.new(c,b.inputs['Base Color'])
    if p: t.links.new(x.outputs[1],b.inputs['Alpha'])
    elif norm:
        y=t.nodes.new('ShaderNodeTexImage'); y.image=bpy.data.images.load(os.path.join(KL,n+'_normal.jpg')); y.image.colorspace_settings.name='Non-Color'; z=t.nodes.new('ShaderNodeNormalMap'); z.inputs[0].default_value=norm; t.links.new(y.outputs[0],z.inputs[1]); t.links.new(z.outputs[0],b.inputs['Normal'])
    if sub: b.inputs['Subsurface Weight'].default_value=sub; b.inputs['Subsurface Radius'].default_value=(.10,.04,.02); b.inputs['Subsurface Scale'].default_value=.6
    return m
class Kuze:
    """síť s předpočítanými body: ukaz(body)"""
    def __init__(s,jm,F,n,mats,mi=None,uv=None,sub=1,hladce=True,nv=None):
        me=bpy.data.meshes.new(jm); nv=nv or int(F.max())+1; me.vertices.add(nv); me.loops.add(len(F)); me.loops.foreach_set('vertex_index',F.astype(np.int32)); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(n)[:-1]]).astype(np.int32))
        if uv is not None: u=me.uv_layers.new(); u.data.foreach_set('uv',uv.astype(np.float32).ravel())
        for m in mats: me.materials.append(m)
        if mi is not None: me.polygons.foreach_set('material_index',mi.astype(np.int32))
        me.polygons.foreach_set('use_smooth',[hladce]*len(n)); me.update(calc_edges=True); s.o=bpy.data.objects.new(jm,me); col.objects.link(s.o); s.ms=[s.o]
        if sub: g=s.o.modifiers.new('s','SUBSURF'); g.levels=0; g.render_levels=sub
        s.skryj(); LC.objects.link(s.o)
    def skryj(s): s.o.hide_render=True; s.o.visible_camera=False
    def ukaz(s,V): s.o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); s.o.data.update(); s.o.hide_render=False; s.o.visible_camera=True; AKT.append(s)
def clovek(av,mats,sub=1): d=np.load(os.path.join(KL,av+'.npz')); return Kuze(av,d['F'],d['n'],mats,d['mi'],d['uv'],sub,nv=int(d['nv']))
if ch('postava') or ch('postava_zpet'):
    MT=[tkm('m015_body',.8),tkm('m015_head',.48,.8,.4,sub=.12)]; G=clovek('Business_Male_04',MT); B0=[o.matrix_world.copy() for o in BOT[1]]; L0=Matrix.Translation((-BOT[2],-10.7,-3.44)); bpy.context.view_layer.update(); B0=[o.matrix_world.copy() for o in BOT[1]]
    ostrost(1.9)
    print('R lahve',max((Vector(b)).x for o in BOT[1] for b in o.bound_box)*.74)
    for jm,dl_ in (('postava',7.6),('postava_zpet',8.3)):
        if not ch(jm): continue
        D_=np.load(os.path.join(KL,jm+'.npz')); V_=rozbal(D_)
        def f(t):
            AKT.clear(); i=int(round(t*24)); G.ukaz(V_(i)); d=bool(D_['drz'][i]); svetlo('klic',(-1.5,2.5,6.5),'#ffd2a0',55,1.6)
            for o,m in zip(BOT[1],B0): o.visible_camera=True; o.is_holdout=not d; o.matrix_world=Matrix(D_['M'][i].tolist())@L0@m if d else m
        klip(jm,dl_,(0,2048,0,940),62,f,64)
    for o,m in zip(BOT[1],B0): o.matrix_world=m; o.visible_camera=False; o.is_holdout=False

def sit(jm,mats,sub=0): # díly z dily.Snimky: slovník materiálů podle jmen
    d=np.load(os.path.join(KL,jm+'.npz')); return Kuze(jm,d['F'],d['n'],[mats[n] for n in d['mat']],d['mi'],d['uv'],sub,nv=int(d['nv'])),rozbal(d),d
def latk(n,barva,barva2=None,rough=.92,hr=.35,mer=55,nahoda=0): # vlněná látka: jemný šum v barvě i v plastice
    m,t,b=bsdf(n,Roughness=rough); b.inputs['Specular IOR Level'].default_value=.12; b.inputs['Sheen Weight'].default_value=.25; b.inputs['Sheen Roughness'].default_value=.5; c=t.nodes.new('ShaderNodeTexCoord'); x=t.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=mer; x.inputs['Detail'].default_value=4; t.links.new(c.outputs['UV'],x.inputs[0]); y=t.nodes.new('ShaderNodeTexNoise'); y.inputs['Scale'].default_value=2.3; t.links.new(c.outputs['UV'],y.inputs[0])
    h=t.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[6].default_value=(*lin(barva),1); h.inputs[7].default_value=(*lin(barva2 or barva),1); q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; t.links.new(x.outputs[0],q.inputs[0]); q.inputs[1].default_value=.6; t.links.new(y.outputs[0],q.inputs[2]); q2=t.nodes.new('ShaderNodeMath'); q2.operation='SUBTRACT'; q2.use_clamp=True; t.links.new(q.outputs[0],q2.inputs[0]); q2.inputs[1].default_value=.3; t.links.new(q2.outputs[0],h.inputs[0]); o=h.outputs[2]
    if nahoda: i_=t.nodes.new('ShaderNodeObjectInfo'); g=t.nodes.new('ShaderNodeHueSaturation'); r=t.nodes.new('ShaderNodeMapRange'); t.links.new(i_.outputs['Random'],r.inputs[0]); r.inputs[3].default_value=1-nahoda; r.inputs[4].default_value=1+nahoda; t.links.new(r.outputs[0],g.inputs['Value']); t.links.new(o,g.inputs['Color']); o=g.outputs[0]
    t.links.new(o,b.inputs['Base Color']); u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=hr; u.inputs['Distance'].default_value=.02; t.links.new(x.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal']); return m
if ch('dudak'):
    tt_,t,b=bsdf('tartan2',Roughness=.88); b.inputs['Specular IOR Level'].default_value=.15; b.inputs['Sheen Weight'].default_value=.2; x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(os.path.join(KL,'tartan.png')); t.links.new(x.outputs[0],b.inputs['Base Color'])
    ko,t,b=bsdf('kostky',Roughness=.9); c=t.nodes.new('ShaderNodeTexCoord'); p=t.nodes.new('ShaderNodeMapping'); p.inputs['Scale'].default_value=(52,3.0,1); t.links.new(c.outputs['UV'],p.inputs[0]); q=t.nodes.new('ShaderNodeTexChecker'); q.inputs['Scale'].default_value=1; q.inputs[1].default_value=(*lin('#a01c1c'),1); q.inputs[2].default_value=(*lin('#e4dccb'),1); t.links.new(p.outputs[0],q.inputs[0]); t.links.new(q.outputs[0],b.inputs['Base Color'])
    MD=dict(m004_body=tkm('m004_body',.88,1),m004_head=tkm('m004_head',.5,.8,.35,sub=.12),m004_opacity=tkm('m004_opacity',.7),kilt=tt_,mech=tt_,kostky=ko,drevo=mt('ebon2','#17100c',.28),slon=mt('slon2','#eadfc4',.32),stribro=mt('stribro2','#d8d8dc',.22,Metallic=1.0),kuze=mt('kuze2','#1a100b',.42),srst=latk('srst','#e8e0d2','#b8ac98',.95,.9,90),kune=mt('kune','#120d0b',.8),snura=mt('snura','#1d5a34',.8),cepice=latk('cepice','#1a2238','#10172a',.95),bambule=latk('bambule','#b02020','#701010',.95,.8,60))
    G,V_,_=sit('dudak',MD,1)
    def f(t):
        AKT.clear(); G.ukaz(V_(int(round(t*24)))); jenlidi('klic',(-4.5,.5,5.6),'#ffd8ac',330,1.4); jenlidi('hrana',(4.5,10.8,4.6),'#ff9a50',120,.8)
    ostrost(2.4); klipN('dudak',12.6,(0,2048,0,1152),70,f,56)
if ch('pruvod'):
    hn=dict(m251_body=tkm('m251_body',.93,1,.1,('#6a4c36',.85)),m251_head=tkm('m251_head',.55,.8,.3,sub=.1),plast=latk('plast2','#4a3527','#33241a',nahoda=.28),kap=latk('kap2','#4a3527','#33241a',nahoda=.28),provaz=latk('provaz','#b09468','#7a6240',.9,.9,70),drevo=latk('drevoP','#4a3018','#2a1a0e',.8,.5,20),hadr=latk('hadr','#3a2416','#120a06',.95,1,30),zelezo=mt('zelezo','#3a3632',.45,Metallic=1.0))
    PO=[];k=8.7/1.8; OD=[0,1.37,.62,2.1,.95]; VE=[1,.95,1.03,.97,1.0]
    for i in range(5): PO.append(sit('pruvod%d'%(i%2),hn,0))
    OH=[(zarivy('ohA%d'%i,'#ff6a18',1,2.2),zarivy('ohB%d'%i,'#ffc050',1,2.8)) for i in range(5)]
    def f(t):
        AKT.clear()
        for i,(G,V_,d) in enumerate(PO):
            x=-10.4-3.35*i+3.80*t; y=9.0+.55*(i%2); kk=k*VE[i]; zf=4.62-1.86*k
            if not -10.5<x<11.5: continue
            j=int(round((t+OD[i])*24)); o_=np.array([x,y,zf]); G.ukaz(V_(j)*kk+o_)
            if i%2: continue
            P=Vector((d['ohen'][min(j,len(d['ohen'])-1)]*kk+o_).tolist()); w=.5+.25*math.sin(t*23+i*5)+.25*math.sin(t*37.3+i*2.1); na=-.22+.05*math.sin(t*9+i)
            (mA,nA),(mB,nB)=OH[i]; nA(24+7*w,t*1.8+i*7,-t*2.6); nB(70+20*w,t*2.2+i*3,-t*3.0); R=Matrix.Rotation(na,4,'Y'); valec_(mA,P-Vector((0,0,.12)),.30,.10,1.12+.16*w,R); valec_(mB,P-Vector((0,0,.10)),.19,.05,.72+.12*w,R)
            svetlo('po%d'%i,P+Vector((-.05,-.12,.38)),'#ff9440',430*(.85+.22*w),.16)
            jiskry_(t+i,26,lambda z,P=P:(P.x-(t+i-z)*3.8+.2,P.y,P.z+.4),OHN,.014,i+3,1.1,.3,0,12,(.35,.2,1.3))
    OHN=emise('#ffa040',16); ostrost(2.4); klipN('pruvod',9.0,(0,2048,0,1152),62,f,56)
if ch('pani'):
    SI=[]
    def duch(n,barva,tex=None,kr=.55,bw=1.0):
        m=bpy.data.materials.new('duch_'+n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N_=t.nodes.new; L_=t.links.new; o=N_('ShaderNodeOutputMaterial'); d=N_('ShaderNodeBsdfDiffuse'); e=N_('ShaderNodeEmission'); a=N_('ShaderNodeAddShader'); r=N_('ShaderNodeBsdfTransparent'); mx=N_('ShaderNodeMixShader')
        def ma(op,x,y=0.,z=0.): q=N_('ShaderNodeMath'); q.operation=op; [L_(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((x,y,z))]; return q.outputs[0]
        col_=None; al=1
        if tex:
            x=N_('ShaderNodeTexImage'); x.image=bpy.data.images.load(os.path.join(KL,tex[0])); g=N_('ShaderNodeRGBToBW'); L_(x.outputs[0],g.inputs[0]); w=ma('MINIMUM',ma('POWER',ma('MULTIPLY',g.outputs[0],tex[1]),tex[2]),1.1); h=N_('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[6].default_value=(*[c*.10 for c in lin(barva)],1); h.inputs[7].default_value=(*lin(barva),1); L_(w,h.inputs[0]); col_=h.outputs[2]
            if tex[0].endswith('png'): al=x.outputs[1]
            if len(tex)>3: y=N_('ShaderNodeTexImage'); y.image=bpy.data.images.load(os.path.join(KL,tex[3])); y.image.colorspace_settings.name='Non-Color'; z=N_('ShaderNodeNormalMap'); L_(y.outputs[0],z.inputs[1]); L_(z.outputs[0],d.inputs['Normal'])
        for q in (d,e): L_(col_,q.inputs[0]) if col_ else setattr(q.inputs[0],'default_value',(*lin(barva),1))
        e.inputs[1].default_value=.16*bw; L_(d.outputs[0],a.inputs[0]); L_(e.outputs[0],a.inputs[1])
        lw=N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; lp=N_('ShaderNodeLightPath'); prv=ma('LESS_THAN',lp.outputs['Transparent Depth'],1.5); g=N_('ShaderNodeNewGeometry'); s_=N_('ShaderNodeSeparateXYZ'); L_(g.outputs['Position'],s_.inputs[0]); dol=N_('ShaderNodeMapRange'); dol.interpolation_type='SMOOTHSTEP'; L_(s_.outputs[2],dol.inputs[0]); dol.inputs[1].default_value=-1.5; dol.inputs[2].default_value=1.6
        si=N_('ShaderNodeValue'); SI.append(si.outputs[0]); f=ma('MULTIPLY',ma('MULTIPLY',ma('MULTIPLY',ma('MULTIPLY_ADD',lw.outputs['Facing'],.30,kr),prv),al),ma('MULTIPLY',ma('MULTIPLY_ADD',dol.outputs[0],.85,.15),si.outputs[0])); f=ma('MINIMUM',f,.96); L_(f,mx.inputs[0]); L_(r.outputs[0],mx.inputs[1]); L_(a.outputs[0],mx.inputs[2]); L_(mx.outputs[0],o.inputs[0]); return m
    MP=dict(f018_head=duch('hlava','#d4e4f0',('f018_head_color.jpg',2.6,1.25,'f018_head_normal.jpg'),.72,1.3),f018_body=duch('telo','#cfe0ee',('f018_body_color.jpg',5.5,.35,'f018_body_normal.jpg'),.52),f018_opacity=duch('vlas','#a8bccc',('f018_opacity_color.png',4,.8),.62),satna=duch('satna','#cfe0ee',None,.42),zavoj=duch('zavoj','#d8e8f4',None,.30))
    G,V_,_=sit('pani',MP,0); g_=G.o.modifiers.new('s','SUBSURF'); g_.levels=0; g_.render_levels=1; ML,mlN=zarivy('mlhaP','#9fc0dc',1,1.6,True)
    def f(t):
        i=int(round(t*24)); V=V_(i); al=(us(t,.3,2.0)*(1-us(t,8.1,9.7)))*(1+.10*math.sin(t*2.1)+.05*math.sin(t*5.3))
        for s_ in SI: s_.default_value=max(0,al)
        G.ukaz(V); AKT.clear(); MEK.append(G.o); G.o.visible_shadow=False; cx,cy=float(V[:,0].mean()),9.2; h=V[np.argmax(V[:,2])]
        jenlidi('klicP',(float(h[0])+1.5,1.5,5.5),'#cfe4ff',330*al,1.6); svetlo('zarP',(float(h[0])-.6,8.0,2.6),'#a8d0ff',70*al,1.0); mlN(.10*al,t*.35,0)
        for q in range(6): rn=random.Random(q); o=koule((float(h[0])-1.6-1.1*q*.8+.5*math.sin(t*.7+q),9.3+rn.uniform(-.4,.4),.1+.5*rn.random()+.2*math.sin(t*.9+q)),(1.5,.7,.75),ML); mek(o)
    ostrost(2.2); klipN('pani',10,(0,2048,0,1152),62,f,64)
