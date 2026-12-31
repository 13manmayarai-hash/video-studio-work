# woven clothing label with lifted corner and cut threads
from kit import *
import random,mathutils
def label(loc,rz,w=.092,d=.058,ground=None):
    m=bpy.data.materials.new('Woven'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    i=N.new('ShaderNodeTexImage'); i.image=img(f'{ROOT}/art/woven_one.jpg','sRGB'); i.extension='EXTEND'; L.new(tc.outputs['UV'],i.inputs[0]); dk=N.new('ShaderNodeMix'); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; dk.inputs[0].default_value=1; dk.inputs[7].default_value=(.62,.58,.50,1); L.new(i.outputs[0],dk.inputs[6]); L.new(dk.outputs[2],b.inputs['Base Color'])
    hh=N.new('ShaderNodeTexImage'); hh.image=img(f'{ROOT}/art/woven_one_h.png','Non-Color'); hh.extension='EXTEND'; L.new(tc.outputs['UV'],hh.inputs[0]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.0006; L.new(hh.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.62; b.inputs['Sheen Weight'].default_value=.35
    n=70; mb=[]; rnd=random.Random(3)
    def z(u,v): return .0022*math.sin(u*3.1+.4)*math.cos(v*2.3)+.009*max(0,(u-.72)/.28)**2*(.4+.6*v)+.007*max(0,(.25-u)/.25)**2*(1-v)+.0012*mathutils.noise.noise(Vector((u*6,v*6,2)))
    vs=[((u:=i/n-.5)*w,(v:=j/n-.5)*d,z(i/n,j/n)) for j in range(n+1) for i in range(n+1)]; fs=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    me=bpy.data.meshes.new('Label'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new()
    for l in me.loops: k=l.vertex_index; uv.data[l.index].uv=((k%(n+1))/n,(k//(n+1))/n)
    me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new('Label',me)); o.location=loc; o.rotation_euler=(math.radians(4),math.radians(-3),math.radians(rz)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0007
    th=flat('cutthread',(.60,.55,.44),.8)
    for side in (0,1):
        for k in range(26):
            u=rnd.random(); x=(u-.5)*w; y=(-.5 if side==0 else .5)*d; c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=.00016; sp=c.splines.new('BEZIER'); sp.bezier_points.add(2); q=Vector((x,y,z(u,side))); s_=-1 if side==0 else 1; ln=rnd.uniform(.003,.013)
            for bp,p in zip(sp.bezier_points,(q,q+Vector((rnd.uniform(-.3,.3)*ln,s_*ln*.6,ln*.35)),q+Vector((rnd.uniform(-.9,.9)*ln,s_*ln,rnd.uniform(-.1,.7)*ln)))): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
            c.materials.append(th); t=link(bpy.data.objects.new('t',c)); t.parent=o
    return o
