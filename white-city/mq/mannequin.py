"""Faceless clothed mannequins from the CC0 MakeHuman base mesh, rigged and posed in code."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mhload import load

S = 0.1  # MakeHuman decimetres -> metres
import os
HERE = os.path.dirname(os.path.abspath(__file__))
# MakeHuman CC0 data: $MHDATA, else the subset committed in white-city/mhdata/, else the full local package
_MHREPO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mhdata')
MHDATA = os.environ.get('MHDATA') or (_MHREPO if os.path.isdir(_MHREPO) else '/home/user/mhdata/x/usr/share/makehuman/data')
_V, _F, _J = load(os.path.join(HERE, 'assets', 'base.obj'))
J = {k: Vector(v * S) for k, v in _J.items()}

BONES = [  # name, head, tail, parent
    ("hips", "pelvis", "spine-3", None), ("spine", "spine-3", "spine-2", "hips"),
    ("chest", "spine-2", "spine-1", "spine"), ("chest2", "spine-1", "neck", "chest"),
    ("neck", "neck", "head", "chest2"), ("head", "head", "head-2", "neck"),
]
for s in "lr":
    X = s.upper()
    BONES += [(f"clav.{X}", f"{s}-clavicle", f"{s}-shoulder", "chest2"),
              (f"uarm.{X}", f"{s}-shoulder", f"{s}-elbow", f"clav.{X}"),
              (f"farm.{X}", f"{s}-elbow", f"{s}-hand", f"uarm.{X}"),
              (f"hand.{X}", f"{s}-hand", f"{s}-hand-2", f"farm.{X}"),
              (f"thigh.{X}", f"{s}-upper-leg", f"{s}-knee", "hips"),
              (f"shin.{X}", f"{s}-knee", f"{s}-ankle", f"thigh.{X}"),
              (f"foot.{X}", f"{s}-ankle", f"{s}-foot-1", f"shin.{X}"),
              (f"toe.{X}", f"{s}-foot-1", f"{s}-foot-2", f"foot.{X}")]

REGION = {  # which bones' dominant weight puts a vertex in which garment
    "jacket": {"hips", "spine", "chest", "chest2", "clav.L", "clav.R", "uarm.L", "uarm.R", "farm.L", "farm.R"},
    "trousers": {"thigh.L", "thigh.R", "shin.L", "shin.R"},
    "boots": {"foot.L", "foot.R", "toe.L", "toe.R"},
}


def _mat(name, rgb, rough=0.6, sheen=0.0, sss=0.0, noise_bump=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.02, 0.02, 0.02)
    if coat: b.inputs["Coat Weight"].default_value = coat
    if noise_bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 900; n1.inputs["Detail"].default_value = 4
        n2 = nt.nodes.new("ShaderNodeTexWave"); n2.inputs["Scale"].default_value = 140
        n2.inputs["Distortion"].default_value = 6
        mix = nt.nodes.new("ShaderNodeMath"); mix.operation = 'ADD'
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = noise_bump
        bump.inputs["Distance"].default_value = 0.002
        nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        nt.links.new(n1.outputs["Fac"], mix.inputs[0]); nt.links.new(n2.outputs["Fac"], mix.inputs[1])
        nt.links.new(mix.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        # colour variation so fabric isn't flat
        cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = 'RGBA'
        cr.inputs["A"].default_value = (*[c * 0.82 for c in rgb], 1); cr.inputs["B"].default_value = (*rgb, 1)
        nt.links.new(n1.outputs["Fac"], cr.inputs["Factor"]); nt.links.new(cr.outputs["Result"], b.inputs["Base Color"])
    return m


SKIN = None


def build(name, outfit, scale=1.0, head_scale=1.0, collection=None):
    """outfit: dict garment -> rgb (jacket, trousers, boots, cap)"""
    global SKIN
    sc = bpy.context.scene
    col = collection or sc.collection
    if SKIN is None:
        SKIN = _mat("mannequin", (0.17, 0.142, 0.115), rough=0.45, sss=0.0, coat=0.0)
    # --- body mesh
    faces = _F["body"]
    used = np.unique(np.concatenate([np.array(f) for f in faces]))
    remap = -np.ones(len(_V), int); remap[used] = np.arange(len(used))
    verts = (_V[used] * S).tolist()
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [[int(remap[i]) for i in f] for f in faces])
    for p in me.polygons: p.use_smooth = True
    body = bpy.data.objects.new(name, me); col.objects.link(body)
    # --- armature
    ad = bpy.data.armatures.new(name + "_rig"); arm = bpy.data.objects.new(name + "_rig", ad); col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects: o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bn, h, t, par in BONES:
        b = ad.edit_bones.new(bn); b.head = J[h]; b.tail = J[t]
        if par: b.parent = eb[par]; b.use_connect = False
        eb[bn] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    # --- auto weights
    for o in bpy.context.view_layer.objects: o.select_set(False)
    body.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    if FINGER_BONES:   # round 34: thumb + finger phalanx bones under each hand bone, rigid per-segment weights
        add_finger_bones(arm, body)
    # --- faceless egg head (replace the face entirely)
    if not REAL_HEAD:
        hz = J["neck"].z - 0.03
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z > hz for v in f.verts)], context='FACES')
        bm.to_mesh(me); bm.free()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32)
        egg = bpy.context.object; egg.name = name + "_head"
        for v in egg.data.vertices:          # egg: narrower chin, fuller crown
            z = v.co.z; k = 1.0 - 0.18 * max(0.0, -z)
            v.co.x *= 0.085 * k; v.co.y *= 0.099 * k; v.co.z *= 0.116
        for p in egg.data.polygons: p.use_smooth = True
        hc = J["head"] + Vector((0, -0.012, 0.045))
        egg.location = hc
        for c in egg.users_collection: c.objects.unlink(egg)
        col.objects.link(egg)
        egg.data.materials.append(SKIN)
        egg.parent = arm; egg.parent_type = 'BONE'; egg.parent_bone = "head"
        egg.matrix_world = Matrix.Translation(hc)
        # --- ears: real MakeHuman ear shape lifted off the base head, slid out onto the egg surface
        if EARS:
            for side in 'lr':
                ear = _ear_mesh(side, hc)
                if ear is None: continue
                eo = bpy.data.objects.new(f"{name}_ear_{side}", ear); col.objects.link(eo)
                eo.data.materials.append(SKIN)
                em = eo.modifiers.new("sub", 'SUBSURF'); em.levels = 1; em.render_levels = 2
                eo.parent = arm; eo.parent_type = 'BONE'; eo.parent_bone = "head"
                eo.matrix_world = Matrix.Identity(4)
        # --- clean mannequin neck: a smooth tapered column hides the ragged cut and joins body to egg
        nc = J["neck"]; zb = nc.z - 0.07; zt = hc.z - 0.015
        ring = np.array([v.co[:] for v in me.vertices if abs(v.co.z - (nc.z + 0.01)) < 0.012 and abs(v.co.y - nc.y) < 0.09 and abs(v.co.x) < 0.09])
        r0 = float(np.median(np.hypot(ring[:, 0] - nc.x, ring[:, 1] - nc.y))) if len(ring) > 8 else 0.055
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1, depth=1, end_fill_type='NOTHING')
        nk = bpy.context.object; nk.name = name + "_neck"
        for v in nk.data.vertices:
            t = v.co.z + 0.5; r = r0 * (1.10 - 0.18 * t - 0.25 * max(0.0, t - 0.6))
            v.co.x *= r; v.co.y *= r * 0.95; v.co.z = zb + t * (zt - zb)
        for p in nk.data.polygons: p.use_smooth = True
        for c in nk.users_collection: c.objects.unlink(nk)
        col.objects.link(nk); nk.data.materials.append(SKIN)
        nk.location = (nc.x, nc.y + 0.004, 0)
        nk.parent = arm; nk.parent_type = 'BONE'; nk.parent_bone = "neck"
        nk.matrix_world = Matrix.Translation((nc.x, nc.y + 0.004, 0))
    else:   # real MakeHuman head (jaw, cheekbones, ears); blank sculpted eyes in skin material
        for side in 'lr':
            fs = _F.get(f'helper-{side}-eye')
            if not fs: continue
            u = sorted({i for f in fs for i in f}); rmp = {v: n for n, v in enumerate(u)}
            em = bpy.data.meshes.new(f"{name}_eye_{side}")
            em.from_pydata((_V[u] * S).tolist(), [], [[rmp[i] for i in f] for f in fs])
            for pp in em.polygons: pp.use_smooth = True
            eo = bpy.data.objects.new(f"{name}_eye_{side}", em); col.objects.link(eo); em.materials.append(SKIN)
            eo.parent = arm; eo.parent_type = 'BONE'; eo.parent_bone = "head"; eo.matrix_world = Matrix.Identity(4)
    sub = body.modifiers.new("sub", 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    body.data.materials.append(SKIN)
    garments = []
    Z = lambda k: J[k].z
    co = [v.co.copy() for v in me.vertices]
    wrist = lambda c: (abs(c.x) > abs(J["l-hand"].x) - 0.012)
    for gname, rgb in outfit.items():
        if gname == "cap":
            continue
        if gname == "jacket":
            sel = {i for i, c in enumerate(co) if c.z > Z("pelvis") - 0.14 and not wrist(c) and c.z < Z("neck") + 0.03}
            thick, off, it = 0.008, 0.026, 3
        elif gname == "trousers":
            sel = {i for i, c in enumerate(co) if c.z < Z("pelvis") + 0.10 and c.z > Z("l-ankle") + 0.02}
            thick, off, it = 0.006, 0.020, 3
        else:
            sel = {i for i, c in enumerate(co) if c.z < Z("l-ankle") + 0.10}
            thick, off, it = 0.006, 0.030, 80
        g = body.copy(); g.data = me.copy(); g.name = f"{name}_{gname}"; col.objects.link(g)
        for m in list(g.modifiers):
            if m.type != 'ARMATURE': g.modifiers.remove(m)
        bm = bmesh.new(); bm.from_mesh(g.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in sel for v in f.verts)], context='FACES')
        bm.to_mesh(g.data); bm.free()
        if gname in ("jacket",):   # flatten chest: nothing in front of the sternum line
            vs = g.data.vertices
            cz = np.array([v.co.z for v in vs]); cy = np.array([v.co.y for v in vs]); cx = np.array([v.co.x for v in vs])
            band = (cz > Z("spine-2") - 0.05) & (cz < Z("neck"))
            mid = band & (np.abs(cx) < 0.025) & (cy < 0)
            bins = np.round(cz / 0.02).astype(int)
            front = {}
            for b_, y_ in zip(bins[mid], cy[mid]): front[b_] = min(front.get(b_, 9), y_)
            for i in np.where(band & (np.abs(cx) < 0.2) & (cy < 0))[0]:
                fy = front.get(bins[i]);
                if fy is not None and cy[i] < fy: vs[i].co.y = fy
        smo = g.modifiers.new("relax", 'SMOOTH'); smo.factor = 1.0 if it > 20 else 0.6; smo.iterations = it
        g.modifiers.move(len(g.modifiers) - 1, 0)
        d0 = g.modifiers.new("puff", 'DISPLACE'); d0.strength = off; d0.mid_level = 0.0
        if gname == "jacket":
            vgp = g.vertex_groups.new(name="torso_puff")
            for i, v in enumerate(g.data.vertices):
                w = max(0.0, 1.0 - max(0.0, abs(v.co.x) - 0.12) / 0.08)
                if v.co.z < Z("neck") - 0.02 and w > 0: vgp.add([i], w, 'REPLACE')
            ts = g.modifiers.new("flatten", 'SMOOTH'); ts.factor = 1.0; ts.iterations = 45; ts.vertex_group = "torso_puff"
            g.modifiers.move(len(g.modifiers) - 1, 1)
            dp = g.modifiers.new("anorak", 'DISPLACE'); dp.strength = 0.018; dp.mid_level = 0.0; dp.vertex_group = "torso_puff"
        d = g.modifiers.new("folds", 'DISPLACE'); d.strength = off * 0.45; d.mid_level = 0.5
        tex = bpy.data.textures.new(f"{name}{gname}wr", 'CLOUDS'); tex.noise_scale = 0.05; tex.noise_depth = 2
        d.texture = tex; d.texture_coords = 'LOCAL'
        so = g.modifiers.new("thick", 'SOLIDIFY'); so.thickness = thick; so.offset = -1
        su = g.modifiers.new("sub", 'SUBSURF'); su.levels = 0; su.render_levels = 1
        g.data.materials.clear()
        g.data.materials.append(_mat(f"{name}_{gname}_m", rgb, rough=0.85 if gname != "boots" else 0.5,
                                     sheen=0.4 if gname in ("jacket", "cap", "trousers") else 0.0,
                                     noise_bump=0.25 if gname != "boots" else 0.08))
        g.parent = arm
        garments.append(g)
    if "jacket" in outfit:   # anorak hem: a loose skirt of fabric from waist to mid-thigh
        pz = Z("pelvis"); levels = np.linspace(pz + 0.06, pz - 0.25, 10); SEG = 40
        C = np.array([[c.x, c.y, c.z] for c in co])
        prof = []; last = (0, 0, 0)
        for z in levels:
            b = C[(np.abs(C[:, 2] - z) < 0.015) & (np.abs(C[:, 0]) < 0.3)]
            rx = np.abs(b[:, 0]).max() + 0.04; yf = -b[:, 1].min() + 0.04; yb = b[:, 1].max() + 0.04
            last = (max(rx, last[0]), max(yf, last[1]), max(yb, last[2])); prof.append(last)
        vs, fs = [], []
        for k, (z, (rx, yf, yb)) in enumerate(zip(levels, prof)):
            for s in range(SEG):
                a = 2 * math.pi * s / SEG; x = rx * math.sin(a); cy_ = -math.cos(a)
                vs.append((x, cy_ * (yf if cy_ < 0 else yb), z))
        for k in range(len(levels) - 1):
            for s in range(SEG):
                fs.append((k * SEG + s, k * SEG + (s + 1) % SEG, (k + 1) * SEG + (s + 1) % SEG, (k + 1) * SEG + s))
        hm = bpy.data.meshes.new(name + "_hem"); hm.from_pydata(vs, [], fs)
        for p in hm.polygons: p.use_smooth = True
        hem = bpy.data.objects.new(name + "_hem", hm); col.objects.link(hem)
        d = hem.modifiers.new("folds", 'DISPLACE'); d.strength = 0.012; d.mid_level = 0.5
        tex = bpy.data.textures.new(f"{name}hemwr", 'CLOUDS'); tex.noise_scale = 0.06; d.texture = tex; d.texture_coords = 'LOCAL'
        so = hem.modifiers.new("t", 'SOLIDIFY'); so.thickness = 0.008
        su = hem.modifiers.new("sub", 'SUBSURF'); su.levels = 0; su.render_levels = 2
        hem.data.materials.append(garments[0].data.materials[0])
        hem.parent = arm; hem.parent_type = 'BONE'; hem.parent_bone = "hips"; hem.matrix_world = Matrix.Identity(4)
        garments.append(hem)
    if "cap" in outfit:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24)
        cap = bpy.context.object; cap.name = name + "_cap"
        bm = bmesh.new(); bm.from_mesh(cap.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context='VERTS'); bm.to_mesh(cap.data); bm.free()
        for v in cap.data.vertices: v.co.x *= 0.096; v.co.y *= 0.11; v.co.z *= 0.125
        for p in cap.data.polygons: p.use_smooth = True
        so = cap.modifiers.new("t", 'SOLIDIFY'); so.thickness = 0.012
        for c in cap.users_collection: c.objects.unlink(cap)
        col.objects.link(cap)
        cap.data.materials.append(_mat(f"{name}_cap_m", outfit["cap"], rough=0.95, sheen=0.6, noise_bump=0.5))
        cap.location = hc + Vector((0, 0.0, 0.012))
        cap.parent = arm; cap.parent_type = 'BONE'; cap.parent_bone = "head"; cap.matrix_world = Matrix.Translation(hc + Vector((0, 0, 0.012)))
    arm.scale = (scale,) * 3
    pose(arm, {"head": ("scale", head_scale)})
    return arm


def pose(arm, spec):
    """spec: bone -> ('aim', world-ish dir in armature space) | ('rot', axis, deg) | ('scale', s)"""
    vl = bpy.context.view_layer
    order = [b[0] for b in BONES]
    for bn in order:
        if bn not in spec: continue
        kind, *args = spec[bn]
        pb = arm.pose.bones[bn]
        vl.update()
        if kind == "scale":
            pb.scale = (args[0],) * 3
        elif kind == "aim":
            cur = (pb.tail - pb.head).normalized()
            want = Vector(args[0]).normalized()
            q = cur.rotation_difference(want)
            M = Matrix.Translation(pb.head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pb.head) @ pb.matrix
            pb.matrix = M
        elif kind == "rot":  # rotate about armature-space axis through bone head
            axis, deg = args
            q = Quaternion(Vector(axis).normalized(), math.radians(deg))
            M = Matrix.Translation(pb.head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pb.head) @ pb.matrix
            pb.matrix = M
    vl.update()


_TZ = None
def morph(weights):
    """Apply MakeHuman macro targets {name: weight} to the shared base mesh (in place), refresh joints."""
    global _TZ, _J
    if _TZ is None:
        _TZ = np.load(os.path.join(MHDATA, 'targets.npz'))
    for k, w in weights.items():
        idx = _TZ[f'targets/{k}.index'].astype(int); vec = _TZ[f'targets/{k}.vector'].astype(float) * 1e-3
        _V[idx] += w * vec[:, [0, 2, 1]] * np.array([1, -1, 1])
    for k, fs in _F.items():
        if k.startswith('joint-'):
            i = np.unique(np.concatenate([np.array(f) for f in fs])); _J[k[6:]] = _V[i].mean(0)
    for k, v in _J.items():
        J[k] = Vector(v * S)

MALE = {f'macrodetails/{e}-male-young': 1 / 3 for e in ('african', 'asian', 'caucasian')}


def _rot(P, c, axis, ang):
    """Rodrigues rotation of rows of P about axis through point c."""
    k = axis / np.linalg.norm(axis); p = P - c
    ca, sa = math.cos(ang), math.sin(ang)
    return c + p * ca + np.cross(k, p) * sa + np.outer(p @ k, k) * (1 - ca)


def relax_hands(curl=1.0):
    """Curl the fingers of the shared base mesh into a relaxed, half-closed hand (in place, before rigging)."""
    ANG = {2: (30, 45, 25), 3: (34, 50, 28), 4: (38, 55, 30), 5: (44, 60, 32)}   # MCP, PIP, DIP degrees
    for s in 'lr':
        jt = lambda f, j: _J[f'{s}-finger-{f}-{j}']
        hand = _J[f'{s}-hand']; elbow = _J[f'{s}-elbow']
        across = jt(2, 1) - jt(5, 1); along = jt(3, 1) - hand
        n = np.cross(across, along); n /= np.linalg.norm(n)
        if np.dot(jt(1, 4) - hand, n) < 0: n = -n          # n points to the palm side (thumb side)
        # candidate verts near the hand
        near = np.where(np.linalg.norm(_V - hand, axis=1) < 2.6)[0]
        P = _V[near]
        # nearest skeleton element: forearm, palm rays, finger segments
        segs = [('arm', 0, elbow, hand)] + [('palm', f, hand, jt(f, 1)) for f in range(1, 6)]
        segs += [(f, j, jt(f, j), jt(f, j + 1)) for f in range(1, 6) for j in (1, 2, 3)]
        D = []; T = []
        for _, _, a, b in segs:
            ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
            D.append(np.linalg.norm(P - (a + t[:, None] * ab), axis=1)); T.append(t)
        D = np.array(D); best = D.argmin(0)
        for f in range(2, 6):
            fd = jt(f, 4) - jt(f, 1); ax = np.cross(fd, n); ax /= np.linalg.norm(ax)
            # sign: a positive rotation must move the tip towards the palm side
            tip = _rot(jt(f, 4)[None], jt(f, 1), ax, 0.3)[0]
            if np.dot(tip - jt(f, 4), n) < 0: ax = -ax
            ids = [k for k, sg in enumerate(segs) if sg[0] == f]
            sel = np.isin(best, ids)
            # include palm verts close to this knuckle for a soft blend
            Q = P[sel]; segj = np.array([segs[b][1] for b in best[sel]])
            for j in (3, 2, 1):
                m = segj >= j
                if m.any():
                    Q[m] = _rot(Q[m], jt(f, j), ax, math.radians(ANG[f][j - 1] * curl))
            P[sel] = Q
        # thumb: swing towards the index finger, then a small bend
        ids = [k for k, sg in enumerate(segs) if sg[0] == 1]
        sel = np.isin(best, ids); Q = P[sel]; segj = np.array([segs[b][1] for b in best[sel]])
        tgt = jt(2, 2)
        for j, ang in ((3, 18), (2, 18), (1, 32)):
            c = jt(1, j); tipc = _rot(jt(1, 4)[None], c, np.ones(3), 0)[0]
            ax = np.cross(jt(1, 4) - c, tgt - c)
            if np.linalg.norm(ax) < 1e-6: continue
            m = segj >= j
            if m.any(): Q[m] = _rot(Q[m], c, ax, math.radians(ang * curl))
        P[sel] = Q
        _V[near] = P


def scale_hands(f=0.88):
    """Shrink hands+fingers about the wrist joint (MakeHuman hands read long on the mannequin)."""
    for s in 'lr':
        hand = _J[f'{s}-hand']; elbow = _J[f'{s}-elbow']
        near = np.where(np.linalg.norm(_V - hand, axis=1) < 2.6)[0]; P = _V[near]
        segs = [('arm', elbow, hand)] + [('h', hand, _J[f'{s}-finger-{k}-1']) for k in range(1, 6)]
        segs += [('h', _J[f'{s}-finger-{k}-{j}'], _J[f'{s}-finger-{k}-{j+1}']) for k in range(1, 6) for j in (1, 2, 3)]
        D = []
        for _, a, b in segs:
            ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
            D.append(np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
        sel = np.array(D).argmin(0) > 0
        P[sel] = hand + (P[sel] - hand) * f
        _V[near] = P
        for k in list(_J):
            if k.startswith(f'{s}-finger') or k in (f'{s}-hand-2', f'{s}-hand-3'):
                _J[k] = hand + (_J[k] - hand) * f
    _sync_J()


def _sync_J():
    """round 35: keep the metre joint table J (bones, finger_joints, hand_frame_rest) in step with _J (mesh units).
    Before round 35 scale_hands moved only _J, so the finger bones and their weight split sat at the UNSCALED joints:
    10% too far out (middle finger MCP 11 mm, PIP 15 mm, DIP 18 mm past the mesh's own knuckles)."""
    if not SYNC_J: return
    for k, v in _J.items():
        J[k] = Vector(v * S)


SYNC_J = os.environ.get('SYNCJ', '1') == '1'
_ADJ = None
def _adjacency():
    global _ADJ
    if _ADJ is None:
        nb = [set() for _ in range(len(_V))]
        for f in _F['body']:
            for a, b in zip(f, f[1:] + f[:1]): nb[a].add(b); nb[b].add(a)
        _ADJ = [np.array(sorted(x), int) for x in nb]
    return _ADJ


def _envf(k, d):
    return float(os.environ.get(k, d))


def reshape_hands():
    """round 35 hand anatomy pass on the shared base mesh (in place, before rigging; MakeHuman units, 1 mm = 0.01):
    narrower palm (breadth ~45% of hand length), slimmer longer fingers with the taper kept, a longer thumb with a
    thenar mound, metacarpal heads (knuckle row) under the back of the hand, flat nail plates instead of nail dents,
    an ulna bump and a flatter wrist. Joints in _J move with the mesh (and J is re-synced)."""
    KA = _envf('RHKA', '0.86')        # palm breadth factor at the knuckle row (1 at the wrist)
    PT = _envf('RHPT', '0.93')        # palm thickness factor (mid palm)
    FW = _envf('RHFW', '0.93')        # finger width factor (across), reached 15% along the finger
    FT = _envf('RHFT', '0.95')        # finger thickness factor (palm-back)
    FL = [float(v) for v in os.environ.get('RHFL', '1.04,1.03,1.04').split(',')]   # finger segment length factors (prox, mid, dist)
    LFF = {2: 1.0, 3: 1.0, 4: 1.0, 5: _envf('RHLF5', '1.06')}   # extra per finger (little finger reaches the ring DIP crease)
    TL = [float(v) for v in os.environ.get('RHTL', '1.22,0.92,1.05').split(',')]  # thumb metacarpal / proximal / distal length factors
    TW = _envf('RHTW', '1.0')       # thumb phalanx width/thickness factor
    KB = _envf('RHKB', '0.9') * 0.01   # static knuckle (metacarpal head) bump height
    THN = _envf('RHTHN', '5.0') * 0.01 # thenar mound height
    UL = _envf('RHUL', '1.6') * 0.01   # ulna head bump height
    FDI = _envf('RHFDI', '6') * 0.01   # round 36: first dorsal interosseous bulge height
    FDIP = [float(v) for v in os.environ.get('RHFDIP', '0.55,0.55').split(',')]   # its centre: share along the index metacarpal, along the thumb metacarpal
    FDIR = [float(v) for v in os.environ.get('RHFDIR', '0.12,0.10').split(',')]   # its radii (MakeHuman units, 0.1 = 1 cm): along the thumb-index line, across
    WEBD = _envf('RHWEBD', '6') * 0.01; WEBR = _envf('RHWEBR', '1.2') * 0.1   # round 36: thumb web margin deepening (mm) and its reach (cm)
    TCOL = _envf('RHTCOL', '3') * 0.01
    TAP = _envf('RHTAP', '0.85')   # round 36: fingertip cross-section factor at the tip (taper over the end segment)
    PFL = _envf('RHPFL', '0.88')   # round 36: proximal phalanx back-side thickness factor (flatter back)  # round 36: thumb metacarpal column fullness (back/radial side)
    WF = _envf('RHWF', '0.94')         # wrist thickness factor at the wrist crease
    NAIL = int(_envf('RHNAIL', '4'))  # nail smoothing iterations (0 = off)
    NFLAT = _envf('RHNFLAT', '0.3')
    NPASS = int(_envf('RHNPASS', '20')); NSM = int(_envf('RHNSM', '25')); NPAIR = _envf('RHNPAIR', '0.016'); NENV = int(_envf('RHNENV', '0')); NLIFT = _envf('RHNLIFT', '0'); NRAD = _envf('RHNRAD', '0.035'); NPCT = _envf('RHNPCT', '80')   # nail plate flattening (share of the way to the plate's plane)
    adj = _adjacency()
    for s in 'lr':
        jt = lambda f, j: _J[f'{s}-finger-{f}-{j}'].copy()
        hand = _J[f'{s}-hand'].copy(); elbow = _J[f'{s}-elbow'].copy()
        across = jt(5, 1) - jt(2, 1); across /= np.linalg.norm(across)
        along = jt(3, 1) - hand
        n = np.cross(across, along); n /= np.linalg.norm(n)
        if np.dot(jt(1, 4) - hand, n) < 0: n = -n
        d = np.cross(n, across); d /= np.linalg.norm(d)
        if np.dot(d, along) < 0: d = -d
        plen = float(along @ d)
        J0 = {(f, j): jt(f, j) for f in range(1, 6) for j in range(1, 5)}
        near = np.where(np.linalg.norm(_V - hand, axis=1) < 2.6)[0]; P = _V[near].copy()
        segs = [('arm', 0, 0, elbow, hand)] + [('palm', f, 0, hand, J0[(f, 1)]) for f in range(1, 6)]
        segs += [('fing', f, j, J0[(f, j)], J0[(f, j + 1)]) for f in range(1, 6) for j in (1, 2, 3)]
        D = []; T = []
        for _, _, _, a0, b0 in segs:
            ab = b0 - a0; t = ((P - a0) @ ab) / (ab @ ab); tc = np.clip(t, 0, 1)
            D.append(np.linalg.norm(P - (a0 + tc[:, None] * ab), axis=1)); T.append(t)
        D = np.array(D); T = np.array(T)
        # region distances: 0 = palm/forearm, f = finger f (thumb = its 3 segments; its palm ray belongs to the palm)
        reg = np.zeros((6, len(P))) + 1e9
        for k, sg in enumerate(segs):
            r_ = sg[1] if sg[0] == 'fing' else 0
            reg[r_] = np.minimum(reg[r_], D[k])
        tau = 0.02
        Wr = np.exp(-(reg - reg.min(0)) / tau); Wr /= Wr.sum(0)
        # palm field: breadth narrows from the wrist (t=0) to the knuckle row, palm thickens/thins about the joint plane
        def palm_disp(Q):
            q = Q - hand; tq = (q @ d) / plen
            ka = 1 + (KA - 1) * _sstep(tq / 0.75)
            xa = q @ across - float((jt(3, 1) - hand) @ across)
            kt = 1 + (PT - 1) * _sstep((tq - 0.1) / 0.3) * _sstep((1.15 - tq) / 0.3)
            # flatter wrist: thickness squeezed around the wrist crease
            kw = 1 + (WF - 1) * np.exp(-((tq + 0.02) / 0.12) ** 2)
            h = q @ n
            return np.outer(xa * (ka - 1), across) + np.outer(h * (kt * kw - 1), n)
        disp = np.zeros_like(P)
        disp += Wr[0][:, None] * palm_disp(P)
        newJ = {}
        for f in range(1, 6):
            sh = palm_disp(J0[(f, 1)][None])[0]
            Lf = TL if f == 1 else [x * (LFF[f] if k > 0 else 1.0) for k, x in enumerate(FL)]
            if f == 5: Lf = [FL[0] * LFF[5], FL[1] * LFF[5], FL[2] * LFF[5]]
            Jn = [J0[(f, 1)] + sh]
            for j in (1, 2, 3): Jn.append(Jn[-1] + (J0[(f, j + 1)] - J0[(f, j)]) * Lf[j - 1])
            for j in range(4): newJ[(f, j + 1)] = Jn[j]
            seglen = [np.linalg.norm(J0[(f, j + 1)] - J0[(f, j)]) for j in (1, 2, 3)]; tot = sum(seglen)
            ks = [k for k, sg in enumerate(segs) if sg[0] == 'fing' and sg[1] == f]
            kbest = np.array(ks)[np.argmin(D[ks], 0)]
            Pf = np.zeros_like(P)
            for k in ks:
                m = kbest == k
                if not m.any(): continue
                j = segs[k][2]; a0, b0 = J0[(f, j)], J0[(f, j + 1)]
                t = np.clip(T[k][m], 0 if j > 1 else -0.6, 1 if j < 3 else 1.6)
                c = a0 + np.outer(t, b0 - a0); r = P[m] - c
                c2 = Jn[j - 1] + np.outer(t, Jn[j] - Jn[j - 1])
                u = (sum(seglen[:j - 1]) + np.clip(t, 0, 1) * seglen[j - 1]) / tot
                dv = (b0 - a0) / np.linalg.norm(b0 - a0)
                af = np.cross(n, dv); af /= np.linalg.norm(af)
                nf = np.cross(dv, af)
                if f == 1:   # thumb: a little slimmer past its MCP (it read as a thick stub)
                    ramp = _sstep((u - 0.3) / 0.2)
                    sw = 1 + (TW - 1) * ramp; stt = 1 + (TW - 1) * ramp
                else:
                    ramp = _sstep(u / 0.15)
                    sw = 1 + (FW - 1) * ramp; stt = 1 + (FT - 1) * ramp
                    if TAP < 1:   # round 36: fingertips taper over the end segment (they read as round balls)
                        tr_ = _sstep((u - 0.72) / 0.28)
                        sw = sw * (1 + (TAP - 1) * tr_); stt = stt * (1 + (TAP - 1) * 0.6 * tr_)
                    if PFL < 1 and j == 1:   # round 36: proximal phalanx a little flatter on the back (squarer section, less sausage)
                        pf_ = _sstep((u - 0.03) / 0.1) * _sstep((seglen[0] / tot - u) / 0.08)
                        rn_ = r @ nf
                        stt = np.where(rn_ < 0, stt * (1 + (PFL - 1) * pf_), stt)
                ra, rn, rd = r @ af, r @ nf, r @ dv
                Pf[m] = c2 + np.outer(ra * sw, af) + np.outer(rn * stt, nf) + np.outer(rd, dv)
            disp += Wr[f][:, None] * (Pf - P)
        P2 = P + disp
        # knuckle row: metacarpal heads under the back of the hand (static part; seat_grip adds the flexion part)
        for f in range(2, 6):
            M = newJ[(f, 1)] + (newJ[(f, 1)] - newJ[(f, 2)]) * 0.35
            dv = newJ[(f, 2)] - newJ[(f, 1)]; dv /= np.linalg.norm(dv); af = np.cross(n, dv); af /= np.linalg.norm(af)
            q = P2 - M; ga = q @ af; gd = q @ dv; gh = q @ n
            w = np.exp(-(ga / 0.075) ** 2 - ((gd + 0.02) / 0.10) ** 2) * _sstep(-gh / 0.06)
            P2 += np.outer(KB * w, -n)
        # thenar mound: palm side of the thumb metacarpal
        T1, T2 = newJ[(1, 1)], newJ[(1, 2)]; tv = (T2 - T1) / np.linalg.norm(T2 - T1)
        Tc = T1 + 0.5 * (T2 - T1) + n * 0.03 + (jt(3, 1) - hand) / np.linalg.norm(jt(3, 1) - hand) * 0.0
        q = P2 - Tc; tq = np.clip(q @ tv, -0.25, 0.25); rr = q - np.outer(tq, tv); rl = np.linalg.norm(rr, axis=1) + 1e-9
        w = np.exp(-((q @ tv) / 0.22) ** 2 - (np.linalg.norm(q - np.outer(q @ tv, tv), axis=1) / 0.20) ** 2) * _sstep((P2 - hand) @ n / 0.05 + 0.3)
        w *= (Wr[0] + Wr[1])
        P2 += (THN * w)[:, None] * rr / rl[:, None]
        # round 36: first dorsal interosseous - the muscle filling the web between the thumb and index metacarpals on the back of
        # the hand: a rounded bulge there (with a flat web the radial side of the gripping hand read as a fin / duck's foot)
        if FDI > 0:
            Ic = hand + (newJ[(2, 1)] - hand) * FDIP[0]; Tm = T1 + (T2 - T1) * FDIP[1]
            Mc = Ic * 0.5 + Tm * 0.5
            q = P2 - Mc; gh = q @ n
            ax_ = (Tm - Ic) / np.linalg.norm(Tm - Ic); ga = q @ ax_; qd = q - np.outer(ga, ax_) - np.outer(gh, n)
            w = np.exp(-(ga / FDIR[0]) ** 2 - (np.linalg.norm(qd, axis=1) / FDIR[1]) ** 2) * _sstep(-(gh + 0.02) / 0.08) * (Wr[0] + Wr[1])
            P2 += np.outer(FDI * w, -n)
        # round 36: thumb metacarpal column - fuller round the bone on its back/radial side (the edge from the wrist to the thumb
        # knuckle was concave, a waist, instead of the convex column of the thumb)
        if TCOL > 0:
            tv_ = (T2 - T1) / np.linalg.norm(T2 - T1); q = P2 - T1; tq_ = q @ tv_; rr_ = q - np.outer(tq_, tv_); rl_ = np.linalg.norm(rr_, axis=1) + 1e-9
            L1_ = np.linalg.norm(T2 - T1)
            w = _sstep(tq_ / (0.35 * L1_)) * _sstep((1.05 * L1_ - tq_) / (0.3 * L1_)) * np.exp(-(rl_ / 0.30) ** 2) * (Wr[0] + Wr[1])
            w *= np.clip(1.0 - ((rr_ @ n) / rl_ > 0.5), 0, 1)   # not on the palm side (the thenar mound handles that)
            P2 += (TCOL * w)[:, None] * rr_ / rl_[:, None]
        # round 36: thumb web margin pulled toward the wrist in a curve (deepest midway between the thumb and index knuckles): the
        # web reads as a soft concave fold, more of the thumb's proximal phalanx is free
        if WEBD > 0:
            Ia, Tb = newJ[(2, 1)], newJ[(1, 2)]; ab_ = Tb - Ia; tl_ = np.clip(((P2 - Ia) @ ab_) / (ab_ @ ab_), 0, 1)
            rs_ = np.linalg.norm(P2 - (Ia + np.outer(tl_, ab_)), axis=1)
            dirw = hand - (Ia + Tb) / 2; dirw /= np.linalg.norm(dirw)
            w = 4 * tl_ * (1 - tl_) * np.exp(-(rs_ / WEBR) ** 2) * Wr[0]
            P2 += np.outer(WEBD * w, dirw)
        # ulna head: dorsal / little-finger side of the forearm, ~15 mm above the wrist joint
        fa = (hand - elbow) / np.linalg.norm(hand - elbow)
        q = P2 - hand; ax = q @ fa; rad = q - np.outer(ax, fa)
        dirU = across - fa * (across @ fa) - n * 0.9; dirU /= np.linalg.norm(dirU)
        rl = np.linalg.norm(rad, axis=1) + 1e-9
        cosang = (rad @ dirU) / rl
        w = np.exp(-((ax + 0.15) / 0.13) ** 2) * np.clip((cosang - 0.55) / 0.45, 0, 1) ** 2 * Wr[0]
        P2 += (UL * w)[:, None] * rad / rl[:, None]
        _V[near] = P2
        for (f, j), v in newJ.items(): _J[f'{s}-finger-{f}-{j}'] = v
        # nail plates: smooth the nail-bed dent on the back of each end segment, then flatten the plate a little
        if NAIL:
            gidx = {int(g): k for k, g in enumerate(near)}
            for f in range(1, 6):
                a0, b0 = newJ[(f, 3)], newJ[(f, 4)]; ab = b0 - a0; L3 = np.linalg.norm(ab); dv = ab / L3
                af = np.cross(n, dv); af /= np.linalg.norm(af); nf = np.cross(dv, af)
                if f == 1:   # thumb: its pad faces the index finger side; nail on the side away from the pad
                    nf = -(jt(2, 2) - b0); nf = nf - dv * (nf @ dv); nf /= np.linalg.norm(nf); nf = -nf
                q = _V[near] - a0; t = (q @ dv) / L3; r = q - np.outer(q @ dv, dv)
                rn = r @ nf; rl = np.linalg.norm(r, axis=1) + 1e-9
                sel = near[(rl < 0.17) & (t > 0.45) & (t < 1.5)]
                if len(sel) < 4: continue
                # fill the nail-bed pit: in cylinder coordinates about the bone (t along, theta round), each vertex's radius is
                # raised to the local upper envelope (80th percentile over +-0.12 t, +-26 deg) - only raised, never lowered,
                # faded in/out along t so no step appears; then concave-only smoothing (convex skin never moves)
                cs = sel[((((_V[sel] - a0) @ dv) / L3) > 0.3) & ((((_V[sel] - a0) @ dv) / L3) < 0.93)]
                for _ in range(NENV):
                    Q = _V[cs] - a0; tq = (Q @ dv) / L3; R = Q - np.outer(tq * L3, dv)
                    rho = np.linalg.norm(R, axis=1); th = np.arctan2(R @ nf, R @ af)
                    dth = np.abs((th[:, None] - th[None, :] + np.pi) % (2 * np.pi) - np.pi)
                    win = (np.abs(tq[:, None] - tq[None, :]) < 0.12) & (dth < 0.45)
                    env = np.array([np.percentile(rho[win[k]], NPCT) for k in range(len(cs))])
                    fade = _sstep((tq - 0.3) / 0.12) * _sstep((0.93 - tq) / 0.08)
                    rn_ = rho + fade * np.maximum(env - rho, 0)
                    _V[cs] = a0 + np.outer(tq * L3, dv) + R * (rn_ / (rho + 1e-12))[:, None]
                # MakeHuman builds the nail as a doubled edge loop ~0.5 mm apart (plate border + skin fold) with the plate
                # standing proud of the skin: a step that reads as a dent/groove. Close each pair onto its midpoint
                # (a little separation kept so the quads stay valid), then relax the band.
                band = set()
                for i in sel:
                    for j in adj[i]:
                        if j > i and np.linalg.norm(_V[i] - _V[j]) < NPAIR:
                            mid = 0.5 * (_V[i] + _V[j]); dvec = _V[i] - _V[j]
                            _V[i] = mid + 0.12 * dvec; _V[j] = mid - 0.12 * dvec; band.update((int(i), int(j)))
                band = np.array(sorted(band), int)
                if len(band):
                    ring = np.unique(np.concatenate([adj[i] for i in band] + [band]))
                    for _ in range(6):
                        Vn = _V.copy()
                        for i in ring: Vn[i] = 0.5 * _V[i] + 0.5 * _V[adj[i]].mean(0)
                        _V[ring] = Vn[ring]
                if os.environ.get('RHDBG'):
                    q_ = _V[sel] - a0; t_ = (q_ @ dv) / L3; r_ = q_ - np.outer(q_ @ dv, dv); m_ = (r_ @ nf) < 0
                    _V[sel[m_]] += 0.02 * r_[m_] / np.linalg.norm(r_[m_], axis=1)[:, None]
                # nail groove: a heavily smoothed copy of the end segment is the reference surface; skin lying below it
                # (the groove round the nail plate / under its free edge) is raised onto it, skin above it never moves
                Vs = _V.copy(); selset = np.zeros(len(_V), bool); selset[sel] = True
                for _ in range(NSM):
                    Vn = Vs.copy()
                    for i in sel: Vn[i] = 0.5 * Vs[i] + 0.5 * Vs[adj[i]].mean(0)
                    Vs[sel] = Vn[sel]
                Q = _V[sel]; tq = np.clip(((Q - a0) @ dv) / L3, 0, 0.8)
                out_ = Q - (a0 + np.outer(tq * L3, dv)); out_ /= np.linalg.norm(out_, axis=1)[:, None] + 1e-12
                lift = np.maximum(((Vs[sel] - Q) * out_).sum(1), 0) * NLIFT
                _V[sel] = Q + lift[:, None] * out_
                for _ in range(NPASS):
                    Q = _V[sel]; tq = np.clip(((Q - a0) @ dv) / L3, 0, 0.8)
                    out_ = Q - (a0 + np.outer(tq * L3, dv)); out_ /= np.linalg.norm(out_, axis=1)[:, None] + 1e-12
                    Lp = np.array([_V[adj[i]].mean(0) for i in sel]) - Q
                    up = np.maximum((Lp * out_).sum(1), 0)
                    _V[sel] = Q + 0.6 * up[:, None] * out_
                # plate: the middle of the patch is flattened toward its own best-fit plane (only the bulge above it moves)
                Q = _V[sel] - a0; tq = Q @ dv; Rq = Q - np.outer(tq, dv)
                core = (np.abs(Rq @ af) < 0.045) & ((tq / L3) > 0.25) & ((tq / L3) < 0.95) & ((Rq @ nf) < -0.03)
                if core.sum() >= 3 and NFLAT > 0:
                    idx = sel[core]; C = _V[idx]; cen = C.mean(0)
                    pn = np.linalg.svd(C - cen)[2][2]
                    if pn @ nf > 0: pn = -pn            # plane normal points out of the back of the finger
                    dist = (C - cen) @ pn
                    _V[idx] = C - NFLAT * np.outer(np.maximum(dist, 0), pn)
    _sync_J()


EARS = True
# ---------------- round 34: finger skeleton ----------------
FINGER_BONES = False
FB_BLEND = float(os.environ.get('FBBLEND', '0.12'))      # PIP/DIP/IP blend half-width as a share of the shorter adjacent segment
FB_MCPH = float(os.environ.get('FBMCPH', '0.008'))   # round 35: 6 -> 8 mm
FB_DORSHIFT = float(os.environ.get('FBDORSHIFT', '0.5'))      # MCP blend half-width (m)
FB_PALMSHIFT = float(os.environ.get('FBPALMSHIFT', '0.7'))  # palm-side skin bends this much further out (x its depth under the joint): crease at the finger web
FB_THB = float(os.environ.get('FBTHB', '70'))           # thumb flexion direction: deg from the palm normal toward the little finger
FB_THH = float(os.environ.get('FBTHH', '0.012'))        # thumb CMC (metacarpal) blend half-width (m)
FB_SMOOTH = int(os.environ.get('FBSMOOTH', '6'))        # weight smoothing iterations across the thumb/palm seam
FB_MCPSHIFT = float(os.environ.get('FBMCPSHIFT', '0.35'))  # MCP pivot moved this share of the proximal segment toward the wrist: MakeHuman's
# finger-k-1 joints sit at the finger web (its proximal segments come out 25-33 mm, real ~36-43 at this hand size); the knuckle is ~10 mm further in
FB_CMCSHIFT = float(os.environ.get('FBCMCSHIFT', '0.25'))  # thumb CMC pivot moved this share of the metacarpal toward the wrist


def finger_bone_names(X):
    return {'th': [f'hand.th{j}.{X}' for j in (1, 2, 3)], **{f: [f'hand.f{f}_{j}.{X}' for j in (1, 2, 3)] for f in range(2, 6)}}


def hand_frame_rest(s):
    """rest hand frame (metres): across (index->little), palm normal n (palm side), finger direction"""
    jt = lambda f, j: J[f'{s}-finger-{f}-{j}']
    hand = J[f'{s}-hand']
    across = (jt(5, 1) - jt(2, 1)).normalized(); along = jt(3, 1) - hand
    n = across.cross(along).normalized()
    # palm side: the side the finger pads/thumb tip lie on (thumb tip sits in front of the palm plane)
    if (jt(1, 4) - hand).dot(n) < 0: n = -n
    d = n.cross(across).normalized()
    if d.dot(along) < 0: d = -d
    return across, n, d


FB_WEBB = float(os.environ.get('FBWEBB', '0.008'))     # round 36: thumb/index web weight split half-width (m)
FB_WEBCHAIN = False   # round 37: set by handmodel.install
FB_WEBO = float(os.environ.get('FBWEBO', '0'))     # ... and its bias (+ = more on the thumb)
FB_PIVF = float(os.environ.get('FBPIVF', '0.42'))   # round 35: joint axis depth as a share of the finger's thickness from the back
_PIVCACHE = {}

def _finger_joints_raw(s):
    out = {}
    for f in range(1, 6):
        P = [J[f'{s}-finger-{f}-{j}'].copy() for j in range(1, 5)]
        if f > 1 and FB_MCPSHIFT:
            P[0] = P[0] + (P[0] - P[1]) * FB_MCPSHIFT
        if f == 1 and FB_CMCSHIFT:
            P[0] = P[0] + (P[0] - P[1]) * FB_CMCSHIFT
        out[f] = P
    return out


def _pivot_offsets(s):
    """round 35: MakeHuman's finger joints sit just under the BACK of the fingers (the middle knuckle's axis ~5 mm under
    the back skin, ~24 mm above the palm skin; real ~40% of the thickness from the back). Flexing about such an axis
    crushes the palm side and barely moves the back (rubbery fingers, flat knuckles). Each joint is moved palm-ward to
    FB_PIVF of the local thickness, measured on the mesh across the joint."""
    key = (s, round(float(J[f'{s}-finger-3-1'].x), 6))
    if key in _PIVCACHE: return _PIVCACHE[key]
    across, n, d = hand_frame_rest(s)
    across, n = np.array(across[:]), np.array(n[:])
    raw = {f: [np.array(p[:]) for p in v] for f, v in _finger_joints_raw(s).items()}
    hand = np.array(J[f'{s}-hand'][:])
    used = np.unique(np.concatenate([np.array(f_) for f_ in _F['body']]))
    Vm = _V[used] * S; Vm = Vm[np.linalg.norm(Vm - hand, axis=1) < 0.26]
    def dseg(Q, a, b):
        ab = b - a; t = np.clip(((Q - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)
    Dall = np.array([dseg(Vm, raw[f][j], raw[f][j + 1]) for f in range(1, 6) for j in range(3)])
    lab = np.argmin(Dall, 0) // 3 + 1
    off = {}
    for f in range(1, 6):
        if f == 1:
            z = n * math.cos(math.radians(FB_THB)) + across * math.sin(math.radians(FB_THB))
        else:
            z = n
        Pf = Vm[lab == f] if f > 1 else Vm[lab == 1]
        for j in range(4):
            dj = (raw[f][min(j + 1, 3)] - raw[f][max(j - 1, 0)]); dj /= np.linalg.norm(dj)
            zz = z - dj * (z @ dj); zz /= np.linalg.norm(zz); aa = np.cross(dj, zz)
            Q = (Vm if j == 0 else Pf) - raw[f][j]
            m = (np.abs(Q @ dj) < (0.0045 if j <= 1 else 0.003)) & (np.abs(Q @ aa) < (0.009 if j == 0 else 0.010)) & (np.abs(Q @ zz) < 0.03)
            if j == 3:   # fingertip: take the end segment's thickness 5 mm back from the tip joint
                Q = Pf - (raw[f][3] - dj * 0.006); m = (np.abs(Q @ dj) < 0.0025) & (np.abs(Q @ aa) < 0.009) & (np.abs(Q @ zz) < 0.03)
            if m.sum() < 3: off[(f, j)] = np.zeros(3); continue
            h = Q[m] @ zz
            if j == 0 and f > 1: h = h[(h > -0.02)]
            lo_, hi_ = h.min(), h.max()
            want = lo_ + FB_PIVF * (hi_ - lo_)
            if j == 3: want = lo_ + FB_PIVF * (hi_ - lo_) - (raw[f][3] - dj * 0.006 - raw[f][3]) @ zz
            off[(f, j)] = zz * float(np.clip(want, -0.002, 0.009))
    _PIVCACHE[key] = off
    return off


def finger_joints(s):
    """bone joints (metres, rest): thumb T1..T4, fingers J1..J4 (MCP pivot moved toward the wrist; round 35: every
    joint axis moved palm-ward to ~42% of the finger's thickness)"""
    out = _finger_joints_raw(s)
    if FB_PIVF > 0:
        off = _pivot_offsets(s)
        for f in range(1, 6):
            out[f] = [p + Vector(off[(f, j)]) for j, p in enumerate(out[f])]
    return out


def add_finger_bones(arm, body):
    ad = arm.data
    vl = bpy.context.view_layer
    for o in vl.objects: o.select_set(False)
    arm.select_set(True); vl.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for s in 'lr':
        X = s.upper(); across, n, d = hand_frame_rest(s); FJ = finger_joints(s); names = finger_bone_names(X)
        hb = ad.edit_bones[f'hand.{X}']
        for f in range(1, 6):
            P = FJ[f]; nm = names['th' if f == 1 else f]
            par = hb
            for j in range(3):
                b = ad.edit_bones.new(nm[j]); b.head = P[j]; b.tail = P[j + 1]
                y = (P[j + 1] - P[j]).normalized()
                if f == 1:
                    z = (n * math.cos(math.radians(FB_THB)) + across * math.sin(math.radians(FB_THB)))
                else:
                    z = n.copy()
                z = (z - y * z.dot(y)).normalized()
                b.align_roll(z)
                b.parent = par; b.use_connect = (j > 0); b.use_deform = True
                par = b
    bpy.ops.object.mode_set(mode='OBJECT')
    _finger_weights(arm, body)


def _sstep(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def _finger_weights(arm, body):
    """split each hand bone's (auto) weight between the hand and its finger bones: every vertex follows its nearest
    finger segment, rigidly, with a short smooth blend across each joint; palm-side skin at the MCP bends at the web"""
    me = body.data
    R = np.array([v.co[:] for v in me.vertices])
    gi = {g.name: g.index for g in body.vertex_groups}
    nb = [[] for _ in range(len(R))]
    for e in me.edges:
        a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    for s in 'lr':
        X = s.upper(); names = finger_bone_names(X)
        hg = body.vertex_groups[f'hand.{X}']
        h = np.zeros(len(R))
        for v in me.vertices:
            for g in v.groups:
                if g.group == hg.index: h[v.index] = g.weight
        ids = np.nonzero(h > 1e-4)[0]; P = R[ids]
        across, n, d = (np.array(v[:]) for v in hand_frame_rest(s))
        FJ = {f: [np.array(p[:]) for p in v] for f, v in finger_joints(s).items()}
        hand = np.array(J[f'{s}-hand'][:]); elbow = np.array(J[f'{s}-elbow'][:])
        segs = [('arm', 0, elbow, hand)] + [('palm', f, hand, FJ[f][0]) for f in range(1, 6)]
        segs += [('fing', f, FJ[f][j], FJ[f][j + 1]) for f in range(1, 6) for j in range(3)]
        Dm = []
        for _, _, a0, b0 in segs:
            ab = b0 - a0; t = np.clip(((P - a0) @ ab) / (ab @ ab), 0, 1)
            Dm.append(np.linalg.norm(P - (a0 + t[:, None] * ab), axis=1))
        bi = np.array(Dm).argmin(0)
        lab = np.array([segs[k][1] if segs[k][0] != 'arm' else 0 for k in bi])        # finger (or palm ray) number, 0 = forearm side
        isf = np.array([segs[k][0] == 'fing' for k in bi])
        # thumb: palm-ray verts near the thenar belong to the palm; only verts nearest a thumb segment go to the thumb
        lab = np.where((lab == 1) & ~isf, 0, lab)
        F = np.zeros((len(ids), 1 + 15))       # columns: hand, th1..th3, f2_1..f5_3
        F[:, 0] = 1
        def jointw(Q, Jj, dirv, hw):
            return _sstep(((Q - Jj) @ dirv) / (2 * hw) + 0.5)
        for f in range(1, 6):
            m = lab == f
            if not m.any(): continue
            Q = P[m]; Jf = FJ[f]
            L = [np.linalg.norm(Jf[j + 1] - Jf[j]) for j in range(3)]
            dv = [(Jf[j + 1] - Jf[j]) / L[j] for j in range(3)]
            if f == 1:
                A1 = jointw(Q, Jf[0], dv[0], FB_THH) * _sstep((h[ids][m] - 0.1) / 0.65)
                if FB_WEBB > 0:   # round 36: web skin shared between the thumb metacarpal and the index metacarpal by distance (it was
                    # all on the thumb, so the whole radial back of the hand swung with the thumb and stretched into a flat fin)
                    def _dseg(Q_, a_, b_):
                        ab_ = b_ - a_; t_ = np.clip(((Q_ - a_) @ ab_) / (ab_ @ ab_), 0, 1); return np.linalg.norm(Q_ - (a_ + t_[:, None] * ab_), axis=1)
                    dt_ = _dseg(Q, Jf[0], Jf[1]); di_ = _dseg(Q, hand, FJ[2][0])
                    if FB_WEBCHAIN:   # round 37: distance to the whole thumb chain (the modelled thumb rests close along the index ray)
                        dt_ = np.minimum(dt_, np.minimum(_dseg(Q, Jf[1], Jf[2]), _dseg(Q, Jf[2], Jf[3])))
                    A1 = A1 * _sstep((di_ - dt_) / (2 * FB_WEBB) + 0.5 + FB_WEBO)
            else:
                pr = (Q - Jf[0]) @ dv[0] - FB_PALMSHIFT * np.clip((Q - Jf[0]) @ n, 0, None) - FB_DORSHIFT * np.clip(-(Q - Jf[0]) @ n, 0, None)   # round 35: back-of-hand skin stays with the metacarpal head until past the pivot
                A1 = _sstep(pr / (2 * FB_MCPH) + 0.5)
            bis2 = dv[0] + dv[1]; bis2 /= np.linalg.norm(bis2); bis3 = dv[1] + dv[2]; bis3 /= np.linalg.norm(bis3)
            A2 = np.minimum(jointw(Q, Jf[1], bis2, FB_BLEND * min(L[0], L[1])), A1)
            A3 = np.minimum(jointw(Q, Jf[2], bis3, FB_BLEND * min(L[1], L[2])), A2)
            c0 = 1 + 3 * (f - 1)
            Fm = np.zeros((m.sum(), F.shape[1]))
            Fm[:, 0] = 1 - A1; Fm[:, c0] = A1 - A2; Fm[:, c0 + 1] = A2 - A3; Fm[:, c0 + 2] = A3
            F[m] = Fm
        if FB_SMOOTH:   # thumb/palm seam: smooth the split over a few edge rings so the thumb web stretches instead of tearing
            loc = {int(g): k for k, g in enumerate(ids)}
            nbl = [[loc[j] for j in nb[g] if j in loc] for g in ids]
            th = lab == 1
            zone = np.array([any(th[j] != th[k] for j in nbl[k]) for k in range(len(ids))])
            for _ in range(3):
                z2 = zone.copy()
                for k in np.nonzero(zone)[0]:
                    for j in nbl[k]: z2[j] = True
                zone = z2
            zi = np.nonzero(zone)[0]
            for _ in range(FB_SMOOTH):
                Fn = F.copy()
                for k in zi:
                    if nbl[k]: Fn[k] = 0.5 * F[k] + 0.5 * F[nbl[k]].mean(0)
                F = Fn
            F /= F.sum(1)[:, None]
        cols = [f'hand.{X}'] + names['th'] + [b for f in range(2, 6) for b in names[f]]
        for c, bn in enumerate(cols):
            vg = body.vertex_groups.get(bn) or body.vertex_groups.new(name=bn)
            w = h[ids] * F[:, c]
            for k, i in enumerate(ids):
                if w[k] > 1e-5: vg.add([int(i)], float(w[k]), 'REPLACE')
                elif c == 0: vg.remove([int(i)])
        print('finger weights %s: %d hand verts, thumb %d, fingers %s' % (X, len(ids), int((lab == 1).sum()), [int((lab == f).sum()) for f in range(2, 6)]))


REAL_HEAD = True
EGG = (0.085, 0.099, 0.116)
def _ear_mesh(side, hc, scale=1.25, zc=-0.012, yc=0.012):
    global _TZ
    if _TZ is None:
        _TZ = np.load(os.path.join(MHDATA, 'targets.npz'))
    k = f'targets/ears/{side}-ear-trans-backward'
    idx = _TZ[k + '.index'].astype(int); mag = np.linalg.norm(_TZ[k + '.vector'].astype(float), axis=1)
    core = set(idx[mag > 0.45 * mag.max()].tolist())
    faces = [f for f in _F['body'] if all(i in core for i in f)]
    if not faces: return None
    used = sorted({i for f in faces for i in f}); rm = {v: n for n, v in enumerate(used)}
    P = _V[used] * S
    c = np.array(hc)
    m = P.mean(0); P = (P - m) * scale
    P[:, 1] += c[1] + yc; P[:, 2] += c[2] + zc; P[:, 0] += m[0]
    # attachment side = vertices nearest the head's mid-plane
    sx = np.sign(P[:, 0].mean()); ax = np.abs(P[:, 0] - c[0])
    base = P[ax < np.percentile(ax, 18)]
    a, b, e = EGG
    d = base - c; zu = d[:, 2] / e; kk = 1 - 0.18 * np.maximum(0, -zu)
    inner = 1 - (d[:, 1] / (b * kk)) ** 2 - zu ** 2
    surf = a * kk * np.sqrt(np.clip(inner, 0.02, 1))
    shift = np.median(surf - np.abs(d[:, 0])) - 0.006       # sink the root slightly into the egg
    P[:, 0] += sx * shift
    me = bpy.data.meshes.new(f"ear_{side}")
    me.from_pydata(P.tolist(), [], [[rm[i] for i in f] for f in faces])
    for p in me.polygons: p.use_smooth = True
    return me
