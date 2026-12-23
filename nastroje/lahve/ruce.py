# Lidská ruka složená z kapslí (záprstí, klouby, články, bříška), přetavená voxely do hladké sítě. Souřadnice: x = k palci, y = hřbet, z = prsty.
import bpy,bmesh,math
from mathutils import Matrix,Vector
POZY={ # ohnutí tří kloubů u čtyř prstů (stupně), rozevření, palec: (od dlaně, do dlaně, ohnutí článků)
 'visi':  dict(o=[(16,26,14),(22,32,18),(28,36,20),(34,40,22)],r=(4,1,-2,-5),p=(15,16,(14,18))),
 'stul':  dict(o=[(6,14,18),(6,16,18),(6,18,18),(8,18,18)],r=(9,3,-4,-12),p=(38,8,(10,12))),
 'svira': dict(o=[(38,44,26),(42,46,28),(46,46,28),(50,46,28)],r=(3,1,-2,-5),p=(46,52,(14,24))),
 'hraje': dict(o=[(40,34,16),(24,30,12),(44,36,18),(30,32,14)],r=(9,3,-4,-11),p=(20,62,(16,20)))}
def ruka_sit(poza,kuze,nehet):
    """Vrátí síť pravé ruky dlouhé 1,9 (19 cm) a její nehty jako druhý materiál."""
    P=POZY[poza]; b=bmesh.new(); N=[]
    def kap(a,r,c,s,pl=1):
        a,c=Vector(a),Vector(c); h=bmesh.new()
        for q,k in ((a,r),(c,s)):
            v=bmesh.ops.create_icosphere(h,subdivisions=2,radius=k)['verts']
            for x in v: x.co=Vector((x.co.x,x.co.y*pl,x.co.z))+q
        g=bmesh.ops.convex_hull(h,input=h.verts[:]); bmesh.ops.delete(h,geom=list({v for v in g['geom_interior'] if isinstance(v,bmesh.types.BMVert)}),context='VERTS')
        m=bpy.data.meshes.new('t'); h.to_mesh(m); h.free(); b.from_mesh(m); bpy.data.meshes.remove(m)
    KL=[(.285,.03,.93),(.095,.065,.985),(-.095,.05,.95),(-.27,.0,.865)]; DL=[(.47,.27,.20),(.52,.31,.21),(.48,.29,.21),(.37,.215,.19)]; RA=[(.112,.099,.088,.074),(.115,.101,.089,.075),(.109,.096,.085,.071),(.096,.084,.075,.063)]
    kap((0,0,-.42),.225,(0,0,.02),.225,.74) # předloktí a zápěstí
    for i,k in enumerate(KL): kap((k[0]*.55,.0,.08),.165,(k[0],k[1]-.045,k[2]-.10),.150 if i<3 else .130,.82)
    kap((.10,-.03,.10),.19,(.21,-.03,.70),.15,.8); kap((-.10,-.04,.10),.18,(-.24,-.05,.62),.145,.85); kap((.12,-.09,.16),.17,(.33,-.12,.42),.150,.9); kap((0,-.07,.72),.12,(.18,-.07,.80),.11,.7); kap((-.22,-.07,.70),.10,(0,-.07,.78),.11,.7)
    for i,k in enumerate(KL):
        ps=math.radians(P['r'][i]); p=Vector(k); uh=0; r=RA[i]
        for j in range(3):
            uh+=math.radians(P['o'][i][j]); d=Vector((math.sin(ps)*math.cos(uh),-math.sin(uh),math.cos(ps)*math.cos(uh))); q=p+d*DL[i][j]; kap(p,r[j]*(1.05 if j else 1.08),q,r[j+1]*(1.03 if j<2 else .97),.95)
            up=Vector((0,math.cos(uh),math.sin(uh)))
            if j<2: m_=(p*.45+q*.55)-up*r[j]*.18; kap(m_-d*.05,r[j]*.98,m_+d*.05,r[j+1]*.98)
            else: N.append((q+d*r[3]*.02-d*.035,d,up,r[3])); kap(p+d*DL[i][2]*.5-up*.012,r[3]*1.06,q-up*.006,r[3]*.93)
            p=q
    od,do,oh=P['p']; a1,a2=math.radians(od),math.radians(do); p=Vector((.30,-.10,.36)); d=Vector((math.sin(a1)*math.cos(a2),-math.sin(a2),math.cos(a1)*math.cos(a2))).normalized(); osa=Vector((0,-1,0)).cross(d); r=(.150,.122,.108,.084)
    dov=Vector((-.75,-.45,.1)).normalized() # palec se ohýbá směrem k ostatním prstům
    for j,l in enumerate((.36,.33,.25)):
        if j: d=(d*math.cos(math.radians(oh[j-1]))+(dov-d*dov.dot(d)).normalized()*math.sin(math.radians(oh[j-1]))).normalized()
        q=p+d*l; kap(p,r[j],q,r[j+1])
        if j==2: up=-(dov-d*dov.dot(d)).normalized(); N.append((q-d*.04,d,up,r[3]*1.08)); kap(p+d*.10,r[3]*1.18,q-d*.01,r[3]*1.0)
        p=q
    m=bpy.data.meshes.new('ruka'); b.to_mesh(m); b.free(); o=bpy.data.objects.new('ruka_t',m); bpy.context.scene.collection.objects.link(o)
    x=o.modifiers.new('r','REMESH'); x.mode='VOXEL'; x.voxel_size=.017; x.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=9
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); vy=bpy.data.meshes.new_from_object(e); bpy.data.objects.remove(o)
    b=bmesh.new(); b.from_mesh(vy)
    for q,d,up,r in N: # nehty
        z0=len(b.verts); st=d.cross(up).normalized(); f0=len(b.faces); v=bmesh.ops.create_uvsphere(b,u_segments=16,v_segments=10,radius=1)['verts']; M=Matrix((st,up,d)).transposed()
        for x in v: x.co=q-d*.012+up*(r*.70)+M@Vector((x.co.x*r*.72,x.co.y*r*.30-abs(x.co.x)**2*r*.16,x.co.z*r*.98))
        b.faces.ensure_lookup_table()
        for f in b.faces[f0:]: f.material_index=1; f.smooth=True
    b.to_mesh(vy); b.free(); vy.materials.clear(); vy.materials.append(kuze); vy.materials.append(nehet); return vy
def ruka_matice(zapesti,smer,hrbet,prava=True,m=1.0):
    w=Vector(smer).normalized(); v=Vector(hrbet); v=(v-w*v.dot(w)).normalized(); u=v.cross(w)*(1 if prava else -1)
    return Matrix.Translation(zapesti)@Matrix((u,v,w)).transposed().to_4x4()@Matrix.Scale(m,4)
