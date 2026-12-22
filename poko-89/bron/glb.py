import sys; S,D=sys.argv[1:3]; sys.path.insert(0,S+'/poko'); import bpy
from model import build
sc,root,parts,M,F=build(S); root.scale=(.01,)*3
parts['switch'][0].location.x+=.76
b=next(x for x in M['led'].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value=(1,.1,.01,1); b.inputs['Emission Strength'].default_value=2
for im in bpy.data.images: im.pack()
bpy.ops.export_scene.gltf(filepath=D+'/POKO-89.glb',export_format='GLB',export_yup=True,export_apply=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D+'/POKO-89.glb'); ms=[o for o in bpy.data.objects if o.type=='MESH']; print('REIMPORT meshes',len(ms),'polys',sum(len(o.data.polygons) for o in ms),'images',len(bpy.data.images))
