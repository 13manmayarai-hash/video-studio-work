# round 37 (Dec 26): HANDMODEL=1 (default): the MakeHuman hand mesh is replaced by a modelled hand ("Hand Topology Study" by Johnson Martin, Sketchfab, CC BY 4.0; mq/handmodel.py; credit in assets/hands/CREDITS.txt): fitted to the round-36 wrist/knuckles, 189 mm long, hand axis on the forearm axis (straight wrist), joined 4.5 cm above the wrist with a matched cross-section and smoothed seam; finger joint table from the new mesh (axes 40% of the thickness from the back), old MCP/CMC shifts and pivot reshaping off; thumb web weights split by distance to the whole thumb chain (FB_WEBCHAIN); relaxed thumb CMC swing kept small (RELAXTHK); grip rim seat GRIPDOFF -0.012 against the palm strip it crosses (GRIPSEATBAND), natural finger range GBNATR 30-80/35-100/12-70. HANDMODEL=0 = round 36.
# round 36 (Dec 26): hand audit 2. Grip thumb placed by explicit targets (MCP joint on the rim driver face, IP over the inner edge, tip down onto the spoke; pad may squash 3 mm; MCP 5-20, IP 20-60), web weights split thumb/index (FBWEBB), fuller thumb (RHTW 1.0, thenar 5 mm, thumb column 3 mm), first dorsal interosseous bulge 6 mm, web margin deepened 6 mm, fingertip taper 0.85, flatter proximal backs 0.88, sharper PIP/DIP blend (FBBLEND 0.12), fingers less drawn together (GBADD 0.25, GBSEP 1.5 mm), fingers keep 1.5 mm more from the spoke (GBSPKX). Standing: hand keeps its straight line with the forearm (STANDHAND; aiming it down bent the wrist 21 deg radial), relaxed curl index 10/12/8 .. little 22/26/19, fingers together (RELAXADD 1.15), thumb tip beside the index (RELAXTT), right hand mirrored from the left.
# round 35 (Dec 26): hand anatomy audit. mannequin: scale_hands now re-syncs J (finger bones/weights were built at the UNSCALED joints, 10% too far out: PIP bend 15 mm and DIP 18 mm past the mesh knuckles); joint axes moved palm-ward to 42% of finger thickness (_pivot_offsets); reshape_hands (hand 0.96 scale, longer slimmer fingers, thumb metacarpal longer, thenar, knuckle row, nail-loop fix, ulna bump). Grip: rim deeper in the palm (GRIPDOFF -0.032, per-psi seat), joint priors (GB_MT/GB_PT, DIP coupling, natural range first), thumb IP 10-35 prior, dynamic knuckle bulge (GB_KNK). Standing: relax_fingers v35 (fingers together, cascade curl, thumb beside the index).
# round 34 (Dec 25): real finger skeleton (mannequin.add_finger_bones: thumb CMC/MCP/IP + 3 phalanges per finger, MCP pivots ~10 mm in from MakeHuman's web-level joints, rigid per-segment weights with short knuckle blends). Seated grip = bone angles found by search inside human joint ranges (_grip_bones, HandLBS); relaxed standing hand = relax_fingers (bones). Mesh-edit finger curl/thumb push and relax_hands mesh curl are off (FINGERBONES=0 brings back round 33).
# round 29 (Dec 25): _shoulder_even (EVEN*): front-view evening of the side of both shoulder caps (right copied toward the mirrored mean, -40..+10 deg) + Taubin smoothing of the posed skin round both caps: takes out the pointed corner above the right sleeve. TEESUB=1: render subdivision on the baked tee + trousers (the cloth faces are ~3 cm; their corners made the point on the outline).
# round 28 (Dec 25): round shoulder caps (_shoulder_cap, CAP*): each shoulder outline follows the circle fitted to his photo (r ~0.48 head heights),
# standing and seated. Proportions, head and everything else unchanged.
# round 27 (Dec 25): body grid vs his full-body photo: legs ~19 cm longer (MORPH27: 8.76 head heights like his, was 7.87), waist 3.5 cm lower (WAISTDZ,
# garment cut along the band, BANDLOW), torso straighter (VSHAPE, torso-scale-horiz), arms further out (UARMX/UARMXR/FARMX), near shoulder up (CLAVZR), legs lean like his
# (THIGHX/SHINX), trouser legs flare to the hem (TROUSERR), sleeves 2 cm shorter; seated legs re-aimed (SEATTHZ/SEATSHY). Head shape untouched.
# round 26 (Dec 24): SQ off; narrower rounder shoulders (MORPH26 morphs, _round_shoulders RNDN), arms closer (UARMX), tight short
# sleeves (SLEEVEOFF/SLEEVELEN), head 1 cm lower (HEADDZ 0.045->0.035) with collar/neck/chain params moved by the same amount
# The driver: white faceless mannequin from Rajiv's reference (egg head, black fitted tee, silver cross chain,
# grey baggy sweatpants with drawstrings, black sneakers, silver watch). Built on the repo's MakeHuman CC0 pipeline.
import os, sys, math, json
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, kdtree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'mq'))
import mannequin as MQ, mhclothes as MC

MQ.REAL_HEAD = False
WAIST_DZ = float(os.environ.get('WAISTDZ', '-0.035'))
WAIST_DZ_SEAT = float(os.environ.get('WAISTDZSEAT', '0.0'))   # round 27: seated keeps the round-26 waist (lower, the black band rows end up between the thighs)
TRR = [float(v) for v in os.environ.get('TROUSERR', '0.068,0.090,0.100').split(',')]   # round 27: trouser leg radius at the crotch, knee, ankle (was 0.092 all the way): his sweatpants are narrow over the hips and flare to the hem
WAIST_CUT = int(os.environ.get('WAISTCUT', '1'))           # round 27: garment cut along the band heights before the band zone is removed
BAND_LOW = float(os.environ.get('BANDLOW', '0.062'))       # round 27: trouser waistband height (m; was 0.05): his ribbed band is ~0.26 head heights tall   # round 27: trouser waistband / tee hem this much lower on the body (his sits 0.17 head heights lower below the chin)
NECKLEAN = float(os.environ.get('NECKLEAN', '12'))    # round 12: visible neck leans forward (was 7)
NECKLEAN0 = 7.0                                       # the round-11 lean that placed the head (kept, so the head does not move)
TILT = float(os.environ.get('HEADTILT', '4'))
HEAD = [float(v) for v in os.environ.get('HEADR', '0.0835,0.096,0.089,0.146').split(',')]
MQ.EARS = False
FINGER_BONES = int(os.environ.get('FINGERBONES', '1'))   # round 34: real finger skeleton (thumb 3 + 4x3 phalanges) instead of mesh-edit finger curl
MQ.FINGER_BONES = FINGER_BONES
HANDMODEL = int(os.environ.get('HANDMODEL', '1'))   # round 37: 1 = modelled hand (mq/handmodel.py), 0 = round-36 MakeHuman hand

def _pbr(name, rgb, rough, metal=0.0, coat=0.0, noise=0.0, nscale=400.0):
    m = bpy.data.materials.new(name); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.15
    if noise:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = nscale; nz.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = noise; bp.inputs['Distance'].default_value = 0.0005
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
        mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'
        mc.inputs['A'].default_value = (*[c * 0.8 for c in rgb], 1); mc.inputs['B'].default_value = (*[min(1, c * 1.15) for c in rgb], 1)
        nt.links.new(nz.outputs['Fac'], mc.inputs['Factor']); nt.links.new(mc.outputs['Result'], b.inputs['Base Color'])
    return m

_built = False
def _prep():
    global _built, V_mh
    if _built: return
    MQ.morph({**MQ.MALE, 'macrodetails/universal-male-young-maxmuscle-averageweight': 0.45})
    MQ.morph({'torso/torso-vshape-incr': float(os.environ.get('VSHAPE', '0.25')),   # round 27: 0.6->0.25 (his tee runs straighter down to the hem: ~3.5 cm wider at the lower chest)
               'measure/measure-shoulder-dist-incr': 0.2, 'measure/measure-waist-circ-decr': float(os.environ.get('WAISTDECR', '0.3')),   # round 27: 0.6->0.3 (his torso ~3.5 cm wider at the lower chest / waist)
             
              'torso/torso-muscle-dorsi-incr': 0.6, 'armslegs/l-upperarm-shoulder-muscle-incr': 0.7, 'armslegs/r-upperarm-shoulder-muscle-incr': 0.7, 'torso/torso-muscle-pectoral-incr': 0.4, 'hip/hip-scale-horiz-decr': float(os.environ.get('HIPDECR', '0.3'))})   # round 27: 0.7 tried (trouser tops 2 cm narrower) but it narrowed the tee hem 4 cm: kept 0.3
    _m26 = os.environ.get('MORPH26', 'measure/measure-shoulder-dist-decr:0.5,torso/torso-muscle-dorsi-incr:0.4,measure/measure-upperarm-circ-incr:0.4')
    if _m26:   # round 26: extra MakeHuman targets 'name:w,name:w' (narrower, rounder shoulders)
        MQ.morph({kv.split(':')[0]: float(kv.split(':')[1]) for kv in _m26.split(',') if kv})
    _m27 = os.environ.get('MORPH27', 'armslegs/upperlegs-height-incr:1.1,armslegs/lowerlegs-height-incr:1.1,torso/torso-scale-horiz-incr:0.15')
    if _m27:   # round 27 (body grid vs his full-body photo): his mannequin is 8.76 head heights tall, ours was 7.87 (same camera); the
        MQ.morph({kv.split(':')[0]: float(kv.split(':')[1]) for kv in _m27.split(',') if kv})   # difference is in the legs (fingertips and waist sit where his do, in head heights)
    MQ.scale_hands(float(os.environ.get('HANDSCALE', '0.96')))   # round 35: 0.9 -> 0.96 (hand was 9.5% of body height, real ~10.5%)
    if os.environ.get('RESHAPE', '1') == '1': MQ.reshape_hands()   # (round 37: still run with HANDMODEL - it sets the round-36 sizes the new hand is fitted to)   # round 35: palm breadth, finger length/taper, thumb, thenar, knuckles, nails, wrist
    if HANDMODEL:   # round 37: modelled hand (Johnson Martin, CC BY) replaces the MakeHuman hand mesh; joint table from the new mesh
        import handmodel as HM
        HM.install(MQ)
        MQ.FB_MCPSHIFT = 0.0; MQ.FB_CMCSHIFT = 0.0; MQ.FB_PIVF = 0.0; MQ.FB_WEBCHAIN = True    # joints already sit at the knuckles, 40% of the thickness from the back
    _rx = float(os.environ.get('RELAXHANDS', '0' if FINGER_BONES else '0.35'))   # round 34: the relaxed curl is now posed with finger bones (relax_fingers); 0.35 = old mesh curl
    if _rx: MQ.relax_hands(_rx)
    V_mh = np.stack([MQ._V[:, 0], MQ._V[:, 2], -MQ._V[:, 1]], 1)
    # glossy white mannequin skin, like the reference
    MQ.SKIN = _pbr('mannequin_white', (0.82, 0.82, 0.81), 0.42, coat=0.08)
    _built = True

def _attach(ob, arm, bone):
    mw = ob.matrix_world.copy()
    ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
    ob.matrix_world = mw

def _tube(name, pts, r, mat, col, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu); col.objects.link(ob); cu.materials.append(mat)
    return ob

def _ear_set(frac=0.06):
    s = set()
    for side in 'lr':
        k = f'targets/ears/{side}-ear-trans-backward'
        idx = MQ._TZ[k + '.index'].astype(int); mag = np.linalg.norm(MQ._TZ[k + '.vector'].astype(float), axis=1)
        s.update(idx[mag > frac * mag.max()].tolist())
    return s

# ---- head shape (round 9: chin traced from his side photo; round 10: broader chin pad, thicker neck, nape) ----------------------------------------------------
CHIN_TAPER = float(os.environ.get('CHINTAPER', '0'))   # front view: how much the lower face narrows toward the chin
CHIN_M = float(os.environ.get('CHINM', '2.5'))            # only used when CHIN_K = 0: chin fades toward the cheeks as rho^m
CHIN_SMOOTH = float(os.environ.get('CHINSMOOTH', '4'))    # degrees of blur on the traced profile: rounds the chin corner
CHIN_K = float(os.environ.get('CHINK', '1'))              # side-to-side spread of the traced chin: w = 1 - x^(2k), 1 = narrow
JAW_FILL = float(os.environ.get('JAWFILL', '0.05'))          # front view: fuller lower face (soft U instead of a V)
JAW_Z = [float(v) for v in os.environ.get('JAWZ', '-0.05,-0.75').split(',')]
JAW_LIFT = float(os.environ.get('JAWLIFT', '0.12'))          # underside behind the chin rises toward the neck (no bulge under the jaw)
JAW_LIFT_Y = [float(v) for v in os.environ.get('JAWLIFTY', '-0.7,0.4').split(',')]
CHIN_PAD = float(os.environ.get('CHINPAD', '0.06'))         # front view: broader, flatter chin pad (smooth x-scale of the bottom of the head)
CHIN_PAD_Z = [float(v) for v in os.environ.get('CHINPADZ', '-0.6,-1.0').split(',')]
BACK_LIFT_CUT = float(os.environ.get('BACKLIFTCUT', '0.8'))   # back of the skull: less of the jaw lift, so the skull comes down to the nape
BACK_LOW = float(os.environ.get('BACKLOW', '0.0'))        # lower back of the skull carries down to the nape
BACK_TUCK = float(os.environ.get('BACKTUCK', '0.07'))         # back of the jaw tucks in above the neck
NECK_TAPER = float(os.environ.get('NECKTAPER', '0.22'))       # neck: how much slimmer at the top than at the base
NECK_DEPTH = float(os.environ.get('NECKDEPTH', '0.03'))       # neck: front-back depth growth toward the top
NECK_RINGS = int(os.environ.get('NECKRINGS', '128'))         # rings in the neck tube (round 12: denser, for the nape fillet; round 13: 128, the diagonal neck muscles need it)
NECK_N = int(os.environ.get('NECKN', '128'))                 # round 13: points round each neck ring (was 64): no stair-step shading along the diagonal muscles
NECK_PIV = float(os.environ.get('NECKPIV', '0.76'))           # height (fraction of the tube) the lean turns about: near the nape join
NAPE_K = float(os.environ.get('NAPEK', '0.032'))              # size of the fillet where the back of the neck flows into the skull (m)
NAPE_DIVE = float(os.environ.get('NAPEDIVE', '0.002'))       # above the fillet the neck skin slips this far under the head surface (m)
NAPE_DW = float(os.environ.get('NAPEDW', '0.02'))            # ... easing in over this much radial depth (m)
NAPE_Y = [float(v) for v in os.environ.get('NAPEY', '-0.045,0.0').split(',')]   # head-local y over which the blend fades in (round 14: starts further forward, -0.02,0.015 before: the throat top now flows into the jaw underside with no knob; the chin overhang (y -0.06) stays clear)   # round 22: -0.02,0.02 -> -0.045,0.0 (the throat top also blends into the jaw underside: a round corner, no peak, in the side view)
NAPE_PIVUP = float(os.environ.get('NAPEPIVUP', '0.02'))
NAPE_IN = float(os.environ.get('NAPEIN', '0.0004'))         # the blend meets the head this far under its surface (m)
NECK_WX = float(os.environ.get('NECKWX', '1.04'))              # round 12: left-right widening of the neck at the side collar line (front view)
NECK_WL = float(os.environ.get('NECKWL', '0.028'))            # ... grown over this height above it (about the bottom 30% of the visible neck, m)
NECK_WDROP = float(os.environ.get('NECKWDROP', '0.165'))       # side collar line below the chin, head heights (as COLLARDROP's side value)      # blend pivot: this far above where the neck axis enters the head (m)
# side silhouette traced from his green side photo: R(a) = c0 + sum ck cos(ka) + sk sin(ka) around the photo head's
# centre, a = 0 toward the face, +90 deg up; metres for a 0.237 m crown-to-chin head (scaled to our head below)
_CHIN_REF = np.array([0.111316, 0.005833, 0.003727, -0.006464, -0.007349, -0.004566, -0.000486, -0.004329, 0.001684,
    0.000374, 0.002498, 0.002427, 0.000028, -0.000268, -0.000305, 0.001108, -0.000488, -0.000925, -0.000917, -0.000599,
    0.000172, -0.000008, 0.000621, 0.000036, 0.000004, 0.000501, 0.000329, 0.000010, -0.000535, -0.000133, -0.000056,
    -0.000213, 0.000095, 0.000100, 0.000037, -0.000020, 0.000130, 0.000131, -0.000118, -0.000072, -0.000008, -0.000035,
    -0.000011, 0.000032, 0.000040, -0.000020, -0.000013, 0.000042, 0.000003])

def _ss5(e0, e1, t):
    """smootherstep (C2): plain smoothstep leaves faint reflection lines on the satin finish"""
    u = np.clip((t - e0) / (e1 - e0), 0, 1); return u * u * u * (u * (6 * u - 15) + 10)

def _head_base(P):
    """egg head without a chin: round back of the skull, soft ear bump, long lower half. P = unit-sphere points (n,3)."""
    G = lambda x, s: np.exp(-(x / s) ** 2)
    x, y, z = P[:, 0].copy(), P[:, 1].copy(), P[:, 2].copy()
    back = _ss5(-0.35, 0.35, y)                      # 0 at the face, 1 at the back of the head
    y *= 1 - BACK_TUCK * back * _ss5(-0.1, -0.9, z)  # back of the jaw tucks in above the neck
    y *= 1 + 0.10 * back * G(z - 0.1, 0.75)          # fuller, round back of the skull
    y *= 1 + BACK_LOW * back * G(z + 0.6, 0.3)       # lower back of the skull carries down into the nape (no step at the neck)
    x += np.sign(x) * EAR_OLD * _ss5(0.5, 0.85, np.abs(x)) * G(y - 0.12, 0.2) * G(z + 0.05, 0.22)   # old faint ear bump (round 16: off, _ear_bump replaces it)
    zs = HEAD[3] + (HEAD[2] - HEAD[3]) * _ss5(-0.6, 0.6, z)
    zs = zs * (1 - JAW_LIFT * _ss5(JAW_LIFT_Y[0], JAW_LIFT_Y[1], P[:, 1]) * (1 - BACK_LIFT_CUT * _ss5(0.1, 0.8, P[:, 1])) * _ss5(-0.3, -0.9, z))
    return np.stack([x * HEAD[0], y * HEAD[1], z * zs], 1)

def _chin_D(sector=(-80, 15), fade=25, n=1440):
    """D(theta): fraction by which the midline moves radially so the face + chin follow the traced side photo.
    theta is the angle on the unit sphere's midline: y = -cos(theta), z = sin(theta)."""
    th = np.linspace(-np.pi, np.pi, n, endpoint=False)
    Pb = _head_base(np.stack([0 * th, -np.cos(th), np.sin(th)], 1))
    fb, ub = -Pb[:, 1], Pb[:, 2]; phb, rb = np.arctan2(ub, fb), np.hypot(fb, ub)
    a = np.linspace(-np.pi, np.pi, 4000, endpoint=False); ra = np.full_like(a, _CHIN_REF[0])
    for k in range(1, (len(_CHIN_REF) - 1) // 2 + 1): ra += _CHIN_REF[2*k-1] * np.cos(k*a) + _CHIN_REF[2*k] * np.sin(k*a)
    fr, ur = ra * np.cos(a), ra * np.sin(a)
    t = -math.radians(TILT); fr, ur = fr * math.cos(t) - ur * math.sin(t), fr * math.sin(t) + ur * math.cos(t)  # undo the head tilt
    k_ = (HEAD[2] + HEAD[3]) / (ur.max() - ur.min()); fr *= k_; ur *= k_     # photo head scaled to our head height
    ur += ub.max() - ur.max()                                                # same crown height
    def front_at(f, u):
        s = f > 0; i = np.argsort(u[s]); return np.interp(0.0, u[s][i], f[s][i])
    fr += front_at(fb, ub) - front_at(fr, ur)                                # same face front at mid height
    phr = np.arctan2(ur, fr); o = np.argsort(phr)
    r_ref = np.interp(phb, phr[o], np.hypot(fr, ur)[o], period=2 * np.pi)
    deg = np.degrees(phb); lo, hi = sector
    w = _ss5(lo - fade, lo, deg) * (1 - _ss5(hi, hi + fade, deg))           # photo only from under the jaw to mid-face
    D = (rb + w * (r_ref - rb)) / rb - 1
    if CHIN_SMOOTH:                                                          # circular blur: rounds the chin corner a little
        sig = CHIN_SMOOTH / (360 / n); g = np.exp(-0.5 * (np.arange(-4*int(sig)-1, 4*int(sig)+2) / sig) ** 2); g /= g.sum()
        D = np.convolve(np.concatenate([D[-len(g):], D, D[:len(g)]]), g, 'same')[len(g):-len(g)]
    return th, D

EAR_OLD = float(os.environ.get('EAROLD', '0'))                # round 16: the old 3 mm ear bump in _head_base (was 0.035, unit sphere)
EAR_A = float(os.environ.get('EARA', '0.014'))   # round 24: 0.007->0.014 (his ear reads as a clear raised oval with a soft shadow behind it)   # round 19: 0.008->0.007               # round 16 (his side photo shows a soft oval ear): outward height of the ear bump (m)   # round 20: 0.007->0.0095 (ear reads in the side view)   # round 22: 0.0095 -> 0.007 (a smaller ear bump, like his side photo)
EAR_HU = [float(v) for v in os.environ.get('EARHU', '0.515,-0.08').split(',')]   # round 23: 0.48,-0.136 -> 0.515,-0.08 (his side photo is turned ~20 deg to the camera, which pushes the ear back in the picture; seen from that angle the ear now lands where his is)   # ... its centre traced from the side photo: h (crown 0 -> chin 1), u (forward of the head's front-back middle), head heights
EAR_R = [float(v) for v in os.environ.get('EARR', '0.135,0.078').split(',')]       # ... half-height and half-width (head heights)
EAR_ROT = float(os.environ.get('EARROT', '15'))               # ... long axis leans back at the top (deg), like his photo
EAR_COMP = float(os.environ.get('EARCOMP', '0.0'))   # round 19: 0.035->0 (left a dent above/below the ear in the front outline); EAR_SIL does the job           # ... head narrowed by this fraction at ear height (Gaussian in h) so the front outline stays his
EAR_COMPW = float(os.environ.get('EARCOMPW', '0.10'))
EAR_SIL = float(os.environ.get('EARSIL', '1.0'))               # round 19: 1 = front-view outline at ear height matched to the head without ears (smooth egg)
EAR_SILS = float(os.environ.get('EARSILS', '0.008'))           # ... and smoothed over this height (m), so no line runs across the side of the head   # round 24: 0.015 -> 0.008 (stronger ear: front outline kept within 1 mm of v23)   # round 22: 0.002 -> 0.015 (grid side: dark hollow round the temple/ear came from the ear draw-in packed into a thin band; spread over 15 mm it is a smooth ear bump)
EAR_SILE = float(os.environ.get('EARSILE', '0.001'))           # ... after an opening of this half-width (m)
EAR_SILD = float(os.environ.get('EARSILD', '1.6'))             # ... camera distance for that outline (m; the front review camera)
EAR_SILU = [float(v) for v in os.environ.get('EARSILU', '0.08,0.22').split(',')]   # ... the matching draws in the sides behind the face; faded out between these u (in front of the middle, head heights)
EAR_SILW = float(os.environ.get('EARSILW', '0.12'))              # round 23: front-back half-width of the ear's draw-in window (head heights); 0 = whole section behind the face
EAR_C = float(os.environ.get('EARC', '0.15'))   # round 24: 0.45->0.15 (rounder oval, no pointed top)                  # round 18: C-bend of the ear bump (fraction of its half-width at its ends)
EAR_P = float(os.environ.get('EARP', '2.5'))   # round 24: 1.0->2.5 (plateau with a soft but defined rim)   # round 19: 2.0->1.0 (softer underside: no dark dot below the ear)                  # ... profile exp(-e^p), e = elliptic radius^2: a soft plateau, no edge
EAR_PF = float(os.environ.get('EARPF', '1.6'))               # round 24: profile power at the ear's front edge (EARP at its back): soft toward the face, crisp rim at the back

FOREHEAD = float(os.environ.get('FOREHEAD', '0.05'))          # round 16: upper forehead slopes back a little (fraction of its distance in front of the head's middle)
FOREHEAD_H = [float(v) for v in os.environ.get('FOREHEADH', '0.03,0.14,0.22,0.40').split(',')]   # ... ramps in, full, full, gone (h: crown 0 -> chin 1)

def _forehead(Q):
    """round 16 (his side photo: the face reads as one long plane that runs on up into the crown; our upper forehead
    sat ~0.03 head heights further forward at h 0.12-0.25, where his edge is seen just above and below the phone
    button): the front of the upper forehead is drawn back toward the head's middle by up to FOREHEAD. Smooth in h,
    and faded in from the sides (C2), so no line at the temples. The face below h 0.40, chin and crown are unchanged."""
    if FOREHEAD <= 0: return Q
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    yc = (Q[:, 1].min() + Q[:, 1].max()) / 2; h = (top - Q[:, 2]) / H
    r = FOREHEAD * _ss5(FOREHEAD_H[0], FOREHEAD_H[1], h) * (1 - _ss5(FOREHEAD_H[2], FOREHEAD_H[3], h))
    wf = _ss5(0.0, 0.35, (yc - Q[:, 1]) / H)
    Q[:, 1] = yc + (Q[:, 1] - yc) * (1 - r * wf)
    return Q

def _ear_bump(Q, P0):
    """round 16: soft oval ear bump on each side of the head, placed in the head's own frame (after the tilt), at the
    height and front-back place of the ear in his side photo. Pushes the side surface outward (x) only; smooth, no rim."""
    if EAR_A <= 0: return Q
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    yc = (Q[:, 1].min() + Q[:, 1].max()) / 2
    dy = Q[:, 1] - (yc - EAR_HU[1] * H); dz = Q[:, 2] - (top - EAR_HU[0] * H)
    f = math.radians(EAR_ROT); a = dy * math.sin(f) + dz * math.cos(f); b = dy * math.cos(f) - dz * math.sin(f)
    b = b - EAR_C * EAR_R[1] * H * (a / (EAR_R[0] * H)) ** 2                    # round 18: bent into a short C (ends curve back), not a straight sliver
    e = (a / (EAR_R[0] * H)) ** 2 + (b / (EAR_R[1] * H * (1 + 0.12 * np.clip(a / (EAR_R[0] * H), -1, 1)))) ** 2
    bf = _ss5(-0.6, 0.6, b / (EAR_R[1] * H))                                   # round 24: 0 at the ear's front edge, 1 at its back edge
    pe = EAR_PF + (EAR_P - EAR_PF) * bf                                        # soft front edge (no line in the front view), defined back rim (soft shadow behind it)
    bump = np.exp(-e ** pe) * _ss5(0.5, 0.8, np.abs(P0[:, 0]))
    h = (top - Q[:, 2]) / H                                                    # the head is a touch narrower at ear height, so the ears
    Q[:, 0] *= 1 - EAR_COMP * np.exp(-((h - EAR_HU[0]) / EAR_COMPW) ** 2)      # do not widen the front-view outline (his front photos)
    Qr = Q.copy()
    Q[:, 0] += np.sign(Q[:, 0]) * EAR_A * bump
    if EAR_SIL > 0:                                                            # round 19: front-view outline kept exactly the smooth egg
        u = (yc - Q[:, 1]) / H                                                 # of the head without the ears: the side of the head behind the
        wy = 1 - _ss5(EAR_SILU[0], EAR_SILU[1], u)                             # face is drawn in, height by height, by just what the ear adds
        if EAR_SILW > 0:                                                       # round 23: only round the ear (front-back Gaussian window), so the
            wy = wy * np.exp(-((Q[:, 1] - (yc - EAR_HU[1] * H)) / (EAR_SILW * H)) ** 2)   # back of the skull behind the ear keeps its full width (no dent)
        D = EAR_SILD; zc = top - 0.165                                         # as seen from the front camera (perspective, D m away)
        pw = D / (D + Q[:, 1] - yc); zp = zc + (Q[:, 2] - zc) * pw
        f = np.ones(len(Q)); Qe = Q.copy()
        for _ in range(8):                                                     # to the widest point (the face front keeps its width)
            r = _sil_width(Qr * pw[:, None], Q * pw[:, None], zp)
            f *= r; Q[:, 0] = Qe[:, 0] * (1 - EAR_SIL * wy * (1 - f))
        if EAR_SILS > 0:                                                       # the draw-in smoothed over height (Gaussian, EAR_SILS m), so it
            zg = np.arange(zp.min() - 0.03, zp.max() + 0.03, 0.0005)          # leaves no line across the side of the head
            fg = np.array([f[np.abs(zp - z) < 0.0006].min() if np.any(np.abs(zp - z) < 0.0006) else 1.0 for z in zg])
            k = np.exp(-0.5 * (np.arange(-int(4 * EAR_SILS / 0.0005), int(4 * EAR_SILS / 0.0005) + 1) * 0.0005 / EAR_SILS) ** 2); k /= k.sum()
            from scipy.ndimage import minimum_filter1d                         # opening first (min filter of the draw-in), so the smoothing
            d = minimum_filter1d(1 - fg, 2 * int(EAR_SILE / 0.0005) + 1, mode='nearest')   # never draws in more than needed: no dent,
            fg = 1 - np.convolve(np.pad(d, len(k) // 2, mode='edge'), k, 'valid')            # at most a faint smooth fullness
            Q[:, 0] = Qe[:, 0] * (1 - EAR_SIL * wy * (1 - np.interp(zp, zg, fg)))
    return Q

def _sil_width(Qr, Q, z):
    """round 19: ratio (<= 1) of the reference half-width to the current half-width of the front-view outline at each
    point's height (max |x| in 1 mm height steps over a 3 mm window, smoothed): Q and Qr share z."""
    zg = np.arange(z.min() - 0.002, z.max() + 0.002, 0.001)
    o = np.argsort(z); zs = z[o]; ar, aq = np.abs(Qr[o, 0]), np.abs(Q[o, 0])
    i0 = np.searchsorted(zs, zg - 0.0015); i1 = np.searchsorted(zs, zg + 0.0015)
    Sr = np.array([ar[a:b].max() if b > a else np.nan for a, b in zip(i0, i1)])
    Sq = np.array([aq[a:b].max() if b > a else np.nan for a, b in zip(i0, i1)])
    rat = np.where(np.isfinite(Sr) & np.isfinite(Sq) & (Sq > 1e-6), Sr / np.maximum(Sq, 1e-6), 1.0)
    rat = np.clip(rat, 0.9, 1.01)                                              # may give back a little where an earlier pass took too much
    k = np.exp(-0.5 * (np.arange(-6, 7) / 1.5) ** 2); k /= k.sum()
    rat = 1 - np.convolve(np.pad(1 - rat, 6, mode='edge'), k, 'valid')
    return np.interp(z, zg, rat)

KEEL = float(os.environ.get('KEEL', '1.1'))   # round 19: 0.38->1.1, KEELA 0.25->0.30, KEELX 0.20,0.50->0.25,0.55, KEELH fade 0.62-0.82 -> 0.66-0.84 (his front: broad dark band down the face middle, shaded ~0.73 of the lit side)                  # round 17 (his front photos: the shading boundary runs down the face's centre line): soft keel, slope of the pull-back (head heights per head height off the centre line)   (round 18: 0.5->0.38, KEELA 0.11->0.25, KEELX 0.10,0.30->0.20,0.50, KEELH fades out at h 0.62-0.82: broad soft gradient, no crease or chin dimple)
KEEL_A = float(os.environ.get('KEELA', '0.30'))               # ... rounded apex: half-width of the soft ridge (head heights); larger = softer, no crease
KEEL_H = [float(v) for v in os.environ.get('KEELH', '-0.2,-0.1,0.6,0.95').split(',')]   # ... fades in over the forehead top, full brow->chin, fades out under the chin (h: crown 0 -> chin 1)   # round 20: fade 0.66-0.84 -> 0.6-0.95 (no ledge across the lower cheeks)
KEEL_F = [float(v) for v in os.environ.get('KEELF', '-0.3,0.35').split(',')]   # ... front weight: 0 at this distance in front of the head's front-back middle, 1 at the second (head heights)   # round 20: -0.05,0.3 -> -0.3,0.35 (the steep ramp squeezed the side of the head into a crisp vertical line in side view)
KEEL_X = [float(v) for v in os.environ.get('KEELX', '0.25,0.55').split(',')]   # ... the V's slope tapers off between these distances off the centre line (head heights), so the cheeks keep their own turn

def _keel(Q):
    """round 17: horizontal sections of the face front become a soft wide V with a rounded apex on the centre line, so
    under a side key the shadow edge falls down the middle of the face (his front photos). Points off the centre line
    move straight back (+y) only: the midline (side profile) and the front-view outline width are unchanged."""
    if KEEL <= 0: return Q
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    yc = (Q[:, 1].min() + Q[:, 1].max()) / 2; h = (top - Q[:, 2]) / H
    u = np.abs(Q[:, 0]) / H; a = KEEL_A
    ut = np.linspace(0, 1.0, 2001)                                            # slope of the V: 0 on the line (rounded apex), ~1 off it,
    sl = ut / np.sqrt(ut * ut + a * a) * (1 - _ss5(KEEL_X[0], KEEL_X[1], ut))   # tapering to 0 toward the cheeks (C2: no crease)
    gt = np.concatenate([[0], np.cumsum((sl[1:] + sl[:-1]) / 2 * np.diff(ut))])
    g = np.interp(u, ut, gt)
    wh = _ss5(KEEL_H[0], KEEL_H[1], h) * (1 - _ss5(KEEL_H[2], KEEL_H[3], h))
    wf = _ss5(KEEL_F[0], KEEL_F[1], (yc - Q[:, 1]) / H)
    Q[:, 1] += KEEL * H * g * wh * wf
    return Q

JAW_IN = float(os.environ.get('JAWIN', '0.25'))               # round 17 (his side photo: the chin flows into a jawline running back and up to below the ear): below/behind the line the side of the head turns in by this fraction   # round 22: 0.35 -> 0.25 (softer jaw diagonal in the side view; the front outline is unchanged)
JAW_OUT = float(os.environ.get('JAWOUT', '0.0'))             # ... above/in front of it the lower face side is this much fuller (a flatter jaw plane down to the edge)
JAW_OUTH = [float(v) for v in os.environ.get('JAWOUTH', '0.74,0.88').split(',')]   # ... the fullness grows in over these heights (h: crown 0 -> chin 1)
JAW_OUTU = [float(v) for v in os.environ.get('JAWOUTU', '0.32,0.18').split(',')]   # ... and fades out toward the chin front between these u (the chin tip stays slim)
JAW_W = [float(v) for v in os.environ.get('JAWW', '0.05,0.14').split(',')]   # ... soft edge: the turn starts this far above the line and is full this far below it (head heights)   # round 22: 0.02,0.05 -> 0.05,0.14 (grid side: dark diagonal along the jaw; a wider, softer turn-in)
JAW_LINE = os.environ.get('JAWLINE', '0.33,1.0;0.15,0.985;0.05,0.955;0.0,0.92;-0.03,0.86;-0.06,0.77;-0.085,0.70')   # (u, h) traced on his side photo: chin corner -> under the ear
JAW_TOP = [float(v) for v in os.environ.get('JAWTOP', '0.70,0.82').split(',')]   # ... the whole effect fades out above the ear's lower end (h)
PIT = [float(v) for v in os.environ.get('PIT', '0.8,-0.11,0.79,0.07').split(',')]   # round 19 (pit under the ear where the jaw edge ends at the neck): jaw turn-in and ledge eased by this fraction in a soft round patch at (u, h), radius (head heights)
JAW_UB = [float(v) for v in os.environ.get('JAWUB', '-0.22,-0.07').split(',')]   # ... and fades out behind these u (back of the skull, the join with the back of the neck)

def _pitw(u, h):
    return 1 - PIT[0] * np.exp(-((u - PIT[1]) ** 2 + (h - PIT[2]) ** 2) / PIT[3] ** 2)

def _jaw_dist(u, h):
    """signed distance (head heights) in the side view from (u, h) to the traced jawline; + below / behind it"""
    L = np.array([[float(a) for a in p.split(',')] for p in JAW_LINE.split(';')])
    t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))]); ts = np.linspace(0, t[-1], 400)
    lu, lh = np.interp(ts, t, L[:, 0]), np.interp(ts, t, L[:, 1])
    k = np.exp(-0.5 * (np.arange(-30, 31) / 10.0) ** 2); k /= k.sum()                # smooth the corners of the traced polyline
    pad = lambda a: np.concatenate([2 * a[0] - a[30:0:-1], a, 2 * a[-1] - a[-2:-32:-1]])
    lu, lh = np.convolve(pad(lu), k, 'valid'), np.convolve(pad(lh), k, 'valid')
    tu, th = np.gradient(lu), np.gradient(lh); tn = np.hypot(tu, th); tu, th = tu / tn, th / tn
    d = np.empty(len(u))
    for i0 in range(0, len(u), 20000):
        du = u[i0:i0+20000, None] - lu[None]; dh = h[i0:i0+20000, None] - lh[None]
        j = np.argmin(du * du + dh * dh, 1); r = np.arange(len(j))
        d[i0:i0+20000] = -(tu[j] * dh[r, j] - th[j] * du[r, j])                    # + on the lower / back side
    return d

def _jawline(Q):
    """round 17: a soft jaw edge running from the chin corner back and up to below the ear (traced on his side photo):
    above/in front of the line the lower face side is a touch fuller, below/behind it the side turns in toward the
    neck, so the chin's underside edge carries on up the jaw. Left-right (x) scaling only: the side profile (midline)
    is unchanged; the edge is a smooth C2 ramp a few centimetres wide, not a crease."""
    if JAW_IN <= 0 and JAW_OUT <= 0: return Q
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    yc = (Q[:, 1].min() + Q[:, 1].max()) / 2; h = (top - Q[:, 2]) / H; u = (yc - Q[:, 1]) / H
    d = _jaw_dist(u, h); s = _ss5(-JAW_W[0], JAW_W[1], d)
    wt = _ss5(JAW_TOP[0], JAW_TOP[1], h) * _ss5(JAW_UB[0], JAW_UB[1], u) * _pitw(u, h)   # not above the ear's lower end, not round the back of the skull / into the nape join
    out = JAW_OUT * _ss5(JAW_OUTH[0], JAW_OUTH[1], h) * _ss5(JAW_OUTU[0], JAW_OUTU[1], u) * (1 - s)
    Q[:, 0] *= 1 + wt * (out - JAW_IN * s)
    return Q

LEDGE = float(os.environ.get('LEDGE', '0.006'))               # round 18 (inspector: jawline invisible): below/behind the jawline the under-jaw and neck-top surface moves in and back this far (m): a rounded ledge   # round 22: 0.008 -> 0.006 (softer jaw ledge)
LEDGE_W = [float(v) for v in os.environ.get('LEDGEW', '0.0,0.09').split(',')]   # ... it starts on the line and is full this far below it (head heights): a rounded edge, not a crease   # round 22: 0.0,0.045 -> 0.0,0.09 (softer jaw ledge)
CHIN_OH = [float(v) for v in os.environ.get('CHINOH', '0.0008,0.003').split(',')]   # ... chin tip moved forward, down (m): the under-chin crescent shows from the front
CHIN_OHR = float(os.environ.get('CHINOHR', '0.07'))           # ... radius of that move round the chin corner (head heights)

def _jawledge(Q):
    """round 18 (his green side photo: a soft shadow line from under the chin back and up to below the ear; his front photo:
    a soft crescent under the chin tip): along the traced jawline the under-jaw / neck-top surface is pulled in (x toward
    the centre) and back (+y) by LEDGE, ramping in (C2) from the line to LEDGE_W below it, so the jaw edge becomes a rounded
    ledge that catches the light above and shadow below. The chin tip moves a few mm forward and down (Gaussian round the
    chin corner). The face above the line (front outline, side profile of the face) is unchanged."""
    if LEDGE <= 0 and CHIN_OH[0] <= 0: return Q
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    yc = (Q[:, 1].min() + Q[:, 1].max()) / 2; h = (top - Q[:, 2]) / H; u = (yc - Q[:, 1]) / H
    d = _jaw_dist(u, h); s = _ss5(LEDGE_W[0], LEDGE_W[1], d)
    wt = _ss5(JAW_TOP[0], JAW_TOP[1], h) * _ss5(JAW_UB[0], JAW_UB[1], u) * _pitw(u, h)
    L = LEDGE * s * wt; ax = np.abs(Q[:, 0])
    Q[:, 0] -= np.sign(Q[:, 0]) * L * ax / (ax + 0.012)                        # in (none on the midline: no crease there)
    Q[:, 1] += L                                                                 # and back
    g = np.exp(-((u - 0.33) ** 2 + (h - 0.99) ** 2) / CHIN_OHR ** 2) * (1 - _ss5(0.08, 0.22, ax / H))
    Q[:, 1] -= CHIN_OH[0] * g; Q[:, 2] -= CHIN_OH[1] * g
    return Q

CHIN_UP = float(os.environ.get('CHINUP', '0.016'))   # round 22: 0.04->0.016, CHINUPD 0.13,0.32->0.15,0.34 (grid: our underside climbed 14 mm to the neck in a peak, his ~8 mm, nearly level)             # round 21 (his words: chin 'slightly curved downwards not upwards'; his side photo: behind the chin's low point the underside rises back to the neck, slope ~0.5): the jaw underside behind the chin is lifted by this (head heights), so the chin's lowest, roundest part sits at its bottom and the tip points down
CHIN_UPD = [float(v) for v in os.environ.get('CHINUPD', '0.15,0.34').split(',')]   # ... the lift grows in between these distances behind the face front (head heights)
CHIN_UPX = [float(v) for v in os.environ.get('CHINUPX', '0.12,0.32').split(',')]   # ... full near the midline, gone at these distances off it (head heights)

def _chin_under(Q):
    if CHIN_UP <= 0: return Q
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    h = (top - Q[:, 2]) / H; d = (Q[:, 1] - Q[:, 1].min()) / H; ax = np.abs(Q[:, 0]) / H
    Q[:, 2] += CHIN_UP * H * _ss5(CHIN_UPD[0], CHIN_UPD[1], d) * _ss5(0.84, 0.95, h) * (1 - _ss5(CHIN_UPX[0], CHIN_UPX[1], ax))
    return Q

CHINW = float(os.environ.get('CHINW', '0.34'))                # round 22 (grid vs his front photo: our chin a narrow V, his a broad soft U, 7.5-8.6 mm wider per side at h 0.90-0.98): the chin's horizontal sections are widened (x scaled) by up to this fraction at its bottom, so the lowest square is ~15 mm wider with a flatter, rounder bottom; a scale keeps each section's own round shape (no pads)   # round 22: 0.38 -> 0.34 (grid: chin 3-4 mm per side too wide at h 0.90-0.95)
CHINW_H = [float(v) for v in os.environ.get('CHINWH', '0.80,1.02').split(',')]   # ... grows in between these heights (h: crown 0 -> chin 1)
CHINW_U = [float(v) for v in os.environ.get('CHINWU', '0.24,0.42').split(',')]   # ... only in front of the neck: fades out between these u behind the face front (the jaw corners over the neck stay)
JAWW = float(os.environ.get('JAWW2', '0.022'))                # round 22 (his jaw line curves down into the chin, ours a straight diagonal 4-6 mm narrower per side at h 0.70-0.80): fuller lower face at the outline (head heights, pushed out)
JAWW_H = [float(v) for v in os.environ.get('JAWWH', '0.42,0.80').split(',')]   # ... grows in over these heights (long and soft: the outline stays convex, no shoulder)
JAWW_HE = [float(v) for v in os.environ.get('JAWWHE', '0.80,0.92').split(',')]   # ... and hands over to the chin widening between these heights
JAWW_U = [float(v) for v in os.environ.get('JAWWU', '0.12,0.30').split(',')]   # ... and only behind the face front (u behind it, head heights): the face front and its shadow band stay
JAWW_X = float(os.environ.get('JAWWX', '0.10'))               # ... none on the midline, full this far off it (head heights)
CHINW_B = [float(v) for v in os.environ.get('CHINWB', '0.50,0.75').split(',')]  # ... both fade out toward the back of the skull / nape (u behind the face front)

def _chin_widen(Q):
    """round 22: left-right only (x), smooth C2: the lower face is pushed outward and the chin's sections widened, so
    the front outline curves down from a fuller jaw into a broad, flat-bottomed U chin. Heights and the midline (side
    profile) are unchanged."""
    if CHINW <= 0 and JAWW <= 0: return Q
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    h = (top - Q[:, 2]) / H; u = (Q[:, 1] - Q[:, 1].min()) / H; ax = np.abs(Q[:, 0]) / H
    back = 1 - _ss5(CHINW_B[0], CHINW_B[1], u)
    sc = 1 + CHINW * _ss5(CHINW_H[0], CHINW_H[1], h) * (1 - _ss5(CHINW_U[0], CHINW_U[1], u)) * back
    add = JAWW * _ss5(JAWW_H[0], JAWW_H[1], h) * (1 - _ss5(JAWW_HE[0], JAWW_HE[1], h)) * _ss5(JAWW_U[0], JAWW_U[1], u) * _ss5(0, JAWW_X, ax) * back
    Q[:, 0] = Q[:, 0] * sc + np.sign(Q[:, 0]) * add * H
    return Q

FACE_SQ = float(os.environ.get('FACESQ', '0.8'))            # round 13: front of the face a broader, flatter plane; the sides turn away
FACE_SQZ = [float(v) for v in os.environ.get('FACESQZ', '0.8,-0.05,-0.3,-0.7').split(',')]   # unit-sphere z: fade in below the crown, full brow->jaw, fade out under the chin

def _face_planes(P):
    """round 13 (his round-7 and round-12 words: 'slight shadow running down the side of the face'): horizontal
    sections of the front half become a soft superellipse |x|^n + |y|^n = 1 (n a little above 2), so the front of the
    face is a broader, flatter plane and the sides turn away more sharply about 45 deg round: a soft vertical shading
    band down each side of the face. The midline (side-view profile) and the ear-to-ear width are unchanged."""
    if FACE_SQ <= 0: return P
    P = P.copy(); x, y, z = P[:, 0], P[:, 1], P[:, 2]
    wz = _ss5(FACE_SQZ[0], FACE_SQZ[1], z) * _ss5(FACE_SQZ[3], FACE_SQZ[2], z)
    rh = np.hypot(x, y) + 1e-12
    c, s = np.clip(-y / rh, 0, 1), np.abs(x) / rh                      # front half only (y < 0)
    n = 2.0 + FACE_SQ * wz
    r = np.maximum(c ** n + s ** n, 0.5) ** (-1.0 / n)
    r = np.where((y < 0) & (rh > 1e-6), r, 1.0)
    P[:, 0] *= r; P[:, 1] *= r
    return P

BACK_FILL = float(os.environ.get('BACKFILL', '1.0'))   # round 23 (his words on v22: 'side view back of head do not match'; grid vs his side photo seen from its own angle, head turned ~20 deg to the camera): the back of the skull is pushed back (y) by A(h) head heights, fuller and rounder, and carried lower over the nape
BACK_FILLK = os.environ.get('BACKFILLK', '0.0:0.02,0.1:0.04,0.2:0.035,0.3:0.03,0.45:0.035,0.6:0.032,0.7:0.035,0.8:0.06,0.9:0.03,1.0:0.0')   # h (crown 0 -> chin 1) : push (head heights)
BACK_FILLU = [float(v) for v in os.environ.get('BACKFILLU', '0.0,0.30').split(',')]   # ... grows in behind the head's front-back middle between these distances (head heights): the face, ears' front and the front outline stay

def _back_fill(Q):
    if BACK_FILL <= 0: return Q
    from scipy.interpolate import PchipInterpolator
    kn = np.array([[float(a) for a in k.split(':')] for k in BACK_FILLK.split(',')])
    Q = Q.copy(); top = Q[:, 2].max(); ym = Q[:, 1].mean()
    mid = Q[(np.abs(Q[:, 0]) < 0.006) & (Q[:, 1] < ym)]; chin = mid[:, 2].min(); H = top - chin
    yc = (Q[:, 1].min() + Q[:, 1].max()) / 2; h = (top - Q[:, 2]) / H
    a = PchipInterpolator(kn[:, 0], kn[:, 1], extrapolate=False)(np.clip(h, kn[0, 0], kn[-1, 0]))
    a = np.where(h > kn[-1, 0], kn[-1, 1], a)
    Q[:, 1] += BACK_FILL * a * H * _ss5(BACK_FILLU[0], BACK_FILLU[1], (Q[:, 1] - yc) / H)
    return Q

def head_points(P):
    """unit-sphere points (n,3) -> head-local mesh points (after the head tilt)"""
    th, D = _chin_D()
    P0 = P
    P = _face_planes(P)
    Q = _head_base(P)
    y, z = P[:, 1], P[:, 2]
    w = 1 - np.abs(P[:, 0]) ** (2 * CHIN_K) if CHIN_K else np.hypot(y, z) ** CHIN_M   # 1 on the midline, 0 at the ear poles
    d = np.interp(np.arctan2(z, -y), th, D, period=2 * np.pi) * w
    Q[:, 1] *= 1 + d; Q[:, 2] *= 1 + d
    Q[:, 0] *= (1 + JAW_FILL * _ss5(JAW_Z[0], JAW_Z[1], z)) * (1 - CHIN_TAPER * _ss5(-0.15, -0.95, z))   # front-view lower face
    Q[:, 0] *= 1 + CHIN_PAD * _ss5(CHIN_PAD_Z[0], CHIN_PAD_Z[1], z)   # broader, flatter chin pad (smootherstep: no wave)
    t = math.radians(-TILT); c, s = math.cos(t), math.sin(t)                 # chin forward, crown back
    return _back_fill(_ear_bump(_chin_widen(_chin_under(_jawledge(_jawline(_keel(_forehead(np.stack([Q[:, 0], Q[:, 1] * c - Q[:, 2] * s, Q[:, 1] * s + Q[:, 2] * c], 1))))))), P0))

def face_head(name):
    """featureless mannequin head: egg crown, round back, soft ear bumps, and a chin traced from his side photo
    (upright face, tight rounded chin corner, nearly level jaw underside). No eyes, mouth or ears."""
    egg = bpy.data.objects[name + '_head']
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=192, v_segments=128, radius=1.0)   # dense: enough rings across the chin corner
    P = np.array([v.co.normalized()[:] for v in bm.verts])
    for v, p in zip(bm.verts, head_points(P)): v.co = Vector(p)
    me = bpy.data.meshes.new(name + '_face'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MQ.SKIN)
    old = egg.data; egg.data = me; bpy.data.meshes.remove(old)
    m_ = egg.matrix_world.copy(); m_.translation.z += float(os.environ.get('HEADDZ', '0.035')); egg.matrix_world = m_
    sub = egg.modifiers.new('sub', 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    # neck: slimmer at the top, widening into the shoulders, leaning forward, with soft tendon lines
    nk = bpy.data.objects.get(name + '_neck')
    if nk:
        V0 = np.array([v.co[:] for v in nk.data.vertices]); z0_, z1_ = V0[:, 2].min(), V0[:, 2].max()
        z1_ = min(z1_, egg.matrix_world.translation.z - 0.065)     # stop inside the head, behind the chin
        rb = np.median(np.hypot(V0[V0[:, 2] < z0_ + 1e-4, 0], V0[V0[:, 2] < z0_ + 1e-4, 1]))
        N, M = NECK_N, NECK_RINGS
        verts = []
        # round 12: the neck leans further forward (NECKLEAN) about a pivot height near the nape join, so the head stays
        # where the round-11 neck (NECKLEAN0) put it and only the base moves back
        zj = z0_ + NECK_PIV * (z1_ - z0_)
        lean_j = -math.tan(math.radians(NECKLEAN0)) * (zj - z0_)
        tt = np.linspace(0, 1, 2001); rho = 1 + 2.0 * _ss5(0.5, 0.7, tt)               # rings ~3x denser over the top (the nape blend)
        cum = np.concatenate([[0], np.cumsum((rho[1:] + rho[:-1]) / 2)]); cum /= cum[-1]
        TK = np.interp(np.linspace(0, 1, M), cum, tt)
        for k in range(M):
            t = float(TK[k]); z = z0_ + t * (z1_ - z0_)
            f = 1.16 - NECK_TAPER * t ** 0.6
            lean = lean_j - math.tan(math.radians(NECKLEAN)) * (z - zj)
            for i in range(N):
                a_ = 2 * math.pi * i / N; ang = math.atan2(math.sin(a_), -math.cos(a_))   # 0 = front
                r = rb * f
                ar = 0.32 + 0.95 * t                                                        # tendons run from the notch up behind the jaw
                if TEND_OLD and 0.08 < t < 0.92:
                    r *= 1 + 0.06 * (math.exp(-((ang - ar) / 0.22) ** 2) + math.exp(-((ang + ar) / 0.22) ** 2)) * math.sin(math.pi * t)
                    r *= 1 - 0.03 * math.exp(-(ang / 0.25) ** 2) * math.sin(math.pi * t)     # slight hollow between them (round 13: replaced by _neck_muscles)
                verts.append((math.sin(a_) * r, math.cos(a_) * r * (0.95 + NECK_DEPTH * t) + lean, z))
        # the head follows the (round-11) neck lean: same head placement as before
        m_ = egg.matrix_world.copy(); m_.translation.y += -math.tan(math.radians(NECKLEAN0)) * (z1_ - z0_) * 0.8 + float(os.environ.get('HEADDY', '0.03')); egg.matrix_world = m_
        verts = np.array(verts)
        # round 12: the neck widens left-right into the shoulders over the bottom of its visible length (concave flare)
        HVw = np.array([(egg.matrix_world @ v.co)[:] for v in egg.data.vertices]); hcy = HVw[:, 1].mean()
        frw = HVw[(np.abs(HVw[:, 0]) < 0.02) & (HVw[:, 1] < hcy - 0.02)]; chin_w = frw[:, 2].min(); H_w = HVw[:, 2].max() - chin_w
        zc_ = chin_w - NECK_WDROP * H_w - nk.matrix_world.translation.z                 # side collar line, neck-local z
        u = np.clip((zc_ + NECK_WL - verts[:, 2]) / NECK_WL, 0, 1.5)
        g = np.where(u < 1, u * u, 1 + 2 * (u - 1) - 2 * (u - 1) ** 2)
        cxr = verts.reshape(M, N, 3)[:, :, 0].mean(1).repeat(N)
        verts[:, 0] = cxr + (verts[:, 0] - cxr) * (1 + (NECK_WX - 1) * g)
        verts = _neck_widen(verts, N, M, chin_w - nk.matrix_world.translation.z, H_w)
        verts = _neck_muscles(verts, N, M, chin_w - nk.matrix_world.translation.z, H_w)
        verts = _nape_slim(verts, N, M, chin_w - nk.matrix_world.translation.z, H_w)
        verts = _neck_straight(verts, N, M, chin_w - nk.matrix_world.translation.z, H_w)
        _PLAIN[name] = verts.copy()                                                # the plain tube: collar() blends it again onto the posed head
        verts = _nape_blend(egg, nk, verts, N, M)
        faces = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(M - 1) for i in range(N)]
        me2 = bpy.data.meshes.new(name + '_neck2'); me2.from_pydata([tuple(v) for v in verts], [], faces); me2.update()
        for p in me2.polygons: p.use_smooth = True
        me2.materials.append(MQ.SKIN)
        oldn = nk.data; nk.data = me2; bpy.data.meshes.remove(oldn)

_PLAIN = {}

SOFT_ALL = int(os.environ.get('SOFTALL', '2'))                # round 13: round-the-neck soften passes of the fan's tube hits (all rows)
SOFT_ROWS = int(os.environ.get('SOFTROWS', '3'))              # ... rows under the tube ring that get all 8 passes
TEND_OLD = float(os.environ.get('TENDOLD', '0'))              # round 13: the old faint tendon lines (off; _neck_muscles replaces them)
SCM_A = float(os.environ.get('SCMA', '0.05'))                # round 13: two neck muscles (sternocleidomastoid): ridge height, fraction of the neck radius
SCM_W = float(os.environ.get('SCMW', '0.45'))                 # ... ridge half-width round the neck (rad), at the top
SCM_W0 = float(os.environ.get('SCMW0', '0.24'))               # round 14: ... and at the bottom (narrower: the two lower ends stay apart)
SCM_TOP = [float(v) for v in os.environ.get('SCMTOP', '0.6,1.05').split(',')]   # round 14: where (0..1 up the run) the ridge fades out before it reaches the jaw (no knob at the jaw corner)
SCM_Z = [float(v) for v in os.environ.get('SCMZ', '0.24,-0.02').split(',')]   # ... from the throat base (head heights below the chin) up to behind the jaw angle
SCM_X = [float(v) for v in os.environ.get('SCMX', '0.18,0.86').split(',')]       # ... front-view offset from the neck centre (fraction of its half-width) at those two heights
SCM_FIN = [float(v) for v in os.environ.get('SCMFIN', '-0.2,0.35').split(',')]   # round 15: where (0..1 up the run) each ridge fades in at its lower end (wider: no hard V-shaped ends at the collar)
SCM_LAT = float(os.environ.get('SCMLAT', '0.0'))           # ... soft groove just outside each ridge (the shadow line along its outer edge in his photos)
SCM_LATO = float(os.environ.get('SCMLATO', '0.42'))          # ... its offset outward from the ridge line (rad)
SCM_HOL = float(os.environ.get('SCMHOL', '0.02'))             # ... soft hollow between them at the front of the throat base (fraction of radius)
SCM_HOLW = float(os.environ.get('SCMHOLW', '0.16'))            # ... its half-width (rad)
SCM_HOLZ = float(os.environ.get('SCMHOLZ', '0.3'))           # ... how far up the muscles' run the hollow fades out (0..1)

NECK_WTOP = float(os.environ.get('NECKWTOP', '-0.04'))         # round 14: neck wider left-right just under the jaw (front view), fraction (round 17: 0, was 0.08: the jaw now overhangs the neck at the sides, his front photo neck ~0.254 head heights half-width; round 18: -0.04, the neck top a touch slimmer so the jaw ledge overhangs it)
NECK_WTAP = float(os.environ.get('NECKWTAP', '0.15'))         # ... and widening steadily from under the jaw corners to the collar: base = top * (1 + this)
NECK_WTZ = [float(v) for v in os.environ.get('NECKWTZ', '-0.04,0.165').split(',')]   # ... over this run (head heights below the chin: jaw corners -> side collar line)
NECK_WTY = float(os.environ.get('NECKWTY', '0.45'))           # ... share of that taper also given to the front-back depth (side view: a thicker, shorter-looking neck)
NECK_WTSOFT = float(os.environ.get('NECKWTSOFT', '0.3'))      # ... soft start of the taper (fraction of the run): no ridge where it begins
NECK_WTCAP = float(os.environ.get('NECKWTCAP', '1.15'))       # ... below the collar it keeps growing only to this (the yoke flare does the rest)

def _neck_widen(V, N, M, zchin, H):
    """round 14 (inspector: our neck looks long because it is thin and straight-sided; his widens ~16% from under the
    jaw corners down to the shoulders): every ring is scaled about its centre, left-right by (1 + NECK_WTOP) *
    (1 + NECK_WTAP * g), front-back by 1 + NECK_WTY * NECK_WTAP * g, where g rises from 0 just under the jaw corners to
    1 at the side collar line (soft start, then steady), and keeps rising a little below the collar (hidden by the tee)."""
    if NECK_WTOP == 0 and NECK_WTAP == 0: return V
    R = V.reshape(M, N, 3).copy()
    for k in range(M):
        z = float(R[k, 0, 2]); hz = (zchin - z) / H
        u = (hz - NECK_WTZ[0]) / (NECK_WTZ[1] - NECK_WTZ[0]); e = NECK_WTSOFT
        if u <= 0: g = 0.0
        elif u < e: g = u * u / (2 * e)
        else: g = u - e / 2
        g = min(g / (1 - e / 2), NECK_WTCAP)
        c = R[k].mean(0)
        R[k, :, 0] = c[0] + (R[k, :, 0] - c[0]) * (1 + NECK_WTOP) * (1 + NECK_WTAP * g)
        R[k, :, 1] = c[1] + (R[k, :, 1] - c[1]) * (1 + NECK_WTY * NECK_WTAP * g)
    return R.reshape(-1, 3)

NAPE_SLIM = float(os.environ.get('NAPESLIM', '0.08'))       # round 16: back of the neck top moves forward this much (head heights), so the skull overhangs the neck (his side photo)
NAPE_SLIMZ = [float(v) for v in os.environ.get('NAPESLIMZ', '-0.14,0.09').split(',')]   # ... full at/above the first height, gone at the second (head heights below the chin; back collar is at 0.23)

NECK_STR = float(os.environ.get('NECKSTR', '1.0'))            # round 21 (his words: 'the side view neck had a bulge'): the back of the neck is pulled onto a straight line in side view (1 = fully)
NECK_STRZ = [float(v) for v in os.environ.get('NECKSTRZ', '-0.06,0.135').split(',')]   # ... from just under the skull to the back collar line (head heights below the chin)
NECK_STRPAR = float(os.environ.get('NECKSTRPAR', '1.06'))     # ... front-back depth at the back collar / at the top: nearly parallel front and back lines
NECK_STRF = float(os.environ.get('NECKSTRF', '1.0'))          # ... the front (throat) line is also pulled onto its straight fit between the jaw and the front collar
NECK_STRFZ = [float(v) for v in os.environ.get('NECKSTRFZ', '0.04,0.21').split(',')]

def _neck_straight(V, N, M, zchin, H):
    """round 21: in side view the back of the neck dipped in under the skull and then swelled out toward the collar
    (an S-curve read as a bulge). Each ring's back half is scaled about the ring centre so the back line runs straight
    from just under the skull (hz0) to the back collar (hz1), with the depth there NECK_STRPAR times the depth at the
    top; the front half is pulled onto the straight fit of the throat line. Fades in above hz0 (the skull blend takes
    over) and out a little below the collars (under the tee). Front view (left-right) unchanged."""
    if NECK_STR <= 0 and NECK_STRF <= 0: return V
    R = V.reshape(M, N, 3).copy()
    zs = R[:, 0, 2]; hz = (zchin - zs) / H
    fy = R[:, :, 1].min(1); by = R[:, :, 1].max(1); cy = R[:, :, 1].mean(1)
    o = np.argsort(hz); ip = lambda arr, h: float(np.interp(h, hz[o], arr[o]))
    h0, h1 = NECK_STRZ
    by0, fy0, fy1 = ip(by, h0), ip(fy, h0), ip(fy, h1)
    by1 = fy1 + NECK_STRPAR * (by0 - fy0)
    bt = by0 + (hz - h0) / (h1 - h0) * (by1 - by0)
    wb = NECK_STR * _ss5(h0 - 0.10, h0, hz) * (1 - _ss5(h1 + 0.02, h1 + 0.12, hz))
    sel = (hz > NECK_STRFZ[0]) & (hz < NECK_STRFZ[1]); A = np.polyfit(hz[sel], fy[sel], 1); ft = np.polyval(A, hz)
    wf = NECK_STRF * _ss5(NECK_STRFZ[0] - 0.08, NECK_STRFZ[0], hz) * (1 - _ss5(NECK_STRFZ[1] + 0.02, NECK_STRFZ[1] + 0.12, hz))
    for k in range(M):
        dy = R[k, :, 1] - cy[k]
        if wb[k] > 0 and by[k] - cy[k] > 1e-6:
            sb = 1 + wb[k] * ((bt[k] - cy[k]) / (by[k] - cy[k]) - 1)
            R[k, :, 1] = np.where(dy > 0, cy[k] + dy * sb, R[k, :, 1])
        if wf[k] > 0 and cy[k] - fy[k] > 1e-6:
            sf = 1 + wf[k] * ((cy[k] - ft[k]) / (cy[k] - fy[k]) - 1)
            R[k, :, 1] = np.where(dy < 0, cy[k] + dy * sf, R[k, :, 1])
    return R.reshape(-1, 3)

def _nape_slim(V, N, M, zchin, H):
    """round 16 (coordinator, checked on his side photo: the back of our neck top sat as far back as his turtleneck,
    so the skull did not overhang it): the back half of each ring is scaled toward the ring centre so the back of the
    neck comes forward by NAPE_SLIM head heights at the nape, fading out smoothly before the back collar. The front
    half (throat, chin overhang) and the front-view width are unchanged; the halves meet with matching tangents."""
    if NAPE_SLIM <= 0: return V
    R = V.reshape(M, N, 3).copy()
    for k in range(M):
        z = float(R[k, 0, 2]); hz = (zchin - z) / H
        g = 1 - float(_ss5(NAPE_SLIMZ[0], NAPE_SLIMZ[1], hz))
        if g <= 0: continue
        c = R[k].mean(0); dy = R[k, :, 1] - c[1]; back = dy.max()
        if back <= 1e-6: continue
        kf = min(NAPE_SLIM * H * g / back, 0.6)
        R[k, :, 1] = np.where(dy > 0, c[1] + dy * (1 - kf), R[k, :, 1])
    return R.reshape(-1, 3)

def _neck_muscles(V, N, M, zchin, H):
    # round 15 (inspector: v14 read as crumpled skin): ridge 0.17->0.10, wider falloff (0.13/0.27 -> 0.18/0.38 rad), outer groove off,
    # hollow 0.07->0.035 and wider, lower ends fade in over a longer run and sit further apart, tops fade out lower (no jaw-corner spot)
    """round 13 (his words: 'two neck muscles'): two smooth ridges run from behind the jaw angle diagonally down and in
    to the base of the throat, where they meet in a V just above the collar, with a soft hollow between them. They are
    drawn as straight lines in the front view (x = offset * half-width), so they read like his photos; the ring radius
    is raised along them (Gaussian across, smooth fade in at the bottom) and lowered a little between them."""
    if SCM_A <= 0 and SCM_HOL <= 0: return V
    R = V.reshape(M, N, 3).copy()
    z_lo, z_hi = zchin - SCM_Z[0] * H, zchin - SCM_Z[1] * H
    for k in range(M):
        z = float(R[k, 0, 2]); u = (z - z_lo) / (z_hi - z_lo)
        if u < -0.25 or u > 1.6: continue
        c = R[k].mean(0); d = R[k, :, :2] - c[:2]
        ang = np.arctan2(d[:, 0], -d[:, 1])                                       # 0 = front, +-pi/2 = the sides
        sx = SCM_X[0] + (SCM_X[1] - SCM_X[0]) * u                                 # straight in the front view
        ar = math.asin(min(sx, 0.97))                                             # stays inside the silhouette: no ring-wise sweep round the side (that read as a crease)
        env = float(_ss5(SCM_FIN[0], SCM_FIN[1], u)) * (1 - float(_ss5(SCM_TOP[0], SCM_TOP[1], u)))   # fades out under the jaw angle
        W_ = SCM_W0 + (SCM_W - SCM_W0) * float(_ss5(0.0, 0.8, u))
        bump = SCM_A * env * (np.exp(-((ang - ar) / W_) ** 2) + np.exp(-((ang + ar) / W_) ** 2))
        bump -= SCM_LAT * env * (np.exp(-((ang - ar - SCM_LATO) / W_) ** 2) + np.exp(-((ang + ar + SCM_LATO) / W_) ** 2))
        hol = SCM_HOL * float(_ss5(-0.06, 0.1, u)) * (1 - float(_ss5(0.15, SCM_HOLZ, u))) * np.exp(-(ang / SCM_HOLW) ** 2)
        R[k, :, :2] = c[:2] + d * (1 + bump - hol)[:, None]
    return R.reshape(-1, 3)

def _nape_blend(egg, nk, V, N, M):
    """round 12: behind the jaw angle the back of the neck flows into the bottom of the skull with a smooth inward
    curve (no line across the neck, no corner at the nape). Every neck vertex is moved along the ray from a pivot that
    sits inside both the head and the neck: its distance becomes a smooth union of the tube and the head (a fillet of
    size NAPE_K), and above the fillet the neck skin slips tangentially NAPE_DIVE under the head surface, so the head
    shows there and no edge is left. The blend fades out forward of the jaw angle (head-local y), where the chin keeps
    its clear overhang over the neck."""
    from mathutils.bvhtree import BVHTree
    mw = nk.matrix_world; Wv = np.array([(mw @ Vector(p))[:] for p in V])
    hw = egg.matrix_world
    subs = [m for m in egg.modifiers if m.type == 'SUBSURF']; lv = [m.levels for m in subs]
    for m in subs: m.levels = m.render_levels                                      # blend onto the head as it renders (subdivided)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    he = egg.evaluated_get(dg); hm = he.to_mesh()
    BH = BVHTree.FromPolygons([hw @ v.co for v in hm.vertices], [list(p.vertices) for p in hm.polygons])
    he.to_mesh_clear()
    for m, l in zip(subs, lv): m.levels = l
    hinv = hw.inverted()
    R0 = Wv.reshape(M, N, 3)
    ax = R0.mean(1)                                                                 # ring centres (the leaning axis)
    # pivot: on the neck axis, NAPE_PIVUP above where that axis enters the head's underside
    za = ax[:, 2]
    def axis_at(z): return np.array([np.interp(z, za, ax[:, 0]), np.interp(z, za, ax[:, 1]), z])
    h = BH.ray_cast(Vector(axis_at(za[0])), Vector((0, 0, 1)), 1.0)
    zhb = h[0].z if h[0] is not None else za[-1] - 0.05
    pv = axis_at(min(zhb + NAPE_PIVUP, za[-1] - 0.005)); pvV = Vector(pv)
    out = Wv.copy(); DL = []
    for n_, p in enumerate(Wv):
        d = p - pv; RT = float(np.linalg.norm(d))
        if RT < 1e-6: continue
        d /= RT
        hh = BH.ray_cast(pvV, Vector(d), 1.0)
        if hh[0] is None: continue
        RH = hh[3] - NAPE_IN                                                        # aim just under the head surface: no coincident skins
        yl = (hinv @ Vector(p)).y                                                   # head-local front/back of this point
        wk = _ss5(NAPE_Y[0], NAPE_Y[1], yl)
        if wk <= 0: continue
        a = NAPE_K; b = 0.5 * a; dl = RH - RT                                       # dl > 0: this tube point is inside the head
        if dl <= -a: F = -dl                                                        # plain neck below the blend
        elif dl >= b: F = 0.0
        else:                                                                       # convex cubic: slope -1 on the neck, 0 on the head
            t = (dl + a) / (a + b); F = (2*t**3 - 3*t**2 + 1) * a - (t**3 - 2*t**2 + t) * (a + b)
        F -= NAPE_DIVE * float(_ss5(b, b + NAPE_DW, dl))                            # beyond the blend: slip under the head, tangentially
        R = RH + F
        k_ = n_ // N
        if k_ >= M - 3: R = min(R, RH - NAPE_DIVE)                                  # the tube's top rings always end under the head
        R = RT + wk * (R - RT)
        DL.append((k_, dl))
        out[n_] = pv + d * R
    if os.environ.get('NAPEDBG'):
        DL = np.array(DL); print('nape dl by ring (min,max):', [(int(k), round(float(DL[DL[:,0]==k,1].min()),4), round(float(DL[DL[:,0]==k,1].max()),4)) for k in range(M-8, M) if (DL[:,0]==k).any()])
    inv = mw.inverted()
    return np.array([(inv @ Vector(p))[:] for p in out])

def build(name='driver', col=None):
    _prep()
    sc = bpy.context.scene; col = col or sc.collection
    arm = MQ.build(name, {}, collection=col)
    face_head(name)
    body = bpy.data.objects[name]
    tee = _pbr(name + '_tee', (0.012, 0.012, 0.013), 0.85, noise=0.15, nscale=900)
    pants = _pbr(name + '_sweats', (0.155, 0.155, 0.16), 0.95, noise=0.5, nscale=180)
    dels = set()
    # T-shirt + trousers garment (short-sleeve tee), split into tee / sweatpants by height
    ob, d = MC.fit('male_casualsuit06', 'male_casualsuit06.mhclo', V_mh, MQ.S, body, arm, col, rough=0.9, name=name + '_outfit')
    dels.update(d)
    hip_z = MQ.J['pelvis'].z + 0.05 + WAIST_DZ
    boxer = _pbr(name + '_boxer', (0.01, 0.01, 0.011), 0.62)
    band = _pbr(name + '_band', (0.22, 0.22, 0.225), 0.9)
    nt = band.node_tree; bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'
    wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 6.0
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = 0.001
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], bs.inputs['Normal'])
    me = ob.data; me.materials.clear()
    for m_ in (tee, pants, boxer, band): me.materials.append(m_)
    for p in me.polygons:
        z = p.center.z
        p.material_index = 0 if z >= hip_z + 0.04 else (2 if z >= hip_z else (3 if z >= hip_z - 0.055 else 1))
    kd = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd.insert(v.co, v.index)
    kd.balance()
    # waist, boxer band and tee: close to the body (fitted tee, flat elastic band)
    for v in me.vertices:
        if v.co.z < hip_z - 0.07: continue
        co, i, dist = kd.find(v.co)
        lim, k = ((0.004, 0.12) if v.co.z >= hip_z + 0.04 else (0.006, 0.3)) if v.co.z >= hip_z - 0.06 else (0.01, 0.6)
        if dist > lim:
            v.co = co + (v.co - co) * (lim + (dist - lim) * k) / dist
    # wide straight sweatpant legs: cloth sits on a near-constant radius around each leg's axis
    crotch = MQ.J['l-upper-leg'].z - 0.06
    ank_z = MQ.J['l-ankle'].z
    def axis(sd, z):
        up, kn, an = MQ.J[f'{sd}-upper-leg'], MQ.J[f'{sd}-knee'], MQ.J[f'{sd}-ankle']
        a_, b_ = (kn, up) if z > kn.z else (an, kn)
        t = (z - a_.z) / max(1e-6, (b_.z - a_.z)); t = min(1, max(0, t))
        return a_.lerp(b_, t)
    for v in me.vertices:
        z = v.co.z
        if z >= hip_z - 0.07: continue
        if z > crotch:
            co, i, dist = kd.find(v.co)
            n = v.co - co; n.z = 0
            if n.length > 1e-6: v.co += n.normalized() * 0.012
            continue
        sd = 'l' if v.co.x > 0 else 'r'
        c = axis(sd, z)
        r = Vector((v.co.x - c.x, v.co.y - c.y, 0))
        if r.length < 1e-6: continue
        blend = min(1.0, (crotch - z) / 0.12)
        tl_ = min(1.0, max(0.0, (crotch - z) / max(1e-6, crotch - ank_z)))     # round 27: 0 at the crotch, 1 at the ankle
        target = max(r.length + 0.012, TRR[0] + (TRR[1] - TRR[0]) * min(1.0, tl_ / 0.5) + (TRR[2] - TRR[1]) * max(0.0, (tl_ - 0.5) / 0.5))
        rr = r.length + (target - r.length) * blend
        if z < ank_z + 0.09:     # soft stack where the hem rests on the sneaker
            w = (ank_z + 0.09 - z) / 0.09
            rr *= 1 + 0.06 * w; v.co.z -= 0.02 * w
        nv = r.normalized() * rr
        v.co.x = c.x + nv.x; v.co.y = c.y + nv.y
    # shoes: black sneakers
    sh, d = MC.fit('shoes06', 'shoes06.mhclo', V_mh, MQ.S, body, arm, col, tint=(0.018, 0.018, 0.02), rough=0.6, name=name + '_shoes')
    dels.update(d)
    # hide body under clothes
    kd2 = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd2.insert(v.co, v.index)
    kd2.balance()
    bi = set()
    nkz = MQ.J['neck'].z
    for i in dels:
        co, j, dist = kd2.find(Vector(MQ._V[i] * MQ.S))
        if dist < 1e-5: bi.add(j)
    cb = body.copy(); cb.data = body.data.copy(); cb.name = name + '_collider'; col.objects.link(cb)
    cb.hide_render = True
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bi], context='VERTS'); bm.to_mesh(body.data); bm.free()
    # silver chain with a cross pendant (rest pose, bound to the chest)
    silver = _pbr(name + '_silver', (0.85, 0.86, 0.88), 0.18, metal=1.0)
    from mathutils.bvhtree import BVHTree
    me.update()
    tree_t = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get()) if False else None
    bvs = []
    for src in (me, body.data):
        bvs.append(BVHTree.FromPolygons([v.co.copy() for v in src.vertices], [list(p.vertices) for p in src.polygons]))
    nk = MQ.J['neck']
    pts = []
    for k in range(64):
        a = 2 * math.pi * k / 64
        dx, dy = math.sin(a), math.cos(a)          # dy < 0 is the front (mannequin faces -y)
        front = max(0.0, -dy)
        z = nk.z - 0.025 - 0.17 * front ** 3
        d = Vector((dx, dy, 0)).normalized()
        origin = Vector((nk.x, nk.y - 0.01, z)) + d * (0.085 + 0.08 * front ** 2)
        best = None
        for bv in bvs:
            hit = bv.ray_cast(origin, -d, 0.3)
            if hit[0] is not None and (best is None or (hit[0] - origin).length < (best - origin).length):
                best = hit[0]
        if best is None: continue
        pts.append(tuple(best + d * 0.0025))
    chain = _tube(name + '_chain', pts, 0.0016, silver, col, closed=True)
    low = min(pts, key=lambda p: p[2])
    cx, cy, cz = low[0], low[1] - 0.004, low[2] - 0.028
    bmc = bmesh.new()
    for (sx, sz, ox, oz) in ((0.009, 0.05, 0, 0), (0.032, 0.009, 0, 0.008)):
        r = bmesh.ops.create_cube(bmc, size=1.0)
        for v in r['verts']: v.co = Vector((cx + ox + v.co.x * sx, cy + v.co.y * 0.004, cz + oz + v.co.z * sz))
    cm = bpy.data.meshes.new(name + '_cross'); bmc.to_mesh(cm); bmc.free(); cm.materials.append(silver)
    cross = bpy.data.objects.new(name + '_cross', cm); col.objects.link(cross)
    bev = cross.modifiers.new('b', 'BEVEL'); bev.width = 0.0012; bev.segments = 2
    _attach(chain, arm, 'chest2'); _attach(cross, arm, 'chest2')
    # drawstrings
    cord = _pbr(name + '_cord', (0.22, 0.22, 0.23), 0.9)
    wz = hip_z - 0.03
    front_y = min(v.co.y for v in me.vertices if abs(v.co.z - wz) < 0.02 and abs(v.co.x) < 0.04) - 0.004
    for sx in (-0.018, 0.018):
        s = _tube(name + '_string', [(sx, front_y, wz), (sx * 1.3, front_y - 0.004, wz - 0.12), (sx * 1.1, front_y - 0.002, wz - 0.24)], 0.0028, cord, col)
        _attach(s, arm, 'hips')
    # silver watch on the left wrist: round 31 builds it after the final pose (fit_watch, called at the end of drape)
    if FINGER_BONES: relax_fingers(arm)     # round 34: relaxed hand posed with the finger bones (seat_grip re-poses them on the wheel)
    return arm

def _bake_static(ob):
    """freeze an object's evaluated (posed) shape into plain mesh, keep its world placement"""
    dg = bpy.context.evaluated_depsgraph_get()
    mw = ob.matrix_world.copy()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data; ob.data = me
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    ob.parent = None; ob.matrix_world = mw
    if old.users == 0: bpy.data.meshes.remove(old)

def _ring(nm, zs, off, mat, center_fn, bvh, col, roll=0.0, N=96):
    """tube that follows the body's waist at heights zs, 'off' outside the skin"""
    rows = []
    for k, z in enumerate(zs):
        c = center_fn(z); row = []
        for i in range(N):
            a = 2 * math.pi * i / N; d = Vector((math.sin(a), math.cos(a), 0))
            hit = bvh.ray_cast(Vector((c.x, c.y, z)), d, 0.5)
            r = (hit[0] - Vector((c.x, c.y, z))).length if hit[0] is not None else 0.15
            t = k / max(1, len(zs) - 1)
            o = off + roll * math.sin(math.pi * t) ** 0.5
            row.append((c.x + d.x * (r + o), c.y + d.y * (r + o), z))
        rows.append(row)
    V = [p for r_ in rows for p in r_]
    F = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(len(rows) - 1) for i in range(N)]
    me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); me.update()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(nm, me); col.objects.link(o)
    return o

def _rz(me):
    a = me.attributes['rz']; out = [0.0] * len(me.vertices); a.data.foreach_get('value', out); return out

def fit_top(name, arm, ob, hipz, hipzR, neckzR):
    """fitted tee hugging the body, and clean boxer and elastic waistbands"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    cb = bpy.data.objects[name + '_collider'].evaluated_get(dg)
    mw = cb.matrix_world
    CV = [mw @ v.co for v in cb.data.vertices]
    bvh = BVHTree.FromPolygons(CV, [list(p.vertices) for p in cb.data.polygons])
    me = ob.data; omw = ob.matrix_world; oinv = omw.inverted()
    neckz = (arm.matrix_world @ arm.pose.bones['neck'].head).z
    if WAIST_CUT:                                    # round 27: the waistband now sits off the garment's own face rows: cut the garment along the
        bm = bmesh.new(); bm.from_mesh(me)           # band / split heights first (in rest height), so the hem and the trouser top are clean lines
        lz = bm.verts.layers.float.get('rz'); rl = bm.verts.layers.float.new('realz')
        oz = oinv.translation.z
        for v in bm.verts: v[rl] = v.co.z; v.co.z = v[lz] + oz
        for zc in (hipzR - 0.075, hipzR - 0.06, hipzR - 0.042, hipzR - 0.02, hipzR + 0.02, hipzR + 0.03, hipzR + 0.04):
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, dist=1e-5, plane_co=Vector((0, 0, zc + oz)), plane_no=Vector((0, 0, 1)))
        for v in bm.verts: v[lz] = v.co.z - oz; v.co.z = v[rl]
        for f in bm.faces:                           # tee / boxer / band / trouser colours from the rest height, as in build(), at this waist
            z_ = sum(v[lz] for v in f.verts) / len(f.verts)
            f.material_index = 0 if z_ >= hipzR + 0.04 else (2 if z_ >= hipzR else (3 if z_ >= hipzR - 0.042 else 1))
        bm.verts.layers.float.remove(rl); bm.to_mesh(me); bm.free(); me.update()
    if SQ_SUB > 0:                                   # round 25: the tee is coarse over the shoulders (3 cm faces cut the corner off): finer there, away from the neckline
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        sh_ = [arm.matrix_world @ arm.pose.bones[b].head for b in ('uarm.L', 'uarm.R')]
        fs = [f for f in bm.faces if min(((omw @ f.calc_center_median()) - s_).length for s_ in sh_) < SQ_SUBR and abs((omw @ f.calc_center_median()).x) > SQ_SUBX]
        es = list({e for f in fs for e in f.edges})
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=SQ_SUB, use_grid_fill=True)
        bm.to_mesh(me); bm.free(); me.update()
        print('fit_top: shoulder faces subdivided', len(fs))
    # tee: snug on the body (fitted muscle tee), a little relaxed toward the hem
    P = [omw @ v.co for v in me.vertices]
    RZ = _rz(me)
    tee = [i for i in range(len(P)) if RZ[i] > hipzR + 0.03 and RZ[i] < neckzR + 0.02]
    NECKCUT = neckzR - 0.035
    hipv = [i for i in range(len(P)) if hipzR - 0.17 < RZ[i] <= hipzR + 0.03]
    d0 = {}
    for i in tee + hipv:
        loc, nrm, idx, dist = bvh.find_nearest(P[i]); d0[i] = dist if loc is not None else 0.01
    nb = {i: set() for i in tee + hipv}
    for e in me.edges:
        a_, b_ = e.vertices
        if a_ in nb and b_ in nb: nb[a_].add(b_); nb[b_].add(a_)
    def project(ids, base, k, cap):
        for i in ids:
            loc, nrm, idx, dist = bvh.find_nearest(P[i])
            if loc is None: continue
            P[i] = loc + nrm * (base + min(cap, k * d0[i]))
    def relax(ids, it, f=0.6):
        for _ in range(it):
            Q = {i: (sum((P[j] for j in nb[i]), Vector()) / len(nb[i])) if nb[i] else P[i] for i in ids}
            for i in ids: P[i] = P[i] * (1 - f) + Q[i] * f
    for it in range(3):
        project(tee, 0.006, 0.25, 0.008)
        project([i for i in hipv if RZ[i] > hipzR - 0.06], 0.007, 0.25, 0.006)
        relax(tee + hipv, 2 if it < 2 else 1)
    # round off the shoulders (skinning leaves a square corner where the arm hangs down)
    shs = [arm.matrix_world @ arm.pose.bones[b].head for b in ('uarm.L', 'uarm.R')]
    shv = [i for i in tee if min((P[i] - s_).length for s_ in shs) < 0.13]
    relax(shv, SQ_REL, 0.4)
    for i in shv:
        loc, nrm, idx, dist = bvh.find_nearest(P[i])
        if loc is not None and (P[i] - loc).dot(nrm) < 0.005: P[i] = loc + nrm * 0.005
    for i in hipv:
        if RZ[i] <= hipzR - 0.06:   # fade the trousers' hip fit into the loose legs
            t = (hipzR - 0.06 - RZ[i]) / 0.11
            P[i] = P[i] * (1 - t) + (omw @ me.vertices[i].co) * t
    # round 26: which tee points lie over the arm (nearest skin weighted to the arm bones): the sleeve
    co_ = bpy.data.objects[name + '_collider']; gi_ = {g.index for g in co_.vertex_groups if g.name.split('.')[0] in ('uarm', 'farm', 'hand')}
    AW = np.array([sum(g.weight for g in v.groups if g.group in gi_) for v in co_.data.vertices])
    FV = [list(p.vertices) for p in cb.data.polygons]
    SLV = np.zeros(len(P))
    for i in tee:
        loc, nrm, idx, dist = bvh.find_nearest(P[i])
        if loc is not None: SLV[i] = AW[FV[idx]].mean()
    if 'slv' not in me.attributes: me.attributes.new('slv', 'FLOAT', 'POINT')
    me.attributes['slv'].data.foreach_set('value', SLV.tolist())
    if SLV_OFF > 0:                                  # the sleeve hugs the upper arm (raglan muscle tee): eased onto SLV_OFF off the skin down the arm
        for b_ in ('uarm.L', 'uarm.R'):
            h_ = arm.matrix_world @ arm.pose.bones[b_].head; ax_ = (arm.matrix_world @ arm.pose.bones[b_].tail) - h_; ax_.normalize()
            for i in tee:
                v_ = P[i] - h_; t_ = v_.dot(ax_); r_ = (v_ - ax_ * t_).length
                if t_ <= SLV_T[0] or r_ > SLV_R or SLV[i] < 0.5: continue
                w_ = min(1.0, (t_ - SLV_T[0]) / (SLV_T[1] - SLV_T[0])); w_ = w_ * w_ * (3 - 2 * w_) * min(1.0, (SLV[i] - 0.5) / 0.3)
                loc, nrm, idx, dist = bvh.find_nearest(P[i])
                if loc is None: continue
                off_ = SLV_OFF
                if SLV_LEN > 0:                      # the hem itself sits tight on the arm (no step like a padded cuff)
                    e_ = min(1.0, max(0.0, (t_ - (SLV_LEN - SLV_HEMW)) / SLV_HEMW)); off_ += (SLV_HEMOFF - SLV_OFF) * e_ * e_ * (3 - 2 * e_)
                P[i] = P[i] * (1 - w_) + (loc + nrm * off_) * w_; nmv_ = locals().get('nmv_', 0) + 1
        print('fit_top: sleeve points eased onto the arm:', locals().get('nmv_', 0), 'of', int((SLV > 0.5).sum()), 'arm-weighted')
    import os
    if os.environ.get('NOPROJ'): P = [omw @ v.co for v in me.vertices]
    for i in tee + hipv: me.vertices[i].co = oinv @ P[i]
    # cut out the band zone, replace with clean bands
    bm = bmesh.new(); bm.from_mesh(me)
    lay = bm.verts.layers.float['rz']
    kill = [f for f in bm.faces if hipzR - 0.042 < sum(v[lay] for v in f.verts) / len(f.verts) < hipzR + 0.02]
    kill = list(set(kill))
    if os.environ.get('NOCUT'): kill = []
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
    zs_all = [p.z for p in CV]
    def center(z):
        sl = [p for p in CV if abs(p.z - z) < 0.01 and abs(p.x) < 0.25]
        return sum(sl, Vector()) / len(sl) if sl else Vector((0, 0, z))
    col = ob.users_collection[0]
    boxer = bpy.data.materials[name + '_boxer']; band = bpy.data.materials[name + '_band']
    zs1 = [hipz - 0.01 + 0.036 * k / 7 for k in range(8)]
    zs2 = [hipz + 0.002 - BAND_LOW + BAND_LOW * k / 9 for k in range(10)]
    r1 = _ring(name + '_boxerband', zs1, 0.005, boxer, center, bvh, col)
    r2 = _ring(name + '_waistband', zs2, 0.008, band, center, bvh, col, roll=0.002)
    # drawstrings onto the waistband front
    fy = min(v.co.y for v in r2.data.vertices if abs(v.co.x) < 0.03)
    for o in bpy.data.objects:
        if o.name.startswith(name + '_string'):
            m_ = o.matrix_world.copy(); p0 = m_ @ Vector(o.data.splines[0].points[0].co[:3])
            m_.translation.y += fy - 0.004 - p0.y; o.matrix_world = m_
    for o in (r1, r2):
        m_ = o.matrix_world.copy(); o.parent = arm; o.matrix_world = m_

COLLAR_DROP = [float(v) for v in os.environ.get('COLLARDROP', '0.26,0.165,0.135').split(',')]   # top of the crew neck below the chin bottom, in head heights: front, side, back
COLLAR_W = float(os.environ.get('COLLARW', '0.0055'))     # binding height along the skin (m); round 12: flat 5.5 mm binding (was an 11 mm rib)
TEEFILL_UP = float(os.environ.get('TEEFILLUP', '-0.0012'))  # tee strip under the garment's low opening: offset from the skin near the binding (m), sliding to 1.2 mm under the tee's inner face lower down
NECKLINE_H = int(os.environ.get('NECKLINEH', '16'))       # harmonics in the smooth neckline fit (round 12: 8, was 3: keeps the front a clean U; round 13: 16, the neck is now 256 columns round and 8 left a 3 mm wave at the sides)
NECKLINE_WP = float(os.environ.get('NECKLINEWP', '1'))     # round 13: weight power (steepness) in that fit (was 2)
BAND_R = float(os.environ.get('BANDR', '0.0012'))         # radius of the binding's rounded top edge (m)
BAND_OVL = float(os.environ.get('BANDOVL', '0.003'))      # binding runs this far down over the tee (m)
TEE_STRIP = float(os.environ.get('TEESTRIP', '0.045'))     # round 12: the garment tee is cut this far (m of arc) below the neckline; a clean tee strip built on the skin grid replaces it up to the binding
YOKE_K = float(os.environ.get('YOKEK', '0.016'))          # fillet where the neck flows into the shoulders (m), front and back
YOKE_KS = float(os.environ.get('YOKEKS', '0.03'))         # round 12: ... at the sides (the neck widens into the shoulder slope)
YOKE_KP = float(os.environ.get('YOKEKP', '2'))
YOKE_BLUR = int(os.environ.get('YOKEBLUR', '3'))          # smoothing passes over the neck-to-shoulder skin
YOKE_BLURW = float(os.environ.get('YOKEBLURW', '6'))      # rows below the tube over which that smoothing fades in            # how the side fillet fades toward front and back: |sin(azimuth)|^p
TEE_OFF = float(os.environ.get('TEEOFF', '0.0015'))       # tee off the skin at the neckline (m); round 12: lies on the skin (was 5.5 mm)
YOKE_DOWN = float(os.environ.get('YOKEDOWN', '0.03'))     # how far the new neck skin reaches under the tee below its edge (m)
TEE_BLEND = float(os.environ.get('TEEBLEND', '0.09'))     # arc below the neckline over which the tee eases onto that offset (m)

_GRID = {}     # the neck skin grid from collar(), used by rebuild_chain()

def _bvh_of(o, dg):
    from mathutils.bvhtree import BVHTree
    e = o.evaluated_get(dg); mw = o.matrix_world
    me = e.to_mesh()
    V = [mw @ v.co for v in me.vertices]; F = [list(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return BVHTree.FromPolygons(V, F)

def _neck_frame(name, arm, dg):
    """chin height, head height H and the neck-base centre c used by the yoke, collar and chain"""
    hd = bpy.data.objects[name + '_head']; nko = bpy.data.objects[name + '_neck']
    HV = np.array([(hd.matrix_world @ v.co)[:] for v in hd.evaluated_get(dg).data.vertices])
    cy = HV[:, 1].mean(); fr = HV[(np.abs(HV[:, 0]) < 0.02) & (HV[:, 1] < cy - 0.02)]
    chin = fr[:, 2].min(); H = HV[:, 2].max() - chin
    NV = np.array([(nko.matrix_world @ v.co)[:] for v in nko.evaluated_get(dg).data.vertices])
    nk = arm.matrix_world @ arm.pose.bones['neck'].head
    zc = nk.z - 0.04; s_ = np.abs(NV[:, 2] - zc) < 0.006
    c = Vector((NV[s_, 0].mean(), NV[s_, 1].mean(), zc))
    return chin, H, c, NV

def _dir(a, ph):
    return Vector((math.sin(a) * math.cos(ph), -math.cos(a) * math.cos(ph), math.sin(ph)))   # a = 0 toward the face (-y)

def collar(name, arm, teeo):
    """round 11: a low crew neck. The neck tube is rebuilt as one skin from inside the head down through a smooth
    fillet into the shoulders, chest and upper back (it replaces the ragged body rim), the tee is cut along a crew
    neckline well below the chin, and a ribbed band with a rolled edge sits on the cut."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    body = bpy.data.objects[name]; cb = bpy.data.objects[name + '_collider']; nko = bpy.data.objects[name + '_neck']
    chin, H, c0_, NV = _neck_frame(name, arm, dg)
    if name in _PLAIN:                                                             # round 12: redo the nape blend against the head as posed (seated: head bone turns)
        hd_ = bpy.data.objects[name + '_head']; Pl = _PLAIN[name]
        NV = np.array([(nko.matrix_world @ Vector(p))[:] for p in _nape_blend(hd_, nko, Pl, NECK_N, len(Pl) // NECK_N)])
        dg = bpy.context.evaluated_depsgraph_get()
    nk = arm.matrix_world @ arm.pose.bones['neck'].head
    B_neck = _bvh_of(nko, dg)
    # body skin with the neck opening capped (the egg-head cut left the tops of the shoulders open beside the neck)
    ce = cb.evaluated_get(dg); cm = ce.to_mesh(); bmc = bmesh.new(); bmc.from_mesh(cm); ce.to_mesh_clear(); bmc.transform(cb.matrix_world)
    opn = [ed for ed in bmc.edges if ed.is_boundary and all((v.co - nk).length < 0.2 for v in ed.verts)]
    if opn:
        rf = bmesh.ops.holes_fill(bmc, edges=opn, sides=0); bmesh.ops.triangulate(bmc, faces=rf['faces'])
    B_col = BVHTree.FromBMesh(bmc); bmc.free()
    # tube rings (face_head builds 28 rings of 64), upsampled to 128 round with a periodic cubic
    Nt = NECK_N; Mt = len(NV) // Nt; RING = NV.reshape(Mt, Nt, 3)
    mid = (-np.roll(RING, 1, 1) + 9 * RING + 9 * np.roll(RING, -1, 1) - np.roll(RING, -2, 1)) / 16
    RING = np.stack([RING, mid], 2).reshape(Mt, 2 * Nt, 3); N = 2 * Nt
    kj = int(np.argmin(np.abs(RING[:, :, 2].mean(1) - (nk.z + 0.002))))           # the skin is the plain tube above this ring
    ax = Vector(RING[kj].mean(0))
    c = Vector((ax.x, ax.y, nk.z - 0.13))                                          # fan pivot deep in the neck root: sees the tube, shoulders, chest and back
    # below that ring: per column, rays from the pivot sweep from the ring point down over the body; skin = smooth union of tube and body
    Mg = 64; PHB = math.radians(-20.0)
    ez = Vector((0, 0, 1))
    RT = np.zeros((N, Mg)); RC = np.zeros((N, Mg)); DIR = np.zeros((N, Mg, 3))
    for i in range(N):
        v0 = Vector(RING[kj, i]) - c; ph0 = math.asin(v0.normalized().z)
        w = Vector((v0.x, v0.y, 0)).normalized()
        for j in range(Mg):
            ph = ph0 + (PHB - ph0) * (j + 1) / Mg
            d = w * math.cos(ph) + ez * math.sin(ph); DIR[i, j] = d[:]
            h = B_neck.ray_cast(c + d * 0.5, -d, 0.5)                              # round 13: the tube's OUTERMOST skin along the ray (a ray from the
            RT[i, j] = 0.5 - h[3] if h[0] is not None else 0.0                     # pivot grazing the muscle relief could exit early and land a column low)
            h = B_col.ray_cast(c, d, 0.6)
            RC[i, j] = (h[0] - c).length if h[0] is not None else 0.0
    # round 13: despike the tube hits round each row (a grazing ray on the muscle relief can land a column off the surface: a thin line)
    for p_ in range(8):                                                            # and a light round-the-neck soften (more on the rows just under the tube ring)
        sm_ = 0.5 * RT + 0.25 * (np.roll(RT, 1, 0) + np.roll(RT, -1, 0)); wq = 1.0 if p_ < SOFT_ALL else (np.arange(Mg) < SOFT_ROWS)[None, :].astype(float)
        RT = np.where(RT > 0, RT + wq * (sm_ - RT), RT)
    RTs = np.stack([np.roll(RT, k, 0) for k in (-2, -1, 0, 1, 2)], 0); RTm = np.median(RTs, 0)
    spk = (np.abs(RT - RTm) > 0.0012) & (RTm > 0)
    if spk.any(): print('collar: despiked', int(spk.sum()), 'tube hits')
    RT = np.where(spk, RTm, RT)
    def blur(X, n):
        for _ in range(n):
            X = 0.5 * X + 0.125 * (np.roll(X, 1, 0) + np.roll(X, -1, 0)) + 0.125 * (np.concatenate([X[:, :1], X[:, :-1]], 1) + np.concatenate([X[:, 1:], X[:, -1:]], 1))
        return X
    RTh = RT.copy()                                                                # round 13: judged against the tube without its muscle relief (round-the-neck blur),
    for _ in range(40): RTh = 0.5 * RTh + 0.25 * (np.roll(RTh, 1, 0) + np.roll(RTh, -1, 0))   # so the hidden/visible body edge does not jump column to column (a thin line)
    hidden = (RC < 1e-6) | (RC < RTh - 0.003)                                      # the body's neck stub and cap inside the tube
    # round 12: next to the tube, carry the shoulder surface on (linear in the row) instead of dropping it 3 cm inside: the
    # union then meets the tube in a proper fillet, not a ridge where the body suddenly appears
    RCx = RC.copy(); ext = np.zeros_like(hidden)
    for i in range(N):
        vis = np.where(~hidden[i])[0]
        if len(vis) < 6: continue
        j1 = vis[0]
        if j1 == 0 or hidden[i, j1:j1 + 6].any(): continue
        sl = (RC[i, j1 + 5] - RC[i, j1]) / 5.0
        RCx[i, :j1] = RC[i, j1] + sl * (np.arange(j1) - j1); ext[i, :j1] = True
    hid2 = hidden & ~ext
    vm = (~hid2).astype(float)                                                     # the low-poly body is faceted: blur it well, over body hits only
    RCb = blur(np.where(hid2, 0.0, RCx), 16) / np.maximum(blur(vm, 16), 1e-6)
    RC = np.where(hid2, RT - 0.03, RCb)
    sx = np.array([abs(DIR[i, 0, 0]) / (math.hypot(DIR[i, 0, 0], DIR[i, 0, 1]) + 1e-12) for i in range(N)])[:, None]
    k = YOKE_K + (YOKE_KS - YOKE_K) * sx ** YOKE_KP                                # round 12: a broad fillet at the sides: the neck widens into sloping shoulders
    q = np.maximum(k - np.abs(RT - RC), 0.0) / k
    R = np.maximum(RT, RC) + q * q * k / 4 * _ss5(-0.5, 5.0, np.arange(Mg))[None, :]   # smooth union: a fillet in the crease (none on the tube ring itself)
    Rb = blur(R, YOKE_BLUR); wj = np.clip((np.arange(Mg) - 2) / YOKE_BLURW, 0, 1)[None, :]   # last soften, kept exact next to the tube ring
    R = R * (1 - wj) + Rb * wj
    G = np.array(c[:]) + DIR * R[:, :, None]
    P = np.concatenate([G[:, ::-1], np.transpose(RING[kj:], (1, 0, 2))], 1)        # columns run from low on the body up into the head
    M = P.shape[1]
    S = np.concatenate([np.zeros((N, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    S -= S[:, Mg:Mg + 1]                                                           # arc measured from the tube ring the fan starts at: same origin in every column
    # round 13: re-zero each column's arc at a height just below the whole neckline (under the neck muscles), so the
    # muscles' extra arc length higher up cannot put a wave into the smooth neckline fit
    zref = chin - H * max(COLLAR_DROP) - 0.004
    for i in range(N):
        j = M - 1
        while j > 0 and P[i, j - 1, 2] < P[i, j, 2]: j -= 1
        if P[i, j, 2] < zref: S[i] -= np.interp(zref, P[i, j:, 2], S[i, j:])
    dPa = np.roll(P, -1, 0) - np.roll(P, 1, 0); dPp = np.gradient(P, axis=1)
    NRM = np.cross(dPp, dPa); NRM /= np.linalg.norm(NRM, axis=2, keepdims=True) + 1e-12
    out_ = P - np.array(c[:])                                                      # away from the deep pivot: outward everywhere, shelves included
    NRM *= np.sign((NRM * out_).sum(2) + 1e-9)[:, :, None]
    # the neckline: arc position along each column of the collar top, rib, and tee edge
    def drop(a):
        u = (1 - math.cos(a)) / 2; f, s, b = COLLAR_DROP
        return f + (b - f) * u + 4 * (s - (f + b) / 2) * u * (1 - u)
    AZ = np.array([math.atan2(P[i, -1, 0] - c.x, -(P[i, -1, 1] - c.y)) for i in range(N)])
    J0 = np.zeros(N, int)                                                          # rows that run monotonically down from the top
    for i in range(N):
        j = M - 1
        while j > 0 and P[i, j - 1, 2] < P[i, j, 2]: j -= 1
        J0[i] = j
    s_raw = np.array([np.interp(chin - H * drop(AZ[i]), P[i, J0[i]:, 2], S[i, J0[i]:]) for i in range(N)])
    # where the skin is a flat shelf (tops of the shoulders) a height picks a poor spot: fit a smooth curve round the
    # neck, weighted by how steep the skin is at each raw point, so the neckline never jumps between columns
    wt = np.array([max(0.02, abs(np.interp(s_raw[i] + 0.002, S[i], P[i, :, 2]) - np.interp(s_raw[i] - 0.002, S[i], P[i, :, 2])) / 0.004) ** NECKLINE_WP for i in range(N)])
    Bf = np.stack([np.ones(N)] + [f_(k * AZ) for k in range(1, NECKLINE_H + 1) for f_ in (np.cos, np.sin)], 1)
    coef = np.linalg.lstsq(Bf * wt[:, None], s_raw * wt, rcond=None)[0]
    s_top = Bf @ coef
    g = np.array([1, 4, 6, 4, 1], float) / 16
    s_tee = s_top - COLLAR_W; s_cut = s_tee + 0.003; s_low = s_tee - YOKE_DOWN
    def at(i, s):
        return (np.array([np.interp(s, S[i], P[i, :, k]) for k in range(3)]), np.array([np.interp(s, S[i], NRM[i, :, k]) for k in range(3)]))
    _GRID[name] = dict(P=P, S=S, NRM=NRM, s_top=s_top, AZ=AZ, c=np.array(c[:]), RT=RT, RC=RC, R=R, Mg=Mg)
    # queries on the skin: nearest point, its smooth normal, its column and arc position
    Fq = [(i * M + j, i * M + j + 1, ((i + 1) % N) * M + j + 1, ((i + 1) % N) * M + j) for i in range(N) for j in range(M - 1)]
    B_skin = BVHTree.FromPolygons([Vector(p) for p in P.reshape(-1, 3)], Fq)
    def skin(p, maxd=0.06):
        loc, nrm, fi, dist = B_skin.find_nearest(p, maxd)
        if loc is None: return None
        i, j = divmod(fi, M - 1); i1 = (i + 1) % N
        e1 = Vector(P[i, j + 1] - P[i, j]); e2 = Vector(P[i1, j] - P[i, j]); dl = loc - Vector(P[i, j])
        t = min(1, max(0, dl.dot(e1) / max(e1.length_squared, 1e-12))); u = min(1, max(0, dl.dot(e2) / max(e2.length_squared, 1e-12)))
        n = Vector(NRM[i, j] * (1 - t) * (1 - u) + NRM[i, j + 1] * t * (1 - u) + NRM[i1, j] * (1 - t) * u + NRM[i1, j + 1] * t * u).normalized()
        s = (S[i, j] + t * (S[i, j + 1] - S[i, j])) * (1 - u) + (S[i1, j] + t * (S[i1, j + 1] - S[i1, j])) * u
        return loc, n, s, s_cut[i] * (1 - u) + s_cut[i1] * u, s_low[i] * (1 - u) + s_low[i1] * u
    # the new neck skin replaces the tube: tube rings above, fillet and body below, trimmed a little under the tee
    Fk = [(i * M + j, ((i + 1) % N) * M + j, ((i + 1) % N) * M + j + 1, i * M + j + 1) for i in range(N) for j in range(M - 1)
          if S[i, j + 1] >= s_low[i] and S[(i + 1) % N, j + 1] >= s_low[(i + 1) % N]]
    inv = nko.matrix_world.inverted()
    nm = bpy.data.meshes.new(name + '_neck3'); nm.from_pydata([tuple(inv @ Vector(p)) for p in P.reshape(-1, 3)], [], Fk); nm.update()
    bm = bmesh.new(); bm.from_mesh(nm); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(nm); bm.free()
    for p in nm.polygons: p.use_smooth = True
    nm.materials.append(MQ.SKIN)
    old = nko.data; nko.data = nm; bpy.data.meshes.remove(old)
    # body skin now covered by the neck skin goes (it was the ragged rim)
    be = body.evaluated_get(dg); BW = [body.matrix_world @ v.co for v in be.data.vertices]
    kill = set()
    for vi, p in enumerate(BW):
        if (p - c).length > 0.25: continue
        r = skin(p, 0.03)
        if r is not None and r[2] >= r[4] + 0.008: kill.add(vi)
    if kill:
        bm = bmesh.new(); bm.from_mesh(body.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.index in kill for v in f.verts)], context='FACES')
        bm.to_mesh(body.data); bm.free()
    # cut the tee along the neckline; just below it, ease the tee onto a clean, even offset off the skin
    tme = teeo.data; tmw = teeo.matrix_world; tinv = tmw.inverted()
    TV = [tmw @ v.co for v in tme.vertices]
    fval = np.full(len(TV), -1.0)                                                  # < 0 keeps, > 0 is above the neckline (metres of arc)
    for vi, w in enumerate(TV):
        if (w - c).length > 0.25: continue
        r = skin(w, 0.05)
        if r is None: continue
        loc, n, s, sc_, sl_ = r; fval[vi] = s - (sc_ - TEE_STRIP)
        if s > sc_ - TEE_BLEND:                                                    # near the neckline: fully onto the clean offset, easing out below
            t = _ss5(sc_ - TEE_BLEND, sc_ - 0.4 * TEE_BLEND, s); TV[vi] = w * (1 - t) + (loc + n * TEE_OFF) * t
        dn = (TV[vi] - loc).dot(n)                                                 # round 12: never closer to the skin than TEE_OFF (the neck now flares into the shoulders)
        if dn < TEE_OFF: TV[vi] = TV[vi] + n * (TEE_OFF - dn)
    newV = [tuple(p) for p in TV]; ekey = {}
    def cut_pt(i, j):
        k_ = (min(i, j), max(i, j))
        if k_ not in ekey:
            lo, hi = (i, j) if fval[i] <= 0 else (j, i); a_, b_ = TV[lo].copy(), TV[hi].copy()
            for _ in range(10):                                                    # bisect the edge to the exact neckline
                m_ = (a_ + b_) / 2; r = skin(m_, 0.06)
                if r is None or r[2] - (r[3] - TEE_STRIP) <= 0: a_ = m_
                else: b_ = m_
            w = (a_ + b_) / 2
            r = skin(w, 0.06); p = (r[0] + r[1] * TEE_OFF) if r is not None else w
            ekey[k_] = len(newV); newV.append(tuple(p))
        return ekey[k_]
    newF = []; newM = []
    for p in tme.polygons:
        vs = list(p.vertices)
        if all(fval[v] <= 0 for v in vs): newF.append(vs); newM.append(p.material_index); continue
        if all(fval[v] > 0 for v in vs): continue
        out = []
        for k_ in range(len(vs)):
            i, j = vs[k_], vs[(k_ + 1) % len(vs)]
            if fval[i] <= 0: out.append(i)
            if (fval[i] <= 0) != (fval[j] <= 0): out.append(cut_pt(i, j))
        if len(out) >= 3: newF.append(out); newM.append(p.material_index)
    nm_ = bpy.data.meshes.new(name + '_tee_cut'); nm_.from_pydata([tuple(tinv @ Vector(p)) for p in newV], [], newF); nm_.update()
    nm_.polygons.foreach_set('material_index', newM)
    bm = bmesh.new(); bm.from_mesh(nm_)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0004)
    # round 12: a clean tee strip on the skin grid from the cut up under the binding, bridged onto the garment's cut edge
    # (one mesh, so shading runs on across the join; the garment's own neck opening is jagged and sits too low in front)
    K3 = 10; rows = []
    for k_ in range(1, K3):
        row = []
        for i in range(N):
            s = (s_cut[i] - TEE_STRIP) + TEE_STRIP * k_ / (K3 - 1)
            p, n = at(i, s); row.append(bm.verts.new(tuple(tinv @ Vector(p + n / (np.linalg.norm(n) + 1e-12) * TEE_OFF))))
        rows.append(row)
    bm.verts.ensure_lookup_table()
    _, n0 = at(0, s_cut[0] - 0.5 * TEE_STRIP); n0l = (tinv.to_3x3() @ Vector(n0)).normalized()
    strip_f = []
    for a_ in range(K3 - 2):
        for i in range(N):
            f_ = bm.faces.new((rows[a_][i], rows[a_ + 1][i], rows[a_ + 1][(i + 1) % N], rows[a_][(i + 1) % N])); f_.material_index = 0; strip_f.append(f_)
    bm.normal_update()
    if strip_f[0].normal.dot(n0l) < 0: bmesh.ops.reverse_faces(bm, faces=strip_f)
    cut_e = []
    for e in bm.edges:
        if not e.is_boundary or e.verts[0] in rows[0] or e.verts[0] in rows[-1]: continue
        ok = True
        for v in e.verts:
            r = skin(tmw @ v.co, 0.03)
            if r is None or abs(r[2] - (r[3] - TEE_STRIP)) > 0.0015: ok = False; break
        if ok: cut_e.append(e)
    row_e = [bm.edges.get((rows[0][i], rows[0][(i + 1) % N])) for i in range(N)]
    try:
        res = bmesh.ops.bridge_loops(bm, edges=cut_e + row_e)
        bf = res['faces']; bm.normal_update()
        for f_ in bf:
            f_.material_index = 0
            r = skin(tmw @ f_.calc_center_median(), 0.03)
            if r is not None and (tmw.to_3x3() @ f_.normal).dot(r[1]) < 0: bmesh.ops.reverse_faces(bm, faces=[f_])
        print('collar: tee strip bridged,', len(cut_e), 'cut edges,', len(bf), 'faces')
    except Exception as ex:
        print('collar: tee strip bridge failed:', ex, len(cut_e))
    bm.to_mesh(nm_); bm.free()
    for p in nm_.polygons: p.use_smooth = True
    for m_ in tme.materials: nm_.materials.append(m_)
    teeo.data = nm_; bpy.data.meshes.remove(tme)
    # round 12: a flat, thin binding (like his tee): from over the tee's cut edge it lies on the skin slope, easing from the
    # tee's outer surface down to a small rounded top edge that rests on the skin (no puffy rib, no rolled towel edge)
    h_tee = TEE_OFF + 0.0025                                                       # tee offset + its thickness
    K = 9; Vb = []
    for i in range(N):
        for k_ in range(K):
            t = k_ / (K - 1); s = (s_tee[i] - BAND_OVL) + t * (s_top[i] - BAND_R - (s_tee[i] - BAND_OVL))
            u = _ss5(s_tee[i] - 0.0005, s_top[i] - BAND_R, s)
            hh = (h_tee + 0.0006) * (1 - u) + (2 * BAND_R + 0.0002) * u
            p, n = at(i, s); Vb.append(tuple(p + n / (np.linalg.norm(n) + 1e-12) * hh))
    Fb = [(i * K + k_, ((i + 1) % N) * K + k_, ((i + 1) % N) * K + k_ + 1, i * K + k_ + 1) for i in range(N) for k_ in range(K - 1)]
    tee_m = bpy.data.materials[name + '_tee']
    bme = bpy.data.meshes.new(name + '_collarband'); bme.from_pydata(Vb, [], Fb); bme.update()
    for p in bme.polygons: p.use_smooth = True
    bme.materials.append(tee_m)
    band = bpy.data.objects.new(name + '_collarband', bme); teeo.users_collection[0].objects.link(band)
    so = band.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.0012; so.offset = 0
    # the garment's own neck opening is wider at the back and sides than the new crew neck: a tee strip just under the
    # tee's surface fills from under the band down over that gap (where the tee is there, it hides the strip)
    K2 = 12; Vs = []
    for i in range(N):
        for k_ in range(K2):
            s = s_cut[i] + 0.002 - 0.075 * k_ / (K2 - 1)
            p, n = at(i, s); Vs.append(tuple(p + n / (np.linalg.norm(n) + 1e-12) * (TEE_OFF + TEEFILL_UP - (TEEFILL_UP + 0.0012) * _ss5(s_cut[i] - 0.006, s_cut[i] - 0.014, s))))
    Fs = [(i * K2 + k_, i * K2 + k_ + 1, ((i + 1) % N) * K2 + k_ + 1, ((i + 1) % N) * K2 + k_) for i in range(N) for k_ in range(K2 - 1)]
    sme = bpy.data.meshes.new(name + '_teefill'); sme.from_pydata(Vs, [], Fs); sme.update()
    for p in sme.polygons: p.use_smooth = True
    sme.materials.append(tee_m)
    fill = bpy.data.objects.new(name + '_teefill', sme); teeo.users_collection[0].objects.link(fill)
    # the binding's small rounded top edge, resting on the skin
    pts = []
    for i in range(N):
        p, n = at(i, s_top[i] - BAND_R); pts.append(tuple(p + n / (np.linalg.norm(n) + 1e-12) * (BAND_R + 0.0002)))
    cobj = _tube(name + '_collar', pts, BAND_R, tee_m, teeo.users_collection[0], closed=True)
    cobj.data.bevel_resolution = 4
    for o in (band, cobj, fill):
        m_ = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'chest2'; o.matrix_world = m_

def BVHTree_from_mesh(me, mw):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [list(p.vertices) for p in me.polygons])

CHAIN_UP = float(os.environ.get('CHAINUP', '0.014'))     # chain above the collar top round the back and sides (m of arc along the skin)
CHAIN_DROP = float(os.environ.get('CHAINDROP', '0.757'))   # bottom of the chain's V (cross top) below the chin, in head heights
CHAIN_JW = float(os.environ.get('CHAINJW', '14'))         # round 12: chain points (each side of a join) smoothed into the bend
CHAIN_JS = int(os.environ.get('CHAINJS', '40'))           # ... smoothing passes there
CHAIN_A0 = float(os.environ.get('CHAINA0', '58'))         # where the chain leaves the neck side for the straight front run (deg from the front)

def rebuild_chain(name, arm, teeo):
    """round 11: the chain lies on the neck skin just above the collar round the back and sides, then runs in two
    straight lines (as seen from the front) over the rib and down the tee to the cross: it rides on the outermost
    surface everywhere, so it never goes under the cloth and has no loose ends"""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    chin, H, _c, NV = _neck_frame(name, arm, dg)
    g = _GRID[name]; P, S, NRM, s_top, AZ, c = g['P'], g['S'], g['NRM'], g['s_top'], g['AZ'], g['c']
    N = len(P)
    surf = [bpy.data.objects.get(name + s) for s in ('_tee', '_neck', '_collarband', '_collar', '_teefill')]
    bvs = [_bvh_of(o, dg) for o in surf if o is not None]
    rch = 0.0016
    def at(i, s):
        return np.array([np.interp(s, S[i], P[i, :, k]) for k in range(3)]), np.array([np.interp(s, S[i], NRM[i, :, k]) for k in range(3)])
    # round the back: on the skin, CHAIN_UP of arc above the collar top
    a0 = math.radians(CHAIN_A0)
    order = np.argsort(AZ % (2 * np.pi)); AZs = AZ[order] % (2 * np.pi)
    back = []
    for t in np.linspace(a0, 2 * np.pi - a0, 160):
        k = np.searchsorted(AZs, t) % N; i0 = order[k - 1]; i1 = order[k]
        u = ((t - AZ[i0]) % (2 * np.pi)) / max(1e-9, ((AZ[i1] - AZ[i0]) % (2 * np.pi)))
        p0, n0 = at(i0, s_top[i0] + CHAIN_UP); p1, n1 = at(i1, s_top[i1] + CHAIN_UP)
        p = p0 * (1 - u) + p1 * u; n = n0 * (1 - u) + n1 * u; n /= np.linalg.norm(n) + 1e-12
        back.append(p + n * (rch + 0.0006))
    back = np.array(back)
    # the front V, drawn in the front view (x, z): straight sides, a small round at the cross
    low = chin - H * CHAIN_DROP
    pL, pR = back[-1], back[0]                                                     # a = -a0 (viewer's left) and +a0
    def line(pa, pb, n):
        return [pa + (pb - pa) * t for t in np.linspace(0, 1, n)]
    bot = np.array([c[0], 0, low])
    rr = 0.012
    vL = np.array([pL[0], 0, pL[2]]); vR = np.array([pR[0], 0, pR[2]])
    dL = (vL - bot) / np.linalg.norm(vL - bot); dR = (vR - bot) / np.linalg.norm(vR - bot)
    qL = bot + dL * rr * 1.5; qR = bot + dR * rr * 1.5
    seg = line(vL, qL, 90)[1:]
    for t in np.linspace(0, 1, 13)[1:-1]:                                          # quadratic round through the bottom
        seg.append((1 - t) ** 2 * qL + 2 * (1 - t) * t * bot + t * t * qR)
    seg += line(qR, vR, 90)[:-1]
    front = []
    for q in seg:
        best = None
        for bv in bvs:
            h = bv.ray_cast(Vector((q[0], c[1] - 0.5, q[2])), Vector((0, 1, 0)), 1.0)
            if h[0] is not None and (best is None or h[3] < best[3]): best = h
        if best is None: front.append(None); continue
        ny = abs(best[1].y) if best[1] is not None else 1.0
        front.append(best[0].y - (rch + 0.0007) / max(0.35, ny))
    fy = np.array([v if v is not None else np.nan for v in front])
    if np.isnan(fy).any():
        ok = ~np.isnan(fy); fy[~ok] = np.interp(np.where(~ok)[0], np.where(ok)[0], fy[ok])
    # keep outside: min-filter (more forward), then smooth, never behind the raw hit
    w = 3; fm = np.array([fy[max(0, j - w):j + w + 1].min() for j in range(len(fy))])
    gk = np.exp(-0.5 * (np.arange(-4, 5) / 2.0) ** 2); gk /= gk.sum()
    fs = np.convolve(np.pad(fm, 4, mode='edge'), gk, 'valid')
    fy = np.minimum(fs, fy)
    front = np.array([(q[0], y, q[2]) for q, y in zip(seg, fy)])
    # blend the joins (back end -> V); front points are then laid back onto the outermost surface
    pts = np.vstack([back, front]); nb = len(back)
    for _ in range(3): pts = 0.5 * pts + 0.25 * (np.roll(pts, 1, 0) + np.roll(pts, -1, 0))
    # round 12: where the chain turns from round the neck into the front V it bends in a soft curve, not a corner:
    # extra smoothing near the two joins, then the points near the joins are kept just outside every surface
    nP = len(pts); idx = np.arange(nP)
    dj = np.minimum(np.minimum(np.abs(idx - nb), np.abs(idx - nb + nP)), np.minimum(np.abs(idx - (nP - 1)), np.abs(idx + 1)))
    wj_ = np.exp(-(dj / CHAIN_JW) ** 2)[:, None]
    for _ in range(CHAIN_JS):
        sm = 0.5 * pts + 0.25 * (np.roll(pts, 1, 0) + np.roll(pts, -1, 0)); pts = pts + wj_ * (sm - pts)
        for j in np.where(wj_[:, 0] > 0.02)[0]:                                   # only ever pushed outward, away from the neck axis
            q = pts[j]; dh = np.array([q[0] - c[0], q[1] - c[1], 0.0]); rq = np.linalg.norm(dh)
            if rq < 1e-6: continue
            dh /= rq; o_ = Vector((c[0] + dh[0] * 0.3, c[1] + dh[1] * 0.3, q[2]))
            rmax = 0.0
            for bv in bvs:
                h = bv.ray_cast(o_, Vector((-dh[0], -dh[1], 0.0)), 0.3)
                if h[0] is not None: rmax = max(rmax, 0.3 - h[3])
            rn = rmax + rch + 0.0006
            if rn > rq: pts[j] = np.array([c[0] + dh[0] * rn, c[1] + dh[1] * rn, q[2]])
    for j in range(nb, len(pts)):
        best = None
        for bv in bvs:
            h = bv.ray_cast(Vector((pts[j][0], c[1] - 0.5, pts[j][2])), Vector((0, 1, 0)), 1.0)
            if h[0] is not None and (best is None or h[3] < best[3]): best = h
        if best is not None:
            pts[j][1] = min(pts[j][1], best[0].y - (rch + 0.0007) / max(0.35, abs(best[1].y)))
    pts = [Vector(p) for p in pts]
    ch = bpy.data.objects[name + '_chain']; cr = bpy.data.objects[name + '_cross']
    for o in (ch, cr): o.parent = None; o.matrix_world = Matrix.Identity(4)
    ch.data.splines.clear(); sp = ch.data.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    lowp = min(pts, key=lambda p: p.z)
    # cross: hangs from the bottom of the V, flat on the tee (tilted to the chest)
    cs = [v.co.copy() for v in cr.data.vertices]; c0 = sum(cs, Vector()) / len(cs); top = max(v.z for v in cs)
    ctr = Vector((lowp.x, 0, lowp.z - 0.003 - (top - c0.z)))
    hit = None
    for bv in bvs:
        h = bv.ray_cast(Vector((ctr.x, c[1] - 0.5, ctr.z)), Vector((0, 1, 0)), 1.0)
        if h[0] is not None and (hit is None or h[3] < hit[3]): hit = h
    nrm = hit[1] if hit is not None else Vector((0, -1, 0))
    if nrm.y > 0: nrm = -nrm
    tilt = math.atan2(nrm.z, -nrm.y)                                               # chest leans back: the cross lies on it
    yy = (hit[0].y if hit is not None else lowp.y) - 0.0035
    rot = Matrix.Rotation(-tilt, 3, 'X')
    for v, co in zip(cr.data.vertices, cs):
        d = rot @ (co - Vector((c0.x, c0.y, top)))
        v.co = Vector((lowp.x, yy + 0.0005, lowp.z - 0.003)) + d
    for o in (ch, cr):
        mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'chest2'; o.matrix_world = mw

# round 25 (his front photos: squared shoulders, a flat shoulder line ending in a defined deltoid corner): the top of each
# shoulder is lifted, in the posed body, onto a target line SQ_T (drop below the chin, head heights, at SQ_A lateral distances
# from the neck centre, head heights); near the neck (a <= 0.5) the line, the trapezius and the visible neck stay as they were.
# Only columns below the target are lifted (the seated pose, with higher shoulders, gets less). Done on the body and its collider
# before the tee is fitted, so the tee follows.
SQ = float(os.environ.get('SQ', '0.0'))
SQ_A = [float(v) for v in os.environ.get('SQA', '0.5,0.6,0.7,0.8,0.9,0.95,1.0,1.05,1.08,1.11,1.14,1.17').split(',')]
SQ_T = [float(v) for v in os.environ.get('SQT', '0.315,0.35,0.385,0.42,0.452,0.468,0.485,0.505,0.525,0.56,0.63,0.74').split(',')]
SQ_D = [float(v) for v in os.environ.get('SQD', '0.10,0.45').split(',')]     # lift full down to this depth below the shoulder top, gone at the second (head heights)
SQ_X = float(os.environ.get('SQX', '0.0'))       # outer deltoid pulled in toward the arm by this (head heights) at a >= 1.1 (narrower, cleaner corner)
SQ_OFF = float(os.environ.get('SQOFF', '0.0086'))   # the fitted tee's top lies this far above the skin's (m, measured on v24)
SQ_NEG = int(os.environ.get('SQNEG', '0'))         # round 26: 1 = the target line may also lower the outline (rounder, lower shoulder corner)
SQ_REL = int(os.environ.get('SQREL', '5'))         # tee: relax passes that round off the shoulders (as before)
SQ_SUB = int(os.environ.get('SQSUB', '0'))         # tee: extra cuts in the faces over the shoulders (within SQ_SUBR of the shoulder joints)
SQ_SUBR = float(os.environ.get('SQSUBR', '0.12'))
SQ_SUBX = float(os.environ.get('SQSUBX', '0.14'))   # ... and only this far out from the middle (m): the neckline, its tee strip and the collar stay as they were

COL_NOHAND = int(os.environ.get('COLNOHAND', '1'))   # round 26: standing drape collides with the body minus the hands
SLV_OFF = float(os.environ.get('SLEEVEOFF', '0.0015'))     # round 26: sleeve this far off the upper-arm skin (m); 0 = as fitted
SLV_T = [float(v) for v in os.environ.get('SLEEVET', '0.03,0.09').split(',')]   # ... eased in between these distances down the upper-arm bone (m)
SLV_R = float(os.environ.get('SLEEVER', '0.085'))      # ... only within this radius of the bone (m)
SLV_LEN = float(os.environ.get('SLEEVELEN', '0.10'))      # round 27: 0.12->0.10 (grid: his near sleeve ends ~4 cm higher); round 26: sleeve cut this far down the upper-arm bone (m); 0 = garment hem
SLV_HEMOFF = float(os.environ.get('SLEEVEHEMOFF', '0.0005'))   # ... at the hem the sleeve eases down to this offset (m)
SLV_HEMW = float(os.environ.get('SLEEVEHEMW', '0.03'))         # ... over this length above the hem (m)

def _square_shoulders(name, arm):
    if SQ <= 0: return
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    chin, H, c, NV = _neck_frame_head(name, dg)
    xc = c
    objs = [bpy.data.objects[name + '_collider'], bpy.data.objects[name]]
    def posed(o):
        dg_ = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg_); me = e.to_mesh()
        P = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); e.to_mesh_clear(); return P
    from mathutils.bvhtree import BVHTree
    o0 = objs[0]; e0 = o0.evaluated_get(dg); m0 = e0.to_mesh()
    bvh = BVHTree.FromPolygons([o0.matrix_world @ v.co for v in m0.vertices], [list(p.vertices) for p in m0.polygons]); e0.to_mesh_clear()
    ab = np.arange(0.40, 1.36, 0.01)
    ys = np.linspace(-0.2, 0.2, 61)
    tops = {}
    for sg in (-1, 1):
        t = np.full(len(ab), np.nan)
        for k, a in enumerate(ab):                            # top of the body's front-view outline at this lateral distance
            for y in ys:
                h = bvh.ray_cast(Vector((xc + sg * a * H, y, chin + 0.05)), Vector((0, 0, -1)), 1.3 * H)
                if h[0] is not None and h[0].z < chin - 0.05 * H and (np.isnan(t[k]) or h[0].z > t[k]): t[k] = h[0].z
        ok = ~np.isnan(t); t = np.interp(ab, ab[ok], t[ok])
        tgt = chin - H * np.interp(ab, SQ_A, SQ_T, right=np.nan) - SQ_OFF      # target for the skin: the tee lies SQ_OFF above it
        lift = np.where(np.isnan(tgt), 0.0, np.maximum(0.0, tgt - t) if not SQ_NEG else (tgt - t))   # round 26: SQNEG=1 also lowers (rounds the corner)
        lift = np.convolve(np.pad(lift, 3, mode='edge'), np.ones(7) / 7, 'valid')
        r = np.clip((ab - SQ_A[0]) / 0.1, 0, 1); lift *= r * r * (3 - 2 * r)
        tops[sg] = (t, lift)
        print('square_shoulders side', sg, 'lift (mm) at a 0.6/0.8/0.9/1.0/1.1:', [round(1000 * float(np.interp(a_, ab, lift)), 1) for a_ in (0.6, 0.8, 0.9, 1.0, 1.1)])
    for o in objs:
        me = o.data; n = len(me.vertices)
        P0 = posed(o); R0 = np.array([v.co[:] for v in me.vertices])
        J = np.zeros((n, 3, 3))
        for k in range(3):                                   # the posed shape is linear in the rest co per vertex: dP = J dco
            R1 = R0.copy(); R1[:, k] += 0.01; me.vertices.foreach_set('co', R1.ravel()); me.update()
            bpy.context.view_layer.update(); J[:, :, k] = (posed(o) - P0) / 0.01
        D = np.zeros((n, 3))
        for sg in (-1, 1):
            t, lift = tops[sg]
            a = np.abs(P0[:, 0] - xc) / H; s = (np.sign(P0[:, 0] - xc) == sg) & (P0[:, 2] > chin - 1.6 * H) & (P0[:, 2] < chin) & (a > SQ_A[0] - 0.02)
            ti = np.interp(a, ab, t); li = np.interp(a, ab, lift, left=0.0, right=0.0)
            dep = (ti - P0[:, 2]) / H
            f = 1.0 - np.clip((dep - SQ_D[0]) / (SQ_D[1] - SQ_D[0]), 0, 1); f = f * f * (3 - 2 * f)
            D[s, 2] += (SQ * li * f)[s]
            if SQ_X:
                g = np.clip((a - 1.0) / 0.1, 0, 1) * f
                D[s, 0] -= (sg * SQ_X * H * g)[s]
        dR = np.linalg.solve(J, D[:, :, None])[:, :, 0]
        me.vertices.foreach_set('co', (R0 + dR).ravel()); me.update()
    bpy.context.view_layer.update()

RND_N = int(os.environ.get('RNDN', '12'))            # round 26: smoothing passes that round the deltoid cap (0 = off)
RND_L = float(os.environ.get('RNDL', '0.5'))         # ... step of each pass
RND_W = [float(v) for v in os.environ.get('RNDW', '0.22,0.5').split(',')]   # ... full within this front-view distance of the shoulder corner, gone at the second (head heights)
RND_C = [float(v) for v in os.environ.get('RNDC', '0.0,0.0').split(',')]     # ... centre moved by (out, down) from the outline's 45-deg point (head heights)

def _round_shoulders(name, arm):
    """round 26 (his words on v25: 'the shoulders are off'; his photo: a smooth sloping trapezius into a round, narrower deltoid):
    curvature-flow smoothing of the posed skin round each shoulder corner (front view), which rounds and shrinks the deltoid cap;
    written back to the rest mesh through the per-vertex pose Jacobian (as _square_shoulders), so every pose carries it"""
    if RND_N <= 0: return
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    chin, H, xc, NV = _neck_frame_head(name, dg)
    from mathutils.bvhtree import BVHTree
    co = bpy.data.objects[name + '_collider']; bo = bpy.data.objects[name]
    def posed(o):
        dg_ = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg_); me = e.to_mesh()
        P = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); e.to_mesh_clear(); return P
    PC = posed(co)
    bvh = BVHTree.FromPolygons([Vector(p) for p in PC], [list(p.vertices) for p in co.data.polygons])
    ab = np.arange(0.40, 1.36, 0.01); ys = np.linspace(-0.2, 0.2, 61)
    W = np.zeros(len(PC))
    for sg in (-1, 1):
        t = np.full(len(ab), np.nan)
        for k, a in enumerate(ab):
            for y in ys:
                h = bvh.ray_cast(Vector((xc + sg * a * H, y, chin + 0.05)), Vector((0, 0, -1)), 1.3 * H)
                if h[0] is not None and h[0].z < chin - 0.05 * H and (np.isnan(t[k]) or h[0].z > t[k]): t[k] = h[0].z
        ok = ~np.isnan(t); dr = (chin - np.interp(ab, ab[ok], t[ok])) / H
        sl = np.gradient(dr, ab); k45 = int(np.argmax((ab > 0.55) & (sl >= 1.0)))
        cx = xc + sg * (ab[k45] + RND_C[0]) * H; cz = chin - (dr[k45] + RND_C[1]) * H
        d2 = np.hypot(PC[:, 0] - cx, PC[:, 2] - cz) / H
        f = np.clip((RND_W[1] - d2) / (RND_W[1] - RND_W[0]), 0, 1); f = f * f * (3 - 2 * f)
        W = np.maximum(W, f * (np.sign(PC[:, 0] - xc) == sg))
        print('round_shoulders side', sg, 'corner (45 deg) at a %.2f drop %.3f H' % (ab[k45], dr[k45]))
    nb = [[] for _ in range(len(PC))]
    for e in co.data.edges:
        a_, b_ = e.vertices; nb[a_].append(b_); nb[b_].append(a_)
    act = np.nonzero(W > 0)[0]
    Q = PC.copy()
    for _ in range(RND_N):
        avg = np.array([Q[nb[i]].mean(0) for i in act])
        Q[act] += (RND_L * W[act])[:, None] * (avg - Q[act])
    DC = Q - PC
    kd = kdtree.KDTree(len(PC))
    for i, p in enumerate(PC): kd.insert(Vector(p), i)
    kd.balance()
    for o, D in ((co, DC), (bo, None)):
        me = o.data; n = len(me.vertices)
        P0 = PC if o is co else posed(o)
        if D is None:
            D = np.zeros((n, 3))
            for i, p in enumerate(P0):
                c_, j, dd = kd.find(Vector(p))
                if dd < 1e-5: D[i] = DC[j]
        mv = np.nonzero(np.abs(D).sum(1) > 1e-7)[0]
        if not len(mv): continue
        R0 = np.array([v.co[:] for v in me.vertices]); J = np.zeros((n, 3, 3))
        for k in range(3):
            R1 = R0.copy(); R1[:, k] += 0.01; me.vertices.foreach_set('co', R1.ravel()); me.update()
            bpy.context.view_layer.update(); J[:, :, k] = (posed(o) - P0) / 0.01
        me.vertices.foreach_set('co', R0.ravel()); me.update()
        dR = np.zeros((n, 3)); dR[mv] = np.linalg.solve(J[mv], D[mv][:, :, None])[:, :, 0]
        me.vertices.foreach_set('co', (R0 + dR).ravel()); me.update()
        print('round_shoulders', o.name, 'moved', len(mv), 'max %.1f mm' % (1000 * np.abs(D).max()))
    bpy.context.view_layer.update()

# round 28 (his words on v26/v27: "The shoulders still off. The dont curce like a semi circle"): his photo's shoulder outline is a flat
# trapezius that turns into a tight ROUND cap (circle fit in his body_match view: r ~0.48 head heights, centre high and well out); ours
# was a wide bell (r 0.59-0.67 H, centre lower/inner). _shoulder_cap pushes the posed skin radially, in the plane of his photo's camera
# (body turned CAPYAW), round a target circle per side so the cap outline follows his circle; written back through the pose Jacobian.
CAP = int(os.environ.get('CAP', '1'))
CAP_YAW = float(os.environ.get('CAPYAW', '15'))      # his photo's camera azimuth (deg; views.py BMYAW)
CAP_K = float(os.environ.get('CAPK', '0.2256'))      # metres per grid unit (his head height on our model, gridbody mm_per_square)
# his circles (body_match grid units: u out from the torso centre, h down from the crown): cu, ch, r, arc start deg, arc end deg; side -1 = left in picture
CAP_HIS = {-1: [float(v) for v in os.environ.get('CAPHISL', '0.607,1.767,0.490,-57,4').split(',')],
           1: [float(v) for v in os.environ.get('CAPHISR', '0.590,1.967,0.472,-50,0').split(',')]}
# calibration: (render fit - skin-silhouette fit) of the same v27 model, units: tee thickness / render vs raster offsets (du, dh, dr)
CAP_CAL = {-1: [float(v) for v in os.environ.get('CAPCALL', '0,0,0.025').split(',')],
           1: [float(v) for v in os.environ.get('CAPCALR', '0,0,-0.012').split(',')]}
CAP_BAND = float(os.environ.get('CAPBAND', '0.07'))   # inward fall-off of the push below the outline (m)
CAP_FADE = [float(v) for v in os.environ.get('CAPFADE', '18,25').split(',')]   # angular fade before the arc start / after the arc end (deg)
CAP_GAIN = float(os.environ.get('CAPGAIN', '1.3'))   # makes up for the mesh smoothing (skin within 3 mm of his circle over his arc)
CAP_SMA = float(os.environ.get('CAPSMA', '6'))        # angular smoothing of the push (deg, gaussian sigma)
CAP_SMN = int(os.environ.get('CAPSMN', '4'))          # mesh smoothing passes of the push
CAP_MEASURE = int(os.environ.get('CAPMEASURE', '0'))  # 1: print the skin-silhouette fit only, change nothing
CAP_SEAT = int(os.environ.get('CAPSEAT', '1'))       # 1: the seated build gets the cap too (made in the standing pose)

def _cap_raster(P, F, ra, crown, ac, res=0.001):
    """front-of-camera silhouette of the posed mesh: returns mask, and unit<->pixel helpers"""
    from PIL import Image as _I, ImageDraw as _D
    a = P @ ra; b = P[:, 2]
    x0, x1, z0, z1 = a.min() - 0.02, a.max() + 0.02, b.min() - 0.02, b.max() + 0.02
    W, Hh = int((x1 - x0) / res) + 1, int((z1 - z0) / res) + 1
    im = _I.new('L', (W, Hh), 0); d = _D.Draw(im)
    X = (a - x0) / res; Y = (z1 - b) / res
    for f in F: d.polygon([(X[i], Y[i]) for i in f], fill=1)
    m = np.asarray(im) > 0
    tp = lambda u, h: ((ac + u * CAP_K - x0) / res, (z1 - (crown - h * CAP_K)) / res)
    tu = lambda x, y: ((x * res + x0 - ac) / CAP_K, (crown - (z1 - y * res)) / CAP_K)
    return m, tp, tu

def _cap_rays(m, tp, tu, sg, cu, ch, th):
    cx, cy = tp(sg * cu, ch); pxu = CAP_K / 0.001
    out = []
    for t in np.radians(th):
        dx, dy = sg * np.cos(t), np.sin(t); r = 0.0; last = None
        while r < 1.2 * pxu:
            x, y = int(round(cx + r * dx)), int(round(cy + r * dy))
            if 0 <= y < m.shape[0] and 0 <= x < m.shape[1] and m[y, x]: last = r
            elif last is not None and r - last > 3: break
            r += 0.5
        out.append(np.nan if last is None else last / pxu)
    return np.array(out)

def _cap_fit(m, tp, tu, sg):
    """same cap fit as the round-28 image tool (body28/scr/shfit.py): flat trapezius end -> vertical tangent"""
    th = np.arange(-178, 60, 0.5); r = _cap_rays(m, tp, tu, sg, 0.62, 1.95, th); ok = ~np.isnan(r)
    P = np.c_[0.62 + r[ok] * np.cos(np.radians(th[ok])), 1.95 + r[ok] * np.sin(np.radians(th[ok]))]
    P = P[(P[:, 1] < 2.4) & (P[:, 0] > 0.3)]
    if os.environ.get('CAPDUMP'): np.save(os.environ['CAPDUMP'] + '_%d.npy' % sg, P)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; ss = np.arange(0, s[-1], 0.01)
    Q = np.c_[np.interp(ss, s, P[:, 0]), np.interp(ss, s, P[:, 1])]
    from scipy import ndimage as _nd
    Qs = np.c_[_nd.gaussian_filter1d(Q[:, 0], 2.5, mode='nearest'), _nd.gaussian_filter1d(Q[:, 1], 2.5, mode='nearest')]
    dd = np.gradient(Qs, axis=0); phi = np.degrees(np.unwrap(np.arctan2(dd[:, 1], dd[:, 0])))
    k = int(np.nonzero(Q[:, 1] > 2.03)[0][0]) if (Q[:, 1] > 2.03).any() else len(Q); Q, phi = Q[:k], phi[:k]
    trap = (Q[:, 0] > 0.5) & (Q[:, 0] < 0.75); phit = float(np.median(phi[trap]))
    cand = np.nonzero((Q[:, 0] > 0.6) & (phi > phit + 8))[0]; i0 = int([c for c in cand if (phi[c:c + 8] > phit + 8).all()][0])
    vv = np.nonzero((np.arange(len(phi)) > i0) & (phi >= 84))[0]
    iv = int(vv[0]) if len(vv) else int(np.argmax(Q[:, 0]))
    S_ = Q[i0:iv + 1]; A = np.c_[2 * S_[:, 0], 2 * S_[:, 1], np.ones(len(S_))]; x = np.linalg.lstsq(A, (S_ ** 2).sum(1), rcond=None)[0]
    rr = float(np.sqrt(x[2] + x[0] ** 2 + x[1] ** 2)); ang = lambda p: float(np.degrees(np.arctan2(p[1] - x[1], p[0] - x[0])))
    return [float(x[0]), float(x[1]), rr, ang(Q[i0]), ang(Q[iv])], phit

def _posed_np(o):
    dg_ = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg_); me = e.to_mesh()
    P = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); e.to_mesh_clear(); return P

def _write_posed_disp(name, PC, DC, tag):
    """move the collider's posed verts by DC (and the coincident body verts), through the per-vertex pose Jacobian into the rest mesh"""
    co = bpy.data.objects[name + '_collider']; bo = bpy.data.objects[name]
    kd = kdtree.KDTree(len(PC))
    for i, p in enumerate(PC): kd.insert(Vector(p), i)
    kd.balance()
    for o in (co, bo):
        me = o.data; n = len(me.vertices)
        P0 = PC if o is co else _posed_np(o)
        if o is co: D = DC
        else:
            D = np.zeros((n, 3))
            for i, p in enumerate(P0):
                c_, j, dd = kd.find(Vector(p))
                if dd < 1e-5: D[i] = DC[j]
        mv = np.nonzero(np.abs(D).sum(1) > 1e-7)[0]
        if not len(mv): continue
        R0 = np.array([v.co[:] for v in me.vertices]); J = np.zeros((n, 3, 3))
        for k in range(3):
            R1 = R0.copy(); R1[:, k] += 0.01; me.vertices.foreach_set('co', R1.ravel()); me.update()
            bpy.context.view_layer.update(); J[:, :, k] = (_posed_np(o) - P0) / 0.01
        me.vertices.foreach_set('co', R0.ravel()); me.update()
        dR = np.zeros((n, 3)); dR[mv] = np.linalg.solve(J[mv], D[mv][:, :, None])[:, :, 0]
        me.vertices.foreach_set('co', (R0 + dR).ravel()); me.update()
        print(tag, o.name, 'moved', len(mv), 'max %.1f mm' % (1000 * np.abs(D).max()))
    bpy.context.view_layer.update()

def _shoulder_cap(name, arm):
    if not CAP: return
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    chin, H, xc, HV = _neck_frame_head(name, dg); crown = float(HV[:, 2].max())
    co = bpy.data.objects[name + '_collider']; PC = _posed_np(co); F = [list(p.vertices) for p in co.data.polygons]
    yw = math.radians(CAP_YAW); ra = np.array([math.cos(yw), -math.sin(yw), 0.0])
    m, tp, tu = _cap_raster(PC, F, ra, crown, 0.0)
    rows = [int(round(tp(0, h)[1])) for h in np.linspace(2.6, 3.3, 8)]          # torso centre as gridbody (tee centre at chin + 1.6..2.3 H)
    cs = []
    for y in rows:
        r_ = np.nonzero(m[y])[0]; br = np.nonzero(np.diff(r_) > 1)[0]
        runs = list(zip([r_[0]] + list(r_[br + 1]), list(r_[br]) + [r_[-1]])); a_, b_ = max(runs, key=lambda t: t[1] - t[0]); cs.append(tu((a_ + b_) / 2, y)[0])
    ac = float(np.median(cs)) * CAP_K
    m, tp, tu = _cap_raster(PC, F, ra, crown, ac)
    a_v = PC @ ra - ac; z_v = PC[:, 2]
    DC = np.zeros_like(PC)
    for sg in (-1, 1):
        fit, phit = _cap_fit(m, tp, tu, sg)
        print('shoulder_cap side %d skin fit: centre (%.3f, %.3f) r %.3f arc %.0f..%.0f trap %.0f deg' % (sg, *fit, phit))
        if CAP_MEASURE: continue
        cu, ch, r, a0, a1 = CAP_HIS[sg]; du, dh, dr = CAP_CAL[sg]
        cu, ch, r = cu - du, ch - dh, r - dr                                          # his circle in skin-silhouette units
        th = np.arange(a0 - CAP_FADE[0] - 10, a1 + CAP_FADE[1] + 10, 0.5)
        rc = _cap_rays(m, tp, tu, sg, cu, ch, th)
        w = np.clip(np.minimum((th - (a0 - CAP_FADE[0])) / CAP_FADE[0], ((a1 + CAP_FADE[1]) - th) / CAP_FADE[1]), 0, 1); w = w * w * (3 - 2 * w)
        dl = np.where(np.isnan(rc), 0.0, (r - rc) * w)
        from scipy import ndimage as _nd
        dl = _nd.gaussian_filter1d(dl, CAP_SMA / 0.5, mode='nearest') * CAP_GAIN
        print('shoulder_cap side %d push (mm) at arc deg %s: %s' % (sg, [int(t) for t in th[::20]], [round(1000 * CAP_K * v, 1) for v in dl[::20]]))
        # vertices in the camera plane, polar round the target centre (units)
        U = sg * a_v / CAP_K; Hh = (crown - z_v) / CAP_K
        du_, dh_ = U - cu, Hh - ch; rho = np.hypot(du_, dh_); tv = np.degrees(np.arctan2(dh_, du_))
        sel = (U > 0.25) & (tv > th[0]) & (tv < th[-1])
        rcv = np.interp(tv, th, np.where(np.isnan(rc), 0, rc)); dv = np.interp(tv, th, dl)
        band = CAP_BAND / CAP_K
        s_ = np.clip((rho - (rcv - band)) / band, 0, 1); s_ = s_ * s_ * (3 - 2 * s_)
        amt = np.where(sel, dv * s_, 0.0) * CAP_K                                     # metres along the radial direction
        cth, sth = np.cos(np.radians(tv)), np.sin(np.radians(tv))
        DC += amt[:, None] * (sg * cth[:, None] * ra[None, :] - sth[:, None] * np.array([0, 0, 1.0])[None, :])
    if CAP_MEASURE or not np.abs(DC).max(): return
    if CAP_SMN:                                                                      # smooth the push over the mesh (no facets on the cap)
        nb = [[] for _ in range(len(PC))]
        for e in co.data.edges: a_, b_ = e.vertices; nb[a_].append(b_); nb[b_].append(a_)
        act = np.nonzero(np.abs(DC).sum(1) > 0)[0]; act = np.unique(np.r_[act, [j for i in act for j in nb[i]]])
        for _ in range(CAP_SMN): DC[act] = 0.5 * DC[act] + 0.5 * np.array([DC[nb[i]].mean(0) for i in act])
    _write_posed_disp(name, PC, DC, 'shoulder_cap')

# round 29 (v28 review): the right shoulder (in the picture) had a small pointed corner where the trapezius line met the cap push, and the two
# shoulders did not mirror each other in the front view (pose + per-side fits differ by up to ~2 cm). _shoulder_even works in the FRONT view:
# each side's outline round a centre inside the shoulder is pushed radially toward the smoothed mean of the two (mirrored) outlines over the
# trapezius + cap window (faded toward the neck and down the arm), then the push is mesh-smoothed; repeated EVENIT times.
EVEN = int(os.environ.get('EVEN', '1'))
TEE_SUB = int(os.environ.get('TEESUB', '1'))       # render-time subdivision of the baked tee + trousers (0 = off)
EVEN_WIN = [float(v) for v in os.environ.get('EVENWIN', '-45,-25,10,28').split(',')]   # polar deg: fade in from/to, fade out from/to (0 = out, -90 = up)
EVEN_C = [float(v) for v in os.environ.get('EVENC', '0.62,1.95').split(',')]             # polar centre (u, h units) inside the shoulder
EVEN_SM = float(os.environ.get('EVENSM', '7'))       # angular gaussian sigma of the target outline (deg): takes out corners
EVEN_MIX = float(os.environ.get('EVENMIX', '0.7'))   # 0.5 = both sides to the mean; 1 = right copies the left (mirrored), 0 = left copies the right
EVEN_IT = int(os.environ.get('EVENIT', '3'))
EVEN_K = float(os.environ.get('EVENK', '1.0'))      # share of the evening (0 = each side only smoothed toward its own outline, 1 = both to the mean)
EVEN_SMN = int(os.environ.get('EVENSMN', '6'))       # mesh smoothing passes of each push
EVEN_BAND = float(os.environ.get('EVENBAND', '0.06'))
EVEN_TAUB = int(os.environ.get('EVENTAUB', '16'))    # Taubin (no-shrink) smoothing passes of the posed skin over both shoulder caps (takes out the corner)
EVEN_TREG = [float(v) for v in os.environ.get('EVENTREG', '0.55,1.25,2.45').split(',')]   # region: u from the torso centre >= a, h below the crown b..c (units)

def _shoulder_even(name, arm):
    if not EVEN: return
    from scipy import ndimage as _nd
    co = bpy.data.objects[name + '_collider']; F = [list(p.vertices) for p in co.data.polygons]
    nb = [[] for _ in range(len(co.data.vertices))]
    for e in co.data.edges: a_, b_ = e.vertices; nb[a_].append(b_); nb[b_].append(a_)
    ra = np.array([1.0, 0.0, 0.0]); cu, ch = EVEN_C
    th = np.arange(EVEN_WIN[0] - 5, EVEN_WIN[3] + 5, 0.5)
    w = np.clip(np.minimum((th - EVEN_WIN[0]) / (EVEN_WIN[1] - EVEN_WIN[0]), (EVEN_WIN[3] - th) / (EVEN_WIN[3] - EVEN_WIN[2])), 0, 1); w = w * w * (3 - 2 * w)
    for it in range(EVEN_IT + 1):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        chin, H, xc, HV = _neck_frame_head(name, dg); crown = float(HV[:, 2].max())
        PC = _posed_np(co)
        m, tp, tu = _cap_raster(PC, F, ra, crown, 0.0)
        rows = [int(round(tp(0, h)[1])) for h in np.linspace(2.6, 3.3, 8)]; cs = []
        for y in rows:
            r_ = np.nonzero(m[y])[0]; br = np.nonzero(np.diff(r_) > 1)[0]
            runs = list(zip([r_[0]] + list(r_[br + 1]), list(r_[br]) + [r_[-1]])); a_, b_ = max(runs, key=lambda t: t[1] - t[0]); cs.append(tu((a_ + b_) / 2, y)[0])
        ac = float(np.median(cs)) * CAP_K
        m, tp, tu = _cap_raster(PC, F, ra, crown, ac)
        rs = {sg: _cap_rays(m, tp, tu, sg, cu, ch, th) for sg in (-1, 1)}
        ok = ~(np.isnan(rs[-1]) | np.isnan(rs[1]))
        mean = np.where(ok, (1 - EVEN_MIX) * rs[1] + EVEN_MIX * rs[-1], np.nan)
        mean = np.interp(th, th[ok], mean[ok])
        tg = {sg: _nd.gaussian_filter1d((1 - EVEN_K) * np.interp(th, th[ok], rs[sg][ok]) + EVEN_K * mean, EVEN_SM / 0.5, mode='nearest') for sg in (-1, 1)}
        a_v = PC @ ra - ac; z_v = PC[:, 2]; DC = np.zeros_like(PC); rep = []
        for sg in (-1, 1):
            dl = np.where(ok, (tg[sg] - rs[sg]) * w, 0.0)
            rep.append(round(1000 * CAP_K * float(np.nanmax(np.abs(np.where(w > 0.99, rs[1] - rs[-1], 0)))), 1)); rep.append(round(1000 * CAP_K * float(np.nanmax(np.abs(np.where(w > 0, rs[1] - rs[-1], 0)))), 1))
            U = sg * a_v / CAP_K; Hh = (crown - z_v) / CAP_K
            du_, dh_ = U - cu, Hh - ch; rho = np.hypot(du_, dh_); tv = np.degrees(np.arctan2(dh_, du_))
            sel = (U > 0.25) & (tv > th[0]) & (tv < th[-1])
            rcv = np.interp(tv, th, np.where(np.isnan(rs[sg]), 0, rs[sg])); dv = np.interp(tv, th, dl); band = EVEN_BAND / CAP_K
            s_ = np.clip((rho - (rcv - band)) / band, 0, 1); s_ = s_ * s_ * (3 - 2 * s_)
            amt = np.where(sel, dv * s_, 0.0) * CAP_K
            cth, sth = np.cos(np.radians(tv)), np.sin(np.radians(tv))
            DC += amt[:, None] * (sg * cth[:, None] * ra[None, :] - sth[:, None] * np.array([0, 0, 1.0])[None, :])
        print('shoulder_even it %d: front |R-L| max %.1f mm full-weight window, %.1f mm whole window (axis x %.4f), push max %.1f mm' % (it, rep[0], rep[1], ac, 1000 * np.abs(DC).max()))
        if it == EVEN_IT:
            if EVEN_TAUB:                                                            # Taubin smoothing of the posed skin round both caps
                U = np.abs(a_v) / CAP_K; Hh = (crown - z_v) / CAP_K; a0_, h0_, h1_ = EVEN_TREG
                wt = np.clip((U - a0_) / 0.15, 0, 1) * np.clip((Hh - h0_) / 0.15, 0, 1) * np.clip((h1_ - Hh) / 0.25, 0, 1); wt = wt * wt * (3 - 2 * wt)
                act = np.nonzero(wt > 0)[0]; Q = PC.copy()
                for k_ in range(2 * EVEN_TAUB):
                    lam = 0.5 if k_ % 2 == 0 else -0.53
                    L = np.array([Q[nb[i]].mean(0) for i in act]) - Q[act]; Q[act] += lam * wt[act, None] * L
                DT = Q - PC; print('shoulder_even taubin: %d verts, max move %.1f mm' % (len(act), 1000 * np.abs(DT).max()))
                _write_posed_disp(name, PC, DT, 'shoulder_even_taubin')
            break
        if not np.abs(DC).max(): break
        act = np.nonzero(np.abs(DC).sum(1) > 0)[0]
        for _ in range(2): act = np.unique(np.r_[act, [j for i in act for j in nb[i]]])
        for _ in range(EVEN_SMN): DC[act] = 0.5 * DC[act] + 0.5 * np.array([DC[nb[i]].mean(0) for i in act])
        _write_posed_disp(name, PC, DC, 'shoulder_even')

def _neck_frame_head(name, dg):
    hd = bpy.data.objects[name + '_head']
    HV = np.array([(hd.matrix_world @ v.co)[:] for v in hd.evaluated_get(dg).data.vertices])
    cy = HV[:, 1].mean(); fr = HV[(np.abs(HV[:, 0]) < 0.02) & (HV[:, 1] < cy - 0.02)]
    chin = fr[:, 2].min(); H = HV[:, 2].max() - chin
    return chin, H, float(HV[:, 0].mean()), HV

def drape(name, arm, frames=60, seated=False, colliders=('_collider',), shoe_boxes=True, stretch=1.0):
    """cloth-simulate the tee and sweatpants on the posed body so they hang and fold naturally"""
    sc = bpy.context.scene
    _square_shoulders(name, arm)
    if not seated: _round_shoulders(name, arm); _shoulder_cap(name, arm); _shoulder_even(name, arm)
    elif CAP and CAP_SEAT:   # round 28: the seated driver gets the same cap, made in the standing pose (rest mesh), then the seated pose comes back
        _mb = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
        for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
        MQ.pose(arm, STAND); _shoulder_cap(name, arm); _shoulder_even(name, arm)
        for pb in arm.pose.bones: pb.matrix_basis = _mb[pb.name]
        bpy.context.view_layer.update()
    bpy.context.view_layer.update()
    pb = arm.pose.bones
    W = lambda b, tail=False: arm.matrix_world @ (pb[b].tail if tail else pb[b].head)
    _wdz = WAIST_DZ_SEAT if seated else WAIST_DZ
    hipz = W('hips').z + 0.05 + _wdz; neck = W('neck')
    cols = []; tmpcol = []
    for nm in colliders:
        o = bpy.data.objects[name + nm]
        if COL_NOHAND and not seated:              # round 26: the arms now hang close to the body: the fingers caught the trouser cloth (torn creases);
            o2 = o.copy(); o2.data = o.data.copy(); o2.name = o.name + '_sim'; o.users_collection[0].objects.link(o2)   # the sim collides with a copy without hands
            gi_ = {g.index for g in o2.vertex_groups if g.name.split('.')[0] == 'hand'}
            bmh_ = bmesh.new(); bmh_.from_mesh(o2.data); dl_ = bmh_.verts.layers.deform.verify(); bmh_.verts.ensure_lookup_table()
            kill_ = [v for v in bmh_.verts if sum(w for g, w in v[dl_].items() if g in gi_) > 0.3]
            bmesh.ops.delete(bmh_, geom=kill_, context='VERTS'); bmh_.to_mesh(o2.data); bmh_.free()
            print('drape: hands left out of the cloth collider (%d verts)' % len(kill_))
            tmpcol.append(o2); o = o2
        c = o.modifiers.new('col', 'COLLISION'); c.settings.thickness_outer = 0.006; c.settings.cloth_friction = 8
        cols.append(o)
    boxes = []
    if shoe_boxes and not seated:   # simple solid stand-ins for the sneakers (the shoe mesh is an open shell that traps cloth)
        sh = bpy.data.objects[name + '_shoes']
        Sv = np.array([(sh.matrix_world @ v.co)[:] for v in sh.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
        for sg in (1, -1):
            q = Sv[np.sign(Sv[:, 0]) == sg]
            cen = q.mean(0); q = cen + (q - cen) * 0.96
            bmh = bmesh.new()
            for pt in q: bmh.verts.new(pt)
            bmesh.ops.convex_hull(bmh, input=bmh.verts[:])
            hm = bpy.data.meshes.new('shoe_hull'); bmh.to_mesh(hm); bmh.free()
            bx = bpy.data.objects.new('shoe_hull', hm); bpy.context.scene.collection.objects.link(bx)
            c = bx.modifiers.new('col', 'COLLISION'); c.settings.cloth_friction = 8; c.settings.thickness_outer = 0.006
            boxes.append(bx)
    # ground under the shoes, or the seat cushion under the thighs
    if seated:   # seat cushion: a slab under the thighs only, ending short of the knees
        z = min(W('thigh.L').z, W('thigh.R').z) - 0.085
        y0 = W('hips').y + 0.15; y1 = min(W('shin.L').y, W('shin.R').y) + 0.08
        bpy.ops.mesh.primitive_cube_add(size=1, location=(W('hips').x, (y0 + y1) / 2, z - 0.05))
        bpy.context.object.scale = (0.56, abs(y0 - y1), 0.1)
    else:
        z = min((o.matrix_world @ v.co).z for o in [bpy.data.objects[name + '_shoes']] for v in o.data.vertices)
        bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, z))
    fl = bpy.context.object; c = fl.modifiers.new('col', 'COLLISION'); c.settings.cloth_friction = 10
    ob = bpy.data.objects[name + '_outfit']
    for m in ob.modifiers:
        if m.type == 'SOLIDIFY': ob.modifiers.remove(m); break
    arms_ = [m for m in ob.modifiers if m.type == 'ARMATURE']
    for m in arms_: m.show_viewport = False
    bpy.context.view_layer.update()
    ev_ = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    rzs = [(ob.matrix_world @ v.co).z for v in ev_.data.vertices]
    for m in arms_: m.show_viewport = True
    bpy.context.view_layer.update()
    hipzR = (arm.matrix_world @ arm.data.bones['hips'].head_local).z + 0.05 + _wdz
    neckzR = (arm.matrix_world @ arm.data.bones['neck'].head_local).z
    _bake_static(ob)
    me = ob.data
    at = me.attributes.new('rz', 'FLOAT', 'POINT'); at.data.foreach_set('value', rzs)
    fit_top(name, arm, ob, hipz, hipzR, neckzR)
    # split: the tee stays as fitted, only the trousers are simulated
    teeo = ob.copy(); teeo.data = me.copy(); teeo.name = name + '_tee'; ob.users_collection[0].objects.link(teeo)
    for o_, keep_top in ((teeo, True), (ob, False)):
        bm_ = bmesh.new(); bm_.from_mesh(o_.data)
        lay_ = bm_.verts.layers.float['rz']
        kill = [f for f in bm_.faces if (sum(v[lay_] for v in f.verts) / len(f.verts) > hipzR - 0.02) != keep_top]
        bmesh.ops.delete(bm_, geom=kill, context='FACES')
        bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if not v.link_faces], context='VERTS')
        bm_.to_mesh(o_.data); bm_.free()
    if SLV_LEN > 0:                                  # round 26: shorter sleeves (his tee: the hem sits high on the upper arm)
        bm_ = bmesh.new(); bm_.from_mesh(teeo.data); mwt_ = teeo.matrix_world; sl_ = bm_.verts.layers.float['slv']
        cut_ = []; hem_ = 0.0; mwti_ = mwt_.inverted()
        for b_ in ('uarm.L', 'uarm.R'):
            h_ = W(b_); ax_ = W(b_, True) - h_; ax_.normalize()
            def ins_(v_):
                q_ = (mwt_ @ v_.co) - h_; t_ = q_.dot(ax_)
                return v_[sl_] > 0.3 and (q_ - ax_ * t_).length < SLV_R and t_ > 0.0
            for v_ in bm_.verts:
                if ins_(v_): hem_ = max(hem_, ((mwt_ @ v_.co) - h_).dot(ax_))
            fs_ = [f_ for f_ in bm_.faces if all(ins_(v_) for v_ in f_.verts)]
            pc_ = mwti_ @ (h_ + ax_ * SLV_LEN); pn_ = (mwti_.to_3x3() @ ax_).normalized()   # straight cut across the arm: a clean hem
            geom_ = list({e for f_ in fs_ for e in f_.edges}) + fs_ + list({v for f_ in fs_ for v in f_.verts})
            bmesh.ops.bisect_plane(bm_, geom=geom_, dist=1e-5, plane_co=pc_, plane_no=pn_)
            for f_ in bm_.faces:
                c_ = mwt_ @ f_.calc_center_median(); q_ = c_ - h_; t_ = q_.dot(ax_)
                if t_ > SLV_LEN and (q_ - ax_ * t_).length < SLV_R and all(v_[sl_] > 0.3 for v_ in f_.verts): cut_.append(f_)
        print('sleeves: hem was %.3f m down the upper arm, cut at %.3f (%d faces)' % (hem_, SLV_LEN, len(set(cut_))))
        bmesh.ops.delete(bm_, geom=list(set(cut_)), context='FACES')
        bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if not v.link_faces], context='VERTS')
        bm_.to_mesh(teeo.data); bm_.free()
    for p_ in teeo.data.polygons: p_.use_smooth = True
    # longer legs that open over the sneakers, so gravity drops them into a stack on the shoe
    mwi_ = ob.matrix_world.inverted(); mw_ = ob.matrix_world
    sh = bpy.data.objects[name + '_shoes']
    S_ = np.array([(sh.matrix_world @ v.co)[:] for v in sh.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
    stop = S_[:, 2].max(); sole = S_[:, 2].min()
    for v in (me.vertices if not seated else []):
        p = mw_ @ v.co
        sd = 'L' if p.x > 0 else 'R'
        kn = W('shin.' + sd); an = W('shin.' + sd, True)
        if p.z >= kn.z or p.z > hipz - 0.1: continue
        p.z = kn.z + (p.z - kn.z) * stretch
        if p.z < stop + 0.05:
            t = max(0.0, min(1.0, (kn.z - p.z) / max(1e-6, kn.z - an.z)))
            ax = kn.lerp(an, t); r = Vector((p.x - ax.x, p.y - ax.y)); rl = r.length
            if rl > 1e-6:
                d = r / rl
                side = S_[(np.sign(S_[:, 0]) == np.sign(p.x)) & (S_[:, 2] > p.z - 0.03)]
                if len(side):
                    q = side[:, :2] - np.array([ax.x, ax.y]); ql = np.linalg.norm(q, axis=1) + 1e-9
                    cosang = (q @ np.array([d.x, d.y])) / ql
                    near = ql[cosang > 0.9]
                    need = (near.max() if len(near) else 0.0) * 0.55 + 0.02
                    if need > rl: r = d * need
                p.x = ax.x + r.x; p.y = ax.y + r.y
        p.z = max(p.z, sole + 0.02)
        v.co = mwi_ @ p
    if not seated:   # hems end at the top of the sneakers so the shoes show
        bm = bmesh.new(); bm.from_mesh(me)
        cut = [f for f in bm.faces if all((mw_ @ v.co).z < sole + 0.065 for v in f.verts)]
        bmesh.ops.delete(bm, geom=cut, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(me); bm.free()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    vg = ob.vertex_groups.new(name='pin')
    RZ = _rz(me)
    for v in me.vertices:
        if RZ[v.index] > hipzR - 0.075: vg.add([v.index], 1.0, 'REPLACE')   # waistband holds the trousers up
    cm = ob.modifiers.new('cloth', 'CLOTH'); st = cm.settings
    st.quality = 7; st.mass = 0.25; st.air_damping = 1.5
    st.tension_stiffness = 6; st.compression_stiffness = 2.5; st.shear_stiffness = 3; st.bending_stiffness = 0.05
    st.vertex_group_mass = 'pin'
    cm.collision_settings.distance_min = 0.004; cm.collision_settings.collision_quality = 3
    cm.point_cache.frame_start = 1; cm.point_cache.frame_end = frames
    f0 = sc.frame_current
    for f in range(1, frames + 1): sc.frame_set(f)
    _bake_static(ob)
    sc.frame_set(f0)
    # back onto the rig so it moves with the mannequin
    for o_ in (ob, teeo):
        mw = o_.matrix_world.copy(); o_.parent = arm; o_.matrix_world = mw
        if TEE_SUB:                                  # round 29: the baked cloth faces are ~3 cm: their corners showed as a point on the shoulder outline
            ss_ = o_.modifiers.new('sub', 'SUBSURF'); ss_.levels = 0; ss_.render_levels = TEE_SUB; ss_.boundary_smooth = 'PRESERVE_CORNERS'
        so = o_.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.0025; so.offset = 1
    collar(name, arm, teeo)
    rebuild_chain(name, arm, teeo)
    if WATCH: fit_watch(name, arm)
    for o in cols: o.modifiers.remove(o.modifiers['col'])
    for o in tmpcol:
        o0_ = bpy.data.objects.get(o.name[:-4])
        if o0_ and 'col' in o0_.modifiers: o0_.modifiers.remove(o0_.modifiers['col'])
        bpy.data.objects.remove(o)
    bpy.data.objects.remove(fl)
    for bx in boxes: bpy.data.objects.remove(bx)

# ---------------------------------------------------------------------------------------------------------------
# round 31 (Dec 25): rigid silver LINK WATCH on the left wrist (his tee photo). Built after the final pose (standing
# STAND or seated SEAT + seat_grip) from the posed, evaluated skin: rays from the forearm bone axis out to the skin over
# the band width give the forearm cross-section; an offset ellipse (oval) is fitted round it with a small even gap and
# a ring of rounded three-piece links, end pieces, lugs and a round case (bezel, dark face, hands, crown) are built on
# it. One mesh, BONE-parented to farm.L (no armature deform), so it keeps its shape whatever the wrist does.
WATCH = int(os.environ.get('WATCH', '1'))
WATCH_UP = float(os.environ.get('WATCHUP', '0.030'))       # band centre this far up the forearm from the wrist joint (m)
WATCH_W = float(os.environ.get('WATCHW', '0.019'))         # bracelet width (along the forearm)
WATCH_T = float(os.environ.get('WATCHT', '0.0035'))        # bracelet thickness
WATCH_GAP = float(os.environ.get('WATCHGAP', '0.0015'))    # target gap bracelet -> skin
WATCH_GMIN = float(os.environ.get('WATCHGMIN', '0.0010'))  # never closer than this
WATCH_GMAX = float(os.environ.get('WATCHGMAX', '0.0027'))  # round 36: gaps over this cost extra (the rigid oval left 3.3 mm at one spot)
WATCH_GMAXW = float(os.environ.get('WATCHGMAXW', '300'))
WATCH_CR = float(os.environ.get('WATCHCR', '0.0185'))      # case radius
WATCH_CH = float(os.environ.get('WATCHCH', '0.0085'))      # case height (with the bezel)
WATCH_LINK = float(os.environ.get('WATCHLINK', '0.0058'))  # link pitch along the bracelet

def fit_watch(name, arm, side='L'):
    from mathutils.bvhtree import BVHTree
    from scipy.optimize import minimize
    vl = bpy.context.view_layer; vl.update()
    body = bpy.data.objects[name]; col = body.users_collection[0]
    old = bpy.data.objects.get(name + '_watch')
    if old: bpy.data.objects.remove(old)
    sub = body.modifiers.get('sub'); lv0 = None
    if sub is not None: lv0 = sub.levels; sub.levels = sub.render_levels      # measure the skin as it renders
    vl.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    mw = body.matrix_world
    SV = [mw @ v.co for v in me.vertices]
    bvh = BVHTree.FromPolygons(SV, [list(p.vertices) for p in me.polygons])
    ev.to_mesh_clear()
    if sub is not None: sub.levels = lv0
    vl.update()
    s = side.lower()
    pb = arm.pose.bones['farm.' + side]; bn = arm.data.bones['farm.' + side]
    E = arm.matrix_world @ pb.head; Wj = arm.matrix_world @ pb.tail
    a = (Wj - E).normalized()
    D3 = (arm.matrix_world @ pb.matrix @ bn.matrix_local.inverted()).to_3x3()
    r = D3 @ (MQ.J[f'{s}-finger-1-1'] - MQ.J[f'{s}-hand'])                 # toward the thumb (radial side)
    r = (r - a * r.dot(a)).normalized()
    d = r.cross(a) if side == 'L' else a.cross(r)                              # back of the wrist (dorsal)
    d.normalize(); e = a.cross(d)
    c = Wj - a * WATCH_UP
    # forearm cross-section over the band width (+1 mm each side): rays from the bone axis out to the skin
    NA = 240; TH = np.linspace(0, 2 * np.pi, NA, endpoint=False)
    SX = np.linspace(-WATCH_W / 2 - 0.001, WATCH_W / 2 + 0.001, 9)
    R = np.full((len(SX), NA), np.nan)
    for i, sx in enumerate(SX):
        o = c + a * sx
        for j, t in enumerate(TH):
            h = bvh.ray_cast(o, d * math.cos(t) + e * math.sin(t), 0.08)
            if h[0] is not None: R[i, j] = (h[0] - o).length
    hw = WATCH_W / 2
    SL = []
    for i, sx in enumerate(SX):
        ok = ~np.isnan(R[i]); SL.append((sx / hw, np.stack([R[i] * np.cos(TH), R[i] * np.sin(TH)], 1)[ok]))
    P2 = np.concatenate([q_ for _, q_ in SL])
    c0 = P2.mean(0); U, S_, Vt = np.linalg.svd(P2 - c0); phi0 = math.atan2(Vt[0, 1], Vt[0, 0])
    q = (P2 - c0) @ Vt.T; A0, B0 = np.abs(q[:, 0]).max(), np.abs(q[:, 1]).max()
    def ell(x, z):     # the oval's ellipse at width position z = sx / (half width): a slightly conical band, still rigid
        return x[0] + x[5] * z, x[1] + x[6] * z, x[2], abs(x[3] + x[7] * z), abs(x[4] + x[8] * z)
    def gaps(el, pts):
        cx, cy, ph, A, B = el
        v = pts - np.array([cx, cy]); cr, sr = math.cos(ph), math.sin(ph)
        qx = v[:, 0] * cr + v[:, 1] * sr; qy = -v[:, 0] * sr + v[:, 1] * cr
        k = np.sqrt((qx / A) ** 2 + (qy / B) ** 2); rr = np.hypot(qx, qy)
        return rr * (1 / k - 1)
    def allg(x): return np.concatenate([gaps(ell(x, z), q_) for z, q_ in SL])
    def obj(x):
        g = allg(x)
        return np.sum((g - WATCH_GAP) ** 2) + 1e3 * np.sum(np.minimum(0, g - WATCH_GMIN) ** 2) + WATCH_GMAXW * np.sum(np.maximum(0, g - WATCH_GMAX) ** 2)
    x0 = np.array([c0[0], c0[1], phi0, A0 + WATCH_GAP, B0 + WATCH_GAP, 0, 0, 0, 0])
    res = minimize(obj, x0, method='Powell', options=dict(maxiter=40000, xtol=1e-7, ftol=1e-13))
    res = minimize(obj, res.x, method='Nelder-Mead', options=dict(maxiter=20000, xatol=1e-8, fatol=1e-14))
    X = res.x; dlt = max(0.0, WATCH_GMIN - allg(X).min())                                # offset so nothing is closer than GMIN
    PS = np.linspace(0, 2 * np.pi, 2880, endpoint=False)
    OV = {}
    def oval(sx):
        if sx in OV: return OV[sx]
        cx, cy, ph, A, B = ell(X, sx / hw)
        er = 1 / np.sqrt((np.cos(PS - ph) / A) ** 2 + (np.sin(PS - ph) / B) ** 2) + dlt
        O = np.stack([cx + er * np.cos(PS), cy + er * np.sin(PS)], 1)
        seg = np.linalg.norm(np.roll(O, -1, 0) - O, axis=1); arc = np.concatenate([[0], np.cumsum(seg)]); L_ = arc[-1]
        iT = int(np.argmax(O[:, 0])); arc = (arc[:-1] - arc[iT]) % L_
        o_ = np.argsort(arc); OV[sx] = (arc[o_], O[o_], L_, np.array([cx, cy])); return OV[sx]
    Lp = oval(0.0)[2]
    def at(sa, sx=0.0):   # sa: arc length from the top along the centre oval; same arc fraction on the oval at sx
        arcs, Os, L_, cc = oval(sx); sa = (sa / Lp * L_) % L_
        x = np.interp(sa, arcs, Os[:, 0], period=L_); y = np.interp(sa, arcs, Os[:, 1], period=L_)
        x1 = np.interp(sa + 1e-4, arcs, Os[:, 0], period=L_); y1 = np.interp(sa + 1e-4, arcs, Os[:, 1], period=L_)
        t2 = np.array([x1 - x, y1 - y]); t2 /= np.linalg.norm(t2); n2 = np.array([t2[1], -t2[0]])
        if n2 @ (np.array([x, y]) - cc) < 0: n2 = -n2
        P = c + d * float(x) + e * float(y) + a * sx; T3 = d * float(t2[0]) + e * float(t2[1]); N3 = d * float(n2[0]) + e * float(n2[1])
        return P, T3, N3
    bm = bmesh.new()
    def hull(pts, mat=0, smooth=False):
        vs = [bm.verts.new(p) for p in pts]
        rr_ = bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.delete(bm, geom=[v for v in rr_.get('geom_interior', []) if isinstance(v, bmesh.types.BMVert)], context='VERTS')
        for f in [f for f in rr_['geom'] if isinstance(f, bmesh.types.BMFace)]: f.material_index = mat; f.smooth = smooth
    def box(sa, l, a0, a1, h0, h1, h1b=None):      # h1b: top height at the a1 edge (rounded-over outer edge of the bracelet)
        pts = []
        for ax_, ht_ in ((a0, h1), (a1, h1 if h1b is None else h1b)):
            P, T3, N3 = at(sa, ax_); pts += [P + T3 * tl + N3 * hn for tl in (-l / 2, l / 2) for hn in (h0, ht_)]
        hull(pts)
    # case frame on the top of the oval
    PT, TT, NT = at(0.0)
    Z3 = NT; X3 = a.copy(); Y3 = Z3.cross(X3)                                          # X: 3 o'clock (toward the hand), Y: 12 o'clock
    # case bottom: above the bracelet top and clear of the skin under the whole case + lugs
    hmax = -1.0
    for u in np.linspace(-WATCH_CR - 0.001, WATCH_CR + 0.001, 15):
        for v in np.linspace(-WATCH_CR - 0.004, WATCH_CR + 0.004, 17):
            if u * u + v * v > (WATCH_CR + 0.004) ** 2: continue
            o = PT + Z3 * 0.03 + X3 * float(u) + Y3 * float(v)
            h = bvh.ray_cast(o, -Z3, 0.06)
            if h[0] is not None: hmax = max(hmax, 0.03 - (h[0] - o).length)
    hb = hmax + WATCH_GAP                                                             # caseback sits just off the skin (lugs carry the bracelet)
    B0p = PT + Z3 * hb
    # links (three pieces across: two outer, one centre a little prouder), end pieces and lugs, symmetric about the case
    sA = WATCH_CR + 0.0015; Lrem = Lp - 2 * sA; nl = max(8, int(round(Lrem / WATCH_LINK))); p = Lrem / nl
    ln = p - 0.0005
    for k in range(nl):
        sk = sA + p * (k + 0.5)
        box(sk, ln, -0.0037, -hw, 0, WATCH_T, WATCH_T - 0.0009)
        box(sk, ln, 0.0037, hw, 0, WATCH_T, WATCH_T - 0.0009)
        box(sk, ln, -0.0033, 0.0033, 0, WATCH_T + 0.0003)
    for sg in (1, -1):
        pts = []
        for sa in np.linspace(WATCH_CR - 0.006, sA - 0.0004, 5):
            for x_ in (-hw, hw):
                P, T3, N3 = at(sg * sa, x_); pts += [P + N3 * h_ for h_ in (0, WATCH_T)]
        pts += [B0p + Y3 * (sg * (WATCH_CR - 0.003)) + a * x_ + Z3 * 0.0 for x_ in (-hw, hw)]
        pts += [B0p + Y3 * (sg * (WATCH_CR - 0.0005)) + a * x_ + Z3 * (0.45 * WATCH_CH) for x_ in (-hw, hw)]
        hull(pts)
        Pe, Te, Ne = at(sg * (sA + 0.002))                                               # lug tips sit on the first link
        Pe = Pe - a * a.dot(Pe - c)
        for x0_, x1_ in ((hw, hw + 0.0018), (-hw - 0.0018, -hw)):
            lp = [B0p + Y3 * (sg * yy) + a * xx + Z3 * zz for xx in (x0_, x1_) for yy in (WATCH_CR - 0.004, WATCH_CR - 0.001) for zz in (0.0, 0.55 * WATCH_CH)]
            lp += [Pe + a * xx + Ne * hh for xx in (x0_, x1_) for hh in (0.0005, WATCH_T + 0.0008)]
            hull(lp)
    # case: a revolved profile (bezel, recessed dark face), 72 segments
    CR, CH = WATCH_CR, WATCH_CH; zt = CH; zf = CH - 0.0014
    prof = [(0.0, zf, 1), (0.79 * CR, zf, 1), (0.79 * CR, zt - 0.0002, 0), (0.82 * CR, zt, 0), (0.92 * CR, zt, 0), (0.985 * CR, zt - 0.0016, 0),
            (CR, zt - 0.0022, 0), (CR, 0.0012, 0), (0.93 * CR, 0.0, 0), (0.0, 0.0, 0)]
    NS = 72; rings = []
    for (rr_, zz, _) in prof:
        if rr_ == 0: rings.append([bm.verts.new(B0p + Z3 * zz)])
        else: rings.append([bm.verts.new(B0p + Z3 * zz + (X3 * math.cos(2 * math.pi * k / NS) + Y3 * math.sin(2 * math.pi * k / NS)) * rr_) for k in range(NS)])
    for i in range(len(prof) - 1):
        r0, r1 = rings[i], rings[i + 1]; mat = 1 if (prof[i][2] == 1 and prof[i + 1][2] == 1) else 0
        for k in range(NS):
            k1 = (k + 1) % NS
            if len(r0) == 1: vs = (r0[0], r1[k], r1[k1])
            elif len(r1) == 1: vs = (r0[k], r1[0], r0[k1])
            else: vs = (r0[k], r1[k], r1[k1], r0[k1])
            f = bm.faces.new(vs); f.material_index = mat; f.smooth = True
    # hour markers, hands (10:10), centre cap, crown at 3 o'clock
    F0 = B0p + Z3 * zf
    for k in range(12):
        ang = math.pi / 2 - 2 * math.pi * k / 12; u_ = X3 * math.cos(ang) + Y3 * math.sin(ang); w_ = Z3.cross(u_)
        L_ = 0.0028 if k % 3 == 0 else 0.0018
        hull([F0 + u_ * (0.74 * CR + tl) + w_ * ww + Z3 * zz for tl in (-L_, 0) for ww in (-0.0005, 0.0005) for zz in (0.0, 0.0003)], mat=2)
    for ang, L_, wd in ((math.radians(150 - 10 * 0), 0.45 * CR, 0.0008), (math.radians(30), 0.68 * CR, 0.0006)):   # hour at ~10, minute at 2
        u_ = X3 * math.cos(ang) + Y3 * math.sin(ang); w_ = Z3.cross(u_)
        hull([F0 + u_ * tl + w_ * ww + Z3 * zz for tl in (-0.0015, L_) for ww in (-wd, wd) for zz in (0.0004, 0.0008)], mat=2)
    hull([F0 + Z3 * zz + (X3 * math.cos(2 * math.pi * k / 12) + Y3 * math.sin(2 * math.pi * k / 12)) * 0.0011 for k in range(12) for zz in (0.0003, 0.001)], mat=2, smooth=True)
    hull([B0p + Z3 * (0.42 * CH + 0.0019 * math.sin(2 * math.pi * k / 16)) + Y3 * (0.0019 * math.cos(2 * math.pi * k / 16)) + X3 * xx
          for k in range(16) for xx in (CR - 0.0005, CR + 0.0024)], smooth=True)
    wm = bpy.data.meshes.new(name + '_watch'); bm.to_mesh(wm); bm.free()
    silver = _pbr(name + '_watchsilver', (0.86, 0.87, 0.89), 0.25, metal=1.0)
    face = _pbr(name + '_watchface', (0.012, 0.014, 0.02), 0.3, coat=0.5)
    hands = _pbr(name + '_watchhands', (0.92, 0.92, 0.93), 0.15, metal=1.0)
    for m_ in (silver, face, hands): wm.materials.append(m_)
    w = bpy.data.objects.new(name + '_watch', wm); col.objects.link(w)
    bv = w.modifiers.new('bev', 'BEVEL'); bv.width = 0.0008; bv.segments = 3; bv.limit_method = 'ANGLE'
    bv.angle_limit = math.radians(35); bv.harden_normals = True; bv.use_clamp_overlap = True
    _attach(w, arm, 'farm.' + side)
    # report: gap from the bracelet's inner surface to the skin (signed: negative = inside the skin)
    gl = []
    for sa in np.linspace(sA, Lp - sA, 120):
        for sx in (-hw, 0.0, hw):
            q_ = at(sa, sx)[0]; o = c + a * sx; dv = q_ - o
            hh = bvh.ray_cast(o, dv.normalized(), 0.08); nd = bvh.find_nearest(q_)[3]
            gl.append(nd if (hh[0] is None or (hh[0] - o).length <= dv.length) else -nd)
    gl = np.array(gl) * 1000
    rep = dict(gap_min=float(gl.min()), gap_med=float(np.median(gl)), gap_max=float(gl.max()), case_gap=float((hb - hmax) * 1000),
               case_lift=float(hb * 1000), oval_mm=tuple(round(float(2 * (v_ + dlt) * 1000), 1) for v_ in ell(X, 0)[3:]), perim=float(Lp * 1000), links=nl)
    print('WATCH %s: bracelet->skin gap mm min %.2f median %.2f max %.2f | case bottom %.1f mm over the band inner, %.2f mm over the skin | oval %s mm, perimeter %.0f mm, %d links'
          % (side, rep['gap_min'], rep['gap_med'], rep['gap_max'], rep['case_lift'], rep['case_gap'], rep['oval_mm'], rep['perim'], nl))
    arm['watch'] = str(rep)
    return w

_CLZ = float(os.environ.get('CLAVZ', '-0.37'))     # round 11: shoulders a little lower and more sloped (was -0.18)
_CLZR = float(os.environ.get('CLAVZR', '-0.21'))   # round 27: his photo's near (mannequin's right) shoulder sits ~2 cm higher than the far one
_UAX = float(os.environ.get('UARMX', '0.15'))      # round 27: upper arms out from the body (x share of their aim; 0.03 in round 26): his upper arms hang ~4 cm off the tee
_UAXR = float(os.environ.get('UARMXR', '0.19'))    # round 27: ... the right (near) one a little further out
_FAX = float(os.environ.get('FARMX', '-0.07'))     # round 27: forearms back in toward the thighs (0.02 in round 26; R gets +0.01 as before)
_THX = [float(v) for v in os.environ.get('THIGHX', '-0.03,-0.165').split(',')]   # round 27: legs lean to his right (his feet sit ~0.35 head heights to the picture's left of the torso): thigh x aim L, R (was 0.07, -0.07)
_SHX = [float(v) for v in os.environ.get('SHINX', '-0.02,-0.135').split(',')]    # ... shin x aim L, R (was 0.05, -0.05)
STAND = {'clav.L': ('aim', (1, 0.06, _CLZ)), 'clav.R': ('aim', (-1, 0.06, _CLZR)), 'uarm.L': ('aim', (_UAX, 0.04, -1)), 'farm.L': ('aim', (_FAX, -0.08, -1)),
         'uarm.R': ('aim', (-_UAXR, 0.03, -1)), 'farm.R': ('aim', (-_FAX - 0.01, -0.05, -1)),
         'hand.L': ('aim', (0.03, 0.0, -1)), 'hand.R': ('aim', (-0.03, 0.0, -1)),
         'thigh.L': ('aim', (_THX[0], 0, -1)), 'thigh.R': ('aim', (_THX[1], 0, -1)),
         'shin.L': ('aim', (_SHX[0], 0.02, -1)), 'shin.R': ('aim', (_SHX[1], 0.02, -1))}
if os.environ.get('STANDHAND', '1') == '1':   # round 36: the standing hand keeps its own (straight) line with the forearm; aiming it straight down bent the wrist 21 deg toward the thumb and 11 back (a scooped, claw-like hand)
    del STAND['hand.L'], STAND['hand.R']
    _SWX = float(os.environ.get('STANDWX', '0'))   # optional hand extension (deg) about the front-back axis (palm faces the thigh)
    if _SWX: STAND['hand.L'] = ('rot', (0, 1, 0), -_SWX); STAND['hand.R'] = ('rot', (0, 1, 0), _SWX)

_STZ = float(os.environ.get('SEATTHZ', '0.17'))     # round 27: seated thigh rise (z share of its aim)
_SSY = float(os.environ.get('SEATSHY', '-0.43'))    # round 27: seated shin forward reach (y share of its aim)
# seated at the wheel, facing -y; hands forward at the wheel rim
SEAT = {'hips': ('rot', (1, 0, 0), -8), 'chest': ('rot', (1, 0, 0), 4),
        'thigh.L': ('aim', (0.10, -1, _STZ)), 'thigh.R': ('aim', (-0.10, -1, _STZ)),      # round 27: the legs are ~19 cm longer: knees a little higher and
        'shin.L': ('aim', (0.02, _SSY, -1)), 'shin.R': ('aim', (-0.02, _SSY, -1)),         # the shins reach further forward, so the feet stay on the floor (was 0.06 / -0.35)
        'foot.L': ('aim', (0, -1, -0.2)), 'foot.R': ('aim', (0, -1, -0.2)),
        'uarm.L': ('aim', (0.25, -0.75, -0.55)), 'farm.L': ('aim', (-0.25, -1, 0.35)),
        'uarm.R': ('aim', (-0.25, -0.75, -0.55)), 'farm.R': ('aim', (0.25, -1, 0.35)),
        'hand.L': ('aim', (-0.3, -1, 0.3)), 'hand.R': ('aim', (0.3, -1, 0.3)),
        'head': ('rot', (1, 0, 0), -4)}


# ---------------------------------------------------------------------------------------------------------------
# round 30 (Dec 25): seated hands closed round the steering-wheel rim. Only the seated driving pose: after
# MQ.pose(arm, SEAT), seat_grip() re-aims both arms with a two-bone IK so each palm sits on the rim (10-and-2),
# twists the forearm/hand so the palm faces the rim and the wrist stays straight, then curls every finger
# (all three segments, closing until each segment touches the rim) and lays the thumb along the rim. The finger
# shapes are written into the rest mesh through the per-vertex pose Jacobian (so the standing pose is untouched:
# it is only ever built in another process). Wheel geometry comes in armature space (hero.add_driver).
GRIP_CLR = float(os.environ.get('GRIPCLR', '0.0028'))        # finger/palm to rim surface clearance (armature units ~ m)
GRIP_TH = [float(v) for v in os.environ.get('GRIPTH', '0,42').split(',')]    # grip angle range on the rim (deg up from horizontal; 30 = 10-and-2)
GRIP_PHI = [float(v) for v in os.environ.get('GRIPPHI', '30,105').split(',')]  # palm position round the rim tube (0 = driver side, 90 = outer edge)
GRIP_ELB = [float(v) for v in os.environ.get('GRIPELB', '0.55,0.35,-1').split(',')]   # elbow pole (out, back, down) for the left arm
GRIP_OPEN = float(os.environ.get('GRIPOPEN', '-25'))       # finger start angle (deg, opened from the relaxed curl) before closing on the rim
GRIP_DOFF = float(os.environ.get('GRIPDOFF', ('-0.012' if HANDMODEL else '-0.032') if FINGER_BONES else '-0.012'))   # round 37: modelled hand -0.012 (rim under the finger bases; deeper pushed the index into the rim)   # round 35: rim in the palm, ~14 mm in from the (now correctly placed) knuckle pivots   # round 34: 3 mm further toward the wrist (MCP pivots sit ~10 mm in from MakeHuman's)     # rim seat this far toward the fingers from under the knuckles
GRIP_AOFF = float(os.environ.get('GRIPAOFF', '0'))   # round 36: rim seat shifted across the palm (- = toward the index/thumb side: the rim sits deeper in the thumb web)
GRIP_PSIW = float(os.environ.get('GRIPPSIW', '1.5'))        # score cost per degree of rim-across-the-fingers tilt
GRIP_WSEL = float(os.environ.get('GRIPWSEL', '0.95'))
GRIP_ADD = float(os.environ.get('GRIPADD', '0.9'))          # share of each finger's spread from the middle finger taken out
GRIP_STRAIGHT = int(os.environ.get('GRIPSTRAIGHT', '1'))    # round 32: pick the grip spot / elbow so the wrist is straight
GRIP_SWW = float(os.environ.get('GRIPSWW', '3.0'))          # score per degree of wrist bend (round 32)
GRIP_PSIM = float(os.environ.get('GRIPPSIM', '35'))         # rim-across-the-fingers tilt searched (+-deg)
GRIP_PUSH = int(os.environ.get('GRIPPUSH', '2'))   # round 33: 2 = soft pad press
GRIP_BAND = float(os.environ.get('GRIPBAND', '0.008'))
GRIP_THPEN = float(os.environ.get('GRIPTHPEN', '400'))      # thumb-into-rim penalty weight
GRIP_TWW = float(os.environ.get('GRIPTWW', '1.0'))         # score per degree of forearm/hand twist (round 32)
GRIP_THP = float(os.environ.get('GRIPTHP', '15'))           # preferred grip angle (deg up from 9-and-3)
GRIP_ELBR = [float(v) for v in os.environ.get('GRIPELBR', '105,150').split(',')]   # relaxed elbow range (deg, 180 = locked straight)
GRIP_DROP = float(os.environ.get('GRIPDROP', '0.06'))       # elbow at least this far below the shoulder joint (armature m)
GRIP_OUT = [float(v) for v in os.environ.get('GRIPOUT', '-0.03,0.08').split(',')]  # elbow sideways from the shoulder joint (out > 0): not tucked into the ribs, not winged
GRIP_TWF = float(os.environ.get('GRIPTWF', '0.55'))          # share of the forearm/hand twist taken by the forearm bone (rest at the wrist)
# round 33 ("roll the thumb over the strings"): thumb rolled over the rim onto the 9/3 spoke, fingers wrapped round the rim
GRIP_PSIR = [float(v) for v in os.environ.get('GRIPPSIR', '').split(',')] if os.environ.get('GRIPPSIR') else None   # round 33: psi range for the left hand (mirrored for the right)
GRIP_SEATIN = float(os.environ.get('GRIPSEATIN', '0.006' if FINGER_BONES else '0'))   # round 35: rim 6 mm into the soft palm (real palm tissue squashes 5-8 mm)      # round 33: rim pressed this far into the soft palm pad (skin then pressed back onto the rim)
GRIP_KPS = int(os.environ.get('GRIPKPS', '1'))
GRIP_SEATBAND = float(os.environ.get('GRIPSEATBAND', '0.018' if HANDMODEL else '0'))   # round 37: palm strip (half-width along the hand, m) the rim seat clears
GRIP_SEATPAD = int(os.environ.get('GRIPSEATPAD', '0'))
GRIP_FDEV = float(os.environ.get('GRIPFDEV', '-30'))         # round 33: side bend of all fingers at the knuckles (deg, + = left-hand sense)
GRIP_FSEP = float(os.environ.get('GRIPFSEP', '0.0012'))     # min distance of a finger's middle/end segment skin to the fingers closed before it
GRIP_WEBS = int(os.environ.get('GRIPWEBS', '12'))           # thumb-web seam smoothing iterations (0 = off)
GRIP_WEBR = int(os.environ.get('GRIPWEBR', '3'))            # edge rings either side of the seam
GRIP_THW = [float(v) for v in os.environ.get('GRIPTHW', '0.1,0.75').split(',')]   # hand-weight ramp of the thumb base swing
GRIP_FTOL = float(os.environ.get('GRIPFTOL', '0.003'))     # round 33 finger grid: skin may come this much inside clr (pressed back after)
GRIP_FPROX = float(os.environ.get('GRIPFPROX', '0.5'))      # weight of the proximal-segment gap
GRIP_FNAT = float(os.environ.get('GRIPFNAT', '0.05'))       # mm per deg of DIP away from 0.7 x PIP (total flexion)
GRIP_FCURL = float(os.environ.get('GRIPFCURL', '0.04'))      # mm reward per deg of total extra flexion
GRIP_FCAP = [float(v) for v in os.environ.get('GRIPFCAP', '90,100,75').split(',')]   # total flexion caps MCP/PIP/DIP (deg)
GRIP_THALPHA = float(os.environ.get('GRIPTHALPHA', '1')) if os.environ.get('GRIPTHALPHA', '1') != '' else None   # thumb tip 1 deg up from 9/3: spoke about level
GRIP_THAW = float(os.environ.get('GRIPTHAW', '1.0'))
GRIP_THOFF = float(os.environ.get('GRIPTHOFF', '0.0085'))    # thumb half-thickness (axis to pad)
GRIP_THB = [float(v) for v in os.environ.get('GRIPTHB', '105,165').split(',')]   # tube angle of the thumb IP joint / tip (90 = driver-side face, 180 = inner edge)
GRIP_THHW = float(os.environ.get('GRIPTHHW', '1.0'))         # weight of the hook targets
GRIP_THBASE = float(os.environ.get('GRIPTHBASE', '1.2'))     # max thumb base swing (rad) before a penalty
GRIP_FTOUCH = float(os.environ.get('GRIPFTOUCH', '0.0004'))  # each finger segment closes to clr + this from the rim
GRIP_SPKOFF = float(os.environ.get('GRIPSPKOFF', '0'))       # spoke centre line offset from the thumb tip (deg round the wheel)
GRIP_SPKW = float(os.environ.get('GRIPSPKW', '0.037'))       # 9/3 spoke width at the rim (armature m; 34 mm in the car)
GRIP_SPKR0 = float(os.environ.get('GRIPSPKR0', '0.05'))      # spoke starts at the hub (armature m)
GRIP_SPKT = float(os.environ.get('GRIPSPKT', '0.0176'))      # spoke thickness (armature m; 16 mm)
GRIP_SPKZF = [float(v) for v in os.environ.get('GRIPSPKZF', '-0.012,0.011').split(',')]   # allowed spoke front face (armature m, + toward the driver)

# ---------------- round 34: finger bones (pose, joint limits, a numpy copy of the armature's linear blend for the grip search) ----------------
FB_RELAX = [float(v) for v in os.environ.get('FBRELAX', '0.35').split(',')]          # standing relaxed curl, share of RELAX_BASE
RELAX_BASE = {2: (30, 45, 25), 3: (34, 50, 28), 4: (38, 55, 30), 5: (44, 60, 32)}     # MCP, PIP, DIP deg at curl 1 (the old relax_hands table)
FLIM = dict(mcp=(0.0, 90.0), pip=(0.0, 110.0), dip=(0.0, 80.0), spread=(-20.0, 20.0))  # anatomical ranges (deg)
TLIM = dict(cmc=float(os.environ.get('TLIMCMC', '65')), mcp=(-5.0, 60.0), ip=(-15.0, 80.0))

def _qaxis(axis, ang):
    from mathutils import Quaternion
    return Quaternion(Vector(axis).normalized(), ang)

def finger_pose(arm, X, fingers=None, thumb=None):
    """fingers: {f: (mcp, pip, dip, spread) deg}; thumb: (rotvec in armature rest space (rad, 3), mcp deg, ip deg).
    Flexion is each bone's local +X rotation (the roll puts local Z on the palm side, so + = flexion)."""
    from mathutils import Quaternion
    names = MQ.finger_bone_names(X); pb = arm.pose.bones; B = arm.data.bones
    for f, an in (fingers or {}).items():
        b1, b2, b3 = (pb[n] for n in names[f])
        for b in (b1, b2, b3): b.rotation_mode = 'QUATERNION'
        b1.rotation_quaternion = Quaternion((1, 0, 0), math.radians(an[0])) @ Quaternion((0, 0, 1), math.radians(an[3] if len(an) > 3 else 0))
        b2.rotation_quaternion = Quaternion((1, 0, 0), math.radians(an[1]))
        b3.rotation_quaternion = Quaternion((1, 0, 0), math.radians(an[2]))
    if thumb is not None:
        rv, m_, i_ = thumb
        t1, t2, t3 = (pb[n] for n in names['th'])
        for b in (t1, t2, t3): b.rotation_mode = 'QUATERNION'
        Bl = B[names['th'][0]].matrix_local.to_3x3()
        th_ = float(np.linalg.norm(rv))
        Rr = Matrix.Rotation(th_, 3, Vector(rv).normalized()) if th_ > 1e-9 else Matrix.Identity(3)
        t1.rotation_quaternion = (Bl.transposed() @ Rr @ Bl).to_quaternion()
        t2.rotation_quaternion = Quaternion((1, 0, 0), math.radians(m_))
        t3.rotation_quaternion = Quaternion((1, 0, 0), math.radians(i_))
    bpy.context.view_layer.update()

def relax_thumb_rv(s, curl):
    """thumb base swing of the old relaxed hand (toward the index finger, 32 deg x curl) as a rest-space rotation vector"""
    FJ = MQ.finger_joints(s); T1, T4 = np.array(FJ[1][0][:]), np.array(FJ[1][3][:]); tgt = np.array(MQ.J[f'{s}-finger-2-2'][:])
    ax = np.cross(T4 - T1, tgt - T1); ax /= np.linalg.norm(ax)
    return ax * math.radians(32 * curl)

RELAX35 = {2: (10, 12, 8), 3: (14, 16, 12), 4: (18, 21, 15), 5: (22, 26, 19)}   # round 36: relaxed hanging hand, MCP/PIP/DIP deg (index ~10/joint, little ~22-26; round 35's 16..44 read as a claw)
if os.environ.get('RELAX36'):
    _r = [float(v) for v in os.environ['RELAX36'].split(',')]
    RELAX35 = {f: tuple(_r[3 * (f - 2): 3 * (f - 2) + 3]) for f in range(2, 6)}
RELAX_TT = [float(v) for v in os.environ.get('RELAXTT', '0.5,0.012,0.0').split(',')]   # thumb tip spot: share PIP->DIP along the index, mm-ish radial off its axis (m), palm-ward (m)
RELAX_ADD = float(os.environ.get('RELAXADD', '1.15'))     # share of each finger's splay (from the middle finger) taken out: fingers lightly together
RELAX_V = int(os.environ.get('RELAXV', '35'))
RELAX_THK = float(os.environ.get('RELAXTHK', '0.004' if HANDMODEL else '0'))
RELAX_MIRROR = os.environ.get('RELAXMIRROR', '1') == '1'

def _seg_dist(a0, a1, b0, b1, k=12):
    P = a0[None] + np.linspace(0, 1, k)[:, None] * (a1 - a0)[None]; ab = b1 - b0
    t = np.clip(((P - b0) @ ab) / (ab @ ab), 0, 1); return float(np.linalg.norm(P - (b0 + t[:, None] * ab), axis=1).min())

def relax_fingers(arm, curl=None):
    """standing hand. round 35: a relaxed hanging hand - fingers lightly together (splay from the middle finger mostly
    taken out), a cascade of curl (index least, little most), thumb resting along the side of the index finger."""
    if RELAX_V < 35:
        c = FB_RELAX[0] if curl is None else curl
        for s in 'lr':
            X = s.upper()
            finger_pose(arm, X, {f: (RELAX_BASE[f][0] * c, RELAX_BASE[f][1] * c, RELAX_BASE[f][2] * c, 0.0) for f in range(2, 6)},
                        (relax_thumb_rv(s, c), 18 * c, 18 * c))
        return
    from scipy.optimize import minimize
    body = next(o for o in arm.children if o.type == 'MESH' and o.vertex_groups.get('hand.L'))
    solved = {}
    for s in 'lr':
        X = s.upper(); names = MQ.finger_bone_names(X)
        if s == 'r' and RELAX_MIRROR and 'l' in solved:   # round 36: the right hand is the left one mirrored (x = 0 plane), so both hands match
            fl_, xl_ = solved['l']
            finger_pose(arm, X, {f: (a[0], a[1], a[2], -a[3]) for f, a in fl_.items()}, (np.array([xl_[0], -xl_[1], -xl_[2]]), xl_[3], xl_[4]))
            print('relax_fingers R: mirrored from L')
            continue
        L = HandLBS(arm, body, X, [0])
        across, n, d = (np.array(v[:]) for v in MQ.hand_frame_rest(s))
        fing = {}
        M1, M4 = L.H[names[3][0]], L.T[names[3][2]]
        pr_ = lambda v: v - (v @ n) * n
        for f in range(2, 6):
            fn = names[f]; J1, J4 = L.H[fn[0]], L.T[fn[2]]
            sp = 0.0
            if f != 3:
                df_, d3_ = pr_(J4 - J1), pr_(M4 - M1)
                sp = math.degrees(math.atan2(np.cross(df_, d3_) @ n, df_ @ d3_)) * RELAX_ADD
                if np.array(L.Bl[fn[0]][:, 2]) @ n < 0: sp = -sp
            fing[f] = (*RELAX35[f], float(np.clip(sp, *FLIM['spread'])))
        Tf = {}
        for f in range(2, 6): Tf.update(dict(zip(names[f], L.finger_T(f, fing[f]))))
        i1, i2 = names[2][0], names[2][1]
        A = [L.point(Tf, i1, L.H[i1]), L.point(Tf, i1, L.T[i1]), L.point(Tf, i2, L.T[i2])]   # index MCP, PIP, DIP (posed)
        tgt = A[1] * RELAX_TT[0] + A[2] * (1 - RELAX_TT[0]) - across * RELAX_TT[1] + n * RELAX_TT[2]
        t1, t2, t3 = names['th']
        def tob(x):
            Ts = dict(zip(names['th'], L.thumb_T(np.array(x[:3]), x[3], x[4])))
            T2, T3, T4 = (L.point(Ts, b, L.T[b]) for b in (t1, t2, t3))
            e = np.sum((T4 - tgt) ** 2) * 1e4
            dd = min(_seg_dist(T3, T4, A[0], A[1]), _seg_dist(T3, T4, A[1], A[2]), _seg_dist(T2, T3, A[0], A[1]))
            e += 400 * max(0.0, 0.0165 - dd) ** 2 * 1e4
            e += 0.002 * ((x[3] - 15) ** 2 + (x[4] - 15) ** 2) + 0.5 * max(0.0, np.linalg.norm(x[:3]) - math.radians(TLIM['cmc'])) ** 2
            if RELAX_THK: e += RELAX_THK * math.degrees(np.linalg.norm(x[:3])) ** 2   # round 37: the modelled thumb already rests near the index: keep the CMC swing small
            return e
        best = None
        for x0 in ([0, 0, 0, 15, 15], list(relax_thumb_rv(s, 1.0)) + [15, 15], list(0.3 * across) + [15, 15], list(-0.3 * across) + [15, 15], list(0.3 * d) + [10, 10], list(-0.3 * d) + [10, 10]):
            r_ = minimize(tob, np.array(x0, float), method='Powell', options={'maxiter': 4000, 'xtol': 1e-5, 'ftol': 1e-10})
            if best is None or r_.fun < best.fun: best = r_
        xt = best.x
        Ts = dict(zip(names['th'], L.thumb_T(np.array(xt[:3]), xt[3], xt[4])))
        T4 = L.point(Ts, t3, L.T[t3])
        print('relax_fingers %s: fingers %s | thumb CMC %.0f MCP %.0f IP %.0f, tip %.1f mm from its spot beside the index' % (X, {f: tuple(round(v) for v in fing[f]) for f in fing}, math.degrees(np.linalg.norm(xt[:3])), xt[3], xt[4], 1000 * np.linalg.norm(T4 - tgt)))
        finger_pose(arm, X, fing, (xt[:3], xt[3], xt[4]))
        solved[s] = (fing, np.array(xt))

class HandLBS:
    """numpy linear-blend skinning of one hand in rest space with the hand bone held still (exactly the armature's
    deformation for verts weighted only to the hand and finger bones)"""
    def __init__(self, arm, body, X, ids):
        self.X = X; self.names = MQ.finger_bone_names(X); B = arm.data.bones
        self.ids = np.asarray(ids)
        gi = {g.index: g.name for g in body.vertex_groups}
        order = self.names['th'] + [n for f in range(2, 6) for n in self.names[f]]
        col = {n: k for k, n in enumerate(order)}
        W = np.zeros((len(self.ids), len(order)))
        me = body.data
        for r, i in enumerate(self.ids):
            for g in me.vertices[int(i)].groups:
                nm = gi[g.group]
                if nm in col: W[r, col[nm]] = g.weight
        self.W = W; self.order = order
        self.R0 = np.array([me.vertices[int(i)].co[:] for i in self.ids])
        self.Bl = {n: np.array(B[n].matrix_local.to_3x3()) for n in order}
        self.H = {n: np.array(B[n].head_local[:]) for n in order}
        self.T = {n: np.array(B[n].tail_local[:]) for n in order}
    def rot_local(self, n, q):
        """bone-local rotation (3x3) -> rest-space rotation"""
        return self.Bl[n] @ q @ self.Bl[n].T
    @staticmethod
    def rx(a):
        c, s_ = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
    @staticmethod
    def rz(a):
        c, s_ = math.cos(a), math.sin(a); return np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    @staticmethod
    def rvec(rv):
        th = np.linalg.norm(rv)
        if th < 1e-12: return np.eye(3)
        k = rv / th; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
    def chain(self, names, locs):
        """locs: bone-local 3x3 rotations of a 3-bone chain -> list of (R, t) deform transforms (rest space)"""
        out = []; Rp, tp = np.eye(3), np.zeros(3)
        for n, L in zip(names, locs):
            Rl = self.rot_local(n, L); h = self.H[n]
            R = Rp @ Rl; t = Rp @ (h - Rl @ h) + tp
            out.append((R, t)); Rp, tp = R, t
        return out
    def finger_T(self, f, an):
        a = [math.radians(x) for x in an]
        return self.chain(self.names[f], [self.rx(a[0]) @ self.rz(a[3] if len(a) > 3 else 0), self.rx(a[1]), self.rx(a[2])])
    def thumb_T(self, rv, m_, i_):
        n0 = self.names['th'][0]
        L0 = self.Bl[n0].T @ self.rvec(np.asarray(rv)) @ self.Bl[n0]
        return self.chain(self.names['th'], [L0, self.rx(math.radians(m_)), self.rx(math.radians(i_))])
    def deform(self, Ts, rows=None, P=None):
        """Ts: {bone name: (R, t)}; bones not given stay with the hand. Returns deformed rest-space positions."""
        R0 = self.R0 if rows is None else self.R0[rows]; W = self.W if rows is None else self.W[rows]
        out = R0 * (1 - W.sum(1))[:, None]
        for n, (R, t) in Ts.items():
            k = self.order.index(n); w = W[:, k]
            if not w.any(): continue
            out += w[:, None] * (R0 @ R.T + t)
        return out
    def point(self, Ts, n, p):
        R, t = Ts[n]; return R @ p + t

def _relaxed_joints(s, curl=0.35):
    """hand joints (metres, rest) with relax_hands' finger curl applied (relax_hands moves the mesh, not _J)"""
    _J = MQ._J; S = MQ.S
    jt = lambda f, j: _J[f'{s}-finger-{f}-{j}']
    hand = _J[f'{s}-hand']
    across = jt(2, 1) - jt(5, 1); along = jt(3, 1) - hand
    n = np.cross(across, along); n /= np.linalg.norm(n)
    if np.dot(jt(1, 4) - hand, n) < 0: n = -n
    ANG = {2: (30, 45, 25), 3: (34, 50, 28), 4: (38, 55, 30), 5: (44, 60, 32)}
    P = {(f, j): jt(f, j).copy() for f in range(1, 6) for j in range(1, 5)}
    AX = {}
    for f in range(2, 6):
        fd = jt(f, 4) - jt(f, 1); ax = np.cross(fd, n); ax /= np.linalg.norm(ax)
        tip = MQ._rot(jt(f, 4)[None], jt(f, 1), ax, 0.3)[0]
        if np.dot(tip - jt(f, 4), n) < 0: ax = -ax
        AX[f] = ax
        for j in (3, 2, 1):
            c = jt(f, j)
            for k in range(j + 1, 5): P[(f, k)] = MQ._rot(P[(f, k)][None], c, ax, math.radians(ANG[f][j - 1] * curl))[0]
    tgt = jt(2, 2)
    for j, ang in ((3, 18), (2, 18), (1, 32)):
        c = jt(1, j); ax = np.cross(jt(1, 4) - c, tgt - c)
        if np.linalg.norm(ax) < 1e-6: continue
        for k in range(j + 1, 5): P[(1, k)] = MQ._rot(P[(1, k)][None], c, ax, math.radians(ang * curl))[0]
    out = {k: v * S for k, v in P.items()}
    return out, hand * S, _J[f'{s}-elbow'] * S, n, AX

def _torus_d(P, C, N, R, rt):
    q = P - C; z = q @ N; rho = np.linalg.norm(q - np.outer(z, N), axis=1)
    return np.sqrt((rho - R) ** 2 + z ** 2) - rt

def _mrot(axis, ang):
    return Matrix.Rotation(ang, 3, Vector(axis).normalized())

def _hand_frame(s, Jr, hand, n0, bvh):
    """rest-space hand frame: across (index->pinky), palm normal, finger direction; the point where the rim centre should sit"""
    K = np.mean([Jr[(f, 1)] for f in range(2, 6)], 0)
    a = Jr[(5, 1)] - Jr[(2, 1)]; a /= np.linalg.norm(a)
    n = n0 - (n0 @ a) * a; n /= np.linalg.norm(n)
    d = np.cross(a, n)
    if d @ (Jr[(3, 1)] - hand) < 0: d = -d
    hit = bvh.ray_cast(Vector(K), Vector(n), 0.05)
    Ks = np.array(hit[0][:]) if hit[0] is not None else K + n * 0.012
    return a, n, d, K, Ks

def seat_grip(name, arm, wheel, render_check=True):
    """wheel: dict c, n (towards the driver), r (rim radius), rt (tube radius), all in armature space"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Quaternion
    vl = bpy.context.view_layer; vl.update()
    body = bpy.data.objects[name]; me = body.data
    R0 = np.array([v.co[:] for v in me.vertices])
    bvh = BVHTree.FromPolygons([Vector(p) for p in R0], [list(p.vertices) for p in me.polygons])
    C = np.array(wheel['c'][:]); WN = np.array(wheel['n'][:]); WN /= np.linalg.norm(WN)
    Rr, rt = wheel['r'], wheel['rt']
    vup = np.array([0, 0, 1.0]) - WN[2] * WN; vup /= np.linalg.norm(vup)
    clr = GRIP_CLR
    gi = {g.index: g.name for g in body.vertex_groups}
    Wt = {}
    for v in me.vertices:
        tot = sum(g.weight for g in v.groups) or 1.0
        for g in v.groups:
            if g.weight > 0: Wt.setdefault(gi[g.group], {})[v.index] = g.weight / tot
    pb = arm.pose.bones
    report = {}; spokes_dbg = []
    newR = R0.copy()
    for s, X, sx in (('l', 'L', 1.0), ('r', 'R', -1.0)):
        Jr, hand, elbow_r, n0, AXF = _relaxed_joints(s, 0.0 if FINGER_BONES else 0.35)
        a_r, n_r, d_r, K, Ks = _hand_frame(s, Jr, hand, n0, bvh)
        hw = dict(Wt.get('hand.' + X, {}))
        if FINGER_BONES:   # round 34: the hand's own weight is now split with the finger bones: the IK part works on the whole hand chain
            for gn, d_ in Wt.items():
                if gn.startswith('hand.') and gn.endswith('.' + X) and gn != 'hand.' + X:
                    for i_, w_ in d_.items(): hw[i_] = hw.get(i_, 0.0) + w_
        ids = np.array([i for i, w in hw.items() if w > 0.05]); P = R0[ids].copy()
        segs = [('palm', f, hand, Jr[(f, 1)]) for f in range(1, 6)] + [('arm', 0, elbow_r, hand)]
        segs += [(f, j, Jr[(f, j)], Jr[(f, j + 1)]) for f in range(1, 6) for j in (1, 2, 3)]
        Dm = []
        for _, _, a0, b0 in segs:
            ab = b0 - a0; t = np.clip(((P - a0) @ ab) / (ab @ ab), 0, 1)
            Dm.append(np.linalg.norm(P - (a0 + t[:, None] * ab), axis=1))
        Dm = np.array(Dm); bi = Dm.argmin(0)
        fing = np.array([segs[b][1] if segs[b][0] in ('palm',) else (segs[b][0] if segs[b][0] != 'arm' else 0) for b in bi])
        palmv = np.array([segs[b][0] in ('palm', 'arm') and segs[b][1] != 1 for b in bi]) & (np.array([hw[i] for i in ids]) > 0.5)
        hwv = np.array([hw[i] for i in ids])
        def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
        def mcp_w(Q, f, hwq):
            J1_, J2_ = Jr[(f, 1)], Jr[(f, 2)]; ds_ = (J2_ - J1_) / np.linalg.norm(J2_ - J1_)
            pr = (Q - J1_) @ ds_ - 0.7 * np.clip((Q - J1_) @ n_r, 0, None)
            return sstep(pr / 0.024 + 0.5) * np.clip((hwq - 0.3) / 0.4, 0, 1)
        basev = np.zeros(len(P), bool)
        for f in range(2, 6):
            mf = fing == f; basev[mf] = mcp_w(P[mf], f, hwv[mf]) < 0.5
        palm_only = palmv.copy()
        palmv = palmv | basev
        hwv = np.array([hw[i] for i in ids])
        # rim seat: a straight bar along the knuckle line, as close to the palm as the palm's own surface allows
        Pp = P[palm_only] if GRIP_SEATPAD else P[palmv]     # round 33: the finger-web pads may be pressed by the rim (pushed back onto it after)
        if GRIP_SEATBAND > 0:   # round 37: seat against the palm strip the rim actually crosses; the thenar and the heel of the hand wrap round it
            def _dsg(Q_, a_, b_):
                ab_ = b_ - a_; t_ = np.clip(((Q_ - a_) @ ab_) / (ab_ @ ab_), 0, 1); return np.linalg.norm(Q_ - (a_ + t_[:, None] * ab_), axis=1)
            _dd = (Pp - Ks) @ d_r
            _keep = (np.abs(_dd - GRIP_DOFF) < GRIP_SEATBAND) & (_dsg(Pp, Jr[(1, 1)], Jr[(1, 2)]) > _dsg(Pp, hand, Jr[(2, 1)]))
            if _keep.sum() > 20: Pp = Pp[_keep]
        def bar_d(Kc, ax=None):
            ax = a_r if ax is None else ax
            q = Pp - Kc; return np.linalg.norm(q - np.outer(q @ ax, ax), axis=1) - rt
        Krim = Ks + n_r * (rt + clr) + d_r * GRIP_DOFF + a_r * GRIP_AOFF
        for _ in range(6):
            Krim = Krim + n_r * (clr - GRIP_SEATIN - bar_d(Krim).min())
        _Kps = {}
        def krim_ps(ps_):   # round 35: the rim crosses the hand tilted by psi: seat the tilted bar (it cleared only the untilted one before)
            k_ = round(float(ps_), 3)
            if k_ not in _Kps:
                ax_ = np.array(_mrot(n_r, math.radians(-ps_)) @ Vector(a_r))
                Kc = Ks + n_r * (rt + clr) + d_r * GRIP_DOFF + a_r * GRIP_AOFF
                for _ in range(6): Kc = Kc + n_r * (clr - GRIP_SEATIN - bar_d(Kc, ax_).min())
                _Kps[k_] = Kc
            return _Kps[k_] if GRIP_KPS else Krim
        print('seat_grip %s: rim seat %.1f mm off the palm surface under the knuckles' % (X, 1000 * (np.linalg.norm(Krim - Ks) - rt)))
        if os.environ.get('GRIPDBG'):
            dd_ = bar_d(Krim); o_ = np.argsort(dd_)[:8]; Q_ = Pp[o_] - K
            print('DBG limiting palm verts (a,n,d mm):', [tuple(int(1000 * x) for x in (q @ a_r, q @ n_r, q @ d_r)) for q in Q_], 'Ks', tuple(int(1000 * x) for x in ((Ks - K) @ a_r, (Ks - K) @ n_r, (Ks - K) @ d_r)))
        Fr = Matrix([a_r, n_r, np.cross(a_r, n_r)]).transposed()
        hdir_r = np.array((arm.data.bones['hand.' + X].tail_local - arm.data.bones['hand.' + X].head_local)[:]); hdir_r /= np.linalg.norm(hdir_r)
        S_ = np.array(pb['uarm.' + X].head[:]); L1 = pb['uarm.' + X].length; L2 = pb['farm.' + X].length
        Bu = arm.data.bones['uarm.' + X].matrix_local.to_3x3(); Bf = arm.data.bones['farm.' + X].matrix_local.to_3x3()
        Ru0 = pb['uarm.' + X].matrix.to_3x3() @ Bu.inverted(); Rf0 = pb['farm.' + X].matrix.to_3x3() @ Bf.inverted()
        udir_r = (arm.data.bones['uarm.' + X].tail_local - arm.data.bones['uarm.' + X].head_local).normalized(); fdir_r = (arm.data.bones['farm.' + X].tail_local - arm.data.bones['farm.' + X].head_local).normalized()
        ex = np.array([sx, 0, 0.0]); ex = ex - (ex @ WN) * WN; ex /= np.linalg.norm(ex)
        pole = np.array([sx * GRIP_ELB[0], GRIP_ELB[1], GRIP_ELB[2]]); pole /= np.linalg.norm(pole)
        best = None
        for th in np.arange(GRIP_TH[0], GRIP_TH[1] + 0.1, 2.0):
            t_ = math.radians(th); u = math.cos(t_) * ex + math.sin(t_) * vup
            g = C + Rr * u
            tup = -math.sin(t_) * ex + math.cos(t_) * vup
            for ph in np.arange(GRIP_PHI[0], GRIP_PHI[1] + 0.1, 5.0):
                p_ = math.radians(ph)
                n_d = -(math.cos(p_) * WN + math.sin(p_) * u)
                for ps in (np.arange(GRIP_PSIR[0], GRIP_PSIR[1] + 0.1, 5.0) * sx if GRIP_PSIR else np.arange(-GRIP_PSIM, GRIP_PSIM + 0.1, 5.0)):
                    a_d = np.array(_mrot(n_d, math.radians(ps)) @ Vector(-tup))
                    Fd = Matrix([a_d, n_d, np.cross(a_d, n_d)]).transposed()
                    Rh = Fd @ Fr.transposed()
                    W = g + np.array(Rh @ Vector(hand - krim_ps(ps)))
                    dv = W - S_; dd = np.linalg.norm(dv)
                    if dd > 0.97 * (L1 + L2) or dd < 0.6 * (L1 + L2): continue
                    e = dv / dd; aa = (L1 ** 2 - L2 ** 2 + dd ** 2) / (2 * dd); hh = math.sqrt(max(0.0, L1 ** 2 - aa ** 2))
                    pp = pole - (pole @ e) * e
                    if GRIP_STRAIGHT:     # round 32: elbow on the side where the forearm lines up with the hand (straight wrist)
                        fw = np.array(Rh @ Vector(fdir_r)); ps_ = (W - L2 * fw) - S_; ps_ = ps_ - (ps_ @ e) * e
                        if np.linalg.norm(ps_) > 1e-4: pp = ps_
                    pp /= np.linalg.norm(pp)
                    E = S_ + aa * e + hh * pp
                    qu = (Ru0 @ udir_r).rotation_difference(Vector(E - S_)).to_matrix()
                    Rf1 = qu @ Rf0
                    fwant = Vector(W - E).normalized()
                    qf = (Rf1 @ fdir_r).rotation_difference(fwant).to_matrix()
                    Rf2 = qf @ Rf1
                    # wrist: Q = Rf^T Rh; twist about the forearm axis is shared between forearm and wrist
                    Q2 = Rf2.transposed() @ Rh
                    fr_ax = Vector(fdir_r)                     # rest forearm axis (Q2 lives in rest space)
                    q = Q2.to_quaternion()
                    pv = Vector((q.x, q.y, q.z)); proj = fr_ax * pv.dot(fr_ax)
                    tq = Quaternion((q.w, proj.x, proj.y, proj.z)); tq.normalize()
                    twist = 2 * math.atan2(Vector((tq.x, tq.y, tq.z)).dot(fr_ax), tq.w)
                    twist = (twist + math.pi) % (2 * math.pi) - math.pi
                    swing = (q @ tq.conjugated()).angle
                    swing = min(swing, 2 * math.pi - swing)
                    hd_world = np.array(Rh @ Vector(hdir_r))
                    elbang = math.degrees(math.acos(max(-1, min(1, ((S_ - E) @ (W - E)) / (L1 * L2)))))
                    score = math.degrees(swing) + 0.25 * abs(math.degrees(twist)) + 0.6 * max(0, 105 - elbang) + 0.15 * abs(th - 30) + GRIP_PSIW * abs(ps)
                    if GRIP_STRAIGHT:     # round 32: straight wrist first; elbow relaxed (bent, below the shoulder, not winged out)
                        drop_ = S_[2] - E[2]; out_ = sx * (E[0] - S_[0])
                        score = (GRIP_SWW * math.degrees(swing) + GRIP_TWW * abs(math.degrees(twist)) + 0.15 * abs(th - GRIP_THP) + GRIP_PSIW * abs(ps)
                                 + 2.0 * max(0, GRIP_ELBR[0] - elbang) + 2.0 * max(0, elbang - GRIP_ELBR[1])
                                 + 400 * max(0, GRIP_DROP - drop_) + 400 * max(0, out_ - GRIP_OUT[1]) + 400 * max(0, GRIP_OUT[0] - out_))
                    if best is None or score < best[0]:
                        best = (score, th, ph, ps, Rh, W, E, twist, swing, elbang, g, a_d, n_d)
        if best is None:
            print('seat_grip: rim out of reach for the', X, 'arm'); return None
        score, th, ph, ps, Rh, W, E, twist, swing, elbang, g, a_d, n_d = best
        Krim = krim_ps(ps)
        print('seat_grip %s: theta %.0f phi %.0f psi %.0f | wrist bend %.1f twist %.1f elbow %.0f deg | elbow below shoulder %.0f mm, out %.0f mm' % (X, th, ph, ps, math.degrees(swing), math.degrees(twist), elbang, 1000 * (S_[2] - E[2]), 1000 * sx * (E[0] - S_[0])))
        if os.environ.get('GRIPSEARCHONLY'): continue
        # apply: upper arm, forearm (+ its share of the twist), hand (absolute)
        def aim(bn, want):
            vl.update(); p = pb[bn]
            cur = (p.tail - p.head).normalized(); q = cur.rotation_difference(Vector(want).normalized())
            p.matrix = Matrix.Translation(p.head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p.head) @ p.matrix
        aim('uarm.' + X, E - S_); aim('farm.' + X, W - E)
        vl.update(); p = pb['farm.' + X]; ax = (p.tail - p.head).normalized()
        Rf_now = p.matrix.to_3x3() @ Bf.inverted()
        Qn = Rf_now.transposed() @ Rh
        q = Qn.to_quaternion(); fr_ax = Vector(fdir_r); pv = Vector((q.x, q.y, q.z)); proj = fr_ax * pv.dot(fr_ax)
        tq = Quaternion((q.w, proj.x, proj.y, proj.z)); tq.normalize()
        tw = 2 * math.atan2(Vector((tq.x, tq.y, tq.z)).dot(fr_ax), tq.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
        p.matrix = Matrix.Translation(p.head) @ _mrot(ax, tw * GRIP_TWF).to_4x4() @ Matrix.Translation(-p.head) @ p.matrix
        vl.update()
        Bh = arm.data.bones['hand.' + X].matrix_local
        Mh = Matrix.Translation(Vector(g)) @ Rh.to_4x4() @ Matrix.Translation(Vector(-Krim))
        pb['hand.' + X].matrix = Mh @ Bh
        vl.update()
        # ---- fingers, in rest space: the rim seen from the hand's rest frame
        Mi = Mh.inverted(); Cr = np.array((Mi @ Vector(C))[:]); Nr = np.array((Rh.transposed() @ Vector(WN))[:])
        def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
        if os.environ.get('GRIPDBG'):
            for f in range(1, 6):
                print('DBG', X, f, 'joint gaps mm', [round(1000 * float(_torus_d(Jr[(f, j)][None], Cr, Nr, Rr, rt)[0]), 1) for j in range(1, 5)],
                      'finger verts min gap', round(1000 * float(_torus_d(P[fing == f], Cr, Nr, Rr, rt).min()), 1))
            for f in (3,):
                mf = fing == f; Qd = P[mf] - K
                dd_, nn_ = Qd @ d_r, Qd @ n_r
                for lo_ in range(-20, 90, 10):
                    mm = (dd_ * 1000 >= lo_) & (dd_ * 1000 < lo_ + 10)
                    if mm.any(): print('DBG f3 slice d', lo_, 'n range mm', round(1000 * nn_[mm].min(), 1), round(1000 * nn_[mm].max(), 1))
                print('DBG joints (d,n) mm', [tuple(round(1000 * x, 1) for x in ((Jr[(f, j)] - K) @ d_r, (Jr[(f, j)] - K) @ n_r)) for j in range(1, 5)], 'Krim', tuple(round(1000 * x, 1) for x in ((Krim - K) @ d_r, (Krim - K) @ n_r)))
                mp = palmv; Qd = P[mp] - K
                print('DBG palm d range', round(1000 * (Qd @ d_r).min()), round(1000 * (Qd @ d_r).max()), 'n max', round(1000 * (Qd @ n_r).max()))
            print('DBG Krim gap', 1000 * float(_torus_d(Krim[None], Cr, Nr, Rr, rt)[0]), 'palm min', 1000 * float(_torus_d(P[palmv], Cr, Nr, Rr, rt).min()))
        Pn = P.copy(); log = {}
        BASE = {2: (30, 45, 25), 3: (34, 50, 28), 4: (38, 55, 30), 5: (44, 60, 32)}
        CAP = (88, 105, 75)
        # round 33: wheel frame in the hand's rest space (for the thumb hook and the 9/3 spoke under it)
        exr = np.array((Rh.transposed() @ Vector(ex))[:]); vupr = np.array((Rh.transposed() @ Vector(vup))[:])
        def tube_ang(A):
            q_ = A - Cr; z_ = q_ @ Nr; rho_ = np.linalg.norm(q_ - np.outer(z_, Nr), axis=1); return np.arctan2(z_, rho_ - Rr)
        if FINGER_BONES:   # round 34: fingers and thumb posed with real finger bones (no mesh edits)
            res = _grip_bones(arm, body, X, s, sx, ids, P, palm_only, Cr, Nr, Rr, rt, a_r, n_r, d_r, exr, vupr, tube_ang)
            log = res['log']; alpha = res['alpha']; spk = res['spk']; hwS, r0S = spk['hw'], spk['r0']
            report[X] = dict(theta=th, phi=ph, psi=ps, wrist=math.degrees(swing), elbow=elbang, gap=res['gap'], spoke_gap=res['spoke_gap'],
                             spoke=dict(alpha=math.degrees(alpha), z1=spk['z1'], z0=spk['z0'], hw=hwS, r0=r0S, r1=Rr), fingers=log)
            e1w = math.cos(alpha) * ex + math.sin(alpha) * vup; e2w = np.cross(WN, e1w)
            spokes_dbg.append(dict(c=list(C + e1w * (r0S + Rr) / 2 + WN * (spk['z0'] + spk['z1']) / 2), ax=[list(e1w), list(e2w), list(WN)], h=[(Rr - r0S) / 2, hwS, (spk['z1'] - spk['z0']) / 2]))
            newR[ids] = R0[ids] + res['dP']
            continue
        # ---- thumb (round 33): rolled over the rim. Base swing at the CMC (smoothly over the thenar), flexion at MCP and IP;
        # the IP joint lies over the driver-side face of the rim and the tip hooks round the rim's inner edge (toward the hub)
        m = fing == 1
        Q0 = P[m]; T1, T2, T3, T4 = (Jr[(1, j)] for j in range(1, 5))
        Wb1 = sstep(((Q0 - T1) @ ((T2 - T1) / np.linalg.norm(T2 - T1))) / 0.03 + 0.5) * sstep((hwv[m] - GRIP_THW[0]) / (GRIP_THW[1] - GRIP_THW[0]))   # round 33: wider ramp into the wrist (no step there with the bigger swing)
        Wb2 = sstep(((Q0 - T2) @ ((T3 - T2) / np.linalg.norm(T3 - T2))) / 0.016 + 0.5)
        Wb3 = sstep(((Q0 - T3) @ ((T4 - T3) / np.linalg.norm(T4 - T3))) / 0.012 + 0.5)
        fl_ax = np.cross(T4 - T2, n_r); fl_ax /= np.linalg.norm(fl_ax)
        if (MQ._rot(T4[None], T2, fl_ax, 0.3)[0] - T4) @ n_r < 0: fl_ax = -fl_ax
        tax = np.array([T2, (T2 + T3) / 2, T3, (T3 + T4) / 2, T4])
        def rv_rot(Q, c, rv, w):
            th_ = np.linalg.norm(rv)
            if th_ < 1e-9: return Q
            k = rv / th_; ang = th_ * w; pvec = Q - c
            ca, sa = np.cos(ang)[:, None], np.sin(ang)[:, None]
            return c + pvec * ca + np.cross(k, pvec) * sa + np.outer(pvec @ k, k) * (1 - ca)
        def thumb(x, pts=None):
            rv = np.array(x[:3]); b2, b3 = x[3], x[4]
            Q = Q0
            Q = rv_rot(Q, T3, fl_ax * b3, Wb3); Q = rv_rot(Q, T2, fl_ax * b2, Wb2); Q = rv_rot(Q, T1, rv, Wb1)
            A = tax.copy()
            A[3:] = rv_rot(A[3:], T3, fl_ax * b3, np.ones(2)); A[1:] = rv_rot(A[1:], T2, fl_ax * b2, np.ones(4)); A = rv_rot(A, T1, rv, np.ones(5))
            return Q, A
        th_off = GRIP_THOFF
        bIP, bTIP = math.radians(GRIP_THB[0]), math.radians(GRIP_THB[1])
        arc = rt + th_off
        def obj(x):
            Q, A = thumb(x)
            dA = _torus_d(A, Cr, Nr, Rr, rt) - (th_off + clr)
            dV = _torus_d(Q, Cr, Nr, Rr, rt)
            pen = np.clip(clr - dV, 0, None)
            be = tube_ang(A)
            hook = ((be[2] - bIP) * arc) ** 2 + ((be[4] - bTIP) * arc) ** 2 + 0.3 * ((be[3] - 0.5 * (bIP + bTIP)) * arc) ** 2
            if GRIP_THALPHA is not None:      # where round the wheel the tip lands (deg up from 9/3), so the spoke under it is near level
                q4 = A[4] - Cr; al_ = math.atan2(q4 @ vupr, q4 @ exr)
                hook += GRIP_THAW * ((al_ - math.radians(GRIP_THALPHA)) * Rr) ** 2
            rng = max(0, x[3] - 1.0) ** 2 + max(0, -0.2 - x[3]) ** 2 + max(0, x[4] - 1.2) ** 2 + max(0, -0.2 - x[4]) ** 2 + max(0, np.linalg.norm(x[:3]) - GRIP_THBASE) ** 2
            return float((dA[1:] ** 2).sum() + 0.3 * dA[0] ** 2 + GRIP_THHW * hook + GRIP_THPEN * (pen ** 2).sum() + 0.05 * rng
                         + 1e-5 * (np.array(x[:3]) ** 2).sum() + 1e-5 * (x[3] ** 2 + x[4] ** 2))
        from scipy.optimize import minimize
        bestt = None
        for x0 in ([0, 0, 0, 0.2, 0.2], [0.3 * v for v in fl_ax] + [0.4, 0.5], [-0.3 * v for v in fl_ax] + [0.1, 0.1], [0.5 * v for v in a_r] + [0.3, 0.4], [-0.5 * v for v in a_r] + [0.3, 0.4], [0.5 * v for v in d_r] + [0.3, 0.4]):
            r_ = minimize(obj, np.array(x0, float), method='Powell', options={'maxiter': 8000, 'xtol': 1e-5, 'ftol': 1e-12})
            if bestt is None or r_.fun < bestt.fun: bestt = r_
        x = bestt.x
        Qt, At = thumb(x)
        Pn[m] = Qt
        dmin_t = _torus_d(Qt, Cr, Nr, Rr, rt).min()
        beT = np.degrees(tube_ang(At))
        log['thumb'] = (np.degrees(np.linalg.norm(x[:3])), np.degrees(x[3]), np.degrees(x[4]), dmin_t, _torus_d(At, Cr, Nr, Rr, rt))
        # ---- the 9/3 spoke goes under the thumb tip: its centre line at the tip's angle round the wheel, its front face just
        # under the thumb pad (so the thumb rests on it where it meets the rim)
        qt_ = At[4] - Cr; alpha = math.atan2(qt_ @ vupr, qt_ @ exr) + math.radians(GRIP_SPKOFF)
        e1 = math.cos(alpha) * exr + math.sin(alpha) * vupr; e2 = -math.sin(alpha) * exr + math.cos(alpha) * vupr
        hwS, r0S = GRIP_SPKW / 2, GRIP_SPKR0
        qq = Qt - Cr; s_, t_, z_ = qq @ e1, qq @ e2, qq @ Nr
        foot = (np.abs(t_) < hwS + clr) & (s_ > r0S) & (s_ < Rr)
        zf = float(np.clip((z_[foot].min() - clr) if foot.any() else GRIP_SPKZF[1], GRIP_SPKZF[0], GRIP_SPKZF[1]))
        spk = dict(alpha=alpha, e1=e1, e2=e2, hw=hwS, r0=r0S, r1=Rr, z1=zf, z0=zf - GRIP_SPKT)
        def spoke_d(Q):
            q_ = Q - Cr; L_ = np.stack([q_ @ spk['e1'], q_ @ spk['e2'], q_ @ Nr], 1)
            cen = np.array([(spk['r0'] + spk['r1']) / 2, 0, (spk['z0'] + spk['z1']) / 2]); hh = np.array([(spk['r1'] - spk['r0']) / 2, spk['hw'], (spk['z1'] - spk['z0']) / 2])
            qv = np.abs(L_ - cen) - hh
            return np.linalg.norm(np.clip(qv, 0, None), axis=1) + np.minimum(qv.max(1), 0)
        print('seat_grip %s thumb: tube angle MCP %.0f IP %.0f tip %.0f deg (90 = driver face, 180 = inner edge) | spoke at %.1f deg, front face %.1f mm, thumb-spoke gap %.1f mm' % (
            X, beT[0], beT[2], beT[4], math.degrees(alpha), 1000 * zf, 1000 * spoke_d(Qt).min()))
        prior_tips = [Qt[Wb3 > 0.3], P[palm_only]]
        # ---- fingers (round 33): all three joints solved together so every segment closes onto the rim (wrap, fingertips
        # to the back/inner side), no skin closer than clr to the rim or the spoke
        for f in range(2, 6):
            m = fing == f
            Q0 = P[m]; ax = AXF[f]
            J1, J2, J3, J4 = (Jr[(f, j)] for j in range(1, 5))
            Wb = []
            for (Jj, Jn, h) in ((J1, J2, 0.012), (J2, J3, 0.0075), (J3, J4, 0.006)):
                dseg = (Jn - Jj) / np.linalg.norm(Jn - Jj)
                Wb.append(sstep(((Q0 - Jj) @ dseg) / (2 * h) + 0.5))
            Wb = np.array(Wb)
            Wb[0] = mcp_w(Q0, f, hwv[m])        # palm-side skin starts bending at the finger web, not under the knuckle
            if f != 3 and GRIP_ADD > 0:          # fingers drawn together (the relaxed MakeHuman hand spreads them)
                pr_ = lambda v: v - (v @ n_r) * n_r
                df_, d3_ = pr_(J4 - J1), pr_(Jr[(3, 4)] - Jr[(3, 1)])
                ang_ = math.atan2(np.cross(df_, d3_) @ n_r, df_ @ d3_) * GRIP_ADD
                pv_ = Q0 - J1; an_ = ang_ * Wb[0]; ca_, sa_ = np.cos(an_)[:, None], np.sin(an_)[:, None]
                Q0 = J1 + pv_ * ca_ + np.cross(n_r, pv_) * sa_ + np.outer(pv_ @ n_r, n_r) * (1 - ca_)
                J2, J3, J4 = (MQ._rot(Jx[None], J1, n_r, ang_)[0] for Jx in (J2, J3, J4))
                ax = MQ._rot(ax[None], np.zeros(3), n_r, ang_)[0]
            if GRIP_FDEV:      # round 33: fingers turned together at the knuckles (side bend) so they cross the rim square, not along it
                ang_ = math.radians(GRIP_FDEV) * sx
                pv_ = Q0 - J1; an_ = ang_ * Wb[0]; ca_, sa_ = np.cos(an_)[:, None], np.sin(an_)[:, None]
                Q0 = J1 + pv_ * ca_ + np.cross(n_r, pv_) * sa_ + np.outer(pv_ @ n_r, n_r) * (1 - ca_)
                J2, J3, J4 = (MQ._rot(Jx[None], J1, n_r, ang_)[0] for Jx in (J2, J3, J4))
                ax = MQ._rot(ax[None], np.zeros(3), n_r, ang_)[0]
            if os.environ.get('GRIPDBG2'):
                q_ = J1 - Cr; z_ = q_ @ Nr; rd_ = q_ - z_ * Nr; rd_ /= np.linalg.norm(rd_); tg_ = np.cross(Nr, rd_)
                fd_ = (J3 - J1); fd_ -= (fd_ @ n_r) * n_r; fd_ /= np.linalg.norm(fd_)
                tgp = tg_ - (tg_ @ n_r) * n_r; tgp /= np.linalg.norm(tgp)
                print('DBG2', X, f, 'finger-vs-rim angle in palm plane %.0f deg' % math.degrees(math.acos(abs(fd_ @ tgp))), 'J1 gap %.1f' % (1000 * _torus_d(J1[None], Cr, Nr, Rr, rt)[0]))
            def bend(angs, Q0=Q0, Wb=Wb, J1=J1, J2=J2, J3=J3, J4=J4, ax=ax):
                Q = Q0.copy(); Jc = [J1, J2, J3, J4]
                for j in (2, 1, 0):
                    a_ = math.radians(angs[j])
                    if abs(a_) < 1e-9: continue
                    pvec = Q - Jc[j]
                    ang = a_ * Wb[j]
                    ca, sa = np.cos(ang)[:, None], np.sin(ang)[:, None]
                    k = ax
                    Q = Jc[j] + pvec * ca + np.cross(k, pvec) * sa + np.outer(pvec @ k, k) * (1 - ca)
                return Q
            segsel = []
            for jj in range(3):
                sl = Wb[jj] > GRIP_WSEL
                if jj < 2: sl &= Wb[jj + 1] < 0.5
                segsel.append(sl)
            lo = [-10.0, -10.0, -10.0]; hi = [GRIP_FCAP[jj] - BASE[f][jj] * 0.35 for jj in range(3)]
            tgt = clr + GRIP_FTOUCH
            def fobj(an):
                Q = bend(an); d = _torus_d(Q, Cr, Nr, Rr, rt); ds = spoke_d(Q)
                dd = np.minimum(d, ds)
                gs = [dd[sl].min() if sl.any() else tgt for sl in segsel]
                pen = np.clip(clr - dd, 0, None)
                rg = sum(max(0, an[j] - hi[j]) ** 2 + max(0, lo[j] - an[j]) ** 2 for j in range(3))
                return float(sum((g - tgt) ** 2 for g in gs) + 400 * (pen ** 2).sum() + 1e-6 * rg + 2e-11 * ((an[1] - 1.1 * an[0]) ** 2))
            # brute-force grid (5 deg) then a 1 deg refine: among poses with no skin closer than clr (- a small tolerance the
            # soft-pad press fixes), take the one closed tightest round the rim with a natural joint ratio
            relx = [BASE[f][jj] * 0.35 for jj in range(3)]
            movv = Wb[0] > (0.5 if GRIP_SEATPAD else -1)
            tipv = Wb[1] > 0.5           # middle + end segments: kept clear of the fingers already closed (no fingertip through a neighbour)
            from scipy.spatial import cKDTree
            prior_tree = cKDTree(np.vstack(prior_tips)) if prior_tips else None
            def fscore(an):
                Q = bend(an); dd = np.minimum(_torus_d(Q, Cr, Nr, Rr, rt), spoke_d(Q))
                if dd[movv].min() < clr - GRIP_FTOL: return 1e9, None
                if prior_tree is not None and tipv.any() and prior_tree.query(Q[tipv])[0].min() < GRIP_FSEP: return 1e9, None
                gs = [1000 * (dd[sl].min() - clr) if sl.any() else 0.0 for sl in segsel]
                pt, dt = an[1] + relx[1], an[2] + relx[2]
                return (gs[1] + gs[2] + GRIP_FPROX * gs[0] + GRIP_FNAT * abs(dt - 0.7 * pt) - GRIP_FCURL * (an[0] + an[1] + an[2])), gs
            best_ = (1e9, None, None)
            for a0_ in np.arange(lo[0], hi[0] + 0.1, 5.0):
                for a1_ in np.arange(lo[1], hi[1] + 0.1, 5.0):
                    for a2_ in np.arange(lo[2], hi[2] + 0.1, 5.0):
                        sc_, gs_ = fscore((a0_, a1_, a2_))
                        if sc_ < best_[0]: best_ = (sc_, [a0_, a1_, a2_], gs_)
            if best_[1] is None:
                print('seat_grip: finger', f, 'no clear pose found, left open'); best_ = (0, [lo[0], lo[1], lo[2]], None)
            for stp in (2.0, 1.0, 0.5):
                imp = True
                while imp:
                    imp = False
                    for jj in range(3):
                        for sg in (-1, 1):
                            t_ = list(best_[1]); t_[jj] = float(np.clip(t_[jj] + sg * stp, lo[jj], hi[jj]))
                            sc_, gs_ = fscore(t_)
                            if sc_ < best_[0] - 1e-6: best_ = (sc_, t_, gs_); imp = True
            angs = list(best_[1])
            Qf = bend(angs)
            dmin_f = min(_torus_d(Qf, Cr, Nr, Rr, rt).min(), spoke_d(Qf).min())
            segg = [round(1000 * float(np.minimum(_torus_d(Qf[sl], Cr, Nr, Rr, rt), spoke_d(Qf[sl])).min()), 1) if sl.any() else None for sl in segsel]
            Pn[m] = Qf; log[f] = (angs, dmin_f, segg)
            prior_tips.append(Qf[tipv])
        if os.environ.get('GRIPPLOT'):
            np.savez(os.environ['GRIPPLOT'] + '_' + X + '.npz', P=P, Pn=Pn, fing=fing, palmv=palmv, Cr=Cr, Nr=Nr, Rr=Rr, rt=rt, a=a_r, n=n_r, d=d_r, K=K, Krim=Krim,
                     J=np.array([[Jr[(f, j)] for j in range(1, 5)] for f in range(1, 6)]))
        if GRIP_WEBS > 0:   # round 33: the thumb's big base swing moves thumb skin but not the index/palm skin next to it; smooth the
            # displacement across that seam (a few edge rings) so the thumb web has no fold or fin
            gl = {int(g): k for k, g in enumerate(ids)}
            nb = [[] for _ in ids]
            for e_ in me.edges:
                a_, b_ = e_.vertices
                if a_ in gl and b_ in gl: nb[gl[a_]].append(gl[b_]); nb[gl[b_]].append(gl[a_])
            th_ = fing == 1
            zone = np.zeros(len(ids), bool)
            for k in range(len(ids)):
                if any(th_[j] != th_[k] for j in nb[k]): zone[k] = True
            for _ in range(GRIP_WEBR):
                z2 = zone.copy()
                for k in np.nonzero(zone)[0]:
                    for j in nb[k]: z2[j] = True
                zone = z2
            Dw = Pn - P; zi = np.nonzero(zone)[0]
            for _ in range(GRIP_WEBS):
                Dn = Dw.copy()
                for k in zi:
                    if nb[k]: Dn[k] = 0.4 * Dw[k] + 0.6 * Dw[nb[k]].mean(0)
                Dw = Dn
            Pn = P + Dw
            print('seat_grip %s: thumb-web seam smoothed over %d verts' % (X, len(zi)))
        if GRIP_PUSH == 2:   # round 33: soft pad. Skin within clr + band of the rim (or inside it) is pressed outward along the
            # rim's surface normal with a smooth C1 profile: the deepest point ends at clr, skin at clr + band is untouched (no crease)
            dq = _torus_d(Pn, Cr, Nr, Rr, rt); Dd = max(0.0, clr - dq.min()); band = GRIP_BAND
            sel = dq < clr + band
            if Dd > 1e-5 and sel.any():
                xq = dq[sel] - clr; t_ = np.clip((xq + Dd) / (band + Dd), 0, 1); pw = (band + Dd) / band
                newx = band * t_ ** pw
                q_ = Pn[sel] - Cr; z_ = q_ @ Nr; rad_ = q_ - np.outer(z_, Nr); rad_ /= np.linalg.norm(rad_, axis=1)[:, None]
                rp_ = Cr + Rr * rad_; dir_ = Pn[sel] - rp_; dir_ /= np.linalg.norm(dir_, axis=1)[:, None]
                Pn[sel] = Pn[sel] + dir_ * (newx - xq)[:, None]
                print('seat_grip %s: soft pad press, deepest %.1f mm, %d verts eased over a %.0f mm band' % (X, 1000 * Dd, int(sel.sum()), 1000 * band))
            ds_ = spoke_d(Pn); bad = ds_ < clr
            for _ in range(4):
                if not bad.any(): break
                e_ = 1e-4; G_ = np.stack([(spoke_d(Pn[bad] + e_ * np.eye(3)[k]) - ds_[bad]) / e_ for k in range(3)], 1)
                G_ /= np.linalg.norm(G_, axis=1)[:, None] + 1e-12
                Pn[bad] = Pn[bad] + G_ * (clr - ds_[bad])[:, None]
                ds_ = spoke_d(Pn); bad = ds_ < clr - 1e-5
        elif GRIP_PUSH:    # round 32: skin that still dips into the rim (thumb pad, <= 3 mm) is pressed back onto the rim surface, like a soft pad
            dq = _torus_d(Pn, Cr, Nr, Rr, rt); bad = dq < clr
            if bad.any():
                q_ = Pn[bad] - Cr; z_ = q_ @ Nr; rad_ = q_ - np.outer(z_, Nr); rad_ /= np.linalg.norm(rad_, axis=1)[:, None]
                rp_ = Cr + Rr * rad_; dir_ = Pn[bad] - rp_; dir_ /= np.linalg.norm(dir_, axis=1)[:, None]
                print('seat_grip %s: pressed %d verts back onto the rim (deepest %.1f mm)' % (X, int(bad.sum()), 1000 * (clr - dq.min())))
                Pn[bad] = Pn[bad] + dir_ * (clr - dq[bad])[:, None]
        dall = _torus_d(Pn, Cr, Nr, Rr, rt)
        print('seat_grip %s fingers (MCP,PIP,DIP extra deg, min gap mm, segment gaps mm):' % X, {k: ([round(a) for a in v[0]], round(1000 * v[1], 1), v[2]) for k, v in log.items() if k != 'thumb'})
        print('seat_grip %s thumb: base %.0f deg, bends %.0f/%.0f, min gap %.1f mm; hand min gap %.1f mm, verts within 6 mm: %d' % (X, log['thumb'][0], log['thumb'][1], log['thumb'][2], 1000 * dmin_t, 1000 * dall.min(), int((dall < 0.006).sum())))
        dsp = spoke_d(Pn)
        print('seat_grip %s: hand-spoke min gap %.1f mm, verts inside spoke %d' % (X, 1000 * dsp.min(), int((dsp < 0).sum())))
        report[X] = dict(theta=th, phi=ph, psi=ps, wrist=math.degrees(swing), elbow=elbang, gap=float(dall.min()), spoke_gap=float(dsp.min()),
                         spoke=dict(alpha=math.degrees(alpha), z1=spk['z1'], z0=spk['z0'], hw=hwS, r0=r0S, r1=Rr))
        e1w = math.cos(alpha) * ex + math.sin(alpha) * vup; e2w = np.cross(WN, e1w)
        spokes_dbg.append(dict(c=list(C + e1w * (r0S + Rr) / 2 + WN * (spk['z0'] + spk['z1']) / 2), ax=[list(e1w), list(e2w), list(WN)], h=[(Rr - r0S) / 2, hwS, (spk['z1'] - spk['z0']) / 2]))
        newR[ids] = Pn
    # write the new finger shapes into the rest mesh through the pose Jacobian (exact for the armature's linear blend)
    mv = np.nonzero(np.abs(newR - R0).sum(1) > 1e-9)[0]
    if len(mv) == 0:
        print('seat_grip: no mesh edits (finger bones only)')
        arm['grip'] = str(report); arm['spokes'] = json.dumps(spokes_dbg)
        return report
    vl.update(); P0 = _posed_np(body)
    Jm = np.zeros((len(R0), 3, 3))
    for k in range(3):
        R1 = R0.copy(); R1[:, k] += 0.01; me.vertices.foreach_set('co', R1.ravel()); me.update(); vl.update()
        Jm[:, :, k] = (_posed_np(body) - P0) / 0.01
    me.vertices.foreach_set('co', R0.ravel()); me.update()
    # desired posed displacement = hand deform rotation applied to the rest-space displacement
    D = np.zeros_like(R0)
    for X in ('L', 'R'):
        Mh = arm.matrix_world @ pb['hand.' + X].matrix @ arm.data.bones['hand.' + X].matrix_local.inverted()
        R3 = np.array(Mh.to_3x3())
        sel = mv[np.sign(R0[mv, 0]) == (1 if X == 'L' else -1)]
        D[sel] = (newR[sel] - R0[sel]) @ R3.T
    dR = np.zeros_like(R0); dR[mv] = np.linalg.solve(Jm[mv], D[mv][:, :, None])[:, :, 0]
    me.vertices.foreach_set('co', (R0 + dR).ravel()); me.update(); vl.update()
    print('seat_grip: moved %d hand verts' % len(mv))
    arm['grip'] = str(report); arm['spokes'] = json.dumps(spokes_dbg)
    return report


GB_CLR = float(os.environ.get('GBCLR', '0.0016'))          # round 34: finger/thumb skin to rim clearance (armature units; x0.91 in the car)
GB_TOL = float(os.environ.get('GBTOL', '0.0006'))          # skin may come this much inside GB_CLR in the search (eased back by the soft press)
GB_TOUCH = float(os.environ.get('GBTOUCH', '0.0004'))      # each segment closes to GB_CLR + this
GB_FDEV = float(os.environ.get('GBFDEV', '-12'))           # common ulnar (+ = left-hand sense) turn of the fingers at the knuckles (deg)
GB_ADD = float(os.environ.get('GBADD', '0.25'))             # share of each finger's spread from the middle finger taken out
GB_NAT = float(os.environ.get('GBNAT', '0.12'))            # mm per deg of DIP away from GB_DIPR x PIP
GB_DIPR = float(os.environ.get('GBDIPR', '0.67'))
GB_CURL = float(os.environ.get('GBCURL', '0.03'))          # mm reward per deg of total flexion
GB_PROX = float(os.environ.get('GBPROX', '0.5'))
GB_MCPMAX = [float(v) for v in os.environ.get('GBMCPMAX', '90,90,90,90').split(',')]
GB_SEP = float(os.environ.get('GBSEP', '0.0015'))   # round 35: 1.2 -> 0.6 mm (fingers lie together)
GB_PRESS = int(os.environ.get('GBPRESS', '1'))
GB_PALMTOL = float(os.environ.get('GBPALMTOL', '0.018'))   # round 35: the thumb web wraps the rim (squashed, then pressed back out)   # round 35: 3 -> 9 mm (rim sits in the palm)   # palm-side skin at the finger base (mostly hand-weighted) may be squashed this deep by the rim
GB_BAND = float(os.environ.get('GBBAND', '0.014'))   # round 35: wider, softer squash         # soft press band (skin this far outside the clearance is left alone)
GB_THB = [float(v) for v in os.environ.get('GBTHB', '100,135').split(',')]   # round 35: 105,165 -> 95,140 (thumb over the rim's face, tip just round its inner edge)
# round 35: joint-angle priors of a real power grip on a rim (index least curled, little most)
GB_MT = [float(v) for v in os.environ.get('GBMT', '45,52,58,64').split(',')]   # MCP target per finger
GB_PT = [float(v) for v in os.environ.get('GBPT', '78,84,88,90').split(',')]   # PIP target
GB_PRIW = float(os.environ.get('GBPRIW', '0.08'))      # mm per degree away from the targets
GB_THPRI = [float(v) for v in os.environ.get('GBTHPRI', '5,20,20,60').split(',')]   # thumb MCP and IP comfortable ranges (deg)
GB_THPW = float(os.environ.get('GBTHPW', '0.1'))
GB_NATR = [float(v) for v in os.environ.get('GBNATR', '30,80,35,100,12,70' if HANDMODEL else '35,75,45,100,15,70').split(',')] if os.environ.get('GBNATR', '1') != '0' else None
GB_SOFT0 = float(os.environ.get('GBSOFT0', '0.004'))
GB_SOFTW = float(os.environ.get('GBSOFTW', '0.5'))
GB_KNK = float(os.environ.get('GBKNK', '0.0026'))   # round 35: metacarpal-head bulge on the back of the hand at full (90 deg) knuckle flexion
GB_FIRMR = float(os.environ.get('GBFIRMR', '0.016'))
GB_DIPC = [float(v) for v in os.environ.get('GBDIPC', '0.85,8').split(',')]
GB_THDW = np.array([float(v) for v in os.environ.get('GBTHDW', '1,1,1,1,1').split(',')])   # round 36: per-point weights of the thumb axis rim-distance term (MCP, mid prox, IP, mid distal, tip)
GB_THOFF = float(os.environ.get('GBTHOFF', '0'))   # round 36: thumb axis to pad distance used by the rim-distance term (0 = GRIPTHOFF)
GB_SPKX = float(os.environ.get('GBSPKX', '0.0015'))
GB_THT = [float(v) for v in os.environ.get('GBTHT', '100,14,147,26,175,30').split(',')] if os.environ.get('GBTHT', '100,14,147,26,175,30') else None
GB_THSQ = float(os.environ.get('GBTHSQ', '0.003'))   # round 36: thumb pad may squash this far onto the rim in the thumb search (the soft press eases it after)
GB_THWRAP = os.environ.get('GBTHWRAP', '1') == '1'
GB_WEB = [float(v) for v in os.environ.get('GBWEB', '0,0').split(',')]   # round 36: thumb MCP to index MCP distance cap (mm) and weight: the thumb metacarpal adducted toward the index (short soft web, not a membrane)
GB_THSOFT = [float(v) for v in os.environ.get('GBTHSOFT', '0.5,0.022').split(',')]   # thumb skin counted as hard: thumb weight above, and this far out from the CMC pivot   # tube angle of the thumb IP joint / tip (90 = driver face, 180 = inner edge)

def _grip_bones(arm, body, X, s, sx, ids, P, palm_only, Cr, Nr, Rr, rt, a_r, n_r, d_r, exr, vupr, tube_ang):
    """round 34: pose the thumb and finger bones round the rim (rest space, hand bone held still). Every phalanx stays a
    rigid straight segment; joints stay inside human ranges (MCP 0-90, PIP 0-110, DIP 0-80, thumb CMC <= 55, MCP -5..60, IP -15..80)."""
    from scipy.optimize import minimize
    from scipy.spatial import cKDTree
    L = HandLBS(arm, body, X, ids); W = L.W; names = L.names
    clr = GB_CLR; tgt = clr + GB_TOUCH
    tor = lambda Q: _torus_d(Q, Cr, Nr, Rr, rt)
    col = {n: k for k, n in enumerate(L.order)}
    log = {}
    # ---- thumb: CMC rotation (3 dof) + MCP + IP flexion; IP joint over the driver-side face of the rim, tip hooked round its inner edge
    tw = W[:, [col[n] for n in names['th']]]
    trows = np.nonzero(tw.sum(1) > 0.01)[0]
    th_off = GB_THOFF if GB_THOFF > 0 else GRIP_THOFF; bIP, bTIP = math.radians(GB_THB[0]), math.radians(GB_THB[1]); arc = rt + th_off
    t1, t2, t3 = names['th']
    def taxis(Ts):
        T2, T3, T4 = L.T[t1], L.T[t2], L.T[t3]
        return np.array([L.point(Ts, t1, T2), L.point(Ts, t2, (T2 + T3) / 2), L.point(Ts, t2, T3), L.point(Ts, t3, (T3 + T4) / 2), L.point(Ts, t3, T4)])
    def tposes(x):
        Tl = L.thumb_T(np.array(x[:3]), math.degrees(x[3]), math.degrees(x[4])); return dict(zip(names['th'], Tl))
    thard = ((tw[trows].sum(1) > GB_THSOFT[0]) & (np.linalg.norm(L.R0[trows] - L.H[t1], axis=1) > GB_THSOFT[1])).astype(float)
    lim_c = math.radians(TLIM['cmc']); lm, li = [math.radians(v) for v in TLIM['mcp']], [math.radians(v) for v in TLIM['ip']]
    def tobj(x):
        Ts = tposes(x); A = taxis(Ts); Q = L.deform(Ts, trows)
        dA = (tor(A) - (th_off + clr)) * GB_THDW; dV = tor(Q); pen = np.clip(clr - GB_THSQ - dV, 0, None) * thard
        be = tube_ang(A)
        if GB_THWRAP:   # round 36: angle differences taken round the circle (a tip past the inner edge no longer jumps by 360 deg)
            wd = lambda a_, b_: (a_ - b_ + math.pi) % (2 * math.pi) - math.pi
            hook = (wd(be[2], bIP) * arc) ** 2 + (wd(be[4], bTIP) * arc) ** 2 + 0.3 * (wd(be[3], 0.5 * (bIP + bTIP)) * arc) ** 2
        else:
            hook = ((be[2] - bIP) * arc) ** 2 + ((be[4] - bTIP) * arc) ** 2 + 0.3 * ((be[3] - 0.5 * (bIP + bTIP)) * arc) ** 2
        if GRIP_THALPHA is not None:
            q4 = A[4] - Cr; al_ = math.atan2(q4 @ vupr, q4 @ exr)
            hook += GRIP_THAW * ((al_ - math.radians(GRIP_THALPHA)) * Rr) ** 2
        rng = max(0, np.linalg.norm(x[:3]) - lim_c) ** 2 + max(0, x[3] - lm[1]) ** 2 + max(0, lm[0] - x[3]) ** 2 + max(0, x[4] - li[1]) ** 2 + max(0, li[0] - x[4]) ** 2
        md, idg = math.degrees(x[3]), math.degrees(x[4])
        pri = (max(0, GB_THPRI[0] - md) + max(0, md - GB_THPRI[1])) ** 2 + (max(0, GB_THPRI[2] - idg) + max(0, idg - GB_THPRI[3])) ** 2
        web = 0.0
        if GB_WEB[1] > 0:
            dweb = np.linalg.norm(L.point(Ts, t1, L.T[t1]) - L.H[names[2][0]])
            web = GB_WEB[1] * max(0.0, dweb - GB_WEB[0] * 1e-3) ** 2
        return float((dA[1:] ** 2).sum() + 0.3 * dA[0] ** 2 + GRIP_THHW * hook + GRIP_THPEN * (pen ** 2).sum() + 1.0 * rng + 1e-6 * float(np.dot(x, x)) + GB_THPW * 1e-4 * pri + web)
    if GB_THT:   # round 36: explicit thumb targets (tube angle, axis distance from the rim surface) for the MCP joint, the IP joint and the
        # tip: the proximal phalanx lies on the rim's driver face, the IP over its inner edge, the tip down onto the spoke; the pad may
        # squash GB_THSQ; comfortable MCP/IP ranges; tip at the 9/3 line
        wd_ = lambda a_, b_: (a_ - b_ + math.pi) % (2 * math.pi) - math.pi
        tg_ = {0: GB_THT[0:2], 2: GB_THT[2:4], 4: GB_THT[4:6]}
        def tobj(x):
            Ts = tposes(x); A = taxis(Ts); Q = L.deform(Ts, trows)
            d_ = tor(A); be = tube_ang(A); e = 0.0
            for k_, (ak, dk) in tg_.items():
                e += (d_[k_] - dk * 1e-3) ** 2 + (wd_(be[k_], math.radians(ak)) * (rt + d_[k_])) ** 2
            pen = np.clip(clr - GB_THSQ - tor(Q), 0, None) * thard; e += GRIP_THPEN * (pen ** 2).sum()
            md, idg = math.degrees(x[3]), math.degrees(x[4])
            e += GB_THPW * 1e-4 * ((max(0, GB_THPRI[0] - md) + max(0, md - GB_THPRI[1])) ** 2 + (max(0, GB_THPRI[2] - idg) + max(0, idg - GB_THPRI[3])) ** 2)
            e += 1.0 * (max(0, np.linalg.norm(x[:3]) - lim_c) ** 2 + max(0, x[3] - lm[1]) ** 2 + max(0, lm[0] - x[3]) ** 2 + max(0, x[4] - li[1]) ** 2 + max(0, li[0] - x[4]) ** 2)
            if GRIP_THALPHA is not None:
                q4 = A[4] - Cr; al_ = math.atan2(q4 @ vupr, q4 @ exr); e += GRIP_THAW * ((al_ - math.radians(GRIP_THALPHA)) * Rr) ** 2
            if GB_WEB[1] > 0:
                e += GB_WEB[1] * max(0.0, np.linalg.norm(L.point(Ts, t1, L.T[t1]) - L.H[names[2][0]]) - GB_WEB[0] * 1e-3) ** 2
            return float(e)
    bestt = None
    fl = np.array(L.Bl[t1][:, 0])
    for x0 in ([0, 0, 0, 0.2, 0.2], list(0.3 * fl) + [0.4, 0.5], list(-0.3 * fl) + [0.1, 0.1], list(0.4 * a_r) + [0.3, 0.4], list(-0.4 * a_r) + [0.3, 0.4], list(0.4 * d_r) + [0.3, 0.4], list(0.4 * n_r) + [0.3, 0.3]):
        r_ = minimize(tobj, np.array(x0, float), method='Powell', options={'maxiter': 12000, 'xtol': 1e-5, 'ftol': 1e-12})
        if bestt is None or r_.fun < bestt.fun: bestt = r_
    xt = bestt.x; Tth = tposes(xt); At = taxis(Tth); Qt = L.deform(Tth, trows)
    beT = np.degrees(tube_ang(At))
    if os.environ.get('GBDBGW'):
        def tdesc(p_):
            return 'd %.1f ang %.0f' % (1000 * float(tor(p_[None])[0]), math.degrees(float(tube_ang(p_[None])[0])))
        i1n = names[2][0]
        print('GBDBGW %s rest: CMC %s | thumb MCP %s | IP %s | tip %s | index MCP %s | index PIP %s | middle MCP %s' % (X, tdesc(L.H[t1]), tdesc(L.T[t1]), tdesc(L.T[t2]), tdesc(L.T[t3]), tdesc(L.H[i1n]), tdesc(L.T[i1n]), tdesc(L.H[names[3][0]])))
        print('GBDBGW %s posed: thumb MCP %s | IP %s | tip %s' % (X, tdesc(L.point(Tth, t1, L.T[t1])), tdesc(L.point(Tth, t2, L.T[t2])), tdesc(L.point(Tth, t3, L.T[t3]))))
    print('seat_grip %s bones: thumb MCP to index MCP %.1f mm (rest %.1f)' % (X, 1000 * np.linalg.norm(L.point(Tth, t1, L.T[t1]) - L.H[names[2][0]]), 1000 * np.linalg.norm(L.T[t1] - L.H[names[2][0]])))
    log['thumb'] = dict(cmc=round(math.degrees(np.linalg.norm(xt[:3])), 1), mcp=round(math.degrees(xt[3]), 1), ip=round(math.degrees(xt[4]), 1),
                        gap=round(1000 * float(tor(Qt).min()), 2), tube_ang=[round(v) for v in beT])
    # ---- 9/3 spoke under the thumb tip (as round 33)
    qt_ = At[4] - Cr; alpha = math.atan2(qt_ @ vupr, qt_ @ exr) + math.radians(GRIP_SPKOFF)
    e1 = math.cos(alpha) * exr + math.sin(alpha) * vupr; e2 = -math.sin(alpha) * exr + math.cos(alpha) * vupr
    hwS, r0S = GRIP_SPKW / 2, GRIP_SPKR0
    qq = Qt - Cr; s_, t_, z_ = qq @ e1, qq @ e2, qq @ Nr
    foot = (np.abs(t_) < hwS + clr) & (s_ > r0S) & (s_ < Rr)
    zf = float(np.clip((z_[foot].min() - clr) if foot.any() else GRIP_SPKZF[1], GRIP_SPKZF[0], GRIP_SPKZF[1]))
    spk = dict(alpha=alpha, e1=e1, e2=e2, hw=hwS, r0=r0S, r1=Rr, z1=zf, z0=zf - GRIP_SPKT)
    def spoke_d(Q):
        q_ = Q - Cr; L_ = np.stack([q_ @ spk['e1'], q_ @ spk['e2'], q_ @ Nr], 1)
        cen = np.array([(spk['r0'] + spk['r1']) / 2, 0, (spk['z0'] + spk['z1']) / 2]); hh = np.array([(spk['r1'] - spk['r0']) / 2, spk['hw'], (spk['z1'] - spk['z0']) / 2])
        qv = np.abs(L_ - cen) - hh
        return np.linalg.norm(np.clip(qv, 0, None), axis=1) + np.minimum(qv.max(1), 0)
    dist = lambda Q: np.minimum(tor(Q), spoke_d(Q) - GB_SPKX)   # round 36: fingers keep GB_SPKX more clearance from the spoke (index tip was wedged on it)
    prior = [Qt[(W[trows][:, [col[t2], col[t3]]].sum(1) > 0.3)], P[palm_only]]
    # ---- fingers: per finger, a grid over MCP/PIP/DIP within anatomical limits (5 deg, then refined to 0.5 deg)
    Tall = dict(Tth)
    for f in range(2, 6):
        fn = names[f]; fw = W[:, [col[n] for n in fn]]
        rows = np.nonzero(fw.sum(1) > 0.01)[0]; fwr = fw[rows]
        segsel = [fwr[:, j] > 0.9 for j in range(3)]
        tipv = (fwr[:, 1] + fwr[:, 2]) > 0.5
        firm = fwr.sum(1) > 0.5          # the finger itself (the palm-side base, still mostly on the hand, is soft)
        if GB_FIRMR > 0:   # round 35: the pad over the knuckle (first ~14 mm of the finger) is soft tissue too: the rim may squash it
            firm &= np.linalg.norm(L.R0[rows] - L.H[fn[0]], axis=1) > GB_FIRMR
        # spread: drawn toward the middle finger, plus a common turn so they cross the rim square
        J1, J4 = L.H[fn[0]], L.T[fn[2]]; M1, M4 = L.H[names[3][0]], L.T[names[3][2]]
        pr_ = lambda v: v - (v @ n_r) * n_r
        df_, d3_ = pr_(J4 - J1), pr_(M4 - M1)
        spread = (math.degrees(math.atan2(np.cross(df_, d3_) @ n_r, df_ @ d3_)) * GB_ADD if f != 3 else 0.0) + GB_FDEV * sx
        zl = np.array(L.Bl[fn[0]][:, 2])
        if zl @ n_r < 0: spread = -spread         # bone Z is the palm normal: + rotation about it = about n_r
        spread = float(np.clip(spread, *FLIM['spread']))
        tree = cKDTree(np.vstack(prior))
        lo = [FLIM['mcp'][0], FLIM['pip'][0], FLIM['dip'][0]]; hi = [min(FLIM['mcp'][1], GB_MCPMAX[f - 2]), FLIM['pip'][1], FLIM['dip'][1]]
        if GB_NATR:   # round 35: search a natural power-grip range first (no hooked or straight fingers); full range only if nothing fits
            lo_n = [GB_NATR[0], GB_NATR[2], GB_NATR[4]]; hi_n = [min(hi[0], GB_NATR[1]), GB_NATR[3], GB_NATR[5]]
        else:
            lo_n, hi_n = lo, hi
        def fscore(an):
            if an[2] > GB_DIPC[0] * an[1] + GB_DIPC[1]: return 1e9, None   # round 35: DIP can't curl far without the PIP (tendon coupling)
            Ts = dict(zip(fn, L.finger_T(f, (an[0], an[1], an[2], spread)))); Q = L.deform(Ts, rows)
            dd = dist(Q)
            if dd[firm].min() < clr - GB_TOL: return 1e9, None
            soft = 1000 * max(0.0, (clr - dd.min()) - GB_SOFT0)      # round 35: the knuckle pad may be squashed; deeper than GB_SOFT0 costs
            if soft > 1000 * GB_PALMTOL: return 1e9, None
            if tipv.any() and tree.query(Q[tipv])[0].min() < GB_SEP: return 1e9, None
            gs = [1000 * (dd[sl].min() - tgt) if sl.any() else 0.0 for sl in segsel]
            return (gs[1] + gs[2] + GB_PROX * gs[0] + GB_NAT * abs(an[2] - GB_DIPR * an[1]) - GB_CURL * (an[0] + an[1] + an[2])
                    + GB_PRIW * (abs(an[0] - GB_MT[f - 2]) + 0.6 * abs(an[1] - GB_PT[f - 2])) + GB_SOFTW * soft), gs
        if os.environ.get('GBDBG'):
            dfa = (L.T[fn[0]] - J1) / np.linalg.norm(L.T[fn[0]] - J1)
            ts_ = np.linspace(0, 2 * math.pi, 3600); u_ = np.cross(Nr, [1, 0, 0]); u_ /= np.linalg.norm(u_); v_ = np.cross(Nr, u_)
            cl_ = Cr + Rr * (np.outer(np.cos(ts_), u_) + np.outer(np.sin(ts_), v_)); k_ = np.argmin(np.linalg.norm(cl_ - J1, axis=1)); q_ = cl_[k_] - J1
            print('GBDBG', X, f, 'rim centre line from the MCP pivot: along finger %.1f mm, palm-ward %.1f mm, side %.1f mm; tube radius %.1f' % (1000 * q_ @ dfa, 1000 * q_ @ n_r, 1000 * q_ @ np.cross(n_r, dfa), 1000 * rt))
            for an_ in ((10, 109, 73), (30, 90, 60), (45, 80, 55), (60, 70, 45), (70, 60, 40), (80, 50, 30), (60, 90, 60)):
                Ts_ = dict(zip(fn, L.finger_T(f, (an_[0], an_[1], an_[2], spread)))); Q_ = L.deform(Ts_, rows); dd_ = dist(Q_)
                tq_ = tree.query(Q_[tipv])[0].min() if tipv.any() else 9
                print('GBDBG', X, f, an_, 'firm min %.1f soft min %.1f prior %.1f mm' % (1000 * dd_[firm].min(), 1000 * dd_.min(), 1000 * tq_), 'segs', [round(1000 * float(dd_[sl].min()), 1) for sl in segsel],
                      'which', 'rim' if tor(Q_[firm]).min() <= spoke_d(Q_[firm]).min() else 'spoke', fscore(an_)[0])
        best = (1e9, None, None)
        for lo_, hi_ in ((lo_n, hi_n), (lo, hi)):
            for a0 in np.arange(lo_[0], hi_[0] + 0.1, 5.0):
                for a1 in np.arange(lo_[1], hi_[1] + 0.1, 5.0):
                    for a2 in np.arange(lo_[2], hi_[2] + 0.1, 5.0):
                        sc_, gs_ = fscore((a0, a1, a2))
                        if sc_ < best[0]: best = (sc_, [a0, a1, a2], gs_)
            if best[1] is not None:
                lo, hi = lo_, hi_
                break
        if best[1] is None:
            print('seat_grip bones: finger', f, 'no clear pose, left straight'); best = (0, [0.0, 0.0, 0.0], None)
        for stp in (2.0, 1.0, 0.5):
            imp = True
            while imp:
                imp = False
                for jj in range(3):
                    for sg in (-1, 1):
                        t_ = list(best[1]); t_[jj] = float(np.clip(t_[jj] + sg * stp, lo[jj], hi[jj]))
                        sc_, gs_ = fscore(t_)
                        if sc_ < best[0] - 1e-6: best = (sc_, t_, gs_); imp = True
        an = best[1]; Ts = dict(zip(fn, L.finger_T(f, (an[0], an[1], an[2], spread)))); Tall.update(Ts)
        Q = L.deform(Ts, rows)
        log[f] = dict(mcp=an[0], pip=an[1], dip=an[2], spread=round(spread, 1), gap=round(1000 * float(dist(Q).min()), 2),
                      seg_gaps=[round(1000 * float(dist(Q[sl]).min()), 1) if sl.any() else None for sl in segsel])
        prior.append(Q[tipv])
    finger_pose(arm, X, {f: (log[f]['mcp'], log[f]['pip'], log[f]['dip'], log[f]['spread']) for f in range(2, 6)}, (xt[:3], math.degrees(xt[3]), math.degrees(xt[4])))
    Pn = L.deform(Tall); Pn0 = Pn.copy()
    if GB_PRESS:   # soft pad: skin inside the clearance is pressed out along the rim/spoke normal with a smooth C1 profile:
        # the deepest point ends at clr, skin at clr + band is untouched (a squash, not a crease)
        dq = dist(Pn); Dd = max(0.0, clr - dq.min()); band = GB_BAND
        sel = dq < clr + band
        if Dd > 1e-6 and sel.any():
            xq = dq[sel] - clr; t_ = np.clip((xq + Dd) / (band + Dd), 0, 1); pw = (band + Dd) / band
            newx = band * t_ ** pw
            e_ = 1e-5; G_ = np.stack([(dist(Pn[sel] + e_ * np.eye(3)[k]) - dq[sel]) / e_ for k in range(3)], 1)
            G_ /= np.linalg.norm(G_, axis=1)[:, None] + 1e-12
            Pn[sel] = Pn[sel] + G_ * (newx - xq)[:, None]
    dP = Pn - Pn0
    if GB_KNK > 0:   # round 35: knuckle row - the metacarpal heads stand out on the back of the hand as the knuckles bend
        R0 = L.R0
        for f in range(2, 6):
            fn = names[f]; M = L.H[fn[0]]; dv = L.T[fn[0]] - M; dv /= np.linalg.norm(dv)
            af = np.cross(n_r, dv); af /= np.linalg.norm(af)
            q = R0 - M; ga, gd, gh = q @ af, q @ dv, q @ n_r
            w = np.exp(-(ga / 0.0075) ** 2 - ((gd + 0.002) / 0.011) ** 2) * np.clip((-gh - 0.004) / 0.006, 0, 1)
            amp = GB_KNK * math.sin(math.radians(log[f]['mcp']))
            dP += np.outer(amp * w, -n_r)
    dall = tor(Pn); dsp = spoke_d(Pn)
    print('seat_grip %s bones: thumb CMC %.0f deg, MCP %.0f, IP %.0f, gap %.2f mm, tube angles %s' % (X, log['thumb']['cmc'], log['thumb']['mcp'], log['thumb']['ip'], log['thumb']['gap'], log['thumb']['tube_ang']))
    for f in range(2, 6):
        print('seat_grip %s bones: finger %d MCP %.1f PIP %.1f DIP %.1f spread %.1f | min gap %.2f mm, segment gaps %s' % (X, f, log[f]['mcp'], log[f]['pip'], log[f]['dip'], log[f]['spread'], log[f]['gap'], log[f]['seg_gaps']))
    print('seat_grip %s bones: hand-rim min %.2f mm, hand-spoke min %.2f mm, soft press max %.2f mm on %d verts' % (X, 1000 * dall.min(), 1000 * dsp.min(), 1000 * np.linalg.norm(dP, axis=1).max(), int((np.abs(dP).sum(1) > 0).sum())))
    return dict(log=log, alpha=alpha, spk=spk, gap=float(dall.min()), spoke_gap=float(dsp.min()), dP=dP)


def wrist_angles(arm, s):
    """round 32: hand-to-forearm angles of one side in the current pose (deg). flex > 0 = palm-ward (hand folded down
    onto the rim), < 0 = extension (back of the hand raised); dev > 0 = toward the little finger (ulnar), < 0 = toward
    the thumb (radial). Forearm axis = elbow -> wrist joint, hand axis = wrist joint -> middle-finger knuckle.
    Returned as (posed flex, posed dev, rest flex, rest dev): the rest (MakeHuman) values are the hand's own neutral."""
    X = s.upper(); S = MQ.S; J = MQ._J
    el, wr, k3 = J[f'{s}-elbow'] * S, J[f'{s}-hand'] * S, J[f'{s}-finger-3-1'] * S
    i1, p1 = J[f'{s}-finger-2-1'] * S, J[f'{s}-finger-5-1'] * S
    _, _, _, n0, _ = _relaxed_joints(s)
    def ang(E, W, K, A, N):
        f = (W - E) / np.linalg.norm(W - E); h = (K - W) / np.linalg.norm(K - W)
        a = A - (A @ h) * h; a /= np.linalg.norm(a)
        n = np.cross(h, a)
        if n @ N < 0: n = -n
        return math.degrees(math.atan2(-(f @ n), f @ h)), math.degrees(math.atan2(-(f @ a), f @ h))
    rf, rd = ang(el, wr, k3, p1 - i1, n0)
    pb = arm.pose.bones; B = arm.data.bones
    Mf = np.array(pb['farm.' + X].matrix @ B['farm.' + X].matrix_local.inverted())
    Mh = np.array(pb['hand.' + X].matrix @ B['hand.' + X].matrix_local.inverted())
    T = lambda M, p: M[:3, :3] @ p + M[:3, 3]
    pf, pd = ang(T(Mf, el), T(Mf, wr), T(Mh, k3), Mh[:3, :3] @ (p1 - i1), Mh[:3, :3] @ n0)
    return pf, pd, rf, rd
