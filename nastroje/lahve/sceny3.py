# ---- trpaslík se sekerou a kladivem (model Dwarf Warrior); síť '0' je tělo, jen má vadný tvarový klíč
def prenorm(s,vyska,pred=0):
    """znovu spočítá normalizaci modelu z právě nastavené pózy"""
    s.E.matrix_world=Matrix(); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in s.ms: e=o.evaluated_get(dg); m=np.array(e.matrix_world); q=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',q); P.append(q.reshape(-1,3)@m[:3,:3].T+m[:3,3])
    P=np.concatenate(P); lo_,hi=P.min(0),P.max(0); k=vyska/(hi-lo_)[2]; s.k=k; return Matrix.Rotation(pred,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation((0,0,-lo_[2]))
if ch('trpaslik'):
    TR=Model('trpaslik',1.2,0,'walk',0); TV=1.2
    for o in TR.ms:
        if o.data.shape_keys:
            o.data.shape_keys.animation_data_clear()
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value=0
    TR.poza('walk',0); TR.N=prenorm(TR,TV); KROKU=9.52*TR.k # posun došlapující nohy na jeden snímek chůze
    ARt=next(o for o in TR.ob if o.type=='ARMATURE'); print('TRPASLIK',[ARt.pose.bones[n].parent.name for n in ('MCH_Handel.L_069','Handel.L_070')],TR.k,KROKU*31,flush=True)
    BODY=[(-5.0,-1.25),(-3.6,-1.28),(-2.0,-1.40),(-.6,-1.48),(.8,-1.55),(1.75,-1.40),(2.42,-1.15),(2.78,-1.38),(3.05,-1.70),(3.8,-1.82),(5.0,-1.7),(6.0,-1.6)]
    def cr_(i,w):
        P=lambda k:Vector((*BODY[max(0,min(len(BODY)-1,k))],0)); a,b,c,d=P(i-1),P(i),P(i+1),P(i+2); return .5*((2*b)+(c-a)*w+(2*a-5*b+4*c-d)*w*w+(3*b-a-3*c+d)*w**3)
    HU=[cr_(i,j/60) for i in range(len(BODY)-1) for j in range(60)]+[Vector((*BODY[-1],0))]; DE_=[0]
    for a,b in zip(HU,HU[1:]): DE_.append(DE_[-1]+(b-a).length)
    def bodT(s): s=max(0,min(DE_[-1]-1e-4,s)); return Vector([float(np.interp(s,DE_,[p[k] for p in HU])) for k in range(3)])
    SST=DE_[7*60+4]; V_=1.42; T1=(SST-.45)/V_+.30; T2=T1+1.95 # zastaví se mezi sklenkou a pravým krajem
    def draha(t):
        d=.6 # plynulé zpomalení a rozchod
        if t<T1-d: return SST-V_*(T1-t)+V_*d/2
        if t<T1: u=(T1-t)/d; return SST-V_*d*u*u/2
        if t<T2: return SST
        if t<T2+d: u=(t-T2)/d; return SST+V_*d*u*u/2
        return SST+V_*(t-T2)-V_*d/2
    def kost_(n,x=0,y=0,z=0):
        """přidá natočení kosti v souřadnicích postavy (x doprava, y dozadu, z nahoru)"""
        b=ARt.pose.bones[n]; bpy.context.view_layer.update(); R=ARt.matrix_world.to_3x3().normalized(); q=(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(y,3,'Y')@Matrix.Rotation(x,3,'X')); q=R.inverted()@q@R; M=b.matrix.copy(); p=M.translation.copy(); M=(q@M.to_3x3()).to_4x4(); M.translation=p; b.matrix=M
    def f(t):
        s=draha(t); p=bodT(s); v=bodT(s+.10)-bodT(s-.10); rz=math.atan2(v.y,v.x)+math.pi/2; st=us(t,T1-.15,T1+.45)-us(t,T2-.35,T2+.15); TR.E.matrix_world=Matrix(); TR.poza('walk',((s-SST)/KROKU)%31)
        if st>.001: # nadechne se, kouká na sklenku a pozdraví sekerou
            dy=math.sin((t-T1)*3.6); zd=us(t,T1+.35,T1+.85)-us(t,T2-.60,T2-.10); RUK=[(ARt.pose.bones[a],ARt.pose.bones[b]) for a,b in (('Hand.L_022','MCH_Handel.L_069'),('Hand.R_043','MCH_Handel.R_071'))]; bpy.context.view_layer.update(); st_=[(a.matrix.copy(),b.matrix.copy()) for a,b in RUK]
            kost_('Spine1_03',(-.10+.022*dy)*st,0,-.22*st); kost_('Head_06',-.20*st-.03*dy*st,0,(-.30-.35*(1-zd))*st); kost_('Arm.L_020',-1.0*zd*st,0,0); kost_('ForeArm.L_021',-.45*zd*st,0,0); bpy.context.view_layer.update()
            for (a,b),(a0,b0) in zip(RUK,st_): b.matrix=a.matrix@a0.inverted()@b0 # zbraně drží v dlaních
        TR.ukaz(T(p.x,p.y,0,rz))
        svetlo('tk',(p.x-.8,p.y-1.9,1.75),'#ffd6a4',185,.35); svetlo('tr',(p.x+.75,p.y+1.0,1.55),'#ff8f40',140,.3); svetlo('tl',(p.x-.9,p.y+.9,1.5),'#ffa050',60,.3)
    if O2.get('hlina'): exec(open('/tmp/ag4/hlina.py').read())
    else: klipN('trpaslik',9.4,(0,2048,520,1152),75,f)
# ---- lochneska vykoukne z whisky (model Pistosaur Animated); krk se ohýbá podél křivky, spodek se odřízne ve dně sklenky
if ch('lochneska2'):
    LO=Model('lochneska',1,0,'SwimmingBiting',1); XL,YL=-.75,-.55; KL=.76; HL0=-2.55; ZAD=-.62
    bpy.context.view_layer.update(); dg_=bpy.context.evaluated_depsgraph_get(); DIL=[]
    for o in LO.ms:
        e=o.evaluated_get(dg_); me=bpy.data.meshes.new_from_object(e); m=np.array(e.matrix_world); q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',q); q=q.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        g={v.index:v.name for v in o.vertex_groups}; w=np.array([sum(x.weight for x in v.groups if g.get(x.group,'').startswith(('joint27','joint28'))) for v in o.data.vertices]) if g else np.full(len(q),1. if o.name.startswith('polySurface50') else 0.)
        if o.name.startswith('Object_9'): w=np.full(len(q),.8)
        me.transform(Matrix()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); DIL.append((o.name,me,q,w))
    TELO=next(q for n,_,q,_ in DIL if n.startswith('Object_7')); okoM,_,_=bsdf('okoL',Base_Color=(*lin('#140b05'),1),Roughness=.04,Coat_Weight=1.,Coat_Roughness=.02); duhM,_,_=bsdf('duhL',Base_Color=(*lin('#d98a1c'),1),Roughness=.12,Coat_Weight=1.)
    for s_ in (-1,1): # vlastní oko má model jen jako tečku před bílou skvrnou, z dálky by vypadala slepá
        y,z=-2.675,.045; j=np.hypot(TELO[:,1]-y,TELO[:,2]-z)+9*(TELO[:,0]*s_<0); x=np.abs(TELO[(j<.045),0]).max(); print('OKO',x,(j<.045).sum(),flush=True)
        for r_,dx,mm in ((.047,-.020,duhM),(.036,-.002,okoM)):
            b_=bmesh.new(); bmesh.ops.create_uvsphere(b_,u_segments=24,v_segments=16,radius=r_); me=bpy.data.meshes.new('oko'); b_.to_mesh(me); b_.free(); me.materials.append(mm); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',q); DIL.append(('oko',me,q.reshape(-1,3)*np.array([.8,1.15,1.])+np.array([s_*(x+dx),y-.012*(r_<.04),z]),np.zeros(len(q)//3)))
    for m in {x.material for o in LO.ms for x in o.material_slots if x.material}:
        t_=m.node_tree; b=next(n for n in t_.nodes if n.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']
        if m.name.startswith('blinn4') and i.is_linked: # mokrá kůže, o něco světlejší než hlubina
            z=i.links[0].from_socket; h=t_.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=.45; h.inputs['Saturation'].default_value=.9; h.inputs['Value'].default_value=.62; ga=t_.nodes.new('ShaderNodeGamma'); ga.inputs[1].default_value=.55; t_.links.new(z,ga.inputs[0]); t_.links.new(ga.outputs[0],h.inputs['Color']); t_.links.new(h.outputs[0],i); b.inputs['Roughness'].default_value=.34; b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.12
    NS=80; SS=np.linspace(0,1,NS+1); DEL=(ZAD-HL0)*KL # od kořene krku (0) k hlavě (1)
    def krivka(t):
        v=us(t,.35,1.5)-us(t,5.5,6.6); oh=us(t,1.05,2.1)-us(t,5.0,5.8); tl=.10*math.sin(t*1.7)*oh
        hl=.75*(us(t,2.0,2.5)-us(t,3.0,3.5))-.55*(us(t,3.5,4.1)-us(t,4.7,5.2)) # rozhlédne se
        th=oh*(-.30*np.sin(np.pi*np.clip(SS/.62,0,1))+(1.62-.25*tl)*np.clip((SS-.52)/.48,0,1)**1.5)+tl*.5*SS; ph=(-1.05+.25*math.sin(t*.8))+hl*np.clip((SS-.25)/.75,0,1)**1.4
        d=np.stack([np.cos(ph),np.sin(ph),0*ph],1); up=np.array([0,0,1.]); T_=np.cos(th)[:,None]*up+np.sin(th)[:,None]*d; D_=-np.cos(th)[:,None]*d+np.sin(th)[:,None]*up; L_=np.cross(D_,T_); P=np.zeros((NS+1,3)); P[1:]=np.cumsum((T_[1:]+T_[:-1])/2*DEL/NS,0); z0=.10-(DEL+.62*KL)*(1-v)+.015*math.sin(t*2.3)*v
        return P+np.array([XL+.02,YL+.05,z0]),T_,D_,L_,v
    def f(t):
        P,T_,D_,L_,v=krivka(t); us_=.42*max(0,us(t,2.55,2.75)-us(t,3.0,3.3))+.30*max(0,us(t,4.15,4.3)-us(t,4.45,4.7))
        for jm_,me0,q,w in DIL:
            q=q.copy(); a=-us_*w; y,z=q[:,1]+2.60,q[:,2]-.0; c,s_=np.cos(a),np.sin(a); q[:,1]=c*y+s_*z-2.60; q[:,2]=-s_*y+c*z # čelist
            u=(ZAD-q[:,1])/(ZAD-HL0); k_=np.clip(u,0,1)*NS; i=np.minimum(k_.astype(int),NS-1); r=(k_-i)[:,None]; mi=lambda A:A[i]*(1-r)+A[i+1]*r
            zc=np.interp(q[:,1],[-2.55,-2.0,-1.5,-1.1,-.6],[.03,.04,.06,.09,.14]); t1=mi(T_); X=mi(P)+t1*((u-np.clip(u,0,1))*(ZAD-HL0)*KL)[:,None]+mi(D_)*((q[:,2]-zc)*KL)[:,None]+mi(L_)*(q[:,0]*KL)[:,None]
            r2=X[:,:2]-np.array([XL,YL]); rr=np.hypot(r2[:,0],r2[:,1]); uv=(X[:,2]<.90); X[uv,:2]=np.array([XL,YL])+r2[uv]*np.minimum(1,.30/np.maximum(rr[uv],1e-6))[:,None]
            if X[:,2].max()<.17: continue
            me=me0.copy(); me.vertices.foreach_set('co',X.astype(np.float32).ravel()); b_=bmesh.new(); b_.from_mesh(me); g_=bmesh.ops.bisect_plane(b_,geom=b_.verts[:]+b_.edges[:]+b_.faces[:],plane_co=(0,0,.168),plane_no=(0,0,1),clear_inner=True); ed_=[k for k in g_['geom_cut'] if isinstance(k,bmesh.types.BMEdge)]
            if ed_ and jm_.startswith('Object_7'): bmesh.ops.holes_fill(b_,edges=ed_,sides=0)
            b_.to_mesh(me); b_.free(); o=bpy.data.objects.new('nes2',me); col.objects.link(o); TMP.append(o)
        TU[1].hide_render=True; kapalina_(TVF,Matrix.Translation((XL,YL,0)),rovina=.346+.028*v,sklon=(.10*pruz(t-.8,2.0,1.7)-.10*pruz(t-6.1,2.0,1.8),.04*pruz(t-.85,1.7,1.6)+.02*math.sin(t*2.3)*v),mt_=WHT)
        h=P[-1]; svetlo('l1',(XL-.9,YL-1.7,1.9),'#ffd9a8',60*us(t,0,.5)*(1-us(t,6.4,6.9)),.3); svetlo('l2',(XL+.75,YL+.8,1.5),'#ff9440',50*us(t,0,.5)*(1-us(t,6.4,6.9)),.25)
        for zac_ in (.75,6.05):
            rn=random.Random(int(zac_*100))
            for i in range(11):
                q_=t-zac_-rn.uniform(0,.25); a=rn.uniform(0,6.28); vz=rn.uniform(1.6,3.0); hz=.36+vz*q_-7*q_*q_
                if 0<q_ and hz>.35: rr=.10+.22*q_*rn.uniform(.3,1); koule((XL+rr*math.cos(a),YL+rr*math.sin(a),hz),.016,PRA)
    if O2.get('hlina'): exec(open('/tmp/ag4/hlina2.py').read())
    else: klipN('lochneska2',7,(500,1040,400,1120),100,f)
    TU[1].hide_render=False
