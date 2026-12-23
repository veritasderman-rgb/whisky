# ---- anděl přiletí obloukem kolem lahve, přistane a rozplyne se ve světlo a peří
if ch('andel2'):
    import kostra as KO; AN=Model('andel',2.75,0); me=AN.ms[0].data; CO=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',CO); VH=np.load(os.path.join(K0,'modely','andel_vahy.npz')); uA,inA=np.unique(np.round(CO.reshape(-1,3),4),axis=0,return_inverse=True); inA=inA.ravel(); assert len(uA)==len(VH['u']) and np.abs(uA-VH['u']).max()<1e-3,'andel: jiny model'; WA=VH['W'].astype(np.float32)/255; WA/=WA.sum(1,keepdims=True); LA=VH['lab'][inA]; PR=VH['pryc'][inA]; KN=np.nonzero(np.isin(VH['lab'],[KO.IX['chodP'],KO.IX['chodL']]))[0]
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[q for q in bm.faces if PR[q.verts[0].index] or any(KO.ZAKAZ[LA[q.verts[i].index],LA[q.verts[i-1].index]] for i in range(len(q.verts)))],context='FACES_ONLY'); bm.to_mesh(me); bm.free(); assert len(me.vertices)==len(inA)
    roA=rozpust(AN,'#ffdf9a',8,5); aur,aurN=zarivy('aura','#ffd08a',koule_=True); per=emise('#ffe6b8',10); pir,_,_=bsdf('pirko',Base_Color=(*lin('#efe6d4'),1),Roughness=.7,Emission_Color=(*lin('#ffdca0'),1),Emission_Strength=.22); svA,svAN=zarivy('paprA','#ffe2b0',.6,2)
    def mava(t,zem):
        q=KO.tvar(uA,WA,t); q[:,2]-=q[KN,2].min()*zem; me.vertices.foreach_set('co',q[inA].ravel()); me.update()
    CA_=[(-.8,-11.5,10.5,4.9),(0,-8.4,8.6,3.9),(1.1,-3.7,5.6,2.3),(2.0,-.2,3.9,1.75),(2.8,3.0,3.0,1.7),(3.5,4.35,1.2,1.35),(4.3,3.35,-.40,.06),(5.2,3.3,-.42,.05)]
    def drA(t):
        t=max(0,min(4.3,t)); i=next(k for k in range(1,len(CA_)-2) if t<=CA_[k+1][0]); w=(t-CA_[i][0])/(CA_[i+1][0]-CA_[i][0]); P=lambda k:Vector(CA_[k][1:]); a,b,c,d=P(i-1),P(i),P(i+1),P(i+2); return .5*((2*b)+(c-a)*w+(2*a-5*b+4*c-d)*w*w+(3*b-a-3*c+d)*w**3)
    def pero(M_,m):
        n=9; v=[]
        for j in range(n): # brko, prohnutý prapor a nesouměrný okraj
            q=j/(n-1); y=q-.5; z=.16*(q-.5)**2*2.4; sh=math.sin(math.pi*min(1,q*1.04+.02))**.7; v+=[(-.075*sh-.006,y-.06*sh,z+.030*sh),(.02*math.sin(q*3),y,z),(.115*sh+.006,y-.05*sh,z+.045*sh)]
        o=plocha_(v,[(3*j+k,3*j+k+1,3*j+k+4,3*j+k+3) for j in range(n-1) for k in (0,1)],m,True); o.matrix_world=M_; mek(o)
    def f(t):
        p=drA(t); q=drA(t+.06); v=(q-p) if t<4.2 else Vector((-.2,-1,0)); q2=drA(t+.4)-drA(t+.34) if t<3.9 else v; pr=us(t,3.15,4.25); r0=math.atan2(v.y,v.x)+math.pi/2; r1=-.20+.05*math.sin(t*.9); d=(r1-r0+math.pi)%(2*math.pi)-math.pi; rz=r0+d*pr
        nk=1.02*(1-us(t,2.5,3.5))-.42*(us(t,3.1,3.6)-us(t,3.9,4.5)); zt=math.atan2(q2.y,q2.x)-math.atan2(v.y,v.x); zt=(zt+math.pi)%(2*math.pi)-math.pi; ban=max(-.7,min(.7,1.6*zt))*(1-pr)
        mava(t,us(t,3.95,4.3)); kon=us(t,6.5,8.0); roA(kon)
        M=Matrix.Translation(p)@Matrix.Rotation(rz,4,'Z')@Matrix.Translation((0,0,1.3))@Matrix.Rotation(nk,4,'X')@Matrix.Rotation(ban,4,'Y')@Matrix.Translation((0,0,-1.3))
        if kon<1: AN.ukaz(M)
        s_=us(t,0,.8)*(1-us(t,7.4,8.8)); x,y,z=p; zab=us(t,6.3,6.9)-us(t,7.2,8.4); st=us(t,3.9,4.6)
        st=us(t,3.9,4.6); svetlo('a1',(x,y+.7,z+1.9),'#ffcf85',100*s_+130*zab,.35); svetlo('a2',(x-1.0,y-1.6,z+2.0),'#ffe0b4',210*s_*(1-.45*st),.4); svetlo('a5',(x+1.3,y-2.2,z+1.2),'#ffe6c8',45*s_,.5); svetlo('a3',(x,y-.2,.12),'#ffc878',30*st*s_,.2)
        aurN((.20+.24*st+.7*zab)*s_); mek(koule((x,y+.75,z+1.6),(1.75,.9,1.7),aur)); svAN((.14*st+.5*zab)*s_,t*.3,-t*.2); valec_(svA,(x,y+.3,.01),1.3,.45,6) if st>.01 else None
        u=(t-4.12)/.6
        if 0<u<1: svetlo('a6',(x,y-.4,.3),'#ffd890',90*(1-u)**2,.2)
        jiskry_(t,130,lambda s:tuple(drA(s)+Vector((.8*math.sin(s*47),.5*math.sin(s*91),1.2+.6*math.sin(s*133)))),per,.010,7,1.4,-.35,.1,4.2,(.3,.25,.2)); jiskry_(t,26,lambda s:(x+1.2*math.sin(s*31),y+.5*math.sin(s*57),z+1.3+1.1*math.sin(s*83)),per,.011,8,2.0,-.25,4.4,6.6,(.25,.2,.1)); jiskry_(t,90,lambda s:(x+.9*math.sin(s*50),y+.3*math.cos(s*37),.2+2.4*((s*9.7)%1)),per,.013,9,1.7,.45,6.5,8.0,(.5,.4,.9))
        rn=random.Random(12)
        for i in range(34): # peří
            t0=6.55+1.3*rn.random() if i>9 else 3.75+.6*rn.random(); a,b,c,d_=[rn.uniform(-1,1) for _ in range(4)]; w=t-t0; zv=1.9 if i>9 else 2.3
            if 0<w<zv: k=min(1,w*5)*(1-us(w,zv-.6,zv)); h=(.9+1.3*abs(d_))+(.55*w if i>9 else .25*w-.30*w*w); pero(Matrix.Translation((x+(1.1*a)+a*.45*w+.12*math.sin(w*3+i),y-.35+.5*b,max(.05,h)))@Matrix.Rotation(a*3+w*1.7*b,4,'Z')@Matrix.Rotation(1.0+.6*math.sin(w*2.6+i),4,'X')@Matrix.Rotation(w*1.3*c,4,'Y')@Matrix.Scale(.27*k+.0001,4),pir)
    klipN('andel2',8.8,(0,2048,0,1152),62,f)
# ---- lektvar: whisky ve sklence se rozzáří a vře, mlhu dopočítá kour/lektvar.py
if ch('lektvar'):
    lekM,tL,bL=bsdf('lekM',Base_Color=(*lin('#b8660f'),1),Roughness=.05,Transmission_Weight=.55,IOR=1.34); bub=emise('#e8ffe0',4); GX,GY=1.95,-.35
    def f(t):
        g1[1].hide_render=True; a=us(t,.4,1.5)*(1-us(t,6.4,7.8)); fi=us(t,3.3,4.6); ze,vi,am=[np.array(lin(q)) for q in ('#22ff66','#a23cff','#c8751a')]; b=ze*(1-fi)+vi*fi; pu=1+.22*math.sin(t*5.1)+.12*math.sin(t*8.7)
        bL.inputs['Base Color'].default_value=(*(am*(1-a)+b*a),1); bL.inputs['Emission Color'].default_value=(*b,1); bL.inputs['Emission Strength'].default_value=1.5*a*pu
        hl=.66+.02*a*math.sin(t*3); K_,_=kapalina_(GV,Matrix.Translation((GX,GY,0)),rovina=hl,sklon=(.05*a*math.sin(t*9.1),.05*a*math.cos(t*7.7)),mt_=lekM,jm='lek'); mek(K_); h='#%02x%02x%02x'%tuple(int(255*min(1,max(0,c))**(1/2.2)) for c in b/max(b)); bub.node_tree.nodes['Emission'].inputs[0].default_value=(*(.5*b+.35),1)
        svetlo('l1',(GX,GY,.62),h,34*a*pu,.18); svetlo('l2',(GX,GY-.5,1.35),h,16*a*pu,.2); svetlo('l3',(GX,GY-.1,.16),h,10*a*pu,.1)
        rn=random.Random(4)
        for i in range(46):
            ph=rn.random(); sp=rn.uniform(.8,1.7); an=rn.uniform(0,6.28); rr=rn.random()**.5; s=(t*sp+ph)%1; z=.36+(hl-.36)*s; R=np.interp(z,[.33,.42,.53,.63,.7],[.17,.26,.305,.31,.30])*.88
            if a>.05: mek(koule((GX+rr*R*math.cos(an+s),GY+rr*R*math.sin(an+s),z),(.008+.013*s)*a,bub))
        jiskry_(t,40,lambda q:(GX+.15*math.sin(q*50),GY,1.05),bub,.012,31,1.3,-.6,1.2,6.2,(.35,.35,1.5))
    klipN('lektvar',8.4,(1000,2048,300,1152),85,f); g1[1].hide_render=False
# ---- nadsvětelný skok: pozadí z nastroje/lahve/hvezdy.py svítí jako plátno za stolem a odráží se ve skle
if ch('skok'):
    hv=bpy.data.materials.new('hv'); hv.use_nodes=True; t_=hv.node_tree; t_.nodes.clear(); ou=t_.nodes.new('ShaderNodeOutputMaterial'); im=t_.nodes.new('ShaderNodeTexImage'); im.interpolation='Cubic'; e_=t_.nodes.new('ShaderNodeEmission'); tr=t_.nodes.new('ShaderNodeBsdfTransparent'); mx=t_.nodes.new('ShaderNodeMixShader'); uv=t_.nodes.new('ShaderNodeTexCoord'); t_.links.new(uv.outputs['UV'],im.inputs[0]); t_.links.new(im.outputs[0],e_.inputs[0]); t_.links.new(tr.outputs[0],mx.inputs[1]); t_.links.new(e_.outputs[0],mx.inputs[2]); t_.links.new(mx.outputs[0],ou.inputs[0])
    pm=bpy.data.meshes.new('platno'); pm.from_pydata([(.35+(x-.35)*.888,2.5,2.35+(z-2.35)*.888) for x,z in ((-6.25,-1.2),(6.95,-1.2),(6.95,6.2),(-6.25,6.2))],[],[(0,1,2,3)]); u_=pm.uv_layers.new(); [setattr(u_.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; PLA=bpy.data.objects.new('platno',pm); col.objects.link(PLA); pm.materials.append(hv); PEV.append(PLA)
    def f(t):
        i=int(round(t*FPS)); cesta_=os.path.join(K0,'hvezdy',f'{i:04d}.jpg'); st=im.image; im.image=bpy.data.images.load(cesta_); im.image.colorspace_settings.name='sRGB'
        if st: bpy.data.images.remove(st)
        mx.inputs[0].default_value=us(t,.1,1.3)*(1-us(t,7.4,8.5)); tu=us(t,3.3,3.6)-us(t,5.5,5.9); bl=math.exp(-((t-3.42)/.09)**2)+math.exp(-((t-5.62)/.10)**2); e_.inputs[1].default_value=2.1+1.5*tu+5*bl
        svetlo('k1',(.45,2.1,3.0),'#6fb0ff',150*tu*(1+.15*math.sin(t*37))+500*bl,.8)
    klipN('skok',8.6,(0,2048,0,1152),60,f)
