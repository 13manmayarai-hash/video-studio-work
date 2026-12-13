"""v4: English field trees (oak/ash-like) from Blender's Sapling Tree Gen (GPL add-on, generated geometry is ours).
Builds N variants, converts to mesh, saves /home/user/assets_gen/sapling_trees.blend with objects tree_0..tree_N."""
import bpy, sys, ast, math, random
sys.path.insert(0, '/home/user/blender/blender-addons')
import add_curve_sapling as S
S.register()
bpy.ops.wm.read_factory_settings(use_empty=True)
def preset(name):
    src = open(f'/home/user/blender/blender-addons/add_curve_sapling/presets/{name}.py').read()
    return ast.literal_eval(src[src.index('{'):])
bark = bpy.data.materials.new('sap_bark'); bark.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.045, 0.04, 1)
leaf = bpy.data.materials.new('sap_leaf'); b = leaf.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.03, 0.07, 0.02, 1)
b.inputs['Roughness'].default_value = 0.6; b.inputs['Transmission Weight'].default_value = 0.0
VARIANTS = [('small_maple', dict(scale=16.0, seed=9, leafScale=0.34, ratio=0.034)),    # big field 'oak'
            ('small_maple', dict(scale=14.0, seed=21, leafScale=0.32, ratio=0.032)),
            ('small_maple', dict(scale=11.0, seed=5, leafScale=0.3, ratio=0.03)),
            ('white_birch', dict(scale=13.0, seed=7, leafScale=0.28, ratio=0.025))]
for i, (pn, over) in enumerate(VARIANTS):
    p = preset(pn); p.update(over); p['makeMesh'] = False; p['bevel'] = True; p['showLeaves'] = True; p['armAnim'] = False; p['useArm'] = False
    p = {k: v for k, v in p.items() if k in S.AddTree.__annotations__}
    p['do_update'] = True
    bpy.ops.curve.tree_add(**p)
    objs = list(bpy.context.selected_objects) or [o for o in bpy.data.objects if not o.name.startswith('tree_')]
    new = [o for o in bpy.data.objects if not o.name.startswith('tree_')]
    for o in new:
        o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    for o in [o for o in bpy.data.objects if not o.name.startswith('tree_')]:
        o.data.materials.clear(); o.data.materials.append(leaf if 'leaves' in o.name.lower() else bark)
    bpy.ops.object.select_all(action='DESELECT')
    new = [o for o in bpy.data.objects if not o.name.startswith('tree_')]
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    if len(new) > 1: bpy.ops.object.join()
    t = bpy.context.view_layer.objects.active; t.name = f'tree_{i}'; t.data.name = f'tree_{i}'
    t.location = (i * 30, 0, 0); print('tree', i, len(t.data.polygons), tuple(round(d, 1) for d in t.dimensions))
bpy.ops.wm.save_as_mainfile(filepath='/home/user/assets_gen/sapling_trees.blend')
print('saved')
