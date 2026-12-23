import bpy,sys
f,o_,cil,tex=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); S=bpy.context.scene
ms=[o for o in bpy.data.objects if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active=ms[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
n=len(o.data.polygons)
if n>cil: m=o.modifiers.new('d','DECIMATE'); m.ratio=cil/n; bpy.ops.object.modifier_apply(modifier='d')
for im in bpy.data.images:
    if im.size[0]>tex: im.scale(tex,tex)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
print('PLOCH',n,len(o.data.polygons),o.dimensions[:]); bpy.ops.export_scene.gltf(filepath=o_,export_image_format='JPEG',export_jpeg_quality=92)
