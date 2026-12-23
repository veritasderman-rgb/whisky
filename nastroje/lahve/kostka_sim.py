import bpy,bmesh,math,random,json
from mathutils import Vector,Matrix,Euler,Quaternion
def sim(seed):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=96; S.frame_end=420; bpy.ops.rigidbody.world_add(); W=S.rigidbody_world; W.substeps_per_frame=8; W.solver_iterations=30; S.gravity=(0,0,-26); W.point_cache.frame_end=420; rn=random.Random(seed)
    def rb(o,typ,tvar,fr,re): bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.rigidbody.object_add(type=typ); r=o.rigid_body; r.collision_shape=tvar; r.friction=fr; r.restitution=re; r.use_margin=True; r.collision_margin=.002; o.select_set(False); return r
    bpy.ops.mesh.primitive_cube_add(size=1,location=(1,.5,-.5)); o=bpy.context.object; o.scale=(30,8,1); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); rb(o,'PASSIVE','BOX',.55,.45)
    for x,y,r,h in ((.55,.55,.436,2.2),(1.95,-.35,.28,1.28),(2.95,1.35,.28,1.28),(-.75,-.55,.38,.85)): bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=(x,y,h/2)); rb(bpy.context.object,'PASSIVE','CONVEX_HULL',.3,.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.30); d=bpy.context.object; r=rb(d,'ACTIVE','CONVEX_HULL',.5,.42); r.mass=.05; r.linear_damping=.06; r.angular_damping=.10; d.rotation_mode='QUATERNION'
    p0=Vector((5.9,rn.uniform(-2.0,-1.4),rn.uniform(1.0,1.5))); v=Vector((rn.uniform(-6.4,-4.6),rn.uniform(-.1,.7),rn.uniform(.2,1.4))); q0=Euler([rn.uniform(0,6.28) for _ in range(3)]).to_quaternion(); w=Vector((rn.uniform(-6,6),-rn.uniform(12,22),rn.uniform(-8,8)))
    r.kinematic=True; 
    for f in (1,2,3): k=(f-3)/96; d.location=p0+v*k; d.rotation_quaternion=Quaternion(w.normalized(),w.length*k)@q0; d.keyframe_insert('location',frame=f); d.keyframe_insert('rotation_quaternion',frame=f)
    r.keyframe_insert('kinematic',frame=3); r.kinematic=False; r.keyframe_insert('kinematic',frame=4); out=[]
    for f in range(1,421): S.frame_set(f); m=d.matrix_world; out.append([*m.translation,*m.to_quaternion()])
    return out
best=None
for s in (2,10,18,71,84,102):
    o=sim(s); e=o[-1]; pohyb=[sum(abs(a-b) for a,b in zip(o[i],o[i+1])) for i in range(419)]; kl=next((i for i in range(419) if max(pohyb[i:])<.002),419)/96; dop=[]
    for i in range(3,417):
        a=[(o[i][k]-o[i-1][k])*96 for k in range(3)]; b=[(o[i+1][k]-o[i][k])*96 for k in range(3)]; j=math.dist(a,b)
        if j>1.1 and (not dop or i/96-dop[-1][0]>.05): dop.append([round(i/96,2),round(j,1)])
    ok=-.15<e[0]<1.35 and -2.0<e[1]<-.75 and kl<3.6 and e[2]<.3
    print(s,[round(x,2) for x in e[:3]],round(kl,2),len(dop),ok,flush=True)
    if ok and 1.5<kl:
        sk=len(dop)-abs(kl-2.7)*2-abs(e[0]-.75)*2
        if best is None or sk>best[0]: best=(sk,s,o,kl,dop)
json.dump(dict(seed=best[1],klid=best[3],dopady=best[4],d=[[round(x,5) for x in r] for r in best[2]]),open('/home/claude/lahve/kostka.json','w')); print('BEST',best[0],best[1],best[3],best[4],best[2][-1])
