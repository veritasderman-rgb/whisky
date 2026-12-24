# Nové scénky (prosinec 2026): silvestr, vlacek a další
_ICO={}
def ico_(n=1):
    if n not in _ICO:
        b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=n,radius=1); b.verts.ensure_lookup_table(); _ICO[n]=(np.array([v.co[:] for v in b.verts]),np.array([[v.index for v in f.verts] for f in b.faces])); b.free()
    return _ICO[n]
def shluk(P,R,m,V=None,n=1,pevny=False):
    """mnoho kuliček v jedné síti; V = protažení ve směru letu"""
    P=np.asarray(P,float).reshape(-1,3)
    if not len(P): return
    v,f=ico_(n); R=np.broadcast_to(np.asarray(R,float),(len(P),)); Q=v[None]*R[:,None,None]
    if V is not None: V=np.asarray(V,float).reshape(-1,3); L=np.linalg.norm(V,axis=1,keepdims=True)+1e-9; U=V/L; Q=Q+U[:,None]*((v[None]@np.ones((3,1)))*0+np.einsum('kj,ij->ik',v,U)[...,None]*L[:,None])
    Q=Q+P[:,None]; F=(f[None]+np.arange(len(P))[:,None,None]*len(v)).reshape(-1,3); o=plocha_(Q.reshape(-1,3).tolist(),F.tolist(),m,True)
    if not pevny: mek(o)
    return o
def catmull(PT,n=60):
    P=lambda k:Vector(PT[max(0,min(len(PT)-1,k))]); H=[]
    for i in range(len(PT)-1):
        a,b,c,d=P(i-1),P(i),P(i+1),P(i+2)
        for j in range(n): w=j/n; H.append(.5*((2*b)+(c-a)*w+(2*a-5*b+4*c-d)*w*w+(3*b-a-3*c+d)*w**3))
    H.append(P(len(PT)-1)); H=np.array([h[:] for h in H]); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]
    def f(s): return Vector([float(np.interp(s,D,H[:,k])) for k in range(3)])
    return f,D[-1],H,D
def rozdel(o,skup):
    """rozdělí síť podle volných kusů: skup(střed,rozměr) -> klíč; vrací {klíč: nový objekt v souřadnicích světa}"""
    me=o.data; q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',q); m=np.array(o.matrix_world); q=q.reshape(-1,3)@m[:3,:3].T+m[:3,3]; u,inv=np.unique(np.round(q,3),axis=0,return_inverse=True); inv=inv.ravel(); r=np.arange(len(u))
    e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=inv[e.reshape(-1,2)]
    while True:
        k=np.minimum(r[e[:,0]],r[e[:,1]]); r2=r.copy(); np.minimum.at(r2,e[:,0],k); np.minimum.at(r2,e[:,1],k); r2=r2[r2]
        if (r2==r).all(): break
        r=r2
    lab=r[inv]; kl={}
    for l in np.unique(lab): c=q[lab==l]; kl[l]=skup((c.min(0)+c.max(0))/2,np.ptp(c,axis=0))
    out={}
    for k in set(kl.values()):
        if k is None: continue
        b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[v for v in b.verts if kl[lab[v.index]]!=k],context='VERTS'); b.transform(o.matrix_world); n=bpy.data.meshes.new(f'{o.name}_{k}'); b.to_mesh(n); b.free(); [n.materials.append(x) for x in me.materials]; out[k]=n
    return out
class Kus:
    """pevné díly, které se kreslí jako model (kvůli masce)"""
    def __init__(s,me): s.o=bpy.data.objects.new(me.name,me); col.objects.link(s.o); s.ms=[s.o]; s.skryj()
    def skryj(s): s.o.hide_render=True; s.o.visible_camera=False
    def ukaz(s,M): s.o.hide_render=False; s.o.matrix_world=M; AKT.append(s)
def obl_mat(jm,barva,mer=1.6):
    """levný obláček: ploška natočená ke kameře, která jen přidává světlo; vrací materiál a funkci síly"""
    C.transparent_max_bounces=max(C.transparent_max_bounces,96); m=bpy.data.materials.new(jm); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(barva),1); tr=t.nodes.new('ShaderNodeBsdfTransparent'); ad=t.nodes.new('ShaderNodeAddShader'); c=t.nodes.new('ShaderNodeTexCoord'); inf=t.nodes.new('ShaderNodeObjectInfo')
    def ma(op,a,b=0.): q=t.nodes.new('ShaderNodeMath'); q.operation=op; [t.links.new(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b))]; return q.outputs[0]
    ln=t.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; t.links.new(c.outputs['Object'],ln.inputs[0]); r=ln.outputs['Value']; hu=ma('POWER',ma('MAXIMUM',ma('SUBTRACT',1,ma('MULTIPLY',r,r)),0),2.2); n=t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=mer; n.inputs['Detail'].default_value=3; t.links.new(c.outputs['Object'],n.inputs['Vector']); w=ma('ADD',ma('MULTIPLY',inf.outputs['Random'],37.),0); t.links.new(w,n.inputs['W']); cas=w.node.inputs[1]
    v=ma('MULTIPLY',hu,ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',n.outputs[0],.32),0),3.2)); v=ma('MULTIPLY',v,ma('DIVIDE',inf.outputs['Object Index'],1000.)); si=ma('MULTIPLY',v,1.); t.links.new(si,e.inputs[1]); t.links.new(e.outputs[0],ad.inputs[0]); t.links.new(tr.outputs[0],ad.inputs[1]); t.links.new(ad.outputs[0],o.inputs[0])
    def nast(sila,cs=0): si.node.inputs[1].default_value=sila; cas.default_value=cs
    return m,nast
def oblak(p,r,m,sila=1.,ot=0):
    """sila 0..1 zvlášť pro každý obláček"""
    r=r if hasattr(r,'__len__') else (r,r)
    if min(r)<=.004 or sila<=.004: return
    p=Vector(p); o=plocha_([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],m); o.pass_index=int(1000*sila); o.matrix_world=Matrix.Translation(p)@(S.camera.matrix_world.translation-p).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((r[0],r[1],1,1))@Matrix.Rotation(ot,4,'Z'); o.visible_shadow=False; o.visible_diffuse=False; mek(o); return o
# ---- Silvestr: lahev sektu vystřelí zátku a nad stolem bouchají ohňostroje
if ch('silvestr'):
    SE=Model('sekt',3.0,0); bpy.context.view_layer.update(); KK=[]; TL=[]
    for o in SE.ms: # zátka s drátkem jde pryč zvlášť
        b=bmesh.new(); b.from_mesh(o.data); b.transform(SE.N@o.matrix_world); z=max(v.co.z for v in b.verts)
        if z>2.9:
            c=b.copy(); bmesh.ops.bisect_plane(c,geom=c.verts[:]+c.edges[:]+c.faces[:],plane_co=(0,0,2.70),plane_no=(0,0,1),clear_inner=True); bmesh.ops.translate(c,verts=c.verts,vec=(0,0,-2.85)); n=bpy.data.meshes.new('zatka'); c.to_mesh(n); c.free(); [n.materials.append(x) for x in o.data.materials]; KK.append(Kus(n))
            d=b.copy(); bmesh.ops.bisect_plane(d,geom=d.verts[:]+d.edges[:]+d.faces[:],plane_co=(0,0,2.70),plane_no=(0,0,1),clear_outer=True); n=bpy.data.meshes.new('hrdlo'); d.to_mesh(n); d.free()
        else: n=bpy.data.meshes.new('telo'); b.to_mesh(n)
        b.free(); [n.materials.append(x) for x in o.data.materials]; TL.append(Kus(n))
    RV=max(math.hypot(v.co.x,v.co.y) for k in TL for v in k.o.data.vertices); etS,tS,bS=bsdf('etS',Base_Color=(1,1,1,1),Roughness=.5); imS=tS.nodes.new('ShaderNodeTexImage'); imS.image=bpy.data.images.load(os.path.join(K0,'modely','sekt_etiketa.png')); tS.links.new(imS.outputs[0],bS.inputs['Base Color']); nS=40; meS=bpy.data.meshes.new('etS'); meS.from_pydata([((RV+.007)*math.cos(-2.66+(i/nS-.5)*2.7),(RV+.007)*math.sin(-2.66+(i/nS-.5)*2.7),z) for z in (.27,1.34) for i in range(nS+1)],[],[(i,i+1,nS+2+i,nS+1+i) for i in range(nS)]); uvS=meS.uv_layers.new(); [setattr(uvS.data[p*4+j],'uv',((p+(j in (1,2)))/nS,float(j>1))) for p in range(nS) for j in range(4)]; meS.materials.append(etS); meS.polygons.foreach_set('use_smooth',[True]*nS); TL.append(Kus(meS)); print('SEKT',RV,flush=True)
    pena,_,_=bsdf('pena',Base_Color=(*lin('#fff6e2'),1),Roughness=.35,Subsurface_Weight=.4,Emission_Color=(*lin('#fff2d8'),1),Emission_Strength=.10); XS,YSk=3.75,-.95; POP=2.2; BR=['#ffb52e','#ff2a1c','#2a9cff','#38ff52','#ff3ae0','#ffd48a']
    OHN=[(3.00,(3.3,4.2,3.75),0,1.35),(3.75,(-1.9,4.6,3.85),2,1.45),(4.45,(1.3,4.2,4.05),1,1.35),(5.05,(-4.0,5.4,3.55),3,1.4),(5.45,(5.2,5.4,3.7),4,1.45),(5.95,(.2,4.6,3.9),5,1.85)]; EMO=[emise(BR[k],1) for _,_,k,_ in OHN]; EMB=emise('#fff4d8',30); ras=emise('#ffd8a0',14); LET=.72
    def f(t):
        x=XS+4.2*(1-us(t,.0,1.15))+4.4*us(t,8.0,9.4); tr=(us(t,1.35,2.1) if t<POP else 0); wo=.10*pruz(t-1.05,1.6,3.0)+.016*tr*math.sin(t*75)-.05*pruz(t-POP,2.2,4); M=T(x,YSk,0,1.05)@Matrix.Rotation(wo,4,'Y')
        for k in TL: k.ukaz(M)
        u=t-POP; Z0=2.70
        if u<0:
            for k in KK: k.ukaz(M@Matrix.Translation((0,0,2.85+.05*tr)))
        else: # zátka: oblouk, dva odskoky a dokutálení
            G=10.; vx,vy,vz=-2.45,-.18,6.3; td=(vz+math.sqrt(vz*vz+2*G*(2.85-.15)))/G; X=lambda s:XS+vx*s; ot=u*13
            if u<td: p=(X(u),YSk+vy*u,2.85+vz*u-G*u*u/2)
            else:
                s=u-td; x0,y0=X(td),YSk+vy*td; v2=1.9; t2=2*v2/G; v3=.8; t3=2*v3/G; dx=-.55*min(s,1.1)+.25*max(0,min(s,1.1))**2; z=.15+(v2*s-G*s*s/2 if s<t2 else v3*(s-t2)-G*(s-t2)**2/2 if s<t2+t3 else 0); p=(x0+dx,y0-.10*min(s,1),z); ot=td*13+dx/-.15*1.0
            R=Matrix.Rotation(-.5,4,'Z')@Matrix.Rotation(-ot,4,'Y') if u<td else Matrix.Rotation(-.5,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(ot,4,'Z')
            if t<8.7:
                for k in KK: k.ukaz(Matrix.Translation(p)@R)
            hr=M@Vector((0,0,Z0)); rn=np.random.default_rng(3); n=900; t0=rn.random(n)**1.5*1.5; a=rn.random(n)*6.283; sp=rn.random(n); vz=(5.6*(1-t0/1.9)+rn.normal(0,.5,n)); vr=.35+.85*sp; s=u-t0; ok=(s>0); P=np.stack([hr.x-.10*s+np.cos(a)*vr*s,hr.y+np.sin(a)*vr*s*.8,hr.z+vz*s-G*s*s/2],1); ok&=P[:,2]>.01; r=(.010+.026*rn.random(n))*np.clip(1.3-s*.5,.3,1)*(1-us(u,1.9,2.6)); shluk(P[ok],r[ok],pena,n=2,pevny=True) if ok.any() and u<2.6 else None
            # pěna stéká po hrdle a kaluž na stole
            w=us(u,.15,.8)*(1-us(t,7.6,8.4)); m=320; h=rn.random(m); a=rn.random(m)*6.283; w*=1-.75*us(t,4.2,6.5); zz=Z0+.03-h*1.05*us(u,.2,2.2); rr=np.interp(zz,[1.45,1.9,2.3,2.7],[.40,.235,.19,.185]); rx=(.016+.026*rn.random(m))*w*(1-.55*h); K_=np.array([(M@Vector((math.cos(q)*g,math.sin(q)*g,z_)))[:] for q,g,z_ in zip(a,rr,zz)]); shluk(K_,rx,pena,n=2,pevny=True) if w>.02 else None
            z=us(u,.7,1.5)*(1-us(t,6.6,7.8)); m=420; a=rn.random(m)*6.283; g=rn.random(m)*(.35+.25*np.sin(a*3+1)+.15*np.sin(a*5)); shluk(np.stack([XS+np.cos(a)*(.40+.55*g*z),YSk+np.sin(a)*(.40+.5*g*z),np.full(m,.004)],1),(.014+.024*rn.random(m))*z*(1.2-g),pena,n=2,pevny=True) if z>.02 else None
            bl=math.exp(-((u-.05)/.09)**2); svetlo('sb',(hr.x,hr.y-.3,hr.z+.35),'#fff0d0',160*bl,.15)
        svetlo('sk',(x-1.1,YSk-2.0,2.6),'#ffd8a8',120*us(t,0,.8)*(1-us(t,8.4,9.3)),.4); svetlo('sr',(x+.7,YSk+1.1,2.2),'#ff9a50',90*us(t,0,.8)*(1-us(t,8.4,9.3)),.3)
        for i,(z0,c,k,RR) in enumerate(OHN):
            s=t-z0; c=np.array(c); q0=np.array([XS,YSk,2.75]); rn=np.random.default_rng(40+i)
            if 0<s<LET: # světlice stoupá, za ní jiskry
                w=1-(1-s/LET)**1.7; pt=lambda w:q0+(c-q0)*np.array([w,w,w])+np.array([.10*math.sin(w*9+i),0,.55*math.sin(w*3.14)*.4]); p=pt(w); shluk([p],.030,EMB,[pt(min(1,w+.01))-p]); m=46; a=rn.random(m)*.35; W=np.clip(w-a,0,1); Q=np.array([pt(g) for g in W])+rn.normal(0,1,(m,3))*(.02+.20*a[:,None]); shluk(Q[w>a],(.012*(1-a/.36))[w>a],ras); svetlo(f'so{i}',p,'#ffd090',26,.15)
            s-=LET
            if 0<s<1.9:
                m=300; d=rn.normal(0,1,(m,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); rad=RR*(.86+.18*rn.random(m)); e=1-math.exp(-3.4*s); de=3.4*math.exp(-3.4*s); P=c+d*rad[:,None]*e; P[:,2]-=.42*s*s; V=d*rad[:,None]*de; V[:,2]-=.84*s; zh=(1-us(s,.75,1.9)); EMO[i].node_tree.nodes['Emission'].inputs[1].default_value=(5.5+22*math.exp(-(s/.12)**2))*zh+.8*(s<1.8); bk=1-.8*((rn.random(m)<.5)&(s>.9))*(np.sin(s*40+rn.random(m)*6.28)>0); shluk(P,.0125*(.45+.55*zh)*bk*(.7+.6*rn.random(m)),EMO[i],V*.075)
                if s<.45: shluk([c],.13*(1-s/.45),EMB,n=2)
                svetlo(f'so{i}',c+np.array([0,-1.4,0]),BR[k],430*(math.exp(-s*2.1)+.5*math.exp(-(s/.07)**2)),.5)
    klipN('silvestr',9.4,(0,2048,0,1152),62,f)
# ---- Vánoce: vláček s dárky po polici nad krbem, po světelných kolejích na stůl a pryč
if ch('vlacek'):
    p_=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(K0,'modely','vlacek.glb')); bpy.context.view_layer.update(); OB=[o for o in bpy.data.objects if o not in p_]; DV=[]; SV_=.36; ZD=.535; WC=np.array([-3.215,-.815]); WA_=math.atan2(.63,.91)
    def sk_(c,r):
        if c[0]<-2.5: return 'vk1' if abs(c[0]+3.67)<.08 and c[2]<-.1 else 'vk2' if abs(c[0]+2.76)<.08 and c[2]<-.1 else 'v'
        if np.hypot(c[0]+.96,c[2]-.14)<.70 and (abs(c[1])>.6 or abs(r[1]-1.64)<.02) and r[0]<1.4: return 'kv'
        if abs(c[0]-.24)<.05 and c[2]<-.1 and r[2]>.6: return 'km'
        return 'l'
    for o in [o for o in OB if o.type=='MESH']:
        for k,me in rozdel(o,sk_).items():
            if k[0]=='v': me.transform(Matrix.Rotation(-WA_,4,'Z')@Matrix.Translation((-WC[0],-WC[1],0)))
            c=(0,0,0)
            if k!='l' and k!='v': q=np.array([v.co[:] for v in me.vertices]); c=dict(kv=(-.96,0,.14),km=(.24,0,-.19)).get(k) or ((q[:,0].min()+q[:,0].max())/2,0,-.19)
            me.transform(Matrix.Translation(-Vector(c))); DV+=[(k,Vector(c),Kus(me),0)] if k in('kv','km','l') else [(k,Vector(c),Kus(me.copy() if j else me),j) for j in range(3)]
        o.hide_render=True; bpy.data.objects.remove(o)
    cest,DEL_,HH,DD=catmull([(11.5,10.13,3.44),(9,10.13,3.44),(6,10.13,3.44),(3.5,10.13,3.44),(1.5,10.13,3.44),(0,9.9,3.46),(-1.6,8.9,3.42),(-3.3,7.0,3.05),(-5.0,4.8,2.2),(-6.4,2.4,1.1),(-6.7,.3,.22),(-5.7,-1.15,0),(-4.2,-1.42,0),(-2.4,-1.45,0),(-.6,-1.5,0),(.8,-1.58,0),(2.0,-1.45,0),(3.3,-1.55,0),(4.8,-1.6,0),(7,-1.6,0),(13,-1.6,0)])
    SK_=DD[np.argmin(np.linalg.norm(HH-np.array([8.9,10.13,3.44]),axis=1))]; EK=DD[np.argmin(np.linalg.norm(HH-np.array([9.6,-1.6,0]),axis=1))]; TT=11.; vz_=lambda s:float(np.interp(s,DD,[1 if (y>9.6 or y<-1.0) else 0 for y in HH[:,1]]))
    zl=emise('#ffd27a',9); jz=emise('#ffe6b0',12); par,parN=obl_mat('paraV','#d8d0c8'); sve=emise('#fff0c0',22); vzd=[2.05+.45]
    def ram_(s): # rám vozu na trati: x dopředu
        a,b=cest(s-.16),cest(s+.16); p=(a+b)/2; p.z=max(p.z,0) if p.y<0 else p.z; v=(b-a).normalized(); return Matrix.Translation(p)@Matrix.Rotation(math.atan2(v.y,v.x),4,'Z')@Matrix.Rotation(-math.asin(max(-1,min(1,v.z))),4,'Y')
    sU=np.interp(np.linspace(0,1,400),[0,.44,.58,1],[0,.36,.62,1]); sU=np.convolve(np.pad(sU,20,'reflect',reflect_type='odd'),np.hanning(41)/np.hanning(41).sum(),'valid'); sU=(sU-sU[0])/(sU[-1]-sU[0]); sJ=lambda t:SK_+(EK-SK_)*float(np.interp(max(0,t)/TT,np.linspace(0,1,400),sU))
    def f(t):
        s0=sJ(t); L=ram_(s0)
        for k,c,q,j in DV:
            loko=k in('kv','km','l'); s=s0 if loko else s0-SV_*(3.02+2.30*j); M=(L if loko else ram_(s))@Matrix.Rotation(.012*math.sin(s*9+j*2),4,'X')@Matrix.Scale(SV_,4)@Matrix.Translation(Vector((0,0,ZD))+c)
            if k not in('l','v'): M=M@Matrix.Rotation(s/(SV_*(.67 if k=='kv' else .325)),4,'Y')
            q.ukaz(M)
        # světelné koleje jen tam, kde není police ani stůl
        A=[s0+.9-.12*i for i in range(46)]; A=[a for a in A if vz_(a)<.99 and a>0]
        if len(A)>3:
            for y in (-.19,.19): mek(hadice([tuple(ram_(a)@Vector((0,y,-.012))) for a in A],[.012*min(1,i/5,(len(A)-1-i)/9) for i in range(len(A))],zl,4))
        jiskry_(t,170,lambda z:tuple(ram_(sJ(z)-.4)@Vector((0,.2*math.sin(z*77),.0))) if vz_(sJ(z)-.4)<.9 else (0,-99,-9),jz,.012,5,1.1,-.9,0,TT,(.35,.35,.5))
        for i in range(int(t/.06)+1): # obláčky z komína
            z=i*.06; w=t-z
            if 0<=w<1.9: p=ram_(sJ(z))@Vector((.93*SV_,0,2.52*SV_)); oblak((p.x+.12*math.sin(i*3)*w,p.y+.06*math.cos(i*5)*w,p.z+.05+.45*w**.8),.10+.36*w**.7,par,(1-w/1.9)**1.3*min(1,w*8),i)
        parN(.30,t*.25); p=L@Vector((1.55*SV_,0,.95*SV_)); mek(koule(L@Vector((1.02*SV_,0,1.45*SV_)),.035,sve)); svetlo('vr',L@Vector((2.6*SV_,0,.9*SV_)),'#ffe2a0',16,.05); q=L@Vector((-1.2,0,0)); svetlo('vk',(q.x-.3,q.y-1.7,q.z+1.5),'#ffd8ac',62,.35); svetlo('vz',(q.x+.4,min(q.y+1.1,11.4),q.z+1.4),'#ff9a50',30,.3)
    klipN('vlacek',TT,(0,2048,0,1152),62,f)
def najdi(mat): return [o for o in bpy.data.objects if o.type in('MESH','CURVE') and any(s.material and s.material.name.startswith(mat) for s in o.material_slots)]
def zesvetli(M_,k=1.,em=0.):
    """zjasní textury modelu, případně je nechá žhnout"""
    for m in {x.material for o in M_.ms for x in o.material_slots if x.material}:
        t=m.node_tree; b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not b: continue
        i=b.inputs['Base Color']; z=i.links[0].from_socket if i.is_linked else None
        if z and k!=1: g=t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=1/k; t.links.new(z,g.inputs[0]); t.links.new(g.outputs[0],i); z=g.outputs[0]
        if em: b.inputs['Emission Strength'].default_value=em; (t.links.new(z,b.inputs['Emission Color']) if z else setattr(b.inputs['Emission Color'],'default_value',i.default_value))
def ohni(arm,n,x=0,y=0,z=0):
    """přidá natočení kosti kolem os světa modelu (x doprava, y dozadu, z nahoru)"""
    b=arm.pose.bones[n]; bpy.context.view_layer.update(); R=arm.matrix_world.to_3x3().normalized(); q=(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(y,3,'Y')@Matrix.Rotation(x,3,'X')); q=R.inverted()@q@R; M=b.matrix.copy(); p=M.translation.copy(); M=(q@M.to_3x3()).to_4x4(); M.translation=p; b.matrix=M
# ---- pirátská loď vypluje z mlhy, vystřelí z děla a trefí korek
if ch('lod'):
    LD=Model('lod',2.15,math.pi); BARV={'Sail':'#8d8578','Mat.2':'#3a2a1c','Mat.3':'#4a3624','Mat.1_1':'#4a2a14','Main':'#6a4424','Mat.1':'#9a6430','Mat.5':'#8a7a66','material':'#c89a4a','Polygon_Reduction_1__0':'#5a4128'}
    for m in {x.material for o in LD.ms for x in o.material_slots if x.material}:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b and m.name.split('.0')[0] in BARV: b.inputs['Base Color'].default_value=(*lin(BARV[m.name.split('.0')[0]]),1); b.inputs['Roughness'].default_value=.6
    KOR=najdi('korek2'); K_0=KOR[0].matrix_world.copy(); ml,mlN=obl_mat('mlha','#8fa6bc',1.3); dy,dyN=obl_mat('dymL','#cfc4b4',1.8); zah=emise('#ffd08a',40); kul,_,_=bsdf('koule_d',Base_Color=(.02,.02,.022,1),Roughness=.35,Metallic=.8); lam=emise('#ffb45a',26); TV_=3.9
    ce,CL_,CH,CD=catmull([(10.5,7.6,0),(8.6,5.3,0),(6.4,3.0,0),(4.55,1.05,0),(3.75,.2,0),(3.2,-.75,0),(2.3,-1.75,0),(.6,-2.25,0),(-1.8,-2.2,0),(-4.4,-1.9,0),(-8.5,-1.6,0)]); SVK=CD[4*60]; sL=lambda t:SVK*(1-(1-us(t,-1.2,3.5)) **1.0)-0+.10*max(0,min(1.6,t-3.5)) if t<5.1 else SVK+.16+(CL_-SVK-.3)*((t-5.1)/4.9)**1.7
    def f(t):
        s=sL(t); q=ce(s); v=ce(s+.55)-ce(s-.55); hd=math.atan2(v.y,v.x)+math.pi/2; x,YL=q.x,q.y; u=t-TV_; zp=.26*math.exp(-3*u)*math.sin(5.5*u) if u>0 else 0; no=.035*math.sin(t*1.9)+.05*zp; kl=.055*math.sin(t*1.45+.6); z=-.22+.035*math.sin(t*2.3)
        LM=T(x,YL,z,hd+.03*math.sin(t*.8))@Matrix.Translation((0,.6*zp,0))@Matrix.Rotation(no,4,'X')@Matrix.Rotation(kl,4,'Y'); LD.ukaz(LM); us_=LM@Vector((0,-1.02,.72))
        for i in range(30): # mlha kolem trupu a brázda za lodí
            rn=random.Random(i); a_=rn.uniform(-2.0,3.6); w_=LM@Vector((rn.uniform(-.85,.85)*(1+.25*max(0,a_)),a_,.22)); oblak((w_.x,w_.y,.06+.10*rn.random()),(rn.uniform(.7,1.2),rn.uniform(.20,.34)),ml,.35+.6*rn.random())
        mlN(.20*(us(t,0,.8)*(1-us(t,9.0,10.0))),t*.22)
        for p,e in ((LM@Vector((.0,1.25,1.12)),9),(LM@Vector((0,-.9,.92)),6)): mek(koule(p,.020,lam)); svetlo(f'll{e}',p,'#ffb060',e,.03)
        svetlo('lk',(x-2.2,YL-2.6,2.6),'#d4dcff',210,.5); svetlo('lz',(x+1.2,YL+1.5,2.0),'#ff9a50',160,.3)
        if u>0:
            M0=LM.copy(); us0=T(*P0L)@Vector((0,-1.05,.66)); C0=Vector((1.35,-1.15,.12)); let=.16; bl=math.exp(-(u/.07)**2); svetlo('ls',us0+SM*.25+Vector((0,-.1,.1)),'#ffd090',420*bl,.12)
            if u<.16: mek(koule(us0+SM*(.12+1.0*u),.13*(1-u/.16)+.02,zah))
            if u<let: mek_=koule(us0.lerp(C0,u/let),.045,kul)
            elif u<2.2: s=u-let; koule(C0+Vector((-3.4*s,-1.0*s,max(-.07,.6*s-4*s*s))),.045,kul) if s<.35 else None
            jiskry_(u,60,lambda s:tuple(us0+SM*.15),lam,.013,3,.7,-1.6,0,.05,(1.2,1.0,1.0))
            for i in range(16): # kouř z děla
                rn=random.Random(i); a=.35+1.5*rn.random(); w=1-math.exp(-2.2*u); oblak(us0+SM*(a*w*.95)+Vector(((rn.random()-.5)*.4*w,(rn.random()-.5)*.4*w,(rn.random()-.35)*.45*w+.10*u)),(.10+.62*w)*(.6+.6*rn.random()),dy,(1-us(u,.9,3.2)),i)
            dyN(.55*math.exp(-.45*u)+2.2*math.exp(-u*9),u*.35)
            s=u-let
            if s>0: # korek vyletí, odskočí a nakonec se zas přikutálí
                if t<9.0: G=9.; zz=lambda s:(3.7*s-G*s*s/2) if s<.822 else max(0,1.6*(s-.822)-G*(s-.822)**2/2); xx=1.35-3.6*s; KOR[0].matrix_world=Matrix.Translation((xx,-1.15-.55*s,.11+zz(s)))@Matrix.Rotation(-9*s,4,'Y')@Matrix.Rotation(5*s,4,'X')@Matrix.Translation(-K_0.translation)@K_0
                else: w=1-us(t,9.0,10.8); dx=-6.*w; KOR[0].matrix_world=Matrix.Translation((1.35+dx,-1.15-.25*w,.111))@Matrix.Rotation(-.87*0,4,'Z')@Matrix.Rotation(dx/.11*.65,4,Vector((math.sin(-.7),math.cos(.7),0)))@Matrix.Translation(-K_0.translation)@K_0
        else: KOR[0].matrix_world=K_0
    P0L=(ce(sL(TV_)).x,ce(sL(TV_)).y,-.22,math.atan2(*reversed((ce(sL(TV_)+.55)-ce(sL(TV_)-.55))[:2]))+math.pi/2); SM=(Vector((1.35,-1.15,.12))-T(*P0L)@Vector((0,-1.05,.66))).normalized()
    klipN('lod',10.9,(0,2048,0,1152),62,f); KOR[0].matrix_world=K_0
# ---- fénix vyletí z krbu, zakrouží, vzplane a popel se vrátí do ohně
if ch('fenix'):
    FE=Model('fenix',3.7,-math.pi/2,'Take 001',30,osa=0)
    for m in {x.material for o in FE.ms for x in o.material_slots if x.material}: # peří do barev ohně
        t_=m.node_tree; b=next(n for n in t_.nodes if n.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']; z=i.links[0].from_socket; bw=t_.nodes.new('ShaderNodeRGBToBW'); t_.links.new(z,bw.inputs[0]); cr=t_.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(*lin('#5a0a04'),1); e[0].position=.02; e[1].color=(*lin('#ffe9a0'),1); e[1].position=.75; q=e.new(.16); q.color=(*lin('#d8300a'),1); q=e.new(.40); q.color=(*lin('#ff9a1e'),1); t_.links.new(bw.outputs[0],cr.inputs[0]); mi_=t_.nodes.new('ShaderNodeMixRGB'); mi_.inputs[0].default_value=.78; t_.links.new(z,mi_.inputs[1]); t_.links.new(cr.outputs[0],mi_.inputs[2]); t_.links.new(mi_.outputs[0],i); t_.links.new(mi_.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.75
    roF=rozpust(FE,'#ff8a2a',22,5); plF,plFN=obl_mat('plamF','#ff7a22',2.4); zlF,zlFN=obl_mat('zarF','#ffb050',.6); jF=emise('#ffb050',16); jF2=emise('#ff6a1c',9)
    fe,FL,_,_=catmull([(6.3,12.4,.4),(6.3,10.6,1.2),(5.6,7.8,2.0),(3.6,4.8,2.75),(.6,3.2,3.0),(-2.5,3.4,2.9),(-3.7,5.0,2.75),(-1.6,5.8,2.85),(.9,3.6,2.85),(2.0,1.4,2.55),(2.2,.6,2.25)]); sF=lambda t:.55+(FL-.56)*(1-(1-min(1,max(0,t/5.9)))**1.45); KRB=Vector((6.2,10.6,.6)); TH=6.7
    def f(t):
        s=sF(t); p=fe(s); v=(fe(s+.05)-fe(s-.05)); v=v.normalized() if v.length>1e-4 else Vector((0,-1,0)); d=fe(min(FL,s+.7))-p; vis=us(t,5.0,6.1); rz0=math.atan2(v.y,v.x)+math.pi/2; rz1=-.55; dd=(rz1-rz0+math.pi)%(2*math.pi)-math.pi; rz=rz0+dd*vis; zt=math.atan2(d.y,d.x)-math.atan2(v.y,v.x); zt=(zt+math.pi)%(2*math.pi)-math.pi; ban=max(-.75,min(.75,1.1*zt))*(1-vis); nk=math.asin(max(-1,min(1,v.z)))*(1-vis)-.55*vis; ko=us(t,TH,TH+1.5); zv=us(t,0,1.1)
        p=p+Vector((0,0,.07*math.sin(t*9.2)*(1-vis)+.10*math.sin(t*7.5)*vis)); FE.poza('Take 001',(t*(34+10*vis))%80); roF(ko); M=Matrix.Translation(p)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(-nk,4,'X')@Matrix.Rotation(ban,4,'Y')@Matrix.Scale(.35+.65*zv,4)@Matrix.Translation((0,0,-1.15))
        if ko<1: FE.ukaz(M)
        zi=us(t,.0,.5)*(1-us(t,TH+.9,TH+2.0)); hor=us(t,5.7,TH+.2)*(1-us(t,TH+.7,TH+1.6)); bl=1+.12*math.sin(t*31)+.08*math.sin(t*47)
        plFN(1.0,t*1.1); zlFN(.28,t*.4); oblak(p+Vector((0,.5,.1)),2.6,zlF,min(1,.28*zi+.85*hor)*bl)
        for i in range(46): # jazyky plamenů stoupají a mizí
            rn=random.Random(i); T_=.55+.35*rn.random(); w=(t/T_+rn.random())%1; z0=t-w*T_; q=fe(sF(max(0,z0))) if z0>0 else p; q=q.lerp(p,.35); r_=(.62*zi+.55*hor); oblak(q+Vector((rn.uniform(-1,1)*r_,rn.uniform(-.5,.5)*r_,rn.uniform(-.45,.35)*r_+w*(.55+.5*hor))),((.26+.30*hor)*(1-.55*w),(.36+.55*hor)*(1-.4*w)),plF,min(1,(.35*zi+.85*hor)*math.sin(math.pi*min(1,w*1.05+.03))),0)
        svetlo('f1',p+Vector((0,-.7,-.5)),'#ff9a40',(190*zi+330*hor)*bl,.4); svetlo('f2',p+Vector((-.8,-2.2,.6)),'#ffd2a0',75*zi,.4); svetlo('f3',p+Vector((.7,1.0,.6)),'#ff7a30',90*zi*bl,.3)
        jiskry_(t,190,lambda s_:tuple(fe(sF(s_)-.2)+Vector((.7*math.sin(s_*61),.3*math.sin(s_*37),.45*math.sin(s_*83)))),jF,.017,5,1.5,-1.3,.2,6.6,(.35,.3,.3))
        # popel: žhavé vločky se zvednou a obloukem odletí zpátky do krbu
        n=520; rn=np.random.default_rng(8); a=rn.normal(0,1,(n,3)); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; z0=TH+1.5*rn.random(n); d_=1.7+.7*rn.random(n); w=(t-z0)/d_; ok=(w>0)&(w<1)
        if ok.any():
            c=np.array(p[:]); A=c+a*np.array([1.0,.5,.75])*rn.random((n,1))**.4; B=A+np.array([.2,.4,.8])+rn.normal(0,.35,(n,3)); C_=np.array([4.6,6.5,2.9])+rn.normal(0,.35,(n,3)); D_=np.array(KRB[:])+rn.normal(0,1,(n,3))*np.array([.9,.2,.25]); w=(w**1.25)[:,None]; P=(1-w)**3*A+3*(1-w)**2*w*B+3*(1-w)*w*w*C_+w**3*D_; P+=.06*np.sin(t*5+a*9); r=(.010+.016*rn.random(n))*np.minimum(1,w[:,0]*9)*(1+.45*w[:,0]); h=rn.random(n)<.6; shluk(P[ok&h],r[ok&h],jF); shluk(P[ok&~h],r[ok&~h]*1.2,jF2)
        vz=us(t,TH+1.7,TH+2.5)*(1-us(t,TH+3.0,TH+3.7)); svetlo('f4',(6.2,9.4,1.2),'#ff8a30',900*vz*bl+260*(1-us(t,.4,1.6)),.5)
    klipN('fenix',10.4,(0,2048,0,1152),62,f)
# ---- šachové figurky ožijí a dohrají partii (mat v sedmi tazích)
if ch('sachy'):
    cam.dof.aperture_fstop*=3; SA=Model('sachy',.665,0); KS=SA.k; Z0=.0401*KS; PO=.0351*KS; XB,YB,RB=-.2,-2.12,.16; BM=T(XB,YB,.10,RB)@Matrix.Translation((0,-.95,0))@Matrix.Rotation(.24,4,'X')@Matrix.Translation((0,.95,0)); FG={}; bpy.context.view_layer.update(); DES=None
    for o in SA.ms[:]:
        n=o.parent.name; me=o.data.copy(); me.transform(o.matrix_world); q=np.array([v.co[:] for v in me.vertices]); c=(q.min(0)+q.max(0))/2
        if n.startswith('Chess'): me.transform(Matrix.Scale(KS,4)); DES=Kus(me); continue
        me.transform(Matrix.Scale(KS,4)@Matrix.Translation((-c[0],-c[1],-q.min(0)[2]))); FG[n.rsplit('_',1)[0]]=(Kus(me),np.ptp(q[:,2])*KS,'White' in n)
    SQ=lambda s:Vector((((int(s[1])-1)-3.5)*PO,(3.5-'abcdefgh'.index(s[0]))*PO,Z0)); START={}
    rad=lambda b,r:dict(zip([f'{b}Rook',f'{b}Knight',f'{b}Bishop',f'{b}Queen',f'{b}King',f'{b}Bishop.001',f'{b}Knight.001',f'{b}Rook.001'],[c+r for c in 'abcdefgh']))
    START.update(rad('White','1')); START.update(rad('Black','8')); START.update({('WhitePawn' if i==0 else f'WhitePawn.00{i}'):'abcdefgh'[i]+'2' for i in range(8)}); START.update({f'BlackPawn.00{i+1}':'abcdefgh'[i]+'7' for i in range(8)}); assert set(START)==set(FG),set(FG)^set(START)
    TAHY=[(1.0,'WhitePawn.004','e4',1),(1.75,'BlackPawn.005','e5',1),(2.5,'WhiteBishop.001','c4',0),(3.25,'BlackKnight','c6',2),(4.0,'WhiteQueen','h5',0),(4.85,'BlackKnight.001','f6',2),(5.7,'WhiteQueen','f7',0)]; DT=.52; MAT=6.45
    zlS,zlSN=zarivy('kouzS','#ffd890',.6,3)
    def f(t):
        BB=Matrix.Translation((0,0,.03*math.sin(t*1.3)))@BM; DES.ukaz(BB@Matrix.Translation((0,0,0))); oz=us(t,.2,.9)*(1-us(t,9.0,9.6))
        zlSN(.55*(us(t,.0,.4)*(1-us(t,.7,1.5))+.8*us(t,8.8,9.2)*(1-us(t,9.3,9.8))),t); valec_(zlS,BB@Vector((0,0,Z0)),1.15,1.0,1.1) if t<1.5 or 8.8<t<9.8 else None
        svetlo('sk',(XB-1.2,YB-2.2,2.5),'#ffdcae',240,.35); svetlo('sz',(XB+1.2,YB+1.0,1.9),'#ff9a50',95,.3)
        for i,(n,(kus,h,bily)) in enumerate(sorted(FG.items())):
            rn=random.Random(i*7+1); p=SQ(START[n]); lx=ly=0; zz=0; sq=1; rz=0; tik=False
            for z0,kdo,kam,typ in TAHY:
                if kdo!=n or t<z0: continue
                u=min(1,(t-z0)/DT); b=SQ(kam); w=us(u,.12,.86); skok_=(.34 if typ==2 else .16)*math.sin(math.pi*w) if 0<w<1 else 0; d=b-p; L=max(.01,d.length); nk=.42*math.sin(2*math.pi*w)*(1 if u<1 else 0); lx+=nk*d.x/L; ly+=nk*d.y/L; p=p.lerp(b,w); zz+=skok_; sq=1-.16*math.sin(math.pi*max(0,min(1,u/.12)))*(u<.12)-.18*math.exp(-((t-z0-DT*.9)/.05)**2); tik=u<1
            pz=6.28*rn.random(); ner=oz*(0 if tik else 1); lx+=.035*ner*math.sin(t*3.1+pz); ly+=.03*ner*math.cos(t*2.6+pz); rz+=.12*ner*math.sin(t*1.7+pz)
            u=t-MAT; M2=None
            if n=='BlackPawn.006' and t>5.7+DT*.72: # sebraný pěšec odletí ze šachovnice
                s=t-5.7-DT*.72; G=7.; vz=1.9; h0=Z0; td=(vz+math.sqrt(vz*vz+2*G*(h0-.06)))/G; q=min(s,td); pp=p+Vector((.95*q,-1.15*q,vz*q-G*q*q/2)); r_=0
                if s>td: g=1-math.exp(-1.6*(s-td)); pp=p+Vector((.95*td+.35*g,-1.15*td-.45*g,.045-Z0)); r_=g*4.5
                M2=BB@Matrix.Translation(pp)@Matrix.Rotation(-.9,4,'Z')@(Matrix.Rotation(-(q/td)*math.pi/2*(1 if s>td else 1),4,'X'))@Matrix.Rotation(r_,4,'Z')
            elif n=='BlackKing' and u>0: # král se zachvěje, zavrávorá a padne
                tr=us(u,0,.2)*(1-us(u,.9,1.1)); lx+=.10*tr*math.sin(u*34); pa=max(0,u-1.05); uh=min(math.pi/2,.06*(math.exp(4.6*pa)-1)) if pa>0 else 0; od=0
                if uh>=math.pi/2: s=pa-math.log(1+math.pi/2/.06)/4.6; uh=math.pi/2-.16*abs(math.sin(9*s))*math.exp(-4.5*s); od=.25*(1-math.exp(-2*s))
                r=.0145*KS; M2=BB@Matrix.Translation(p)@Matrix.Rotation(-.35,4,'Z')@Matrix.Translation((-r,0,0))@Matrix.Rotation(-uh,4,'Y')@Matrix.Translation((r,0,0))@Matrix.Rotation(od,4,'Z')
            elif bily and u>1.7 and t<9.0: s=(u-1.7)+.12*rn.random(); zz+=.13*abs(math.sin(5.2*s+pz*.2))*us(s,0,.3)*(1-us(t,8.5,9.0)); rz+=.3*math.sin(5.2*s+pz)
            elif not bily and u>1.3: lx+=.16*us(u,1.3,2.0)*(1-us(t,8.9,9.4)); 
            M=M2 or BB@Matrix.Translation(p+Vector((0,0,zz)))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(lx,4,'Y')@Matrix.Rotation(-ly,4,'X')@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1)); kus.ukaz(M)
        # příchod a odchod: šachovnice vyjede a zajede zpředu
        d=-3.2*(1-us(t,-.1,.75))-3.4*us(t,9.2,10.1)
        for k in AKT: k.o.matrix_world=Matrix.Translation((0,d,0))@k.o.matrix_world
    klipN('sachy',10.1,(0,2048,480,1152),75,f)
# ---- kostlivec vyleze ze staré knihy, připije si, whisky mu proteče žebry a celý se sesype
def rozpad(kusy,zem,delka,seed=1,fps=24):
    """tuhá tělesa s dotykem vrcholů o podložku: kusy = [body (n,3)], vrací pro každý snímek seznam (R,p) vůči původní poloze"""
    rn=np.random.default_rng(seed); h=1/240; G=11.; ST=[]
    for q in kusy:
        c=q.mean(0); d=q-c; k2=(d**2).sum(1).mean()*.7+1e-4; i=np.unique(np.concatenate([np.argsort(d@u)[-2:] for u in rn.normal(0,1,(34,3))])); ST.append(dict(c=c,p=c.copy(),v=rn.normal(0,.35,3)*np.array([1,1,.6]),w=rn.normal(0,1.6,3),R=np.eye(3),d=d[i],k=k2))
    V=[]
    for n in range(int(delka/h)+1):
        if n%10==0: V.append([(s['R'].copy(),s['p'].copy(),s['c']) for s in ST])
        for s in ST:
            s['v'][2]-=G*h; s['p']+=s['v']*h; a=np.linalg.norm(s['w'])*h
            if a>1e-9: u=s['w']/np.linalg.norm(s['w']); K_=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); s['R']=(np.eye(3)+math.sin(a)*K_+(1-math.cos(a))*K_@K_)@s['R']
            r=s['d']@s['R'].T; z=s['p'][2]+r[:,2]; g=np.array([zem(x,y) for x,y in (s['p'][:2]+r[:,:2])]); pr=g-z; j=int(np.argmax(pr))
            for j in np.argsort(pr)[-3:]:
                if pr[j]<=0: continue
                rj=r[j]; vk=s['v']+np.cross(s['w'],rj); n_=np.array([0,0,1.])
                if vk[2]<0:
                    kn=1+(np.cross(rj,n_)**2).sum()/s['k']; J=-(1+(.32 if vk[2]<-.6 else 0))*vk[2]/kn; t_=vk.copy(); t_[2]=0; m=np.linalg.norm(t_); F=n_*J
                    if m>1e-5: F=F-t_/m*min(.55*J,m/(1+(np.cross(rj,t_/m)**2).sum()/s['k']))
                    s['v']+=F; s['w']+=np.cross(rj,F)/s['k']
            if pr.max()>0: s['p'][2]+=pr.max()*.5; s['w']*=.985; s['v']*=.995
    return V
if ch('kostlivec'):
    KO_=Model('kostlivec',2.0,0,'Take 001',0); ARk=next(o for o in KO_.ob if o.type=='ARMATURE'); XK,YK,ZK=-3.0,1.42,.617; HR_=(-3.0,1.5,.05); zelK,zelN=obl_mat('zareK','#8dffb0',1.4); jisK=emise('#b8ffd0',9); TC=7.0
    for m in {x.material for o in KO_.ms for x in o.material_slots if x.material}:
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); z=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
        if z: g=m.node_tree.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=.55; m.node_tree.links.new(z,g.inputs[0]); m.node_tree.links.new(g.outputs[0],b.inputs['Base Color'])
    SKLK=[Kus(g1[0].data),Kus(g1[1].data)]; MS=.36; kapW=emise('#d07a18',1.1); kapM,_,_=bsdf('kapkaK',Base_Color=(*lin('#d8841c'),1),Roughness=.05,Emission_Color=(*lin('#c86a10'),1),Emission_Strength=.35)
    def postoj(t):
        zd=us(t,2.9,3.7)*(1-us(t,4.35,4.75)); pi_=us(t,4.35,4.9)*(1-us(t,5.7,6.2)); div=us(t,5.7,6.2); kl=1-us(t,2.3,3.0); KO_.E.matrix_world=Matrix(); KO_.poza('Take 001',(t*24)%80,'Take 001',2,1-kl*.8)
        dy=.03*math.sin(t*4.2)
        ohni(ARk,'Bip01_Spine_011',.10*zd-.02*pi_+.22*div+dy*.5,0,.10*math.sin(t*2.2)*(1-div)); ohni(ARk,'Bip01_Head1_016',-.12*zd+.42*pi_-.62*div,0,.16*math.sin(t*1.9)*(1-pi_-div))
        ohni(ARk,'Bip01_R_UpperArm_043',-1.25*zd-1.05*pi_-.35*(us(t,2.5,3.0)-us(t,2.9,3.7))-.15*div,-.10*zd,-.25*zd); ohni(ARk,'Bip01_R_Forearm_044',.35*zd-1.30*pi_,0,.75*pi_)
        ohni(ARk,'Bip01_L_UpperArm_019',-.35*div,.35*zd+.15*div,0); ohni(ARk,'Bip01_L_Forearm_020',-.55*div,0,0)
    def ruk(): bpy.context.view_layer.update(); return (ARk.matrix_world@ARk.pose.bones['Bip01_R_Finger2_054'].matrix).translation.lerp((ARk.matrix_world@ARk.pose.bones['Bip01_R_Finger0_046'].matrix).translation,.5)
    # rozpad: kusy podle kostí v okamžiku TC
    SK_K=dict(p='_rootJoint Bip01_Pelvis_01 Bip01_Spine_011',tl='L_Thigh',tr='R_Thigh',cl='L_Calf',cr='R_Calf',fl='L_Foot L_Toe LToe',fr='R_Foot R_Toe RToe',h='Spine1_ Spine2_ Spine4_ Clavicle',ne='Neck1',s='Head',al='L_UpperArm',ar='R_UpperArm',bl='L_Forearm',br='R_Forearm',dl='L_Hand L_Finger LThumb LIndex LMiddle LRing LPinky',dr='R_Hand R_Finger RThumb RIndex RMiddle RRing RPinky'); KUSY=[]; SIM=None
    def rozloz():
        global SIM
        postoj(TC); KO_.ukaz(T(XK,YK,ZK,.18)); AKT.clear(); bpy.context.view_layer.update(); o=KO_.ms[0]; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.data; mw=np.array(e.matrix_world); q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',q); q=q.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; gn={g.index:g.name for g in o.vertex_groups}; ks=list(SK_K); lab=[]
        for v in o.data.vertices:
            g=max(v.groups,key=lambda x:x.weight,default=None); n=gn.get(g.group,'') if g else ''; lab.append(next((i for i,k in enumerate(ks) if any(w in n for w in SK_K[k].split())),0))
        lab=np.array(lab); body=[]
        for i in range(len(ks)):
            if (lab==i).sum()<8: continue
            b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table()
            for v in b.verts: v.co=q[v.index]
            bmesh.ops.delete(b,geom=[f for f in b.faces if sum(lab[v.index]==i for v in f.verts)<2],context='FACES'); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); n=bpy.data.meshes.new(f'kost{i}'); b.to_mesh(n); b.free(); [n.materials.append(m) for m in o.data.materials]
            if len(n.vertices): KUSY.append(Kus(n)); body.append(np.array([v.co[:] for v in n.vertices]))
        cr,sr=math.cos(HR_[2]),math.sin(HR_[2])
        def zem(x,y): dx,dy=x-HR_[0],y-HR_[1]; u,w=dx*cr+dy*sr,-dx*sr+dy*cr; return .617 if abs(u)<.90 and abs(w)<.70 else (.347 if abs(u)<1.05 and abs(w)<.72 else .002)
        h=ruk(); body.append(np.array(h[:])+np.random.default_rng(2).normal(0,1,(60,3))*np.array([.09,.09,.17])); SIM=rozpad(body,zem,3.4,4); KO_.skryj()
    def f(t):
        if SIM is None: rozloz()
        a=us(t,.0,.5)*(1-us(t,2.4,3.1)); b=us(t,8.3,8.8)*(1-us(t,9.6,10.2)); g=max(a,b); p0=Vector((XK,YK,ZK)); zelN(1.0,t*.6)
        for i in range(20):
            rn=random.Random(i); w=(t*.55+rn.random())%1; oblak(p0+Vector((rn.uniform(-.75,.75)*(1-.3*w),rn.uniform(-.5,.5),.06+1.0*w)),(.30+.25*rn.random(),.45+.3*rn.random()),zelK,.55*g*math.sin(math.pi*w))
        svetlo('kz',(XK,YK-.2,ZK+.35),'#7dffa8',60*g*(1+.1*math.sin(t*27)),.25); svetlo('kk',(XK+.9,YK-2.6,2.7),'#ffe0b8',170*us(t,.6,1.6)*(1-us(t,8.9,9.8)),.35); svetlo('kh',(XK-1.1,YK+1.1,2.3),'#ffb060',110*us(t,.6,1.6)*(1-us(t,8.9,9.8)),.3)
        jiskry_(t,60,lambda s:(XK+.7*math.sin(s*51),YK+.4*math.sin(s*77),ZK),jisK,.011,3,1.6,.5,.2,2.8,(.3,.2,.6)); jiskry_(t,40,lambda s:(XK+.7*math.sin(s*51),YK+.4*math.sin(s*77),ZK),jisK,.011,4,1.4,.5,8.4,9.8,(.3,.2,.6))
        if t<TC:
            u=us(t,.45,2.3); le=(1-u)*(u>0); z=ZK-2.15*(1-u)+.05*math.sin(t*7)*le; postoj(t); KO_.ukaz(T(XK+.05*math.sin(t*5)*le,YK,z,.18+.12*math.sin(t*4)*le)); h=ruk(); nk=-1.15*(us(t,4.5,5.0)-us(t,5.65,6.1)); M=Matrix.Translation(h)@Matrix.Rotation(nk,4,'X')@Matrix.Scale(MS,4)@Matrix.Translation((0,0,-.18)); SKLK[0].ukaz(M)
            if t<4.9: SKLK[1].ukaz(M)
            hl=(ARk.matrix_world@ARk.pose.bones['Bip01_Head2_017'].matrix).translation; pa=(ARk.matrix_world@ARk.pose.bones['Bip01_Pelvis_01'].matrix).translation
            for i in range(150): # whisky teče skrz žebra
                rn=random.Random(i); s=t-4.85-1.1*rn.random(); 
                if s<=0: continue
                x,y=rn.uniform(-.05,.05),rn.uniform(-.03,.05); zz=hl.z-.10-.35*s-2.2*s*s; sk=rn.uniform(-.13,.13)*us(s,.12,.5); q=Vector((hl.x+x+sk,hl.y+.10+y,zz))
                if zz>ZK+.02: koule(q,(.011,.011,.022),kapM)
                elif s<4: r=.35*rn.random()**.5; an=6.28*rn.random(); koule((XK+r*math.cos(an),YK-.1+.6*r*math.sin(an),ZK+.002),(.05,.05,.005),kapM)
        else:
            i=min(len(SIM)-1,int(round((t-TC)*24))); po=us(t,8.6,10.0)
            for k,(R,p,c) in zip(KUSY+[None],SIM[i]):
                M=Matrix.Translation(Vector(p)-Vector((0,0,.75*po)))@Matrix(R.tolist()).to_4x4()
                if k is not None: k.ukaz(M@Matrix.Translation(-Vector(c)))
                else: SKLK[0].ukaz(M@Matrix.Scale(MS,4)@Matrix.Translation((0,0,-.62)))
    klipN('kostlivec',10.4,(0,2048,300,1152),66,f)
# ---- měděný destilační kotlík na stole nahřeje várku a nakape do sklenky
if ch('kotlik'):
    medK,t5,b5=bsdf('medK',Base_Color=(*lin('#d07a44'),1),Metallic=1,Roughness=.17); nz=t5.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; bu=t5.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.18; bu.inputs['Distance'].default_value=.03; t5.links.new(nz.outputs[0],bu.inputs['Height']); t5.links.new(bu.outputs[0],b5.inputs['Normal'])
    zelz,_,_=bsdf('zelezo',Base_Color=(.03,.03,.032,1),Metallic=.8,Roughness=.45); mosK,_,_=bsdf('mosazK',Base_Color=(*lin('#d8a850'),1),Metallic=1,Roughness=.22); XK,YK=3.55,-.42; GX,GY=1.95,-.35; plm,plmN=obl_mat('plamK','#ff9a38',2.2); pmo,pmoN=obl_mat('plamM','#4a7dff',1.5); paK,paKN=obl_mat('paraK','#d8d4cc',1.5); lekK=WH
    prof=[(.02,.52),(.30,.52),(.50,.58),(.62,.74),(.64,.90),(.58,1.06),(.44,1.20),(.30,1.29),(.235,1.38),(.215,1.50),(.25,1.58),(.27,1.66),(.24,1.75),(.17,1.84),(.125,1.95),(.11,2.06)]
    def lathe(pr,m,n=48):
        P=[Vector((*p,0)) for p in pr]; H=[]
        for i in range(len(P)-1):
            a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for j in range(5): w=j/5; H.append(.5*((2*b)+(c-a)*w+(2*a-5*b+4*c-d)*w*w+(3*b-a-3*c+d)*w**3))
        H.append(P[-1]); v=[(q.x*math.cos(k/n*6.28319),q.x*math.sin(k/n*6.28319),q.y) for q in H for k in range(n)]; fc=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(H)-1) for k in range(n)]; o=mesh('lathe',v,fc,m); me=o.data; bpy.data.objects.remove(o); return Kus(me)
    DIL=[lathe(prof,medK)]
    def pevna(P,R,m): o=hadice(P,R,m,12); bpy.context.view_layer.update(); n=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); TMP.remove(o); bpy.data.objects.remove(o); n.materials.clear(); n.materials.append(m); return Kus(n)
    DIL.append(pevna([(0,0,2.03),(0,0,2.18),(-.05,0,2.33),(-.22,0,2.42),(-.48,0,2.38),(-.9,0,2.18),(-1.22,.02,2.02),(-1.42,.04,1.93),(-1.55,.06,1.84),(-1.585,.07,1.70),(-1.59,.07,1.56)],[.112,.108,.100,.092,.084,.070,.058,.050,.044,.038,.034],medK))
    for r_,z in ((.640,.88),(.222,1.47),(.115,2.03)): DIL.append(pevna([((r_+.004)*math.cos(a/40*6.2832),(r_+.004)*math.sin(a/40*6.2832),z) for a in range(41)],.018 if r_>.3 else .014,mosK))
    for a in (0.5,2.6,4.7): DIL.append(pevna([(.40*math.cos(a),.40*math.sin(a),.60),(.50*math.cos(a),.50*math.sin(a),.40),(.56*math.cos(a),.56*math.sin(a),.02)],.026,zelz))
    DIL.append(pevna([(.47*math.cos(a/40*6.2832),.47*math.sin(a/40*6.2832),.42) for a in range(41)],.022,zelz)); DIL.append(lathe([(.02,.0),(.20,.0),(.22,.04),(.20,.16),(.10,.20),(.07,.24)],mosK)); DIL.append(pevna([(.17,-.44,.98),(.23,-.60,.99),(.24,-.64,1.02)],[.05,.045,.05],mosK))
    def f(t):
        x=XK+4.6*(1-us(t,0,1.25))+4.8*us(t,9.2,10.6); pri=pruz(t-1.1,1.5,3.2)*.05; va=us(t,2.6,4.0)*(1-us(t,7.9,8.8)); tr=.0035*va*math.sin(t*71)+.0025*va*math.sin(t*97); M=T(x+tr,YK,.0)@Matrix.Rotation(pri+tr*.8,4,'Y')
        for k in DIL: k.ukaz(M)
        oh=us(t,1.5,1.9)*(1-us(t,8.5,8.9)); bl=1+.12*math.sin(t*29)+.08*math.sin(t*43); plmN(1.6,t*1.4); pmoN(1.2,t)
        for i in range(16): rn=random.Random(i); w=(t*(1.7+rn.random())+rn.random())%1; oblak((x+rn.uniform(-.10,.10)*(1-.4*w)+.10*w*math.sin(t*5+i),YK+rn.uniform(-.08,.08),.27+.26*w),(.085*(1-.45*w),.13),plm,oh*math.sin(math.pi*min(1,w+.08)))
        for i in range(5): oblak((x+.05*math.sin(i*2.4),YK,.27),(.09,.06),pmo,oh*.9)
        svetlo('p1',(x,YK-.05,.36),'#ff9440',26*oh*bl,.08); svetlo('p2',(x-.9,YK-2.0,2.6),'#ffe0b8',130*us(t,0,.8)*(1-us(t,9.6,10.5)),.4); svetlo('p3',(x+.8,YK+1.2,2.0),'#ff9a50',90*us(t,0,.8)*(1-us(t,9.6,10.5)),.3); paKN(.42,t*.4)
        for i in range(26): # pára z ventilku a ode dna trubky
            rn=random.Random(i); w=(t*.55+rn.random())%1
            if i<18: oblak((x+.235*math.sin(t*0)+.24+.18*w+.10*w*math.sin(i*3+t),YK-.62-.12*w,1.08+1.0*w**.85),.05+.27*w,paK,va*(1-w)**1.2*min(1,w*9),i)
            else: oblak((GX+.08*math.sin(i*5+t*.8),GY,1.30+.55*w),.05+.16*w,paK,.5*va*(1-w)*min(1,w*6),i)
        # kapky a pramínek do sklenky; hladina se zvedne, ke konci si anděl vezme svůj díl
        plni=us(t,3.6,7.9); hl=.665+.075*plni-.075*us(t,8.8,10.6); g1[1].hide_render=True; vl=sum(.018*math.exp(-3*(t-k))*math.sin(16*(t-k)) for k in np.arange(3.7,8.2,.42) if t>k); K_,_=kapalina_(GV,Matrix.Translation((GX,GY,0)),rovina=hl,sklon=(vl,vl*.6),mt_=lekK,jm='wk'); mek(K_); hor=M@Vector((-1.59,.07,1.54))
        for k in np.arange(3.35,8.0,.21):
            s=t-k
            if 0<s<.8:
                if s<.18: koule(hor+Vector((0,0,-.02*s/.18)),(.018*s/.18+.004,)*3,PRA)
                else: q=s-.18; z=hor.z-.02-4.9*q*q; z>hl and koule((hor.x,hor.y,z),(.017,.017,.017+.05*q),PRA)
        # odlesk varu v kotlíku: kapky rosy
    klipN('kotlik',10.7,(1000,2048,300,1152),80,f); g1[1].hide_render=False
# ---- tři ovce přeběhnou bar, poslední si lízne sklenky
if ch('ovce'):
    OV=[Model('ovce2',h,0,'Animation',0,bez=('Object_25','Object_43')) for h in (1.05,.92,1.0)]; ARo=[next(o for o in m.ob if o.type=='ARMATURE' and 'Baze_4' in o.data.bones) for m in OV]; KRO=.62; jaz,_,_=bsdf('jazyk',Base_Color=(*lin('#d8606a'),1),Roughness=.35); zvM,_,_=bsdf('zvonec',Base_Color=(*lin('#e0b050'),1),Metallic=1,Roughness=.25); cer,_,_=bsdf('oko_o',Base_Color=(.01,.01,.01,1),Roughness=.1)
    OP,OL,OH_,OD=catmull([(-8.5,-1.1,0),(-6.2,-1.2,0),(-4.4,-1.35,0),(-2.6,-1.45,0),(-1.0,-1.6,0),(.4,-1.75,0),(1.35,-1.75,0),(2.6,-1.6,0),(4.2,-1.5,0),(6.4,-1.4,0),(10,-1.3,0)]); SSO=OD[np.argmin(np.linalg.norm(OH_-np.array([.80,-1.72,0]),axis=1))]
    def dro(i,t):
        v=2.05; 
        if i<2: return 2.2+v*(t-.55*i-(0.0))+.12*math.sin(t*1.3+i*2)
        T1=1.35+(SSO-2.2)/v; T2=T1+3.0; d=.5; q=lambda t:SSO-v*(T1-t)
        if t<T1-d: return q(t)+v*d/2
        if t<T1: u=(T1-t)/d; return SSO-v*d*u*u/2
        if t<T2: return SSO
        w=v*1.35; return SSO+(w*(t-T2)**2/(2*d) if t<T2+d else w*(t-T2)-w*d/2)
    To1=1.35+(SSO-2.2)/2.05
    def f(t):
        for i,(m,a) in enumerate(zip(OV,ARo)):
            s=dro(i,t); p=OP(s); v=OP(s+.15)-OP(s-.15); rz=math.atan2(v.y,v.x)+math.pi/2; ds=(dro(i,t+.03)-dro(i,t-.03))/.06; j=min(1,abs(ds)/1.2); f_=s/KRO*2*math.pi+i*1.7; m.E.matrix_world=Matrix(); m.poza('Animation',0)
            st=(us(t,To1+.05,To1+.55)-us(t,To1+2.45,To1+2.95)) if i==2 else 0
            for n,fa,zn in (('FL1_6',0,1),('BR1_12',.35,1),('FR1_10',math.pi,1),('BL1_8',math.pi+.35,1)):
                q=f_+fa; k={'FL1_6':'FL2_5','BR1_12':'BR2_11','FR1_10':'FR2_9','BL1_8':'BL2_7'}[n]; ohni(a,n,.55*math.sin(q)*j,0,0); ohni(a,k,(.55*max(0,math.cos(q)))*j*(1 if n[0]=='F' else -1)*(-1 if n[0]=='F' else -1),0,0)
            sk=.045*abs(math.sin(f_))*j; no=.05*math.sin(2*f_+.6)*j; pas=0; liz=0
            if i==2: # zastaví, otočí hlavu ke sklence a lízne
                l=t-To1-.75; liz=st*(.5-.5*math.cos(2*math.pi*max(0,min(l,1.6))/.53)) if 0<l<1.6 else 0; ohni(a,'neck_3',(.04+.14*liz)*st,0,.14*st); ohni(a,'head_2',(-.10-.22*liz)*st+.06*math.sin(t*3)*(1-st),0,.12*st)
            else: ohni(a,'neck_3',.07*math.sin(2*f_)*j,0,.16*math.sin(t*1.1+i)); ohni(a,'head_2',.05*math.sin(2*f_+1)*j,0,0)
            for e,z in (('EL_0',1),('ER_1',-1)): ohni(a,e,0,z*(.25*math.sin(2*f_+.5)*j+.2*max(0,math.sin(t*2.3+i))**8),0)
            M=T(p.x,p.y,sk,rz+(.12*st),no*.5,.03*math.sin(f_)*j); m.ukaz(M); bpy.context.view_layer.update(); hm=a.matrix_world@a.pose.bones['head_2'].matrix
            nk=(a.matrix_world@a.pose.bones['neck_3'].matrix).translation; dol=M@Vector((0,-.36,.44))
            if i==0: koule(dol+Vector((0,0,.02*math.sin(f_*2))),(.050,.050,.058),zvM); hadice([tuple(dol+Vector((0,0,.05))),tuple(dol+Vector((0,.03,.13)))],.008,jaz,3)
            if i==2 and liz>.05:
                e=(m.ms[0].evaluated_get(bpy.context.evaluated_depsgraph_get())); q=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',q); mw=np.array(e.matrix_world); q=q.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; sm=Vector((1,.22,.05)).normalized(); q=q[q[:,2]>.45]; c=Vector(q[np.argmax(q@np.array(sm[:]))]); c.z-=.05; ko=c+sm*.17*liz+Vector((0,0,.05*liz)); hadice([tuple(c-sm*.06),tuple(c.lerp(ko,.5)-Vector((0,0,.025))),tuple(ko)],[.034,.036,.022],jaz,8)
        c=OP(max(SSO*.3,min(SSO*1.3,dro(1,t)))); svetlo('ok',(c.x-.4,c.y-2.3,2.6),'#ffe2bc',190,.4); svetlo('oz',(c.x+.4,c.y+1.3,1.9),'#ff9a50',70,.3); svetlo('o3',(1.0,-3.6,2.2),'#ffe2bc',90*us(t,2.5,3.5),.4)
    klipN('ovce',10.2,(0,2048,560,1152),78,f)
# ---- golem se složí z kamenů krbu, přihodí poleno a vrátí se do zdi
if ch('golem'):
    KM=[m for m in bpy.data.materials if m.name.startswith('kamen')]; rn=random.Random(5); XG_,YG_=3.55,-.75; okoG=emise('#ffb040',18); zhM=emise('#ff7a20',5); kura,_,_=bsdf('kuraG',Base_Color=(*lin('#5a3a20'),1),Roughness=.9); rezM,_,_=bsdf('rezG',Base_Color=(*lin('#c89a60'),1),Roughness=.8); jisG=emise('#ffb050',14); prG,prGN=obl_mat('prachG','#b8a890',1.6)
    # kosti: jméno: (rodič, kloub vůči rodičovskému kloubu, [kameny: střed, rozměr])
    KG=dict(pas=(None,(0,0,.62),[((0,0,.04),(.42,.30,.22))]),
        hr=('pas',(0,0,.16),[((-.17,0,.12),(.32,.36,.24)),((.17,0,.12),(.32,.36,.24)),((-.23,0,.37),(.42,.40,.26)),((.21,.01,.37),(.40,.40,.26)),((0,.02,.57),(.58,.34,.15))]),
        hl=('hr',(0,-.03,.66),[((0,-.02,.16),(.36,.33,.29)),((0,-.05,.35),(.42,.28,.10))]),
        rl=('hr',(-.47,0,.44),[((-.07,0,-.02),(.27,.29,.26)),((-.09,0,-.24),(.20,.21,.20))]),ll=('rl',(-.09,0,-.35),[((0,0,-.13),(.23,.24,.25)),((0,-.01,-.36),(.29,.30,.22))]),
        rr=('hr',(.47,0,.44),[((.07,0,-.02),(.27,.29,.26)),((.09,0,-.24),(.20,.21,.20))]),lr=('rr',(.09,0,-.35),[((0,0,-.13),(.23,.24,.25)),((0,-.01,-.36),(.29,.30,.22))]),
        nl=('pas',(-.15,0,-.05),[((0,0,-.14),(.21,.24,.24))]),cl=('nl',(0,0,-.27),[((0,-.03,-.09),(.26,.33,.25))]),nr=('pas',(.15,0,-.05),[((0,0,-.14),(.21,.24,.24))]),cr=('nr',(0,0,-.27),[((0,-.03,-.09),(.26,.33,.25))]))
    KAMY=[]
    for k,(_,_,L_) in KG.items():
        for j,(c,r) in enumerate(L_):
            b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=4,use_grid_fill=True); sd=rn.random()*50
            for v in b.verts: q=v.co.copy(); n=.013*math.sin(q.x*7+sd)*math.sin(q.y*6+sd*2)+.011*math.sin(q.z*8+sd*3)+.012*math.sin(q.x*19+q.z*17+sd); v.co=Vector((q.x*r[0],q.y*r[1],q.z*r[2]))*(1-.16*max(0,q.length-.55))+q.normalized()*n
            me=bpy.data.meshes.new('kg'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',[False]*len(me.polygons)); me.materials.append(rn.choice(KM)); ku=Kus(me); bv=ku.o.modifiers.new('b','BEVEL'); bv.width=.018; bv.segments=2; bv.limit_method='ANGLE'
            strana=rn.choice((0,1,2)); w0=Vector((3.05+.9*rn.random(),10.1,.4+2.5*rn.random()) if strana<2 else (4.2+4.2*rn.random(),10.1,2.62+.35*rn.random())); KAMY.append((k,Vector(c),ku,w0,(rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(-1,1)),rn.random(),rn.random()))
    def kost_g(u):
        """matice kostí pro pózu: slovník natočení (x,y,z) + posun celku"""
        M={}; 
        for k,(ro,j,_) in KG.items(): rx,ry,rz=u.get(k,(0,0,0)); L_=Matrix.Translation(j)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y'); M[k]=(M[ro] if ro else u['zem'])@L_
        return M
    def poleno_(M): # poleno s kůrou a dvěma řezy
        n=20; v=[]; 
        for s in (-1,1):
            for k in range(n): a=k/n*6.2832; r=.105*(1+.10*math.sin(a*5)+.06*math.sin(a*11+s)); v.append((s*.40,r*math.cos(a),r*math.sin(a)))
        o=plocha_(v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],kura,True); o.matrix_world=M
        for s in (0,1): c=plocha_([v[s*n+k] for k in range(n)]+[((s*2-1)*.401,0,0)],[(k,(k+1)%n,n) for k in range(n)],rezM); c.matrix_world=M
    TB=2.5; TH=5.85; HOD=Vector((6.1,10.0,.75))
    def f(t):
        sest=lambda r:.35+1.35*r; # kdy se kámen usadí
        kr=us(t,3.1,3.4)*(1-us(t,4.2,4.5)); ch_=(t-3.1)*2*math.pi/.62; ot=us(t,4.35,5.05)-us(t,6.5,7.1); sb=us(t,3.2,3.9)*(1-us(t,4.1,4.6)); nap=us(t,5.0,5.55)-us(t,5.62,5.86); hod=us(t,5.62,5.90)-us(t,6.3,6.9); dy=.02*math.sin(t*2.5); zd=us(t,7.0,7.4)-us(t,7.9,8.2)
        dr=.10*math.exp(-3*max(0,t-2.4))*math.sin(18*max(0,t-2.4)); shyb=us(t,3.35,3.8)-us(t,4.0,4.5); mv=.22*math.sin((t-7.0)*11)*zd
        u=dict(zem=T(XG_,YG_,-.085-.150*shyb-.02*abs(dy),-.28+2.55*ot),pas=(.35*shyb,0,0),hr=(.75*shyb+.14*nap-.30*hod*1+dy+.05,dr,.12*math.sin(t*1.3)*(1-ot)-.30*nap),hl=(-.5*shyb+.08*dy,0,.35*math.sin(t*1.7)*(1-ot)*(1-shyb)-.2*nap),
            rl=(-.12*math.sin(t*1.9)-1.0*shyb-.25*nap+.5*hod,.12+dy,0),ll=(-.45+.3*shyb,0,0),rr=(-1.0*shyb-1.05*(us(t,4.0,4.5)-us(t,5.0,5.3))*1.0+1.0*nap*1.4-1.9*hod-2.3*zd,-.10-dy-mv,0),lr=(-.45+.35*shyb-1.0*(us(t,4.0,4.5)-us(t,5.6,5.8)),0,0),nl=(-1.3*shyb,0,0),cl=(1.5*shyb,0,0),nr=(-1.3*shyb,0,0),cr=(1.5*shyb,0,0))
        M=kost_g(u)
        for k,c,ku,w0,rot,r,r2 in KAMY:
            z0=.15+1.25*r; L_=.95+.25*r2; w=us(t,z0,z0+L_); z1=8.25+.9*(1-r); q=us(t,z1,z1+.95); w=w*(1-q); cil=M[k]@Matrix.Translation(c)
            if t<z0+.02 or q>.985: continue
            if w>=.999: ku.ukaz(cil); continue
            p1=cil.translation; ob=math.sin(math.pi*w); p=w0.lerp(p1,w)+Vector((.5*rot[0]*ob,0,(1.0+.7*r2)*ob)); a=(1-w)*3.2; ku.ukaz(Matrix.Translation(p)@Matrix.Rotation(a*rot[0],4,'X')@Matrix.Rotation(a*rot[1],4,'Y')@Matrix.Rotation(a*rot[2],4,'Z')@cil.to_3x3().to_4x4())
            if q==0 and w>.96: oblak(p1+Vector((0,-.15,0)),.22,prG,.5*(1-w)/.04)
        zi=us(t,2.35,2.6)*(1-us(t,8.15,8.4)); mr=1 if not (2.95<t<3.05 or 7.35<t<7.45) else .15
        if zi>.01:
            for s in (-1,1): e=koule((0,0,0),1,okoG); e.scale=(1,1,1); e.matrix_world=M['hl']@Matrix.Translation((s*.085,-.185,.20))@Matrix.Diagonal((.040*zi,.018,.026*zi*mr+.001,1))
            svetlo('go',M['hl']@Vector((0,-.42,.18)),'#ffb040',7*zi*mr,.06)
        ruka_=M['lr']@Matrix.Translation((-.02,-.02,-.47)); PO0=T(3.75,-1.50,.106,.25)
        if t<8.6: # poleno leží u nohou, golem ho zvedne a hodí do krbu
            if t<3.85: poleno_(Matrix.Translation((0,0,2.6*(1-us(t,1.7,2.1))**2 if t<2.1 else .05*abs(math.sin(9*(t-2.1)))*math.exp(-5*(t-2.1))))@PO0) if t>1.7 else None
            elif t<TH: w=us(t,3.85,4.15); R=PO0.to_quaternion().slerp(ruka_.to_quaternion(),w); poleno_(Matrix.Translation(PO0.translation.lerp(ruka_.translation,w))@R.to_matrix().to_4x4())
            else:
                s=(t-TH)/.95; u0=dict(u); P0=getattr(f,'p0',None)
                if P0 is None or t<f.t0: f.p0=ruka_.translation.copy(); f.r0=ruka_.to_quaternion(); f.t0=t; P0=f.p0
                if s<1: p=P0.lerp(HOD,s)+Vector((0,0,1.5*4*s*(1-s)*.55)); poleno_(Matrix.Translation(p)@Matrix.Rotation(-7*s,4,'X')@f.r0.to_matrix().to_4x4())
        td=TH+.95; s=t-td
        if s>0: bl=1+.2*math.sin(t*33)+.12*math.sin(t*51); svetlo('gk',(6.0,9.2,1.3),'#ff8a30',1500*math.exp(-1.5*s)*min(1,s*9)*bl,.5); jiskry_(t,170,lambda z:(HOD.x+.5*math.sin(z*991),9.6,.7),jisG,.028,6,1.6,-.8,td,td+.55,(1.4,.6,2.6))
        jz=us(t,.7,1.6)*(1-us(t,9.0,9.9)); svetlo('g1',(XG_-1.6,YG_-2.6,2.7),'#ffe0ba',230*jz,.35); svetlo('g2',(XG_+1.0,YG_+1.5,2.2),'#ff9448',190*jz,.3)
    f.t0=99
    klipN('golem',10.2,(960,2048,0,1152),72,f)
# ---- Velikonoce: zajíc schová vajíčko za lahev a vyklube se z něj dráček
if ch('velikonoce'):
    ZA=Model('zajic',1.25,0,'Idle  ',0)
    for m in {x.material for o in ZA.ms for x in o.material_slots if x.material}: # srst má v modelu jen svítící texturu s průhledností
        t_=m.node_tree; z=next((n for n in t_.nodes if n.type=='TEX_IMAGE'),None); o_=next(n for n in t_.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); b=t_.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.12 if m.name.startswith('pup') else .75
        if z: t_.links.new(z.outputs[0],b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value=(.012,.008,.006,1)
        t_.links.new(b.outputs[0],o_.inputs[0])
    DR_=Model('dracek',1.12,0,'idle_another',0,bez=('Object_9',)); XV,YV=1.28,1.05; HV=.60
    vej,t6,b6=bsdf('vejceV',Base_Color=(*lin('#f3ead2'),1),Roughness=.28,Coat_Weight=.4); tc=t6.nodes.new('ShaderNodeTexCoord'); se=t6.nodes.new('ShaderNodeSeparateXYZ'); t6.links.new(tc.outputs['Object'],se.inputs[0]); cr=t6.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation='CONSTANT'; at=t6.nodes.new('ShaderNodeMath'); at.operation='ARCTAN2'; t6.links.new(se.outputs[1],at.inputs[0]); t6.links.new(se.outputs[0],at.inputs[1]); si_=t6.nodes.new('ShaderNodeMath'); si_.operation='SINE'; mu=t6.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=10; t6.links.new(at.outputs[0],mu.inputs[0]); t6.links.new(mu.outputs[0],si_.inputs[0]); ad=t6.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.028; t6.links.new(si_.outputs[0],ad.inputs[0]); t6.links.new(se.outputs[2],ad.inputs[2]); t6.links.new(ad.outputs[0],cr.inputs[0])
    e=cr.color_ramp.elements; pas=[(0,'#c8332c'),(.10,'#f3ead2'),(.15,'#e8a62c'),(.21,'#f3ead2'),(.25,'#2f7f6e'),(.35,'#f3ead2'),(.39,'#c8332c'),(.45,'#f3ead2'),(.50,'#e8a62c')]
    while len(e)<len(pas): e.new(.5)
    for q,(po_,ba) in zip(e,pas): q.position=po_; q.color=(*lin(ba),1)
    t6.links.new(cr.outputs[0],b6.inputs['Base Color']); vni,_,_=bsdf('vejceU',Base_Color=(*lin('#fff8e8'),1),Roughness=.6); ohV,ohVN=obl_mat('ohenV','#ff9a30',2.2); jiV=emise('#ffc060',12)
    def pulka(horni):
        n,m=64,22; v=[]; R=lambda z:.225*math.sqrt(max(0,1-((z-.27)/(.33 if z>.27 else .27))**2)); zl_=lambda k:.315+.030*(1 if k%4<2 else -1)*(1-.5*((k%4)%2))
        for r_ in (1,.93):
            for i in range(m+1):
                for k in range(n): z0=zl_(k); z=(z0+(.60-z0)*(1-math.cos(i/m*math.pi/2))) if horni else (z0*(math.cos(i/m*math.pi/2))); a=k/n*6.2832; v.append((r_*R(z)*math.cos(a),r_*R(z)*math.sin(a),.27+(z-.27)*r_))
        N_=(m+1)*n; fc=[(s*N_+i*n+k,s*N_+i*n+(k+1)%n,s*N_+(i+1)*n+(k+1)%n,s*N_+(i+1)*n+k) for s in (0,1) for i in range(m) for k in range(n)]+[(k,(k+1)%n,N_+(k+1)%n,N_+k) for k in range(n)]; o=mesh('skor',v,fc,vej); me=o.data; me.materials.append(vni); me.polygons.foreach_set('material_index',[1 if N_//n*0+i>=m*n else 0 for i in range(len(fc))]); bpy.data.objects.remove(o); return Kus(me)
    HOR,DOL=pulka(True),pulka(False); zf,ZL,ZH,ZD_=catmull([(7.4,2.2,0),(5.6,2.2,0),(4.0,2.15,0),(2.9,2.25,0),(1.75,1.9,0),(1.55,1.75,0),(2.7,2.35,0),(4.4,2.5,0),(7.8,2.7,0)]); SZ=ZD_[5*60]; TZ=2.5; TO=3.9; TK=5.6
    def f(t):
        # zajíc: skoky po 0,46 s; u lahve položí vajíčko
        SK_=.46; hop=lambda q:(math.floor(q/SK_)+us((q/SK_)%1,.18,.80))*SK_; s=SZ*min(1,hop(t+.02)/TZ) if t<TZ else SZ+(ZL-SZ)*max(0,hop(t-TO))/2.35 if t>TO else SZ; pohyb_=t<TZ or t>TO
        if s<ZL-.05:
            p=zf(s); v=zf(min(ZL,s+.2))-zf(max(0,s-.2)); rz=math.atan2(v.y,v.x)+math.pi/2; q=((t+.02 if t<TZ else t-TO)/SK_)%1; ph=us(q,.18,.80); vy=.34*math.sin(math.pi*ph) if pohyb_ else 0; kl=(.30*math.cos(math.pi*ph)*(1 if .18<q<.8 else 0)) if pohyb_ else 0
            if TZ<=t<=TO: w=us(t,TZ,TZ+.35); rz+=(-.75)*w*(1-us(t,TO-.35,TO)); ZA.poza('Idle  ',(t*30)%47); kl=.38*(us(t,TZ+.3,TZ+.6)-us(t,TZ+.95,TZ+1.25)); vy=0
            else: ZA.poza('run ',(ph*44)%46,'Idle  ',2,1-min(1,math.sin(math.pi*ph)*2.2))
            ZA.ukaz(T(p.x,p.y,vy,rz)@Matrix.Rotation(-kl,4,'X'))
        # vajíčko
        if t>TZ+.45:
            u=us(t,TZ+.45,TZ+.8); chv=(us(t,4.4,4.8))*(1-us(t,TK,TK+.1)); w=chv*.13*math.sin(t*26)*max(0,math.sin(t*4.4))+.02*math.sin(t*3)*chv; pry=us(t,8.9,9.8); E=T(XV,YV,.10*(1-u)+.02,.4)@Matrix.Rotation(w,4,'Y')@Matrix.Rotation(w*.6,4,'X')@Matrix.Scale(max(.001,(.35+.65*u)*(1-pry)),4); o=t-TK
            if pry<.98: DOL.ukaz(E)
            if o<0: HOR.ukaz(E@Matrix.Translation((0,0,.012*us(t,TK-.5,TK)*(1+math.sin(t*30)))))
            elif pry<.98: # vršek odletí a zhoupne se na stole
                G=8.; vz=2.3; z0=.32; td=(vz+math.sqrt(vz*vz+2*G*(z0-.02)))/G; q=min(o,td); s_=max(0,o-td); an=min(1,o/td)*math.pi+.25*math.exp(-2.5*s_)*math.sin(11*s_); HOR.ukaz(Matrix.Translation((XV-.10-.72*q-.10*(1-math.exp(-3*s_)),YV-.30*q,max(0,vz*q-G*q*q/2+(0))+.0))@Matrix.Translation((0,0,.32+.27*(1-math.cos(an))/2*0))@Matrix.Rotation(an,4,'Y')@Matrix.Translation((0,0,-.32))@Matrix.Scale(1-pry,4))
        # dráček
        o=t-TK+.05
        if o>0:
            ros=us(o,0,.9); le=us(t,8.0,8.5); pr=us(t,7.05,7.3)*(1-us(t,7.6,7.8)); od=max(0,t-8.2); vzn=us(t,6.5,7.1); pos=Vector((XV+.04*vzn,YV-.02-.25*vzn,.10+.10*ros+.62*vzn+.05*vzn*math.sin(t*6))); pos+=Vector((.9*od**1.5+.15*math.sin(od*5),-.25*od,.95*od**1.35)); w=us(t,7.85,8.15); DR_.poza('idle_another',(o*32)%149,'fly_another',(t*46)%29,max(w,us(t,6.35,6.6)))
            M=Matrix.Translation(pos)@Matrix.Rotation(-.22+.35*math.sin(o*2.2)*(1-pr)*(1-w)-.9*us(t,8.3,9.0),4,'Z')@Matrix.Rotation(-.20*pr+.12*math.sin(o*3.1)*(1-w),4,'X')@Matrix.Scale(.40+.60*ros,4); DR_.ukaz(M); hu=M@Vector((0,-.36,.60)); sm=(M.to_3x3()@Vector((0,-1,.12))).normalized(); ohVN(2.4,t*2)
            for i in range(18):
                rn=random.Random(i); s=t-7.2-.35*i/18; L_=.38
                if 0<s<L_: q=s/L_; oblak(hu+sm*(.75*q**.8)+Vector((rn.uniform(-.1,.1)*q,0,rn.uniform(-.08,.14)*q)),.045+.17*q,ohV,(1-q)**1.2*min(1,q*8))
            svetlo('vo',hu+sm*.4,'#ff9a40',70*pr*(1+.2*math.sin(t*37)),.1); jiskry_(t,26,lambda z:tuple(hu),jiV,.010,3,.8,-.6,7.2,7.55,(.5,.7,.5))
        jz=us(t,.1,.9)*(1-us(t,9.6,10.3)); svetlo('v1',(XV+.9,YV-3.4,2.8),'#ffe6c4',210*jz,.4); svetlo('v2',(XV+1.3,YV+1.5,2.2),'#ff9a50',120*jz,.3)
    klipN('velikonoce',10.4,(0,2048,200,1152),68,f)
# ---- čarodějnice na koštěti proletí kolem a zavadí o lampu
if ch('carodejnice'):
    CA=Model('carodejnice',1,-math.pi/2); bpy.context.view_layer.update(); zesvetli(CA,1.35); CV=[]; PAR=[]
    for o in CA.ms: # vše do souřadnic: x dopředu po násadě, z nahoru, 1 = výška postavy
        q=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',q); m=np.array(o.matrix_world); q=q.reshape(-1,3)@m[:3,:3].T+m[:3,3]; CV.append(q)
    lo_=np.concatenate(CV).min(0); hi_=np.concatenate(CV).max(0); kc=2.7/(hi_[2]-lo_[2]); os_=np.array([.5,-.2,-7.0]); KUC=[]; KS_=kc*(hi_[2]-lo_[2])/1.9
    for o,q in zip(CA.ms,CV):
        me=o.data.copy(); me.transform(o.matrix_world@o.matrix_world.inverted()); KUC.append((o.name,Kus(me),(q-os_)*kc))
    LAMP=[o for o in SCENA if o.name[:4]!='kniha' and (lambda c:abs(c.x+3.95)<.42 and abs(c.y-11.1)<.45 and 2.70<c.z-DP<4.0)(o.matrix_world@(sum((Vector(b) for b in o.bound_box),Vector())/8))]; print('LAMPA',[o.name for o in LAMP],flush=True); LM0=[(o,o.matrix_world.copy()) for o in LAMP]; LSV=[(o,o.data.energy,o.location.copy()) for k in ('lampy',) for o in SK[k] if o.type=='LIGHT' and (o.location-Vector((-3.95,11.1,3.4+DP))).length<1.3]; jiC=emise('#ffd890',14); hvC=emise('#c8a0ff',10); TN=3.55
    cf,CL2,CH2,CD2=catmull([(9.5,7.5,4.0),(7.2,8.2,3.85),(4.2,8.8,3.75),(1.0,9.2,3.25),(-1.6,9.7,2.45),(-3.55,9.9,3.62+DP),(-5.0,8.6,1.95),(-5.2,6.0,2.35),(-3.2,3.4,2.45),(-.4,1.9,2.40),(2.4,1.2,2.45),(5.0,.8,2.8),(8.5,.4,4.2)]); SN=CD2[5*60]
    def f(t):
        s=SN*(t/TN)**1.02 if t<TN else SN+(CL2-SN)*((t-TN)/4.15)**1.12; s=max(.01,min(CL2-.02,s)); u=t-TN; p=cf(s); v=(cf(min(CL2,s+.12))-cf(max(0,s-.12))).normalized(); d=(cf(min(CL2,s+.9))-p); zt=math.atan2(d.y,d.x)-math.atan2(v.y,v.x); zt=(zt+math.pi)%(2*math.pi)-math.pi; ban=max(-.7,min(.7,1.0*zt)); rn_=math.exp(-2.2*u)*math.sin(15*u) if u>0 else 0
        p=p+Vector((0,0,.06*math.sin(t*3.1)-.10*rn_)); M=Matrix.Translation(p)@Matrix.Rotation(math.atan2(v.y,v.x),4,'Z')@Matrix.Rotation(-math.asin(max(-1,min(1,v.z)))+.22*rn_-.05,4,'Y')@Matrix.Rotation(-ban+.18*rn_,4,'X'); nakl=.16+.10*math.sin(t*2.3)+.35*(rn_)+.10*us(t,0,1)
        for jm,ku,q in KUC:
            q=q/KS_; x,y,z=q[:,0],q[:,1],q[:,2]
            if not jm.startswith(('Broom','Body_2_copy2')):
                w=np.clip((z-.02)/.55,0,1); w=w*w*(3-2*w); a=nakl*w+.10*np.clip((z-1.0)/.4,0,1)*math.sin(t*2.9+1); c_,s_=np.cos(a),np.sin(a); x,z=x*c_+z*s_,-x*s_+z*c_ # předklon trupu
                w=np.clip(-(z+.10)/.8,0,1)*(z<0); a=.30*math.sin(t*3.4)+.22+.35*rn_; a=a*w; c_,s_=np.cos(a),np.sin(a); x,z=x*c_+z*s_,-x*s_+z*c_ # nohy vlají dozadu
                if jm.startswith('Hair'): w=np.clip((1.38-z)/.55,0,1)*np.clip((.05-x)/.35+.4,0,1); x=x-.20*w-.06*w*np.sin(t*11+z*7); y=y+.07*w*np.sin(t*9+z*6+x*4); z=z+.14*w+.04*w*np.sin(t*12+x*9)
                if jm.startswith('Dress_'): w=np.clip((.05-z)/.45,0,1); x=x-.07*w*np.sin(t*13+z*9)-.05*w; y=y+.04*w*np.sin(t*11+x*8)
                if jm.startswith(('Hat','Buckle')): w=np.clip((z-1.45)/.5,0,1); x=x-.10*w*w-.03*w*np.sin(t*10)
            elif jm.startswith('Body_2_copy2'): w=np.clip((-x-.35)/.8,0,1); z=z+.035*w*np.sin(t*17+y*14); y=y+.03*w*np.sin(t*14)
            ku.o.data.vertices.foreach_set('co',(np.stack([x,y,z],1)*KS_).astype(np.float32).ravel()); ku.o.data.update(); ku.ukaz(M)
        svetlo('c1',p+Vector((.3,-2.6,.9)),'#e8d8ff',170,.35); svetlo('c2',p+Vector((-.8,1.1,.7)),'#ff9a50',85,.3)
        jiskry_(t,420,lambda z:tuple(cf(max(.01,(SN*(z/TN)**1.02 if z<TN else SN+(CL2-SN)*((z-TN)/4.15)**1.12)-1.1))+Vector((.15*math.sin(z*61),0,-.05+.16*math.sin(z*97)))),hvC,.008,7,1.2,-.5,0,7.5,(.45,.45,.45))
        # lampa se rozkýve a bliká
        k=(.34*math.exp(-1.15*u)*math.sin(8.2*u) if u>0 else 0); bz=Vector((-3.95,11.1,2.56+DP)); R=Matrix.Translation(bz)@Matrix.Rotation(-k,4,'Y')@Matrix.Rotation(.3*k,4,'Z')@Matrix.Translation(-bz)
        for o,m in LM0: o.matrix_world=R@m
        bl=1 if u<=0 else 1-(.85*(math.sin(u*41)*math.sin(u*17+1)>.05)*(u<1.5))*math.exp(-.25*u)
        for o,e,l in LSV: o.location=R@l; o.data.energy=e*bl
        if 0<u<1.2: jiskry_(t,46,lambda z:(-3.9,10.7,3.7+DP),jiC,.020,9,1.1,-3.2,TN,TN+.12,(1.4,.6,1.6)); svetlo('c3',(-3.8,10.4,3.7+DP),'#ffe0a0',260*math.exp(-u*9),.2)
    klipN('carodejnice',7.8,(0,2048,0,1152),64,f)
    for o,m in LM0: o.matrix_world=m
# ---- Léto: světlušky a bouřka, po blesku na chvíli zhasne
if ch('leto'):
    svl=emise('#d8ff5a',1); SVE=[(o,o.data.energy) for k in ('lampy','zaklad') for o in SK[k] if o.type=='LIGHT']; NEO=[]; TBL=4.6
    for o in SCENA: # žárovky svítí i samy: vlákna a baňky
        for s_ in o.material_slots:
            m=s_.material
            if m and m.use_nodes and not o.name.startswith(('ohe','pole','uhl')):
                for n in m.node_tree.nodes:
                    if n.type=='EMISSION' and (o.matrix_world@(sum((Vector(b) for b in o.bound_box),Vector())/8)).z>1.15: NEO.append((n.inputs[1],n.inputs[1].default_value))
    print('LETO',len(SVE),len(NEO),flush=True); kr_t,_,_=bsdf('brouk',Base_Color=(*lin('#1c1410'),1),Roughness=.4); kri,_,_=bsdf('kridloB',Base_Color=(*lin('#3a3024'),1),Roughness=.3)
    def let_(i,t):
        r=random.Random(i); a,b,c,d,e,g=[r.uniform(-1,1) for _ in range(6)]; w=.55+.25*r.random(); cx=.35+3.7*a; cy=.4+1.9*b; cz=1.25+.95*c; v=us(t,.1+1.6*r.random(),2.4); od=us(t,8.0+.8*r.random(),9.8)
        return Vector((cx+.75*math.sin(w*t+d*6)+.25*math.sin(2.3*w*t+e*5)+(6*(1 if a>0 else -1))*((1-v)+od*od),cy+.55*math.cos(.8*w*t+g*6),max(.12,cz+.40*math.sin(1.2*w*t+e*7)+.12*math.sin(3.7*w*t+a*9))))
    def f(t):
        u=t-TBL; bl=0
        for z,s in ((0,1.),(.13,.45),(.34,1.3),(2.35,.35)): q=u-z; bl+=s*math.exp(-q/.055) if q>0 else 0
        tma=us(u,.36,.42)*(1-us(u,2.7,2.85)*(1 if math.sin(u*47)>-.2 or u>3.25 else 0)); 
        for o,e in SVE: o.data.energy=e*(1-.93*tma)
        for i_,e in NEO: i_.default_value=e*(1-.97*tma)
        svetlo('b1',(-5.4,11.2,3.95),'#a8c4ff',2600*bl,.7); svetlo('b2',(-2.5,-6.5,5.2),'#b0c8ff',900*bl,1.2)
        for i in range(24):
            r=random.Random(i+50); p=let_(i,t); v=let_(i,t+.05)-let_(i,t-.05); bk=max(0,math.sin(t*(1.6+.8*r.random())+6.28*r.random()))**1.5; bk=min(1,bk*(1+.8*tma)+.25*tma); m_=svl; rz=math.atan2(v.y,v.x); M=Matrix.Translation(p)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(-.45,4,'Y')
            koule_M(M,(.012,0,0),(.030,.013,.012),kr_t); mv=1.1*math.sin(t*90+i); [koule_M(M@Matrix.Rotation(s*(1.0+.5*mv),4,'X'),(0,s*.030,.012),(.016,.030,.002),kri) for s in (-1,1)]
            if bk>.02: o=koule_M(M,(-.024,0,-.002),(.021*(.6+.4*bk),.017*(.6+.4*bk),.017*(.6+.4*bk)),svl); mek(o)
            if i<11: svetlo(f'sv{i}',p,'#c8ff50',(1.6+2.6*tma)*bk,.03)
        svl.node_tree.nodes['Emission'].inputs[1].default_value=20
    klipN('leto',10.0,(0,2048,0,1152),64,f)
    for o,e in SVE: o.data.energy=e
# ---- Podzim: vítr přinese listí a s ním ježka
if ch('podzim'):
    JE=Model('jezek',.82,math.pi); bpy.context.view_layer.update(); JK=[]
    for o in JE.ms: q=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',q); m=np.array(JE.N@o.matrix_world); q=q.reshape(-1,3)@m[:3,:3].T+m[:3,3]; me=o.data.copy(); JK.append((Kus(me),q))
    print('JEZEK',np.concatenate([q for _,q in JK]).min(0).round(2),np.concatenate([q for _,q in JK]).max(0).round(2),flush=True); LIM=[bsdf(f'list{i}',Base_Color=(*lin(b),1),Roughness=.55,Subsurface_Weight=.25)[0] for i,b in enumerate(('#d8641c','#c8321a','#e8a42a','#a8501c','#8a2a18','#d8c040'))]
    def list_(M,k,m,oh): # javorový list: laloky v polárních souřadnicích, prohnutý, se stopkou
        n=60; v=[(0,0,0)]
        for i in range(n): a=i/n*2*math.pi; q=abs(math.cos(2.5*(a-math.pi/2)))**.7; r=(.42+.58*q)*(1+.10*math.sin(a*15))*(.72 if math.sin(a)<-.35 else 1)*(1 if abs(a-1.5*math.pi)>.25 else .35); x,y=.5*r*math.cos(a),.5*r*math.sin(a); v.append((x,y,oh*(x*x*1.1+y*y*.5)+.03*math.sin(a*5)))
        o=plocha_([Vector(q)*k for q in v],[(0,1+i,1+(i+1)%n) for i in range(n)],m,True); o.matrix_world=M; st=plocha_([(-.012*k,-.15*k,0),(.012*k,-.15*k,0),(.008*k,-.62*k,.06*k),(-.008*k,-.62*k,.06*k)],[(0,1,2,3)],m); st.matrix_world=M
    jf,JL,JH,JD=catmull([(-8,-1.35,0),(-5.6,-1.35,0),(-3.4,-1.45,0),(-1.4,-1.6,0),(.2,-1.75,0),(1.05,-1.8,0),(2.4,-1.7,0),(4.4,-1.6,0),(8,-1.5,0)]); SJ_=JD[4*60+30]
    def drj(t): return 1.4+1.72*t if t<TJ-.5 else (SJ_-1.72*max(0,TJ-t)**2/(2*.5) if t<TJ else SJ_ if t<TJ+1.5 else SJ_+(2.0*(t-TJ-1.5)**2/(2*.5) if t<TJ+2.0 else 2.0*(t-TJ-1.75)))
    TJ=(SJ_-1.4+1.72*.25)/1.72
    def f(t):
        s=drj(t); p=jf(s); v=jf(s+.1)-jf(max(0,s-.1)); rz=math.atan2(v.y,v.x)+math.pi/2; ds=(drj(t+.02)-drj(t-.02))/.04; j=min(1,abs(ds)/1.2); F=s/.30*2*math.pi; st=us(t,TJ-.1,TJ+.3)*(1-us(t,TJ+1.2,TJ+1.5)); cich=st*math.sin(t*19)
        M=T(p.x,p.y,.012*abs(math.sin(F))*j,rz-.55*st+.05*math.sin(F)*j,0,.045*math.sin(F)*j)
        for ku,q in JK:
            q=q.copy(); x,y,z=q[:,0],q[:,1],q[:,2]; w=np.clip((-y-.18)/.34,0,1); w=w*w*(3-2*w)*np.clip((z-.10)/.2,0,1) # hlava: čenich nahoru a dolů, čenichá
            a=(.20*st+.05*math.sin(F*.5)*j+.035*cich)*w; zc,yc=.42,-.18; c_,s_=np.cos(a),np.sin(a); dy,dz=y-yc,z-zc; y=np.where(w>0,yc+dy*c_-dz*(-s_)*-1*0+dz*s_,y); z=np.where(w>0,zc+dz*c_-dy*s_,z); b_=.22*math.sin(t*2.6)*st*w; x=x+b_*(-(y-yc))
            fo=np.clip((.13-z)/.10,0,1)*np.clip((-y-.02)/.08,0,1); sg=np.sign(x); fa=F+np.where(x>0,0,math.pi); y=y-.055*np.sin(fa)*fo*j; z=z+.045*np.maximum(0,np.cos(fa))*fo*j # tlapky
            x=x*(1+.02*math.sin(F*2)*j); ku.o.data.vertices.foreach_set('co',np.stack([x,y,z],1).astype(np.float32).ravel()); ku.o.data.update(); ku.ukaz(M)
        for i in range(58): # listí: poryv ho žene zleva doprava, část dosedne a zase odletí
            r=random.Random(i); z0=-.6+7.6*r.random(); a,b,c,d,e=[r.uniform(-1,1) for _ in range(5)]; k=.17+.12*r.random(); s=t-z0; vx=2.3+1.3*r.random(); xs=-6.6; y0=-1.9+4.8*r.random() if i%3 else -2.2+.9*r.random(); 
            if s<=0: continue
            sed=i%4==0; ts=(1.2+5.2*r.random())/vx if sed else 99; z1=.7+3.2*r.random(); odl=max(0,t-(8.1+.8*r.random())); q=min(s,ts); x=xs+vx*q+.35*math.sin(2.1*q+a*3); y=y0+.35*math.sin(1.7*q+b*3); h=z1*(1-min(1,q/ts)**1.6)+(.35*math.sin(2.9*q+c*3)*(1-min(1,q/ts)) if sed else .45*math.sin(2.2*q+c*3)-.10*q); le=1-us(s,ts-.35,ts+.05) if sed else 1
            if sed and s>ts and odl>0: x+=2.2*odl**1.6; h+=.75*odl**1.4; le=min(1,odl*3)
            h=max(.018,h)
            if x>7.5: continue
            if sed and le<.5 and -3.95<x<-2.0 and .7<y<2.4: h+=.62
            R=Matrix.Rotation(a*3+e*1.3*q+.9*odl,4,'Z')@Matrix.Rotation(le*(1.1*math.sin(3.3*s+b*4)+.5*c),4,'X')@Matrix.Rotation(le*(1.4*math.sin(2.6*s+d*4)),4,'Y'); list_(Matrix.Translation((x,y,h))@R,k,LIM[i%6],.55+.3*c)
        if t>1: list_(M@T(.05,.22,.80,.7,-.25,.15),.27,LIM[0],.5) # jeden si veze na bodlinách
        svetlo('j1',(p.x-.6,p.y-2.4,2.6),'#ffe2bc',190,.4); svetlo('j2',(p.x+.5,p.y+1.2,1.7),'#ff9a50',80,.3); svetlo('j3',(-1.5,-3.5,3.4),'#ffdcb0',120*us(t,0,1)*(1-us(t,9,10)),.8)
    klipN('podzim',10.0,(0,2048,0,1152),62,f)
# ---- Halloween: dýně se dokutálí, rozsvítí a mrkne
if ch('halloween'):
    DY=Model('dyne',1.72,-math.pi/2); XD,YD=3.55,-.75; bpy.context.view_layer.update(); EMI=[(b.inputs['Emission Strength']) for o in DY.ms for s in o.material_slots if s.material.name.startswith('Emis') for b in s.material.node_tree.nodes if b.type=='BSDF_PRINCIPLED']; EMC=[b for o in DY.ms for s in o.material_slots if s.material.name.startswith('Emis') for b in s.material.node_tree.nodes if b.type=='BSDF_PRINCIPLED']
    for b in EMC: b.inputs['Emission Color'].default_value=(*lin('#ff9a2a'),1); [b.id_data.links.remove(l) for l in list(b.inputs['Emission Color'].links)]
    P_=[]; 
    for o in DY.ms: q=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',q); m=np.array(DY.N@o.matrix_world); P_.append((o,q.reshape(-1,3)@m[:3,:3].T+m[:3,3],np.array((DY.N@o.matrix_world).inverted())))
    em=next(q for o,q,_ in P_ if o.name.startswith('Object_8')); print('DYNE',np.concatenate([q for _,q,_ in P_]).min(0).round(2),np.concatenate([q for _,q,_ in P_]).max(0).round(2),'emis',em.min(0).round(2),em.max(0).round(2),flush=True)
    TEL=next(q for o,q,_ in P_ if o.name.startswith('Object_4')); CD_=(TEL.min(0)+TEL.max(0))/2; koz,koN=obl_mat('zarD','#ff9a30',1.2); netM=[Model('bat',.62,math.pi/2,'flapping',10,osa=1) for _ in range(3)]
    def f(t):
        u=us(t,0,1.35); x=XD+3.6*(1-u)**1.0+4.2*us(t,8.4,9.7)**1.4; val=(x-XD)/.80; pr=t-1.35; dop=.10*math.exp(-3.2*pr)*math.sin(10*pr) if pr>0 else 0; sm_=us(t,5.6,5.9)*(1-us(t,7.4,7.8)); zv=us(t,2.0,2.15)*(.35+.65*us(t,2.3,2.9)); zap=1 if t>2.95 else (1 if math.sin(t*39)*math.sin(t*23)>-.1 else .15); zh=us(t,8.2,8.7); s_=zv*zap*(1-zh)*(1+.10*math.sin(t*19)+.07*math.sin(t*31+1)); mrk=us(t,4.2,4.36)*(1-us(t,4.72,4.92)); sq=.045*sm_*math.sin(t*2*math.pi*3.1)
        M=T(x,YD,.03*sm_*abs(math.sin(t*math.pi*3.1)),-.30+.10*math.sin(t*1.1)*zv+.18*mrk)@Matrix.Translation((0,0,.70))@Matrix.Rotation(val+dop+.10*mrk+.05*sm_*math.sin(t*9.7),4,'Y')@Matrix.Translation((0,0,-.70))
        # výraz: levé oko se přivře (víčko z okolní slupky), úsměv se roztáhne
        for o,q,inv in P_:
            q=q.copy(); x_,y_,z_=q[:,0],q[:,1],q[:,2]; ob=np.exp(-(((x_-OKO[0])/.27)**2+((z_-OKO[2])/.21)**2)**2)*(y_<CD_[1]); z_=z_+(OKO[2]-.045-z_)*.93*ob*mrk; us__=np.exp(-((z_-UST[2])/.18)**2)*(y_<CD_[1]); z_=z_+.09*np.abs(x_-UST[0])**1.2*us__*(sm_+.5*mrk); z_=z_*(1+sq); k=1-.5*sq; x_=CD_[0]+(x_-CD_[0])*k; y_=CD_[1]+(y_-CD_[1])*k
            q=np.stack([x_,y_,z_],1); q=q@inv[:3,:3].T+inv[:3,3]; o.data.vertices.foreach_set('co',q.astype(np.float32).ravel()); o.data.update()
        DY.ukaz(M)
        for e in EMI: e.default_value=9*s_
        c=M@Vector((CD_[0],CD_[1],.62)); svetlo('d1',c,'#ff9a30',95*s_,.10); svetlo('d2',M@Vector((0,-1.35,.62)),'#ff8a2a',34*s_,.25); koN(.5,t*.5); oblak(M@Vector((0,-.95,.62)),1.5,koz,.42*max(0,min(1,s_)))
        jz=us(t,0,.8)*(1-us(t,8.8,9.6)); svetlo('d3',(x-1.2,YD-2.5,2.7),'#c8b8ff',95*jz*(1-.45*zv),.4); svetlo('d4',(x+.9,YD+1.3,2.1),'#ff9a50',110*jz,.3)
        for i,m in enumerate(netM): # z rozsvícené dýně vyletí tři netopýři
            s=t-2.9-.28*i
            if 0<s<3.2: pth=lambda s:Vector((XD-.1+.55*math.sin(s*2.2+i*2.1)*min(1,s*1.5)-(1.9-1.7*i)*.55*s**1.3,YD+.2+1.35*s,1.55+1.05*s+.20*math.sin(s*5+i))); a,b=pth(s),pth(s+.05); v=b-a; m.poza('flapping',1+(t*62+i*17)%53); svetlo(f'dn{i}',a+Vector((-.3,-1.0,.5)),'#ffb060',26*min(1,s),.2); m.ukaz(Matrix.Translation(a)@Matrix.Rotation(math.atan2(v.y,v.x)+math.pi/2,4,'Z')@Matrix.Rotation(.9,4,'X')@Matrix.Scale(min(1,.2+s*2),4))
    OKO=(em[em[:,0]<(em[:,0].min()+em[:,0].max())/2]); OKO=OKO[OKO[:,2]>(em[:,2].min()+em[:,2].max())/2]; OKO=(OKO.min(0)+OKO.max(0))/2 if len(OKO) else np.array([-.25,-.7,.85]); UST=np.array([0,0,em[:,2].min()+.28*(em[:,2].max()-em[:,2].min())]); print('OKO',OKO,UST,flush=True)
    klipN('halloween',9.8,(700,2048,0,1152),74,f)
