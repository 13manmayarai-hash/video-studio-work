"""Fit MakeHuman clothing (.mhclo + .npz) onto the mannequin body, skin it to the rig, texture it.

MakeHuman's output is CC0, and the MakeHuman team relicensed its system assets as CC0 in 2020.
"""
import os, re
import numpy as np
import bpy
from mathutils import kdtree

import os
_MHREPO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mhdata')
CLOTHES = os.path.join(os.environ.get('MHDATA') or (_MHREPO if os.path.isdir(_MHREPO) else '/home/user/mhdata/x/usr/share/makehuman/data'), 'clothes')


def _parse(path):
    refs, deletes, scales = [], [], {}
    mode = None
    for line in open(path):
        line = line.split('#')[0].strip()
        if not line:
            continue
        w = line.split()
        if w[0] in ('x_scale', 'y_scale', 'z_scale'):
            scales[w[0][0]] = (int(w[1]), int(w[2]), float(w[3])); continue
        if w[0] == 'verts':
            mode = 'v'; continue
        if w[0] == 'delete_verts':
            mode = 'd'; continue
        if mode == 'v' and re.match(r'^-?\d', w[0]):
            if len(w) == 1:
                refs.append(((int(w[0]), int(w[0]), int(w[0])), (1.0, 0, 0), (0, 0, 0)))
            elif len(w) >= 9:
                refs.append(((int(w[0]), int(w[1]), int(w[2])), tuple(map(float, w[3:6])), tuple(map(float, w[6:9]))))
            else:
                mode = None
        elif mode == 'd':
            toks = re.sub(r'\s*-\s*', '-', line).split()
            for t in toks:
                if re.match(r'^\d+-\d+$', t):
                    a, b = t.split('-'); deletes.extend(range(int(a), int(b) + 1))
                elif t.isdigit():
                    deletes.append(int(t))
                else:
                    mode = None; break
    return refs, deletes, scales


def fit(folder, mhclo, V_mh, S, body, arm, col, tint=None, rough=0.75, name=None, weave=0.0, hsv=None, dark_tint=None, blue_to=None, red_to=None):
    """V_mh: base-mesh vertices in MakeHuman space (Y up). Returns the clothing object.
    Conversion to scene space matches mhload: (x, y, z) -> (x, -z, y) * S."""
    d = os.path.join(CLOTHES, folder)
    refs, deletes, scales = _parse(os.path.join(d, mhclo))
    sc = []
    for i, ax in enumerate('xyz'):
        a, b, den = scales[ax]
        sc.append(abs(V_mh[a][i] - V_mh[b][i]) / den)
    idx = np.array([r[0] for r in refs]); wts = np.array([r[1] for r in refs]); off = np.array([r[2] for r in refs])
    P = (V_mh[idx] * wts[..., None]).sum(1) + off * np.array(sc)
    P = P[:, [0, 2, 1]] * np.array([1, -1, 1]) * S
    npz = np.load(os.path.join(d, mhclo.replace('.mhclo', '.npz')))
    fv, nf = npz['fvert'], None
    faces = [list(dict.fromkeys(f.tolist())) for f in fv]  # quads; collapse tris stored as quads
    assert len(P) >= fv.max() + 1, (len(P), fv.max())
    me = bpy.data.meshes.new(name or folder)
    me.from_pydata(P.tolist(), [], faces)
    # UVs
    tex, fuv = npz['texco'], npz['fuvs']
    uvl = me.uv_layers.new(name='UVMap'); uvs = np.zeros((len(me.loops), 2))
    li = 0
    for fi, f in enumerate(faces):
        src = list(dict.fromkeys(fv[fi].tolist()))
        for k, v in enumerate(f):
            j = fv[fi].tolist().index(v)
            uvs[li] = tex[fuv[fi][j]]; li += 1
    uvl.data.foreach_set('uv', uvs.ravel())
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name or folder, me); col.objects.link(ob)
    # skin: copy weights from the nearest body vertices (inverse-distance, k=4)
    bme = body.data; kd = kdtree.KDTree(len(bme.vertices))
    for v in bme.vertices: kd.insert(v.co, v.index)
    kd.balance()
    gnames = [g.name for g in body.vertex_groups]
    W = np.zeros((len(bme.vertices), len(gnames)))
    for v in bme.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    vgs = [ob.vertex_groups.new(name=n) for n in gnames]
    for v in me.vertices:
        hits = kd.find_n(v.co, 4)
        acc = np.zeros(len(gnames)); tot = 0
        for co, i, dist in hits:
            w = 1.0 / (dist + 1e-4); acc += W[i] * w; tot += w
        acc /= tot
        for gi in np.nonzero(acc > 0.01)[0]:
            vgs[gi].add([v.index], float(acc[gi]), 'REPLACE')
    m = ob.modifiers.new('arm', 'ARMATURE'); m.object = arm
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.002; so.offset = -1
    su = ob.modifiers.new('sub', 'SUBSURF'); su.levels = 0; su.render_levels = 1
    ob.parent = arm
    # material: MakeHuman diffuse + normal, optional tint (keeps fabric detail, changes colour)
    mat = bpy.data.materials.new((name or folder) + '_m'); nt = mat.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.2
    b.inputs['Sheen Weight'].default_value = 0.06; b.inputs['Sheen Roughness'].default_value = 0.8
    diff = [f for f in os.listdir(d) if f.endswith('_diffuse.png')]
    if not diff and os.path.isdir(os.path.join(d, 'materials')):
        diff = ['materials/' + f for f in os.listdir(os.path.join(d, 'materials')) if f.endswith(('.png', '.jpg')) and 'normal' not in f]
    if diff:
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(os.path.join(d, diff[0]))
        out = ti.outputs['Color']
        if tint:
            bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(out, bw.inputs[0])
            cr = nt.nodes.new('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.blend_type = 'MULTIPLY'
            cr.inputs['Factor'].default_value = 1.0
            nt.links.new(bw.outputs[0], cr.inputs[6]); cr.inputs[7].default_value = (*[c * 1.6 for c in tint], 1)
            out = cr.outputs[2]
        if dark_tint:   # recolour only the darker cloth (suit), keep bright parts (shirt, tie stripes)
            col_rgb, lo, hi = dark_tint
            bw2 = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(out, bw2.inputs[0])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
            mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
            nt.links.new(bw2.outputs[0], mr.inputs['Value'])
            ml = nt.nodes.new('ShaderNodeMix'); ml.data_type = 'RGBA'; ml.blend_type = 'MULTIPLY'; ml.inputs[0].default_value = 1
            nt.links.new(bw2.outputs[0], ml.inputs[6]); ml.inputs[7].default_value = (*col_rgb, 1)
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(out, mx.inputs[6]); nt.links.new(ml.outputs[2], mx.inputs[7])
            out = mx.outputs[2]
        for rgb_to, ca, cb, lo, hi in ((red_to, 0, 1, 0.06, 0.2), (blue_to, 2, 0, 0.04, 0.15)):
            if not rgb_to: continue
            sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(out, sp.inputs[0])
            sb = nt.nodes.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'
            nt.links.new(sp.outputs[ca], sb.inputs[0]); nt.links.new(sp.outputs[cb], sb.inputs[1])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
            nt.links.new(sb.outputs[0], mr.inputs['Value'])
            bw3 = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(out, bw3.inputs[0])
            ml = nt.nodes.new('ShaderNodeMix'); ml.data_type = 'RGBA'; ml.blend_type = 'MULTIPLY'; ml.inputs[0].default_value = 1
            nt.links.new(bw3.outputs[0], ml.inputs[6]); ml.inputs[7].default_value = (*rgb_to, 1)
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(out, mx.inputs[6]); nt.links.new(ml.outputs[2], mx.inputs[7])
            out = mx.outputs[2]
        if False:
            sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(out, sp.inputs[0])
            sb = nt.nodes.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'
            nt.links.new(sp.outputs[2], sb.inputs[0]); nt.links.new(sp.outputs[0], sb.inputs[1])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.04; mr.inputs['From Max'].default_value = 0.15
            nt.links.new(sb.outputs[0], mr.inputs['Value'])
            bw3 = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(out, bw3.inputs[0])
            ml = nt.nodes.new('ShaderNodeMix'); ml.data_type = 'RGBA'; ml.blend_type = 'MULTIPLY'; ml.inputs[0].default_value = 1
            nt.links.new(bw3.outputs[0], ml.inputs[6]); ml.inputs[7].default_value = (*blue_to, 1)
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(out, mx.inputs[6]); nt.links.new(ml.outputs[2], mx.inputs[7])
            out = mx.outputs[2]
        if hsv:   # keep the garment's own colours, just richer / deeper
            hs = nt.nodes.new('ShaderNodeHueSaturation')
            hs.inputs['Hue'].default_value, hs.inputs['Saturation'].default_value, hs.inputs['Value'].default_value = hsv
            nt.links.new(out, hs.inputs['Color']); out = hs.outputs['Color']
        nt.links.new(out, b.inputs['Base Color'])
    nrm = [f for f in os.listdir(d) if f.endswith('_normal.png')]
    if nrm:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(os.path.join(d, nrm[0]))
        tn.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6; nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if weave:   # woven-wool micro relief: fine twill lines + fibre noise, layered over the normal map
        tc = nt.nodes.new('ShaderNodeTexCoord')
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
        wv.inputs['Scale'].default_value = 900; wv.inputs['Distortion'].default_value = 2.0; wv.inputs['Detail'].default_value = 1.0
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2500; nz.inputs['Detail'].default_value = 3
        nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
        nt.links.new(wv.outputs['Fac'], ad.inputs[0]); nt.links.new(nz.outputs['Fac'], ad.inputs[1])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = weave; bp.inputs['Distance'].default_value = 0.0004
        nt.links.new(ad.outputs[0], bp.inputs['Height'])
        if nrm: nt.links.new(nm.outputs[0], bp.inputs['Normal'])
        nt.links.new(bp.outputs[0], b.inputs['Normal'])
        b.inputs['Sheen Weight'].default_value = 0.08; b.inputs['Sheen Tint'].default_value = (0.2, 0.2, 0.22, 1)
    ob.data.materials.append(mat)
    return ob, deletes
