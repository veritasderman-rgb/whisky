# ---- teleport: kosmonaut (model LasquetiSpice)
if ch('teleport'):
    KOS=Model('kosmonaut',1.55,0,'idle',0); roz=rozpust(KOS); slo,sloN=zarivy('sloupT','#8fc8ff',.8,3.2); jad,jadN=zarivy('jadroT','#d8f0ff'); krT=emise('#a8dcff',9); jisT=emise('#cfeaff',14)
    def f(t):
        x,y=3.35,-.75; a1=us(t,.1,.8)-us(t,1.9,2.8); a2=us(t,5.9,6.5)-us(t,7.2,7.9); s_=max(a1,a2); bl=1+.10*math.sin(t*37)+.07*math.sin(t*61); vz=1-us(t,.9,2.0) if t<4 else us(t,6.3,7.2)
        if vz<1:
            roz(vz); w=us(t,2.6,3.0)-us(t,5.1,5.6); KOS.poza('idle',KOS.smycka('idle',t),'wave',KOS.smycka('wave',t-2.6,24),w); KOS.ukaz(T(x,y,0,-.18))
        if s_>.01:
            slN=s_*bl; sloN(3.2*slN,t*.8,-t*1.3); jadN(7*slN*(1-.35*s_)); valec_(slo,(x,y,.004),.62,.50,3.2); valec_(jad,(x,y,.004),.26,.20,2.9)
            for i in range(3):
                p=(t*.75+i/3)%1; R=.55*(1-.12*p); q=[(x+R*math.cos(a/24*6.2832),y+R*math.sin(a/24*6.2832),.02+2.3*p) for a in range(25)]; mek(hadice(q,.007*s_*math.sin(math.pi*p)+.0005,krT,3))
            svetlo('t1',(x,y,.18),'#7fbcff',70*slN,.25); svetlo('t2',(x,y-.1,1.1),'#9fd0ff',85*slN,.3); svetlo('t3',(x,y,2.1),'#7fbcff',45*slN,.25)
            jiskry_(t,60,lambda z:(x+.4*math.cos(z*40),y+.4*math.sin(z*40),.05),jisT,.011,3,1.0,.6,.2,2.4,(.25,.25,2.4)); jiskry_(t,60,lambda z:(x+.4*math.cos(z*40),y+.4*math.sin(z*40),.05),jisT,.011,4,1.0,.6,5.9,7.4,(.25,.25,2.4))
    klipN('teleport',8.2,(960,2048,120,1152),75,f)
# ---- anděl (model Pigcraft)
if ch('andilek'):
    AN=Model('andel',2.75,0); o_=AN.ms[0]; me=o_.data; CO=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',CO); CO=CO.reshape(-1,3).copy(); MW=np.array(o_.matrix_world); print('ANDEL',CO.min(0),CO.max(0),flush=True)
    aur,aurN=zarivy('aura','#ffd08a',koule_=True); per=emise('#ffe6b8',10); svA,svAN=zarivy('paprA','#ffe2b0',.6,2)
    def mava(u): # křídla: body dál od osy se otáčejí kolem ramen
        c=CO.copy(); x=c[:,0]; w=np.clip((np.abs(x)-.10)/.30,0,1); w=w*w*(3-2*w); w=w*(c[:,OSA]>ZR); a=u*w; s=np.sign(x); r=np.abs(x)-.10; dz=np.sin(a)*r; c[:,0]=s*(.10+r*np.cos(a)); c[:,OSA]+=dz; me.vertices.foreach_set('co',c.ravel()); me.update()
    OSA=int(np.argmin(np.abs(CO.min(0)))) if False else (2 if CO[:,2].min()>-.05 else 1); ZR=CO[:,OSA].min()+.42*(CO[:,OSA].max()-CO[:,OSA].min())
    def f(t):
        d=us(t,0,3.0); od=us(t,6.6,8.8); x=3.25; y=-.35; z=4.3*(1-d)**1.5+.10+4.6*od**1.8+.03*math.sin(t*2.1); s_=us(t,0,1.2)*(1-us(t,8.0,8.8)); mv=.30*math.sin(t*(4.2 if d<1 or od>0 else 2.0))*(1-.55*(us(t,2.6,3.4)-us(t,6.2,6.8)))+.05
        mava(mv); AN.ukaz(T(x,y,z,-.22+.12*math.sin(t*.8)))
        svetlo('a1',(x,y+.55,z+1.7),'#ffcf85',110*s_,.35); svetlo('a2',(x-1.0,y-1.6,z+2.0),'#ffe0b4',75*s_,.4); svetlo('a5',(x+1.3,y-2.2,z+1.2),'#ffe6c8',45*s_,.5); svetlo('a3',(x,y-.1,max(.12,z-.1)),'#ffc878',35*s_,.2); svetlo('a4',(x+.1,y-.05,z+2.72),'#ffe0a0',16*s_,.12)
        aurN(.42*s_); mek(koule((x,y+.75,z+1.75),(1.75,.9,1.75),aur)); svAN(.16*s_,t*.3,-t*.2); valec_(svA,(x,y+.3,.01),1.3,.45,6)
        jiskry_(t,46,lambda q:(x+1.0*math.sin(q*31),y+.2,z+1.3),per,.012,7,2.2,-.35,.6,8.4,(.25,.2,.1))
    klipN('andilek',9,(960,2048,0,1152),75,f)
# ---- dvacetistěnka: dráha z fyzikální simulace (kostka.json, 96 kroků/s), padne 20
if ch('kostka'):
    import json
    PIS=bpy.data.fonts.load(os.path.join(K0,'pismo.ttf')); KD=json.load(open(os.path.join(K0,'kostka.json'))); DR=KD['d']; TEMPO=.82; klid=KD['klid']/TEMPO; RK=.30
    prys,t9,b9=bsdf('prysk',Base_Color=(*lin('#8c0f1c'),1),Roughness=.06,Transmission_Weight=.72,IOR=1.45,Coat_Weight=.6,Coat_Roughness=.03,Subsurface_Weight=.15); nz=t9.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.6; nz.inputs['Detail'].default_value=6; nz.inputs['Distortion'].default_value=2.2; cr=t9.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*lin('#3a0410'),1); cr.color_ramp.elements[1].color=(*lin('#e0304a'),1); cr.color_ramp.elements[0].position=.38; cr.color_ramp.elements[1].position=.66; t9.links.new(nz.outputs[0],cr.inputs[0]); t9.links.new(cr.outputs[0],b9.inputs['Base Color'])
    zl2,t8,b8=bsdf('zlc',Base_Color=(*lin('#ffd070'),1),Roughness=.25,Metallic=.9); b8.inputs['Emission Color'].default_value=(*lin('#ffb040'),1)
    bk=bmesh.new(); bmesh.ops.create_icosphere(bk,subdivisions=1,radius=RK); bk.faces.ensure_lookup_table(); PL=[(f.calc_center_median().copy(),f.normal.copy(),[v.co.copy() for v in f.verts]) for f in bk.faces]; dm2=bpy.data.meshes.new('d20n'); bk.to_mesh(dm2); bk.free(); dm2.materials.append(prys); KN=bpy.data.objects.new('d20n',dm2); col.objects.link(KN); b_=KN.modifiers.new('b','BEVEL'); b_.width=.012; b_.segments=4
    QK=Quaternion(DR[-1][3:]); hor=max(range(20),key=lambda i:(QK@PL[i][1]).z); c0,n0_,v0=PL[0]; cf,nf,vf_=PL[hor]
    # symetrie dvacetistěnu, která převede stěnu 0 (dvacítka) na horní, číslice hlavou od kamery
    def ram(n,u): u=u.normalized(); return Matrix((u,n.cross(u),n)).transposed()
    vr=max(vf_,key=lambda q:(QK@(q-cf)).y); RS=ram(nf,vr-cf)@ram(n0_,v0[0]-c0).transposed(); CN=[]
    for (c,n,vs),k in zip(PL,cis):
        cu=bpy.data.curves.new('t','FONT'); cu.body=str(k)+('.' if k in (6,9) else ''); cu.size=.15; cu.font=PIS; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.0025; cu.materials.append(zl2); o=bpy.data.objects.new('t',cu); col.objects.link(o); u=(vs[0]-c).normalized(); M_=Matrix((u.cross(n),u,n)).transposed().to_4x4(); M_.translation=c+n*.001; CN.append((o,RS.to_4x4()@M_))
    PEV+=[KN]+[o for o,_ in CN]; ob20=emise('#ffb648',3.2); prD,prDN=zarivy('kuzelD','#ffb84a',.5,2); jisD=emise('#ffd890',12)
    def f(t):
        i=min(len(DR)-1.001,t*TEMPO*96); a=int(i); w=i-a; A,B=DR[a],DR[a+1]; p=Vector(A[:3]).lerp(Vector(B[:3]),w); q=Quaternion(A[3:]).slerp(Quaternion(B[3:]),w); M=Matrix.Translation(p)@q.to_matrix().to_4x4(); KN.matrix_world=M
        for o,m_ in CN: o.matrix_world=M@m_
        g=us(t,klid+.25,klid+.9)*(1-us(t,6.6,7.3)); b8.inputs['Emission Strength'].default_value=.10+2.2*g; x,y=p.x,p.y
        if g>.01:
            u=us(t,klid+.45,klid+1.5); cu=bpy.data.curves.new('o20','FONT'); cu.body='20'; cu.size=.85*(.3+.7*u); cu.font=PIS; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.03; cu.bevel_depth=.006; cu.materials.append(ob20); o=bpy.data.objects.new('o20',cu); col.objects.link(o); TMP.append(o); MEK.append(o); o.matrix_world=Matrix.Translation((x,y,.62+.75*u+.03*math.sin(t*2.2)))@Matrix.Rotation(.25*math.sin(t*1.3),4,'Z')@Matrix.Rotation(math.pi/2,4,'X'); o.scale=(1,1,1)
            prDN(1.5*g,t*.5,-t*.8); valec_(prD,(x,y,.45),.18,.55,1.5); svetlo('d1',(x,y-.25,1.2),'#ffc060',60*g*(1+.06*math.sin(t*23)),.25); svetlo('d2',(x,y,.30),'#ff6a40',9*g,.05); jiskry_(t,50,lambda z:(x,y,.6),jisD,.012,11,1.5,-1.0,klid+.3,6.4,(.55,.4,1.5))
    klipN('kostka',7.6,(560,2048,260,1152),80,f,64)
# ---- raketa (model Desertsage); kouř dopočítá kour/raketa.py ze stejné dráhy
def rak_h(t):
    if t<2.9: d=t/2.9; return 4.6*(1-d)**2.1
    return 5.4*(max(0,(t-5.4)/2.5))**2.3
def rak_tah(t): return (1-us(t,2.75,3.0))+us(t,4.6,5.2)
if ch('raketa'):
    RA=Model('raketa',1.75,-.35); pl1,pl1N=zarivy('plamR','#ff9a3a',.7,4); pl2,pl2N=zarivy('plamJ','#ffe9b8')
    def f(t):
        x,y=3.45,-.35; h=rak_h(t); th=rak_tah(t); ot=.035*math.sin(t*4.1)*min(1,h*2); RA.ukaz(T(x,y,h,0,.02*math.sin(t*3)*min(1,h*2),ot)); bl=1+.16*math.sin(t*47)+.10*math.sin(t*83)
        if th>.01:
            zn=h+.13; l=min(.95*bl*th,zn-.012) if zn>.05 else .05; l=max(l,.08); R_=Matrix.Rotation(math.pi,4,'X'); pl1N(26*th*bl,t*3,t*6); valec_(pl1,(x,y,zn),.20,.10,l,R_); pl2N(60*th*bl); valec_(pl2,(x,y,zn+.02),.11,.04,l*.62,R_)
            svetlo('r1',(x,y-.02,max(.08,zn-.25)),'#ff9440',120*th*bl,.12); svetlo('r2',(x,y-.35,max(.15,zn-.5)),'#ffb060',45*th*bl,.2)
    klipN('raketa',8.2,(1100,2048,0,1152),75,f)
# ---- létající talíř (model sebslom)
if ch('talir'):
    UF=Model('ufo',1.75,0,osa=0); pU,pUN=zarivy('paprU','#8affb0',.45,2.5); svU=[emise('#7dffa0',12)]; kap=emise('#ffb040',5)
    def f(t):
        d=us(t,0,2.2); o_=us(t,6.0,7.8); x=6.6-4.65*d-7.5*o_*o_; y=-.35+.6*(1-d); z=3.9-1.65*d+2.6*o_*o_+.04*math.sin(t*2.7); nk=.45*(1-d)*math.sin(min(1,t/2.2)*math.pi)-.5*us(t,5.8,6.6); UF.ukaz(T(x,y,z,t*.9,-.10+.03*math.sin(t*1.9),0)); UF.E.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(nk,4,'Y')@Matrix.Translation((-x,-y,-z))@UF.E.matrix_world
        for i in range(8):
            a=i/8*6.2832+t*.9; b=.5+.5*math.sin(t*6-i*.785*2); p=Matrix.Translation((x,y,z))@Matrix.Rotation(nk,4,'Y')@Vector((.60*math.cos(a),.60*math.sin(a),.06)); mek(koule(p,.028,svU[0] if b>.35 else ocel))
        svetlo('u0',(x,y,z-.12),'#8affa8',22,.3); b=us(t,2.5,3.1)-us(t,5.3,5.9)
        if b>.01:
            pUN(2.4*b*(1+.08*math.sin(t*31)),t*.7,t*1.2); valec_(pU,(x,y,z-.02),.16,.42,z-.05,Matrix.Rotation(math.pi,4,'X')); svetlo('u1',(x,y,1.5),'#9affbc',85*b,.12); svetlo('u2',(x,y,.9),'#7dffa0',22*b,.1); rn=random.Random(6)
            for i in range(26): p=(rn.random()+t*(.35+.3*rn.random()))%1; a=rn.uniform(0,6.28)+t*3.2; r_=(.20-.13*p)*rn.random()**.5; mek(koule((x+r_*math.cos(a),y+r_*math.sin(a),.75+(z-.85)*p),(.013*b,.013*b,.020*b),kap))
    klipN('talir',7.8,(760,2048,0,1152),70,f)
# ---- robot (model Yandrack)
if ch('robot'):
    RO=Model('robot',1.35,0,'Take 001',0,bez=('Cylinder001',))
    def f(t):
        x=5.7-3.0*us(t,0,2.3)+3.3*us(t,6.6,8.8); y=-.95; zad=us(t,1.7,2.4)-us(t,6.2,6.8); smer=-math.pi/2*(1-us(t,1.8,2.5))+math.pi/2*us(t,6.1,6.8); sk=.10*abs(math.sin((t-3.3)*7))*(us(t,3.3,3.4)-us(t,4.6,4.7)); nk=.10*math.sin((t-3.3)*7)*(us(t,3.3,3.5)-us(t,4.5,4.7)); RO.poza('Take 001',RO.smycka('Take 001',t)); RO.ukaz(T(x,y,sk,smer+.12*math.sin(t*1.7)*zad,0,nk)); fx,fy=math.sin(smer),-math.cos(smer); svetlo('ro',(x+.6*fx,y+.6*fy,.95+sk),'#8ad0ff',9,.2)
    klipN('robot',9,(1100,2048,420,1152),80,f)
# ---- netopýr (model matisosanimation), za ním hejno
if ch('netopyr'):
    NE=[Model('bat',2.7 if i==0 else 1.5,math.pi/2,'flapping',10,osa=1) for i in range(4)]
    def dr(i,t):
        if i==0: p=t/4.4; return Vector((-6.0+12.2*p+.3*math.sin(p*9),5.2-12.5*p+5.0*p*p,2.35+.65*math.sin(p*5.2+.6)+.10*math.sin(t*9)))
        k=(i-1); p=(t-.35-.33*k)/3.6; return Vector((-6.8+13.5*p,7.6-1.2*k+1.3*math.sin(p*4+k),3.6-.45*k+.7*math.sin(p*6+k*2)))
    def f(t):
        q=dr(0,t); svetlo('n1',(q.x-.6,q.y-1.4,q.z+.5),'#ffc890',26,.3); svetlo('n2',(q.x+.5,q.y+1.2,q.z+.9),'#ff9a50',40,.3)
        for i,m in enumerate(NE):
            a,b=dr(i,t),dr(i,t+.04); v=(b-a).normalized(); c=dr(i,t+.12)-b; rz=math.atan2(v.y,v.x)+math.pi/2; m.poza('flapping',1+(t*(46 if i==0 else 58)+i*17)%53)
            m.ukaz(Matrix.Translation(a)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(max(-.6,min(.6,-(math.atan2(c.y,c.x)-math.atan2(v.y,v.x))*3)),4,'Y')@Matrix.Rotation(.75+.5*v.z,4,'X'))
    klipN('netopyr',4.4,(0,2048,0,1060),62,f)
# ---- drak (model Spinnee)
if ch('drak'):
    DK=Model('drak',3.9,0,'Take 001',60,osa=1); ohD=emise('#ff9a40',14)
    def dr(t): p=t/6.0; return Vector((7.4-14.8*p,6.4-8.0*p+4.6*p*p,2.9+.7*math.sin(p*4.4+2.6)))
    def f(t):
        a,b=dr(t),dr(t+.05); v=(b-a).normalized(); rz=math.atan2(v.y,v.x)+math.pi/2; DK.poza('Take 001',2+(t*34)%200); DK.ukaz(Matrix.Translation(a)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(.22*math.sin(t*.9),4,'Y')@Matrix.Translation((0,0,-2.3))); h=a+v*1.6+Vector((0,-1.2,.3)); svetlo('dr',(h.x,h.y,h.z-.3),'#ff8a3a',34*(1+.2*math.sin(t*31)),.25); svetlo('dz',(a.x+1.2,a.y-2.6,a.z+1.2),'#ffd0a0',60,.4)
    klipN('drak',6,(0,2048,0,1152),62,f)
# ---- kočka a myš (modely Evil_Katz, meewn)
if ch('kocka'):
    KC=Model('kocka',3.5,-math.pi/2,'Take 001',0); MY=Model('mys',.42,math.pi,'rigAction',0); PK=[(-6,-1.2),(-3.4,-1.5),(-1.75,-1.45),(-1.62,-1.42),(-1.2,-1.6),(-.2,-1.75),(1.6,-1.5),(3.6,-1.5),(6.2,-1.3)]; CK=[0,1.5,2.4,4.6,5.0,5.5,6.2,6.9,7.7]
    def mys_p(t):
        i=max(0,min(len(CK)-2,sum(c<=t for c in CK)-1)); w=(t-CK[i])/(CK[i+1]-CK[i]); P=lambda k:Vector((*PK[max(0,min(len(PK)-1,k))],0)); a,b,c,d=P(i-1),P(i),P(i+1),P(i+2); return a*0+b*(1-w)+c*w if i in(2,3) else .5*((2*b)+(c-a)*w+(2*a-5*b+4*c-d)*w*w+(3*b-a-3*c+d)*w**3)
    def f(t):
        v=us(t,.2,1.9)-us(t,8.0,9.6); hl=us(t,4.4,4.9)-us(t,7.8,8.6); lz=min(143,max(0,(t-1.6)*30)) if t<5.4 else 105; f_=(max(0,t-1.4)*26)%144; KC.poza('Take 001',f_,'Take 001',98,hl); vs=math.sin(max(0,min(1,(t-4.9)/2.6))*math.pi/2)
        svetlo('kc1',(-.4,3.6,2.6),'#ffb070',200*v,.4); svetlo('kc2',(-3.4,6.4,2.4),'#ffd880',300*v,.4)
        KC.ukaz(T(-1.9,5.3,-4.3+3.05*v+.02*math.sin(t*1.4),math.radians(28)+.55*(vs-.3)*hl,0,0)); a,b=mys_p(t),mys_p(t+.05); w=b-a; rz=math.atan2(w.y,w.x)+math.pi/2 if w.length>.004 else (math.pi/2+.5); beh=min(1,w.length*9); MY.poza('rigAction',MY.smycka('rigAction',t,30)); MY.ukaz(T(a.x,a.y,.03*beh*abs(math.sin(t*26)),rz+.10*beh*math.sin(t*26),0,0))
    klipN('kocka',9.8,(0,2048,60,1152),62,f)
# ---- orel (model GremorySaiyan)
if ch('orel'):
    OR=Model('orel',4.0,-math.pi/2,'CINEMA_4D_Principal',0,osa=1)
    def dr(t): p=t/5.2; return Vector((-8.2+16.6*p,8.6-7.4*math.sin(p*math.pi)*.9,2.75+.6*math.sin(p*5+1.2)))
    def f(t):
        a,b,c=dr(t),dr(t+.05),dr(t+.35); v=b-a; rz=math.atan2(v.y,v.x)+math.pi/2; kl=us(t,2.0,2.5)-us(t,3.4,3.9); OR.poza('CINEMA_4D_Principal',(t*16)%14,'CINEMA_4D_Principal',1.5,kl); OR.ukaz(Matrix.Translation(a)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(-1.1*(math.atan2((c-b).y,(c-b).x)-math.atan2(v.y,v.x)),4,'Y')@Matrix.Translation((0,0,-.6)))
    klipN('orel',5.2,(0,2048,0,1000),62,f)
# ---- havran doskáče ke skleničce (model warrenblyth)
if ch('havran'):
    HA=Model('havran',1.75,-math.pi/2,'Take 001',0); SK_=[(0,5.9,-1.0),(.7,5.0,-.95),(1.3,4.2,-1.0),(1.9,3.4,-1.05),(2.5,2.75,-1.0),(6.6,2.75,-1.0),(7.1,3.5,-1.05),(7.6,4.3,-1.0),(8.1,5.2,-1.0),(8.6,6.3,-1.0)]
    def f(t):
        i=max(0,min(len(SK_)-2,sum(c[0]<=t for c in SK_)-1)); a,b=SK_[i],SK_[i+1]; w=(t-a[0])/(b[0]-a[0]); st=i==4; u=us(w,.25,.85) if not st else 0; x=a[1]+(b[1]-a[1])*u; y=a[2]; z=0 if st else .42*math.sin(math.pi*u); zpt=us(t,6.1,6.6); ry=-math.pi/2+.12*math.sin(t*1.3)*st+math.pi*zpt; kl=(us(t,3.0,3.25)-us(t,3.4,3.7))+(us(t,3.9,4.1)-us(t,4.2,4.5)); kr=(us(t,4.9,5.0)-us(t,5.2,5.35))+(us(t,5.5,5.6)-us(t,5.8,5.95)); HA.poza('Take 001',HA.smycka('Take 001',t,30)); HA.ukaz(T(x,y,z,ry,.62*kl-.30*kr-.25*math.sin(math.pi*u)*(not st),0))
    klipN('havran',8.6,(900,2048,280,1152),80,f)
# ---- pavouk (model Nikita2013)
if ch('pavouk'):
    PV=Model('pavouk',1.8,0,'walk cycle',0,osa=0); CP=[(-7.0,-1.6),(-4.6,-1.7),(-2.6,-1.95),(-1.0,-2.0),(.3,-1.75),(1.2,-1.55),(2.6,-1.7),(4.4,-1.9),(6.6,-1.8)]
    def cp(u): i=max(0,min(len(CP)-2,int(u))); w=u-i; P=lambda k:Vector((*CP[max(0,min(len(CP)-1,k))],0)); a,b,c,d=P(i-1),P(i),P(i+1),P(i+2); return .5*((2*b)+(c-a)*w+(2*a-5*b+4*c-d)*w*w+(3*b-a-3*c+d)*w**3)
    def f(t):
        u=4.0*us(t,0,1)*0+ (t*1.35 if t<2.6 else 3.51+(0 if t<4.0 else (t-4.0)*1.45)); a,b=cp(u),cp(u+.05); v=b-a; svetlo('pv',(a.x-.7,a.y-.9,1.3),'#ffd0a0',42,.35); svetlo('pw',(a.x+.7,a.y+1.0,1.0),'#ff9a50',40,.3); jde=t<2.6 or t>4.0; PV.poza('walk cycle',(t*30)%16 if jde else (2.6*30)%16+.25*math.sin(t*3)); ot=.5*(us(t,2.6,3.1)-us(t,3.7,4.0)); PV.ukaz(T(a.x,a.y,0,math.atan2(v.y,v.x)+math.pi/2-ot))
    klipN('pavouk',7.3,(0,2048,640,1152),75,f)
# ---- meč se složí z jisker a zabodne se do stolu (model M_Michalak)
def mec_mat(s,ot=0): return s
if ch('mec'):
    ME=Model('mec',3.0,0,osa=1); roM=rozpust(ME,'#ff9a3a',16,7); jiM=emise('#ffb050',14); pM,pMN=zarivy('paprM','#ff9440',.5,2.5); trh=emise('#ff7a28',6)
    L_=max(v for v in [3.0]); 
    def f(t):
        x,y=3.35,-.55; vz=1-us(t,.3,1.8); pad=max(0,min(1,(t-2.55)/.14)); z=1.05-1.32*pad**2+.05*math.sin(t*2.4)*(t<2.55); ot=t*1.1 if t<2.0 else 2.2+(.5*math.pi*0+.35)*us(t,2.0,2.5); ch_=.05*pruz(t-2.71,7.5,2.6); kon=us(t,7.0,8.4)
        M=Matrix.Translation((x,y,max(z,-.27)))@Matrix.Rotation(ch_,4,'Y')@Matrix.Rotation(ch_*.5,4,'X')@Matrix.Rotation(ot,4,'Z')@SV0; roM(max(vz,kon)); 
        if max(vz,kon)<1: ME.ukaz(M); ME.E.matrix_world=M@Matrix.Translation((0,0,0))@ME.N
        zr=(us(t,.1,.8)-us(t,2.0,2.7))+.0; ud=max(0,1-(t-2.71)/.55) if t>2.71 else 0; kl=us(t,3.0,3.8)*(1-kon)
        svetlo('m1',(x,y-.35,1.6 if t<2.6 else .9),'#ff9a48',65*zr+18*kl*(1+.15*math.sin(t*9)),.25); svetlo('m3',(x-1.1,y-1.5,1.9),'#ffe2c0',110*(1-max(vz,kon)),.3); svetlo('m4',(x+.9,y+.9,1.7),'#ff9a50',140*(1-max(vz,kon)),.3); svetlo('m2',(x,y-.12,.10),'#ffb060',190*ud**2+12*kl,.06); pMN(1.3*zr+.35*kl,t*.5,-t); valec_(pM,(x,y,.01),.55,.4,3.6)
        jiskry_(t,90,lambda q:(x+.7*math.sin(q*50),y+.4*math.cos(q*37),1.2+1.6*((q*7.3)%1)),jiM,.013,21,1.1,.3,0,1.9,(-.5,-.3,.1)); jiskry_(t,70,lambda q:(x,y,.05),jiM,.014,22,1.0,-5.5,2.70,2.74,(2.3,1.6,3.6)); jiskry_(t,70,lambda q:(x+.12*math.sin(q*50),y,.3+2.4*((q*5.3)%1)),jiM,.012,23,1.6,.5,6.9,8.3,(.4,.3,.6))
        if t>2.71 and kl+ud>.01:
            rn=random.Random(5)
            for i in range(7): # rozžhavené trhliny v desce
                a=i/7*6.28+rn.uniform(-.3,.3); d_=rn.uniform(.25,.6)*min(1,(t-2.71)/.12+.2); q=[(x+d_*k*math.cos(a+.3*math.sin(k*7+i)),y+d_*k*math.sin(a+.3*math.sin(k*7+i)),.004) for k in (0,.25,.5,.75,1)]; mek(hadice(q,[.014,.012,.009,.006,.001],trh,4))
            trh.node_tree.nodes['Emission'].inputs[1].default_value=(7*ud+2.2*kl*(1+.3*math.sin(t*5)))+.01
    ME.N=zbran(ME,3.0,False); SV0=Matrix()
    klipN('mec',8.6,(1240,2048,0,1152),80,f)
# ---- truhla, která kouše (model joseph.payeur)
if ch('mimik'):
    MI=Model('mimik',1.25,0,None if False else 'Take 001' if False else None); AK=next(iter(MI.akce)) if MI.akce else None; print('MIMIK',AK,MI.akce[AK][1] if AK else 0,flush=True); zlM=mt('mince','#e8b040',.22,Metallic=1)
    def f(t):
        x,y=3.3,-.95; pr=us(t,0,.9); F_=MI.akce[AK][1]; sk=0; rz=-.32
        z=3.4*(1-min(1,t/.42))**1 if t<.42 else .22*abs(math.sin((t-.42)*9))*math.exp(-(t-.42)*6)
        trs=.03*math.sin(t*55)*(us(t,2.0,2.1)-us(t,2.5,2.6)); fr=0
        if t>2.8: fr=min(F_,(t-2.8)*30) if t<2.8+F_/30 else ((t-2.8)*30)%F_ if t<6.4 else F_*(1-us(t,6.4,6.8))
        if t>2.8 and t<6.4: u=(t-2.8)*1.7; sk=.16*abs(math.sin(u*math.pi)); x-=.55*us(t,2.9,4.4); rz+=.18*math.sin(u*math.pi)
        od=us(t,7.2,8.2); MI.poza(AK,fr); MI.ukaz(T(x+5*od**2-.55*(t>=6.4),y,z+sk+.2*abs(math.sin(t*12))*(0<od<1),rz+.9*od,-.10*sk*3,trs))
        svetlo('mv',(x-1.3,y-2.2,2.0),'#ffd9b0',90*us(t,0,.3)*(1-us(t,8.0,8.5)),.5); svetlo('mi',(x-.1,y-.75,.55),'#ff9a50',6*(us(t,2.8,3.1)-us(t,6.4,6.8)),.15)
        rn=random.Random(3)
        for i in range(16):
            q=t-2.95-rn.uniform(0,.5); a=rn.uniform(-2.6,-.5); v=rn.uniform(.8,2.0); vz=rn.uniform(2.2,3.8)
            if q>0: ko=(vz+math.sqrt(vz*vz+2*9*.6))/9; s_=min(q,ko); h=.6+vz*s_-4.5*s_*s_; px,py=3.2+v*math.cos(a)*s_*1.1,-1.0+v*math.sin(a)*s_*.8; m=1-us(t,7.4,8.4); o=koule((0,0,0),1,zlM); o.matrix_world=Matrix.Translation((px,py,max(.012,h)))@Matrix.Rotation(q*14*(q<ko),4,(math.cos(a),math.sin(a),.2))@Matrix.Diagonal((.075*m+.0001,.075*m+.0001,.012,1))
    klipN('mimik',8.6,(1000,2048,120,1152),80,f)
# ---- bitva: démon a pekelní psi z krbu proti rytíři a čarodějce
if ch('demoni'):
    DE=Model('demon',2.45,0,'T-POSE',0); PS=[Model('pes',.95,0,'Idle',0) for _ in range(2)]; RY=Model('rytir',1.5,0,'anim_idle_heavy_weapon',0); CA=Model('kouzelnice',1.38,math.pi,'Idle',0); SL=Model('sloup',2.2,.3); MB=Model('mec',1.5,0,osa=1)
    MB.N=zbran(MB,1.5,True)
    for m in {x.material for o in DE.ms for x in o.material_slots if x.material}:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED': n.inputs['Roughness'].default_value=.42 if not n.inputs['Roughness'].is_linked else 0
    roD=rozpust(DE,'#ff7a20',14,5); roP=[rozpust(p_,'#ff9a30',14,8) for p_ in PS]; roH=[rozpust(q,'#ffd890',12,8) for q in (RY,CA,SL,MB)]
    for m in {x.material for o in MB.ms for x in o.material_slots if x.material}:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED': n.inputs['Emission Color'].default_value=(*lin('#9fc8ff'),1); n.inputs['Emission Strength'].default_value=.55
    ohn=emise('#ff9a38',13); mraz=emise('#9fe0ff',16); zla=emise('#ffe0a0',12); pl,plN=zarivy('ohenB','#ff7a28',.8,3); bl_,blN=zarivy('kouzB','#7fd0ff',0,3,True); st_,stN=zarivy('dopB','#ff8a30',.6,3)
    ANIM=[(5.35,0,'anim_heavy_weapon_attack',24,30),(8.05,0,'anim_hurt_front',22,26),(9.95,0,'anim_heavy_weapon_attack_4',24,24)]
    RP=[(0,1.55),(4.6,1.55),(5.35,1.75),(8.0,1.75),(8.5,1.25),(9.2,1.25),(9.95,2.15),(15.6,2.15)]; ip=lambda R_,t:next((a[1]+(b[1]-a[1])*us(t,a[0],b[0]) for a,b in zip(R_,R_[1:]) if t<=b[0]),R_[-1][1]); kost=lambda m,n:next(o for o in m.ob if o.type=='ARMATURE').matrix_world@next(o for o in m.ob if o.type=='ARMATURE').pose.bones[n].head
    def balist(a,b,t0,t1,h,t): u=max(0,min(1,(t-t0)/(t1-t0))); return Vector(a).lerp(Vector(b),u)+Vector((0,0,4*h*u*(1-u)))
    PSP=[dict(z=(4.6,10.0,-1.0),d=(4.9,-.9,0),t0=3.5,t1=4.35,b=2.55,tb=5.55,um=5.72),dict(z=(4.0,10.0,-1.0),d=(5.0,-2.2,0),t0=4.1,t1=4.95,b=2.3,tb=7.2,um=6.62)]
    def f(t):
        hz=max(1-us(t,.1,1.2),us(t,14.2,15.4)); [r_(hz) for r_ in roH]; ho=us(t,0,.5)-us(t,.9,1.6)+us(t,14.0,14.5)-us(t,15.0,15.5)
        # rytíř s mečem
        rx,ry=ip(RP,t),-1.55; a='anim_idle_heavy_weapon'; F1=RY.smycka(a,t,24); w=0; b='anim_run_heavy_weapon_in_place'; g=RY.smycka(b,t,26); jde=max(0,1-abs(t-4.95)/.35,1-abs(t-9.55)/.38); w=min(1,jde*1.6)
        for t0,_,an,dl,fp in ANIM:
            if t0-.1<t<t0+dl/fp+.12: b,g,w=an,max(0,min(dl,(t-t0)*fp)),us(t,t0-.1,t0)*(1-us(t,t0+dl/fp,t0+dl/fp+.12))
        RY.poza(a,F1,b,g,w); 
        if hz<1:
            RY.ukaz(T(rx,ry,0,math.radians(72))); bpy.context.view_layer.update(); hl,hr=kost(RY,'hand_L_08'),kost(RY,'hand_R_027'); ax=(hl-hr) if (hr-hl).length>.02 else Vector((0,0,1))
            zc=ax.normalized(); yc=(Vector((0,-1,.05))-zc*Vector((0,-1,.05)).dot(zc)).normalized(); mb=Matrix((yc.cross(zc),yc,zc)).transposed().to_4x4(); mb.translation=(hl+hr)/2; MB.ukaz(mb)
            # čarodějka
            kz=[(6.05,6.62,PSP[1]),(8.75,9.35,None),(9.45,10.0,None)]; w=0; g=0
            for t0,t1,_ in kz:
                if t0-.25<t<t0+1.2: g=max(0,min(50,8+(t-t0+.45)*34)); w=us(t,t0-.25,t0-.05)*(1-us(t,t0+.7,t0+1.1))
            CA.poza('Idle',CA.smycka('Idle',t,30),'Attack 1',g,w); CA.ukaz(T(-.12,-1.2,0,math.radians(80))); SL.ukaz(T(4.55,1.15,0))
        svetlo('h1',(1.1,-2.0,1.2),'#ffd890',45*ho+7*(1-hz),.3); jiskry_(t,40,lambda q:(1.0+.7*math.sin(q*60),-1.4,.8),zla,.011,31,1.2,.4,0,1.2,(.5,.3,1)); jiskry_(t,40,lambda q:(1.5+1.2*math.sin(q*60),-1.4,.8),zla,.011,32,1.2,.4,14.2,15.2,(.5,.3,1))
        boj=us(t,1.2,2.2)*(1-us(t,13.2,14.4)); svetlo('b1',(1.6,-4.6,2.7),'#ffd8b0',150*boj,.6); svetlo('b2',(4.9,1.6,2.6),'#ff8a40',150*boj,.4)
        # oheň v krbu vyšlehne
        kr=(us(t,1.0,1.6)-us(t,4.6,5.6))*(1+.22*math.sin(t*19)+.13*math.sin(t*31)); plN(3.2*kr,t*1.6,t*2.5); valec_(pl,(4.35,10.8,-1.2),2.0,1.0,4.4) if kr>.02 else None; svetlo('k1',(4.35,9.6,.3),'#ff7a28',900*kr,.6)
        # démon
        A_=(4.4,9.6,-1.15); B_=(3.45,-1.45,0); dx=0; smr=math.radians(-78); smrt=max(0,t-10.45)
        if 1.5<t<13.6:
            if t<3.05: DE.poza('Empowering',(t-1.5)*62%120); M=T(*A_[:2],A_[2]-1.4*(1-us(t,1.5,2.2)),0)
            elif t<4.35: DE.poza('jump atack',10+(t-3.05)*44); p=balist(A_,B_,3.2,4.05,.12,t); M=T(p.x,p.y,p.z,smr*us(t,3.2,4.1))
            elif t<10.45:
                a,F1='await x 2',(t*30)%320; b,g,w=None,0,0
                for t0,an,od,fp in ((6.95,'atack',0,38),):
                    if t0<t<t0+2.4: b,g,w=an,min(109,(t-t0)*fp*1.2),us(t,t0,t0+.2)*(1-us(t,t0+2.1,t0+2.4))
                ot=.5*max(0,1-abs(t-9.42)/.3)+.6*max(0,1-abs(t-10.08)/.3); 
                if ot: b,g,w='dying',18,ot
                if t<4.85: a,F1,b,w='jump atack',min(87,67+(t-4.35)*40),None,0
                dx=-.95*(us(t,6.6,7.5)-us(t,8.6,9.2))+.25*(us(t,9.35,9.5)); DE.poza(a,F1,b,g,w); M=T(B_[0]+dx,B_[1],0,smr)
            else: DE.poza('dying',min(150,smrt*46),'await x 2',(t*30)%320,1-us(smrt,0,.25)); M=T(B_[0]+.25,B_[1],0,smr)
            roD(us(t,11.6,13.4) if t>11.5 else 0); DE.ukaz(M)
            if 3.05<t<4.85: # skok má v animaci vlastní pohyb dopředu, ten se odečte
                bpy.context.view_layer.update(); ar=next(o for o in DE.ob if o.type=='ARMATURE'); q=[ar.matrix_world@b.head for b in ar.pose.bones if b.name.startswith('DEF')]; c=sum(q,Vector())/len(q); p=M.translation; DE.E.matrix_world=Matrix.Translation((p.x-c.x,p.y-c.y,0))@DE.E.matrix_world
        # psi
        for p_,q,ro_ in zip(PS,PSP,roP):
            if q['t0']-.5<t<q['um']+1.0:
                if t<q['t1']: p=balist(q['z'],q['d'],q['t0'],q['t1'],1.3,t); p_.poza('Walk',22); u=(t-q['t0'])/(q['t1']-q['t0']); M=T(p.x,p.y,p.z,math.radians(-85)*us(u,.1,1),.5*(u-.5) if 0<u<1 else 0)
                else:
                    tk=min(t,q['um']); u=(tk-q['t1'])/(q['tb']-q['t1']); x=q['d'][0]+(q['b']-q['d'][0])*u; y=q['d'][1]+(-1.6-q['d'][1])*us(u,0,1); sk=.42*math.sin(math.pi*max(0,min(1,(tk-q['um']+.42)/.6))); p_.poza('Walk',(tk*78)%32); tl=max(0,t-q['um']); M=T(x+1.5*tl*math.exp(-tl),y,sk+.5*tl-1.6*tl*tl if sk+.5*tl-1.6*tl*tl>0 else 0,math.radians(-85),-.35*sk-1.4*tl)
                ro_(us(t,q['um'],q['um']+.85)); p_.ukaz(M); ps=M.translation; svetlo('p%d'%PS.index(p_),(ps.x,ps.y-.1,ps.z+.45),'#ff6a20',7*(1-us(t,q['um'],q['um']+.8)),.2); jiskry_(t,60,lambda z_,ps=ps:tuple(ps+Vector((0,0,.45))),ohn,.013,40+PS.index(p_),1.0,-2.0,q['um'],q['um']+.3,(1.7,1.2,2.2))
        # dopady, kouzla, jiskry
        for t0,x,y,s_ in ((4.05,3.45,-1.45,1.),(4.35,4.9,-.9,.4),(4.95,5.0,-2.2,.4)):
            u=(t-t0)/.7
            if 0<u<1: stN(6*s_*(1-u)**2,t,0); valec_(st_,(x,y,.005),.4+1.3*u,.5+1.5*u,.5+.4*u); svetlo('z%d'%int(t0*10),(x,y-.2,.35),'#ff8a38',160*s_*(1-u)**2,.2); jiskry_(t,40,lambda q:(x,y,.05),ohn,.014,int(t0*10),.9,-5,t0,t0+.05,(2.0,1.3,2.6))
        for t0,t1,c in ((6.05,6.62,None),(8.75,9.35,1),(9.45,10.0,1)):
            nab=us(t,t0-.5,t0)*(t<t0); a=kost(CA,'wrist.R_059')+Vector((.12,-.02,.05)) if hz<1 else Vector((.2,-1.3,1.0)); cil=Vector((3.0,-1.62,.55)) if c is None else Vector((3.1,-1.5,1.55))
            if nab>0: blN(9*nab); mek(koule(a,.16*nab,bl_)); svetlo('c1',a,'#8fd8ff',26*nab,.08)
            if t0<=t<t1+.05: u=min(1,(t-t0)/(t1-t0)); p=a.lerp(cil,u)+Vector((0,0,.22*math.sin(math.pi*u))); blN(26); mek(koule(p,.26,bl_)); mek(koule(p,.055,mraz)); svetlo('c1',p,'#8fd8ff',75,.08); 
            if t0<=t<t1+.8: jiskry_(t,40,lambda q:tuple(a.lerp(cil,min(1,(q-t0)/(t1-t0)))),mraz,.011,int(t0*10),.7,-.4,t0,t1,(.35,.3,.3))
            u=(t-t1)/.6
            if 0<u<1: blN(9*(1-u)**2); mek(koule(cil,.25+.5*u,bl_)); svetlo('c2',cil+Vector((-.1,-.3,0)),'#8fd8ff',170*(1-u)**2,.1); jiskry_(t,50,lambda q:tuple(cil),mraz,.013,int(t1*10),.8,-3,t1,t1+.04,(2.2,1.5,2.4))
        for t0,x,z in ((5.72,2.35,.8),(8.02,2.0,1.0),(10.42,2.95,1.5)): # údery mečem a drápy
            u=(t-t0)/.35
            if 0<u<1: svetlo('s%d'%int(t0*10),(x,-1.75,z),'#ffd8a0',95*(1-u)**2,.05)
            jiskry_(t,45,lambda q:(x,-1.6,z),zla,.011,int(t0*10)+3,.6,-4,t0,t0+.04,(2.4,1.2,2.0))
        if t>11.5: jiskry_(t,130,lambda q:(3.7+.5*math.sin(q*70),-1.4+.3*math.cos(q*50),.25+.9*((q*9.1)%1)),ohn,.016,77,2.0,.35,11.6,13.4,(.4,.3,.9)); g=us(t,11.4,12.2)-us(t,13.2,14.2); svetlo('ko',(3.6,-1.6,.6),'#ff7a28',70*g*(1+.2*math.sin(t*23)),.3)
    klipN('demoni',15.6,(520,2048,0,1152),72,f,52)
