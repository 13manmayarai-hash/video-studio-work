"""Faceless clothed mannequins from the CC0 MakeHuman base mesh, rigged and posed in code."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mhload import load

S = 0.1  # MakeHuman decimetres -> metres
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MHDATA = os.environ.get('MHDATA', '/home/user/mhdata/x/usr/share/makehuman/data')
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


EARS = True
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
