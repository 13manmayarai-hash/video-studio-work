# Her figure in the wool coat with boots, tied-back hair and ribbon, from the finished character files.
from kit import *
C=f'{ROOT}/chars'
def _hide(cols):
    for n in cols:
        c=bpy.data.collections.get(n)
        if c:
            for o in list(c.objects): bpy.data.objects.remove(o,do_unlink=True)
def _append(path,names):
    with bpy.data.libraries.load(path,link=False) as (a,b): b.objects=[n for n in a.objects if n in names]
    r=[o for o in b.objects if o]
    for o in r: link(o)
    return r
def open_coat():
    """opens the street walk file, strips its studio, fits boots and wig. returns root empty"""
    bpy.ops.wm.open_mainfile(filepath=f'{C}/isdal_woman_street_walk.blend')
    for o in list(sc().objects):
        if o.type in('LIGHT','CAMERA') or o.name in('Floor','Wall') or o.name.startswith('Turntable'): bpy.data.objects.remove(o,do_unlink=True)
    sk=next(o for o in sc().objects if o.type=='ARMATURE')
    for n in ('Body','Hand left','Hand right','Wrist left','Wrist right'):
        o=bpy.data.objects.get(n)
        if o: o.hide_render=True
    sc().frame_set(1); root=link(bpy.data.objects.new('Her',None)); bpy.context.view_layer.update()
    for o in list(sc().objects):
        if o.parent is None and o is not root: o.parent=root
    bo=_append(f'{C}/isdal_outfit_1_paris_saleswoman.blend',['Boots','Soles'])
    for o in bo:
        o.parent=sk; o.matrix_parent_inverse=Matrix(); o.matrix_basis=Matrix()
        for m in o.modifiers:
            if m.type=='ARMATURE': m.object=sk
    wo=_append(f'{C}/isdal_outfit_5_hotel_room_407.blend',['Wig','Wig cap','Hair ribbon bow','Hair ribbon ends'])
    sk5=next(o.parent for o in wo if o.name.startswith('Wig') and o.parent)
    # ribbon ends: take them as they hang in frame 1, bring back to the rest pose, let the head carry them
    en=next(o for o in wo if 'ends' in o.name)
    if sk5.name not in sc().objects: link(sk5)
    sk5.hide_render=True; sc().frame_set(1); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); ks=en.data.shape_keys
    mods=[(m,m.show_viewport) for m in en.modifiers]
    for m,_ in mods: m.show_viewport=False
    dg.update(); ev=en.evaluated_get(dg); me=ev.to_mesh(); co=[v.co.copy() for v in me.vertices]; ev.to_mesh_clear()
    pb=sk5.pose.bones['head']; M=(pb.matrix@pb.bone.matrix_local.inverted()).inverted()
    en.shape_key_clear()
    zs=[(M@c).z for c in co]; lo,hi=min(zs),max(zs)
    for v,c in zip(en.data.vertices,co): v.co=M@c
    for g in list(en.vertex_groups): en.vertex_groups.remove(g)
    gh=en.vertex_groups.new(name='head'); gc=en.vertex_groups.new(name='chest2')
    for v in en.data.vertices:
        t=(v.co.z-lo)/(hi-lo); gh.add([v.index],.55+.45*t,'REPLACE'); gc.add([v.index],.45*(1-t),'REPLACE')
    a=en.modifiers.new('a','ARMATURE'); a.object=sk; en.modifiers.move(len(en.modifiers)-1,0)
    for m,v in mods: m.show_viewport=v
    en.parent=root
    for o in wo:
        if o.name.startswith('Wig'):
            pi=o.matrix_parent_inverse.copy(); mb=o.matrix_basis.copy(); o.parent=sk; o.parent_type='BONE'; o.parent_bone='head'; o.matrix_parent_inverse=pi; o.matrix_basis=mb
        for m in o.modifiers:
            if m.type=='ARMATURE': m.object=sk
        if o.parent is None: o.parent=root
    bpy.data.objects.remove(sk5,do_unlink=True)
    for o in list(sc().objects):
        if o.type=='ARMATURE' and o is not sk: bpy.data.objects.remove(o,do_unlink=True)
    root.location.z=.03
    return root,sk,bo,wo
def slowmo(factor,fend=600):
    """stretch time: film frame f shows clip frame 1+(f-1)*factor"""
    sc().render.frame_map_old=100; sc().render.frame_map_new=int(100/factor)

def lift(names,val=2.4,sheen=.6,tint=None):
    """raise dark cloth so its weave shows under film light"""
    done=set()
    for n in names:
        o=bpy.data.objects.get(n)
        for m in (o.data.materials if o else []):
            if not m or m.name in done: continue
            done.add(m.name); N=m.node_tree.nodes; L=m.node_tree.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']
            if i.is_linked:
                f=i.links[0].from_socket; h=N.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; L.new(f,h.inputs['Color']); L.new(h.outputs[0],i)
            else: i.default_value=[min(1,c*val) for c in i.default_value[:3]]+[1]
            b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.4; b.inputs['Sheen Tint'].default_value=(*(tint or (.8,.88,1)),1)
COAT=['Coat','Collar','Lapel (wearer right)','Lapel (wearer left)','Pocket flap (right)','Pocket flap (left)','Skirt']
