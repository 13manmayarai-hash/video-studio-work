# Street-level detail for the dive: real facades (windows with frames and sills, balconies, shopfronts,
# doors, awnings, floor bands), raised footpaths with kerbs, street lamps, traffic lights and bollards.
# Works on the saved city: plain box buildings near the hero street are swapped for detailed ones.
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix

A = 24 * math.pi / 180
CA, SA = math.cos(A), math.sin(A)
LAND_Z = 2.5
BLOCK, STREET, U0 = 74.0, 20.0, -1400.0
ROAD_HALF = 8.2          # kerb line, measured from the street centre (lanes reach ~7.95)


def _mat(name, col, rough=0.5, metal=0.0, alpha=None, emit=None, estr=0.0, coat=0.0, tiles=None, evar=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if alpha is not None: b.inputs['Alpha'].default_value = alpha
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
        if evar:   # uneven glow, like a lit room seen through glass (bright and dark patches)
            tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = evar
            nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.7
            mr.inputs['To Min'].default_value = estr * 0.15; mr.inputs['To Max'].default_value = estr
            nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs[0], b.inputs['Emission Strength'])
    if tiles:   # paving slabs: brick texture with thin dark joints
        tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick')
        br.inputs['Scale'].default_value = tiles; br.inputs['Mortar Size'].default_value = 0.012
        br.inputs['Color1'].default_value = (*col, 1); br.inputs['Color2'].default_value = (*[c * 0.9 for c in col], 1)
        br.inputs['Mortar'].default_value = (*[c * 0.55 for c in col], 1)
        br.offset = 0.5; br.squash = 1.0
        nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.invert = True
        nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


LIGHT = {'shop': 1.0, 'win': 1.6, 'lamp': 40.0, 'spot': 900.0, 'sign': 5.0, 'litfrac': 0.3}

def _winmat(R, rng):
    r = rng.random()
    if r < LIGHT['litfrac']: return R['lit'] if rng.random() < 0.75 else R['litcool']
    return R['glass'] if r < 0.86 else R['blind']

class Acc:
    def __init__(s): s.v = []; s.f = []; s.n = 0
    def add(s, verts, faces):
        s.v.append(np.asarray(verts, float)); s.f.extend([[i + s.n for i in f] for f in faces]); s.n += len(verts)
    def obj(s, name, mat):
        if s.n == 0: return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.concatenate(s.v).tolist(), [], s.f); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = (0, 0, A)      # built in street (u, v) coordinates
        me.materials.append(mat)
        return o

BOXF = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]

def obox(acc, c, t, n, a, b, h0, h1):
    """box centred on wall point c (u,v), extending +-a along t, from 0..b out along n, z from h0 to h1"""
    cu, cv = c; tu, tv = t; nu, nv = n
    pts = []
    for (sa_, sb_) in ((-a, 0), (a, 0), (a, b), (-a, b)):
        pts.append((cu + sa_ * tu + sb_ * nu, cv + sa_ * tv + sb_ * nv))
    v = [(x, y, h0) for x, y in pts] + [(x, y, h1) for x, y in pts]
    acc.add(v, BOXF)

def oquad(acc, c, t, n, a, off, h0, h1):
    cu, cv = c; tu, tv = t; nu, nv = n
    v = [(cu - a * tu + off * nu, cv - a * tv + off * nv, h0), (cu + a * tu + off * nu, cv + a * tv + off * nv, h0),
         (cu + a * tu + off * nu, cv + a * tv + off * nv, h1), (cu - a * tu + off * nu, cv - a * tv + off * nv, h1)]
    acc.add(v, [(0, 1, 2, 3)])


class Street:
    def __init__(self, uc, vc, urange=(-170, 760), vrange=(-140, 140), seed=5):
        self.uc, self.vc = uc, vc
        self.urange, self.vrange = urange, vrange
        self.rng = np.random.default_rng(seed)
        R = {}
        for k in ('wall', 'glass', 'blind', 'lit', 'litcool', 'shop2', 'signbox', 'frame', 'shop', 'dark', 'awn0', 'awn1', 'awn2', 'rail', 'railglass',
                  'pave', 'kerb', 'pole', 'lampglass', 'sig_r', 'sig_a', 'sig_g', 'door'):
            R[k] = Acc()
        self.R = R
        self.signs = []; self.spots = []
        self.M = {
            'wall': bpy.data.materials.get('clay_white') or _mat('st_wall', (0.84, 0.84, 0.83), 0.75),
            'glass': _mat('st_glass', (0.015, 0.02, 0.026), 0.06, coat=0.0),
            'blind': _mat('st_blind', (0.42, 0.42, 0.41), 0.5),
            'frame': _mat('st_frame', (0.62, 0.63, 0.64), 0.35, metal=0.3),
            'shop': _mat('st_shop', (0.03, 0.028, 0.025), 0.05, emit=(1.0, 0.76, 0.5), estr=LIGHT['shop'], evar=0.35),
            'shop2': _mat('st_shop2', (0.03, 0.03, 0.032), 0.05, emit=(0.85, 0.92, 1.0), estr=LIGHT['shop'], evar=0.35),
            'lit': _mat('st_lit', (0.05, 0.045, 0.04), 0.08, emit=(1.0, 0.78, 0.5), estr=LIGHT['win'], evar=0.6),
            'litcool': _mat('st_litcool', (0.05, 0.05, 0.055), 0.08, emit=(0.88, 0.93, 1.0), estr=LIGHT['win'], evar=0.6),
            'signbox': _mat('st_signbox', (0.03, 0.03, 0.032), 0.4),
            'dark': _mat('st_dark', (0.035, 0.035, 0.038), 0.45),
            'door': _mat('st_door', (0.11, 0.075, 0.05), 0.5),
            'awn0': _mat('st_awn0', (0.07, 0.075, 0.08), 0.85),
            'awn1': _mat('st_awn1', (0.32, 0.12, 0.07), 0.85),
            'awn2': _mat('st_awn2', (0.05, 0.16, 0.14), 0.85),
            'rail': _mat('st_rail', (0.09, 0.09, 0.095), 0.35, metal=0.6),
            'railglass': _mat('st_railglass', (0.55, 0.62, 0.64), 0.05, alpha=0.35),
            'pave': _mat('st_pave', (0.40, 0.40, 0.39), 0.85, tiles=1.4),
            'kerb': _mat('st_kerb', (0.55, 0.55, 0.54), 0.8),
            'pole': _mat('st_pole', (0.12, 0.125, 0.13), 0.4, metal=0.5),
            'lampglass': _mat('st_lampglass', (0.9, 0.9, 0.85), 0.2, emit=(1, 0.86, 0.66), estr=LIGHT['lamp']),
            'sig_r': _mat('st_sig_r', (0.5, 0.02, 0.02), 0.2, emit=(1, 0.05, 0.03), estr=6),
            'sig_a': _mat('st_sig_a', (0.1, 0.07, 0.01), 0.3),
            'sig_g': _mat('st_sig_g', (0.02, 0.1, 0.04), 0.3),
        }

    # ------------------------------------------------------------ buildings
    def _in_region(self, u, v):
        du = u - self.uc; dv = v - self.vc
        return (du > self.urange[0]) & (du < self.urange[1]) & (dv > self.vrange[0]) & (dv < self.vrange[1])

    def swap_buildings(self):
        boxes = []
        for name in ('bld_white', 'bld_hstripe', 'bld_vstripe', 'bld_glass'):
            ob = bpy.data.objects.get(name)
            if not ob: continue
            me = ob.data; nv = len(me.vertices)
            co = np.empty(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            u = co[:, 0] * CA + co[:, 1] * SA; v = -co[:, 0] * SA + co[:, 1] * CA
            inr = self._in_region(u, v)
            par = np.arange(nv)
            def find(a):
                while par[a] != a:
                    par[a] = par[par[a]]; a = par[a]
                return a
            for p in me.polygons:
                vs = p.vertices
                if not inr[vs[0]]: continue
                r0 = find(vs[0])
                for w in vs[1:]:
                    r1 = find(w)
                    if r1 != r0: par[r1] = r0
            comp = {}
            for i in np.where(inr)[0]:
                comp.setdefault(find(i), []).append(i)
            kill = []
            for idx in comp.values():
                if len(idx) != 8: continue          # only plain boxes; round and octagonal towers stay
                cu, cv, cz = u[idx], v[idx], co[idx, 2]
                if not inr[idx].all(): continue
                du = np.ptp(cu); dv = np.ptp(cv)
                if du < 4 or dv < 4: continue
                # must be axis aligned in the street frame
                if not (np.isclose(cu, cu.min(), atol=0.05) | np.isclose(cu, cu.max(), atol=0.05)).all(): continue
                boxes.append((cu.min(), cu.max(), cv.min(), cv.max(), cz.min(), cz.max(), name))
                kill.extend(idx)
            if kill:
                import bmesh
                bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.verts[i] for i in kill], context='VERTS')
                bm.to_mesh(me); bm.free()
        self.boxes = boxes
        for b in boxes: self.building(*b)
        return len(boxes)

    def building(self, u0, u1, v0, v1, z0, z1, src):
        R = self.R; rng = self.rng
        H = z1 - z0
        # core volume
        v = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0), (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
        R['wall'].add(v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        if src == 'bld_glass' or H > 70:
            style = 'curtain' if rng.random() < 0.7 else 'office'
        elif src == 'bld_hstripe':
            style = 'office' if rng.random() < 0.55 else 'res'
        else:
            style = 'res' if rng.random() < 0.7 else 'office'
        ground = z0 < LAND_Z + 0.6
        bal = rng.choice(['concrete', 'glass', 'rails'])
        # four sides: (start corner, direction t, outward normal n, length)
        sides = [((u0, v0), (1, 0), (0, -1), u1 - u0), ((u1, v1), (-1, 0), (0, 1), u1 - u0),
                 ((u1, v0), (0, 1), (1, 0), v1 - v0), ((u0, v1), (0, -1), (-1, 0), v1 - v0)]
        for (p0, t, n, L) in sides:
            self.facade(p0, t, n, L, z0, z1, style, ground, bal)
        # roof coping
        for (p0, t, n, L) in sides:
            c = (p0[0] + t[0] * L / 2, p0[1] + t[1] * L / 2)
            obox(R['wall'], c, t, n, L / 2 + 0.25, 0.25, z1 - 0.6, z1 + 0.35)

    def facade(self, p0, t, n, L, z0, z1, style, ground, bal):
        R = self.R; rng = self.rng
        at = lambda s: (p0[0] + t[0] * s, p0[1] + t[1] * s)
        zg = z0
        if ground:
            zg = z0 + 4.6
            self.shopfront(at, t, n, L, z0)
        fh = 3.3
        nf = int((z1 - 0.8 - zg) // fh)
        if nf <= 0: return
        if style == 'res':
            pitch = 3.0
        elif style == 'office':
            pitch = 1.6
        else:
            pitch = 1.5
        nb = max(1, int(round((L - 1.2) / pitch))); pitch = (L - 1.2) / nb
        cen = [0.6 + pitch * (i + 0.5) for i in range(nb)]
        balcol = set(i for i in range(nb) if (i % 3 == 1)) if (style == 'res' and pitch > 2.3) else set()
        for k in range(nf):
            fb = zg + k * fh
            # floor band
            c = at(L / 2)
            obox(R['wall'], c, t, n, L / 2, 0.14 if style != 'curtain' else 0.09, fb - 0.16, fb + 0.16)
            if style == 'res':
                for i, s in enumerate(cen):
                    c = at(s)
                    if i in balcol and k >= 0:
                        self.balcony(c, t, n, min(pitch - 0.35, 3.2), fb, bal)
                        continue
                    w = min(1.5, pitch - 0.9)
                    self.window(c, t, n, w, fb + 0.95, fb + 2.65)
            elif style == 'office':
                # spandrel then a glass ribbon with mullions
                obox(R['wall'], at(L / 2), t, n, L / 2 - 0.05, 0.1, fb + 0.16, fb + 1.0)
                oquad(_winmat(R, rng), at(L / 2), t, n, L / 2 - 0.3, 0.02, fb + 1.0, fb + fh - 0.16)
                for s in [0.6 + pitch * i for i in range(nb + 1)]:
                    obox(R['frame'], at(s), t, n, 0.045, 0.12, fb + 1.0, fb + fh - 0.16)
                obox(R['frame'], at(L / 2), t, n, L / 2 - 0.3, 0.08, fb + 1.0, fb + 1.06)
            else:
                oquad(_winmat(R, rng), at(L / 2), t, n, L / 2 - 0.2, 0.02, fb + 0.16, fb + fh - 0.16)
                for s in [0.6 + pitch * i for i in range(nb + 1)]:
                    obox(R['frame'], at(s), t, n, 0.035, 0.1, fb + 0.16, fb + fh - 0.16)
                obox(R['frame'], at(L / 2), t, n, L / 2 - 0.2, 0.07, fb + 1.05, fb + 1.12)
        # corner pilasters so walls read as solid
        for s in (0.25, L - 0.25):
            obox(R['wall'], at(s), t, n, 0.25, 0.1, zg, z1 - 0.6)

    def window(self, c, t, n, w, h0, h1):
        R = self.R
        oquad(_winmat(R, self.rng), c, t, n, w / 2, 0.012, h0, h1)
        a = w / 2; fw = 0.07; fd = 0.1
        tu, tv = t
        for sgn in (-1, 1):
            obox(R['frame'], (c[0] + sgn * (a - fw / 2) * tu, c[1] + sgn * (a - fw / 2) * tv), t, n, fw / 2, fd, h0, h1)
        obox(R['frame'], c, t, n, a, fd, h1 - fw, h1)
        obox(R['frame'], c, t, n, a, fd * 0.6, (h0 + h1) / 2 + 0.25, (h0 + h1) / 2 + 0.3)    # transom
        obox(R['frame'], c, t, n, 0.025, fd * 0.6, h0, (h0 + h1) / 2 + 0.25)                 # mullion
        obox(R['wall'], c, t, n, a + 0.15, 0.2, h0 - 0.08, h0 + 0.02)                         # sill

    def balcony(self, c, t, n, w, fb, kind):
        R = self.R
        a = w / 2; d = 1.35
        # french door behind
        oquad(R['glass'], c, t, n, min(a - 0.2, 0.9), 0.012, fb + 0.2, fb + 2.55)
        obox(R['frame'], c, t, n, min(a - 0.2, 0.9), 0.08, fb + 2.5, fb + 2.58)
        obox(R['frame'], c, t, n, 0.03, 0.06, fb + 0.2, fb + 2.5)
        # slab
        obox(R['wall'], c, t, n, a, d, fb - 0.02, fb + 0.2)
        nu, nv = n; tu, tv = t
        front = (c[0] + nu * (d - 0.06), c[1] + nv * (d - 0.06))
        if kind == 'concrete':
            obox(R['wall'], (c[0] + nu * (d - 0.12), c[1] + nv * (d - 0.12)), t, n, a, 0.12, fb + 0.2, fb + 1.15)
            for sg in (-1, 1):
                sc_ = (c[0] + sg * (a - 0.06) * tu, c[1] + sg * (a - 0.06) * tv)
                obox(R['wall'], sc_, t, n, 0.06, d, fb + 0.2, fb + 1.15)
        else:
            if kind == 'glass':
                oquad(R['railglass'], front, t, n, a - 0.05, 0.0, fb + 0.25, fb + 1.05)
            else:
                k = int(w / 0.14)
                for j in range(k + 1):
                    s = -a + 0.05 + (w - 0.1) * j / max(1, k)
                    obox(R['rail'], (front[0] + s * tu, front[1] + s * tv), t, n, 0.012, 0.024, fb + 0.2, fb + 1.05)
            obox(R['rail'], (c[0] + nu * (d - 0.08), c[1] + nv * (d - 0.08)), t, n, a, 0.06, fb + 1.05, fb + 1.1)
            for sg in (-1, 1):
                sc_ = (c[0] + sg * (a - 0.03) * tu, c[1] + sg * (a - 0.03) * tv)
                obox(R['rail'], sc_, t, n, 0.025, d - 0.02, fb + 1.05, fb + 1.1)
                obox(R['rail'], (sc_[0] + nu * (d - 0.06), sc_[1] + nv * (d - 0.06)), t, n, 0.025, 0.05, fb + 0.2, fb + 1.05)

    def shopfront(self, at, t, n, L, z0):
        R = self.R; rng = self.rng
        tu, tv = t
        nb = max(1, int(round((L - 1.0) / 5.2))); pitch = (L - 1.0) / nb
        # fascia / sign band and a slim cornice
        obox(R['wall'], at(L / 2), t, n, L / 2, 0.32, z0 + 3.6, z0 + 4.45)
        obox(R['wall'], at(L / 2), t, n, L / 2 + 0.05, 0.42, z0 + 4.45, z0 + 4.62)
        for i in range(nb + 1):
            s = 0.5 + pitch * i
            obox(R['wall'], at(s), t, n, 0.28, 0.24, z0, z0 + 3.6)       # pilasters
        for i in range(nb):
            s = 0.5 + pitch * (i + 0.5); c = at(s); a = pitch / 2 - 0.3
            kind = rng.random()
            obox(R['dark'], c, t, n, a, 0.08, z0, z0 + 0.45)               # stall riser
            oquad(R['shop'] if rng.random() < 0.7 else R['shop2'], c, t, n, a, 0.02, z0 + 0.45, z0 + 3.5)
            if rng.random() < 0.65:   # lit shop sign on the fascia
                self.signs.append((c, t, n, min(a * 0.8, 2.2), z0 + 4.02))
            obox(R['dark'], c, t, n, a, 0.07, z0 + 2.75, z0 + 2.85)        # transom bar
            obox(R['dark'], c, t, n, a, 0.07, z0 + 3.45, z0 + 3.55)
            # door at one end of the bay: frame, glass, handle
            ds = s - a + 0.65 if rng.random() < 0.5 else s + a - 0.65
            dc = at(ds)
            if kind < 0.18:   # solid street door (flats entrance)
                obox(R['door'], dc, t, n, 0.55, 0.05, z0, z0 + 2.5)
            for sg in (-1, 1):
                obox(R['dark'], (dc[0] + sg * 0.58 * tu, dc[1] + sg * 0.58 * tv), t, n, 0.04, 0.09, z0, z0 + 2.6)
            obox(R['dark'], dc, t, n, 0.62, 0.09, z0 + 2.55, z0 + 2.65)
            hp = (dc[0] + 0.4 * tu, dc[1] + 0.4 * tv)
            obox(R['frame'], hp, t, n, 0.015, 0.12, z0 + 0.8, z0 + 1.5)
            obox(R['frame'], at(s + (0 if ds > s else 0)), t, n, 0.03, 0.07, z0 + 0.45, z0 + 2.75)  # mullion
            if kind > 0.55:   # awning
                acc = R['awn%d' % rng.integers(0, 3)]
                self.awning(acc, c, t, n, a + 0.1, z0 + 3.4, 1.5)

    def awning(self, acc, c, t, n, a, ztop, d):
        cu, cv = c; tu, tv = t; nu, nv = n
        p = lambda s, o, z: (cu + s * tu + o * nu, cv + s * tv + o * nv, z)
        zb = ztop - 0.7
        v = [p(-a, 0.05, ztop), p(a, 0.05, ztop), p(a, d, zb), p(-a, d, zb),
             p(-a, 0.05, ztop + 0.06), p(a, 0.05, ztop + 0.06), p(a, d, zb + 0.06), p(-a, d, zb + 0.06),
             p(-a, d, zb - 0.3), p(a, d, zb - 0.3)]
        f = [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (3, 8, 9, 2)]
        acc.add(v, f)

    # ------------------------------------------------------------ footpaths and street furniture
    def footpaths(self):
        R = self.R
        ku = range(int((self.uc + self.urange[0] - U0) // BLOCK) - 1, int((self.uc + self.urange[1] - U0) // BLOCK) + 2)
        kv = range(int((self.vc + self.vrange[0] - U0) // BLOCK) - 1, int((self.vc + self.vrange[1] - U0) // BLOCK) + 2)
        e = STREET / 2 - ROAD_HALF      # how far the path reaches past the block edge
        rc = 3.0
        for i in ku:
            for j in kv:
                bu0 = U0 + i * BLOCK + STREET / 2 - e; bu1 = U0 + i * BLOCK + BLOCK - STREET / 2 + e
                bv0 = U0 + j * BLOCK + STREET / 2 - e; bv1 = U0 + j * BLOCK + BLOCK - STREET / 2 + e
                cu, cv = (bu0 + bu1) / 2, (bv0 + bv1) / 2
                if not (self.urange[0] - 80 < cu - self.uc < self.urange[1] + 80 and abs(cv - self.vc) < self.vrange[1] + 80):
                    continue
                for (acc, inset, z) in ((R['kerb'], 0.0, LAND_Z + 0.16), (R['pave'], 0.3, LAND_Z + 0.17)):
                    ring = []
                    for (qx, qy, a0) in ((bu1 - rc, bv1 - rc, 0), (bu0 + rc, bv1 - rc, 90), (bu0 + rc, bv0 + rc, 180), (bu1 - rc, bv0 + rc, 270)):
                        for k in range(7):
                            a = math.radians(a0 + 90 * k / 6)
                            ring.append((qx + (rc - inset) * math.cos(a), qy + (rc - inset) * math.sin(a)))
                    m = len(ring)
                    zb = LAND_Z - 0.05
                    v = [(x, y, z) for x, y in ring] + [(x, y, zb) for x, y in ring]
                    f = [tuple(range(m))] + [(k, k + m, (k + 1) % m + m, (k + 1) % m) for k in range(m)]
                    acc.add(v, f)

    def furniture(self):
        R = self.R
        # lamps along both sides of the hero street and the next ones
        for vs in (self.vc - BLOCK, self.vc, self.vc + BLOCK):
            for side in (-1, 1):
                off = side * (ROAD_HALF + 0.7)
                for uu in np.arange(self.uc + self.urange[0], self.uc + self.urange[1], 26.0):
                    if abs(((uu - self.uc) + BLOCK / 2) % BLOCK - BLOCK / 2) < 14: continue   # keep crossings clear
                    self.lamp(uu + (13 if side > 0 else 0), vs + off, -side)
        # traffic lights at the hero crossings, bollards at the corners
        for k in range(-2, 10):
            cu = self.uc + k * BLOCK
            if not (self.urange[0] < cu - self.uc < self.urange[1]): continue
            for vs in (self.vc - BLOCK, self.vc, self.vc + BLOCK):
                for su, sv in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
                    self.signal(cu + su * (ROAD_HALF + 0.6), vs + sv * (ROAD_HALF + 0.6), -sv)
                    for j in range(3):
                        bu = cu + su * (ROAD_HALF + 2.0 + j * 1.6); bv = vs + sv * (ROAD_HALF + 0.45)
                        obox(R['pole'], (bu, bv), (1, 0), (0, 1), 0.09, 0.18, LAND_Z + 0.17, LAND_Z + 1.05)

    def lamp(self, u, v, toward):
        R = self.R
        if abs(v - self.vc) < 12:      # real light pools on the hero street
            self.spots.append((u, v + toward * 2.0))
        obox(R['pole'], (u, v - 0.09), (1, 0), (0, 1), 0.09, 0.18, LAND_Z + 0.17, LAND_Z + 8.0)
        obox(R['pole'], (u, v), (1, 0), (0, toward), 0.05, 2.2, LAND_Z + 7.85, LAND_Z + 7.97)
        hv = v + toward * 2.0
        obox(R['pole'], (u, hv - 0.18 * toward), (1, 0), (0, toward), 0.22, 0.55, LAND_Z + 7.7, LAND_Z + 7.95)
        obox(R['lampglass'], (u, hv - 0.15 * toward), (1, 0), (0, toward), 0.18, 0.48, LAND_Z + 7.64, LAND_Z + 7.7)

    def signal(self, u, v, toward):
        R = self.R
        obox(R['pole'], (u, v - 0.07), (1, 0), (0, 1), 0.07, 0.14, LAND_Z + 0.17, LAND_Z + 3.4)
        # head faces along the street (both ways)
        obox(R['dark'], (u, v - 0.17), (1, 0), (0, 1), 0.12, 0.34, LAND_Z + 2.4, LAND_Z + 3.4)
        for sgn in (-1, 1):
            for j, key in enumerate(('sig_r', 'sig_a', 'sig_g')):
                z = LAND_Z + 3.22 - j * 0.31
                obox(R[key], (u + sgn * 0.125, v - 0.09), (0, 1), (sgn, 0), 0.09, 0.02, z - 0.09, z + 0.09)

    def make_lights(self):
        sc = bpy.context.scene
        ld = bpy.data.lights.new('st_lamp', 'SPOT'); ld.energy = LIGHT['spot']; ld.spot_size = math.radians(115)
        ld.spot_blend = 0.6; ld.color = (1.0, 0.82, 0.6); ld.shadow_soft_size = 0.3
        for (u, v) in self.spots:
            o = bpy.data.objects.new('st_lamp', ld); sc.collection.objects.link(o)
            o.location = (u * CA - v * SA, u * SA + v * CA, LAND_Z + 7.55)
        words = ['CAFE', 'BAKERY', 'BOOKS', 'PHARMACY', 'DELI', 'FLOWERS', 'BAR', 'SHOES', 'OPTICS', 'MARKET', 'NOODLES', 'HARDWARE', 'TAILOR', 'PIZZA', 'GALLERY']
        mats = [_mat('st_sign_w', (0.9, 0.9, 0.9), 0.3, emit=(1, 0.95, 0.88), estr=LIGHT['sign']),
                _mat('st_sign_a', (0.9, 0.6, 0.2), 0.3, emit=(1, 0.62, 0.22), estr=LIGHT['sign']),
                _mat('st_sign_r', (0.8, 0.15, 0.1), 0.3, emit=(1, 0.22, 0.14), estr=LIGHT['sign']),
                _mat('st_sign_b', (0.3, 0.6, 0.9), 0.3, emit=(0.35, 0.7, 1.0), estr=LIGHT['sign'])]
        rot = Matrix.Rotation(A, 3, 'Z')
        for (c, t, n, a, z) in self.signs:
            obox(self.R['signbox'], c, t, n, a, 0.4, z - 0.32, z + 0.32)
            cu = bpy.data.curves.new('sign', 'FONT'); cu.body = str(self.rng.choice(words)); cu.size = 0.42
            cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.01
            ob = bpy.data.objects.new('sign', cu); sc.collection.objects.link(ob)
            cu.materials.append(mats[int(self.rng.integers(0, len(mats)))])
            X = rot @ Vector((t[0], t[1], 0)); Y = Vector((0, 0, 1)); Z = rot @ Vector((n[0], n[1], 0))
            M = Matrix((X, Y, Z)).transposed()
            ob.matrix_world = Matrix.Translation(rot @ Vector((c[0] + n[0] * 0.42, c[1] + n[1] * 0.42, 0)) + Vector((0, 0, z))) @ M.to_4x4()
            # fit long words inside the box
            ob.scale = (min(1.0, 2 * a / max(0.5, 0.3 * len(cu.body))),) * 3

    def build(self):
        n = self.swap_buildings()
        self.footpaths(); self.furniture(); self.make_lights()
        for k, acc in self.R.items():
            acc.obj('street_' + k, self.M[k])
        return n


def clear_road_trees(uc, vc, urange=(-260, 860), vrange=(-230, 230), half=10.8):
    """remove whole tree blobs whose centre stands in a roadway of the detailed area"""
    import bmesh
    for name in ('trees_dark', 'trees_light'):
        ob = bpy.data.objects.get(name)
        if not ob: continue
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
        co = np.array([v.co[:] for v in bm.verts])
        u = co[:, 0] * CA + co[:, 1] * SA; v = -co[:, 0] * SA + co[:, 1] * CA
        inr = (urange[0] < u - uc) & (u - uc < urange[1]) & (vrange[0] < v - vc) & (v - vc < vrange[1])
        seen = np.zeros(len(co), bool); kill = []
        for i in np.where(inr)[0]:
            if seen[i]: continue
            isl = []; stack = [bm.verts[i]]; seen[i] = True
            while stack:
                x = stack.pop(); isl.append(x.index)
                for e in x.link_edges:
                    w = e.other_vert(x)
                    if not seen[w.index]: seen[w.index] = True; stack.append(w)
            cu = u[isl].mean(); cv = v[isl].mean()
            du = abs(((cu - uc) + BLOCK / 2) % BLOCK - BLOCK / 2); dv = abs(((cv - vc) + BLOCK / 2) % BLOCK - BLOCK / 2)
            if du < half or dv < half: kill.extend(isl)
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in kill], context='VERTS')
        bm.to_mesh(ob.data); bm.free()


def detail(uc, vc, **kw):
    s = Street(uc, vc, **kw)
    n = s.build()
    print('street detail: buildings swapped', n)
    return s
