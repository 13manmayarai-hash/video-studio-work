// Timeline of "Pip the Acorn": shots timed to the narration (voice/timeline.json), story state as pure functions of
// time, and the camera in the skill's grammar: smootherstep glides of 18-40 f, every hold creeps in, cuts or
// crossfades on place/time changes, a flip-kick on the landing.
import { LightKey } from "./lights";
export const FPS = 30;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
export const seg = (t: number, a: number, b: number) => clamp01((t - a) / (b - a));
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];

// ---------------- narration (seconds, from voice/timeline.json) ----------------
export const VO = { L1: 0.8, L2: 6.327, L3: 13.043, L4: 18.815, L5: 25.627, L6: 31.218, L7: 38.509, L8: 42.795, L9: 49.74, END: 55.914 };
// word moments (estimated inside each line by character position, then nudged by ear-free reasoning: reactions 0-3 f early)
export const W = {
  named: 4.3, whoosh: 8.35, letGo: 8.95, land: 10.9, rolled: 13.6, snuggled: 15.1, ground: 16.6,
  snow: 20.2, slept: 22.9, rain: 26.7, woke: 28.7, stretched: 29.6, root: 31.6, sprout: 34.0, hello: 36.3,
  grew: 40.2, strong: 44.4, acorns: 46.6, goodnightPip: 49.75, goodnightAcorns: 51.0, sleepTight: 52.6,
};
export const TOTAL = Math.round(VO.END * FPS); // 1677

// ---------------- world layout ----------------
export const CUT_Z = 6;                       // the ground slab's front face (soil cutaway) sits at z = CUT_Z
export const MOTHER: V3 = [-5, 0, -1];        // the old oak
export const TWIG: V3 = [-2.25, 4.95, 0.7];   // tip of the branch Pip hangs from
export const HOME: V3 = [1.6, -0.62, CUT_Z + 0.03]; // where Pip sleeps, in the soil, on the cut face
export const SAPLING: V3 = [1.6, 0, CUT_Z - 1.4];  // Pip's tree trunk base (just behind the cut edge)
export const LAND: V3 = [-1.7, 0, 1.8];

// ---------------- shots ----------------
export type ShotDef = { id: number; a: number; b: number; light: LightKey };
const F = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: F(VO.L2), light: "golden" },
  { id: 2, a: F(VO.L2), b: F(VO.L3), light: "golden" },
  { id: 3, a: F(VO.L3), b: F(VO.L4), light: "golden" },
  { id: 4, a: F(VO.L4), b: F(VO.L5), light: "winter" },
  { id: 5, a: F(VO.L5), b: F(VO.L6), light: "day" },
  { id: 6, a: F(VO.L6), b: F(VO.L7), light: "day" },
  { id: 7, a: F(VO.L7), b: F(VO.L8), light: "day" },
  { id: 8, a: F(VO.L8), b: F(VO.L9 - 0.3), light: "golden" },
  { id: 9, a: F(VO.L9 - 0.3), b: TOTAL, light: "night" },
];
export const XFADE: Record<number, number> = { 3: 8, 4: 16, 5: 16, 8: 16, 9: 20 };
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- story state ----------------
export type Expr = "smile" | "happy" | "oh" | "sleep" | "yawn" | "wonder";
export type PipState = { show: boolean; pos: V3; roll: number; scale: number; expr: Expr; arms: "none" | "up" | "wave" | "hug"; squash: number };
/** Pip, the acorn: on the twig -> falls -> bounces -> rolls to the cut edge -> sinks into the soil -> sleeps -> wakes */
export const pip = (t: number): PipState => {
  const base = { show: true, roll: 0, scale: 1, squash: 0, arms: "none" as const };
  if (t < W.letGo) {
    const sway = Math.sin(t * 2.2) * 0.05 + (t > W.whoosh - 0.6 ? Math.sin((t - W.whoosh) * 14) * 0.12 * seg(t, W.whoosh - 0.6, W.whoosh) : 0);
    return { ...base, pos: TWIG, roll: sway, expr: t > W.whoosh - 0.25 ? "oh" : "happy", arms: t > W.whoosh - 0.25 ? "up" : "wave" };
  }
  if (t < W.land) { // tumble down along a slight arc
    const u = seg(t, W.letGo, W.land), y = lerp(TWIG[1] - 0.05, 0, u * u);
    return { ...base, pos: [lerp(TWIG[0], LAND[0], u), y, lerp(TWIG[2], LAND[2], u)], roll: -u * 7.5, expr: "oh", arms: "up" };
  }
  if (t < W.land + 0.45) { // bounce
    const u = seg(t, W.land, W.land + 0.45);
    return { ...base, pos: [lerp(LAND[0], LAND[0] + 0.35, u), Math.sin(u * Math.PI) * 0.35, lerp(LAND[2], LAND[2] + 0.4, u)], roll: -7.5 - u * 1.2,
      expr: "oh", squash: u < 0.15 ? 0.25 * (1 - u / 0.15) : 0 };
  }
  const R0: V3 = [LAND[0] + 0.35, 0, LAND[2] + 0.4], edge: V3 = [HOME[0], 0, CUT_Z - 0.05];
  if (t < W.snuggled) { // roll to the cut edge
    const u = smooth(seg(t, W.land + 0.45, W.snuggled - 0.2)), p = lerp3(R0, edge, u);
    const dist = Math.hypot(edge[0] - R0[0], edge[2] - R0[2]) * u;
    return { ...base, pos: p, roll: -8.7 - dist / 0.17, expr: u > 0.85 ? "happy" : "smile" };
  }
  const rollEnd = -8.7 - Math.hypot(edge[0] - R0[0], edge[2] - R0[2]) / 0.17, rest = Math.round(rollEnd / (2 * Math.PI)) * 2 * Math.PI;
  if (t < W.ground + 0.8) { // turn upright, wriggle down into the soil
    const u = smooth(seg(t, W.snuggled, W.ground + 0.8));
    return { ...base, pos: [HOME[0], lerp(0, HOME[1], u), lerp(edge[2], HOME[2], smooth(u * 4))], roll: lerp(rollEnd, rest, smooth(u * 2.5)) + Math.sin(u * 22) * 0.08 * (1 - u),
      expr: u > 0.6 ? "sleep" : "happy", arms: u < 0.6 ? "hug" : "none" };
  }
  // asleep in the soil; wakes in spring, stretches, then watches the sprout
  let expr: Expr = "sleep", arms: PipState["arms"] = "none", squash = Math.sin(t * 2.4) * 0.02;
  if (t >= W.woke - 0.1) { expr = t < W.stretched - 0.2 ? "wonder" : t < W.stretched + 1.0 ? "yawn" : "happy"; }
  if (t >= W.stretched - 0.1 && t < W.stretched + 1.2) { arms = "up"; squash = -0.12 * Math.sin(seg(t, W.stretched - 0.1, W.stretched + 1.2) * Math.PI); }
  if (t >= W.hello - 0.4 && t < VO.L7) { arms = "wave"; expr = "happy"; }
  return { ...base, pos: HOME, roll: 0, expr, arms, squash, show: t < VO.L7 + 0.4 };
};
/** sapling growth 0..1 (0.06 sprout peeks, 0.16 a small plant at the end of shot 6, 1 = the grown oak) */
export const growth = (t: number) => {
  if (t < W.sprout - 0.2) return 0;
  if (t < VO.L7) return 0.13 * smooth(seg(t, W.sprout - 0.2, W.hello + 1));
  return 0.13 + 0.87 * smooth(seg(t, VO.L7 + 0.2, W.strong));
};
export const rootGrowth = (t: number) => (t < W.root - 0.1 ? 0 : 0.45 * smooth(seg(t, W.root - 0.1, W.sprout + 0.6)) + 0.55 * smooth(seg(t, VO.L7, W.strong)));
/** mother tree in autumn colours until spring */
export const autumn = (id: number) => id <= 3;

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
const mixCam = (a: Cam, b: Cam, k: number): Cam => ({ pos: lerp3(a.pos, b.pos, k), look: lerp3(a.look, b.look, k), fov: lerp(a.fov, b.fov, k), roll: lerp(a.roll, b.roll, k) });
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mixCam(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
/** creeping push-in toward the look point: rate per frame since f0 */
const push = (c: Shot, f: number, f0: number, rate: number): Shot => {
  const k = 1 - Math.min(0.5, rate * Math.max(0, f - f0));
  return { ...c, pos: lerp3(c.look, c.pos, k) as V3 };
};
const T = (f: number) => f / FPS;
const pipAt = (f: number) => pip(T(f)).pos;

const CAMS: Record<number, Key[]> = {
  1: [ // establishing: the meadow at sunset, the old oak, then glide in to Pip on the branch at "named Pip"
    { f: 0, s: (f) => push({ pos: [3, 2.6, 25], look: [-2.5, 4.2, -1], fov: 38 }, f, 0, 0.0016) },
    { f: F(W.named) - 34, dur: 40, s: (f) => push({ pos: [-0.6, 5.2, 5.6], look: [-2.25, 4.75, 0.7], fov: 36, roll: 0.04 }, f, F(W.named) - 14, 0.0025) },
  ],
  2: [ // close on Pip; the wind; let go; the camera follows the fall; kick on the landing
    { f: F(VO.L2), s: (f) => push({ pos: [-1.05, 5.05, 3.6], look: [-2.25, 4.7, 0.7], fov: 34 }, f, F(VO.L2), 0.003) },
    { f: F(W.letGo), dur: 20, s: (f) => { const p = pipAt(f); return { pos: [p[0] + 2.4, Math.max(0.9, p[1] + 0.5), p[2] + 4.4], look: [p[0], Math.max(0.2, p[1]), p[2]], fov: 36, roll: -0.05 }; } },
    { f: F(W.land) + 12, dur: 30, s: (f) => push({ pos: [0.8, 0.85, 6.4], look: [-1.4, 0.2, 2.1], fov: 36 }, f, F(W.land) + 12, 0.0025) },
  ],
  3: [ // low and close: Pip rolls toward the cut edge; the camera tracks, then settles on the soil cutaway
    { f: F(VO.L3), s: (f) => { const p = pipAt(f); return { pos: [p[0] + 1.6, 0.75, p[2] + 4.2], look: [p[0] + 0.25, 0.15, p[2]], fov: 36 }; } },
    { f: F(W.snuggled) - 6, dur: 36, s: (f) => push({ pos: [HOME[0] + 0.6, 0.05, CUT_Z + 3.0], look: [HOME[0], -0.35, CUT_Z], fov: 36, roll: 0.03 }, f, F(W.snuggled) + 30, 0.0018) },
  ],
  4: [ // winter: snow on the meadow, Pip asleep under it
    { f: F(VO.L4) - 8, s: (f) => push({ pos: [HOME[0] - 1.4, 0.9, CUT_Z + 4.4], look: [HOME[0] - 0.2, -0.05, CUT_Z - 0.5], fov: 38 }, f, F(VO.L4) - 8, 0.0016) },
    { f: F(W.slept) - 20, dur: 36, s: (f) => push({ pos: [HOME[0] + 0.15, -0.3, CUT_Z + 2.0], look: [HOME[0], -0.5, CUT_Z], fov: 36 }, f, F(W.slept) + 16, 0.002) },
  ],
  5: [ // spring rain, then Pip wakes and stretches
    { f: F(VO.L5) - 8, s: (f) => push({ pos: [HOME[0] + 1.3, 0.55, CUT_Z + 3.8], look: [HOME[0] + 0.2, -0.05, CUT_Z - 0.3], fov: 38, roll: -0.03 }, f, F(VO.L5) - 8, 0.0016) },
    { f: F(W.woke) - 14, dur: 30, s: (f) => push({ pos: [HOME[0] + 0.25, -0.35, CUT_Z + 1.9], look: [HOME[0], -0.48, CUT_Z], fov: 36 }, f, F(W.woke) + 16, 0.0025) },
  ],
  6: [ // the root goes down, the sprout comes up: frame both, then rise with the sprout to the sun
    { f: F(VO.L6), s: (f) => push({ pos: [HOME[0] + 0.1, -0.35, CUT_Z + 2.6], look: [HOME[0], -0.6, CUT_Z], fov: 38 }, f, F(VO.L6), 0.0015) },
    { f: F(W.sprout) - 16, dur: 34, s: (f) => push({ pos: [HOME[0] + 0.5, 0.5, CUT_Z + 2.9], look: [HOME[0], 0.05, CUT_Z - 0.4], fov: 36, roll: 0.03 }, f, F(W.sprout) + 18, 0.002) },
  ],
  7: [ // time-lapse: crane up and back while the tree grows
    { f: F(VO.L7), s: () => ({ pos: [HOME[0] + 0.6, 0.6, CUT_Z + 3.6], look: [HOME[0], 0.4, CUT_Z - 0.6], fov: 38 }) },
    { f: F(VO.L7) + 2, dur: F(VO.L8) - F(VO.L7) - 2, s: () => ({ pos: [4.5, 4.2, 25], look: [0.5, 4.2, 1], fov: 40, roll: -0.03 }) },
  ],
  8: [ // the grown oak beside the old one at golden hour; glide to the baby acorns on "little acorns"
    { f: F(VO.L8) - 8, s: (f) => push({ pos: [-0.5, 3.4, 27], look: [-1.5, 4.4, 1.5], fov: 40 }, f, F(VO.L8) - 8, 0.0014) },
    { f: F(W.acorns) - 30, dur: 40, s: (f) => push({ pos: [3.4, 4.3, 12.4], look: [1.6, 5.2, CUT_Z - 0.4], fov: 36, roll: 0.03 }, f, F(W.acorns) + 10, 0.002) },
  ],
  9: [ // goodnight: the two oaks under the moon; a slow pull back
    { f: F(VO.L9) - 18, s: (f) => { const u = smooth((f - F(VO.L9) + 18) / (TOTAL - F(VO.L9) + 18)); return { pos: [lerp(0.4, -0.6, u), lerp(3.6, 4.2, u), lerp(15.5, 27, u)], look: [-0.9, 4.8, 1.2], fov: 40 }; } },
  ],
};
/** landing kick (flip-sign shake, decays over 7 f) */
const KICKS = [F(W.land)];
export const camAt = (id: number, f: number): Cam => {
  const c = run(CAMS[id], f);
  for (const k of KICKS) if (f >= k && f < k + 7) { const a = 0.055 * (1 - (f - k) / 7) * ((f - k) % 2 ? -1 : 1); c.look = [c.look[0], c.look[1] + a, c.look[2]]; }
  return c;
};
/** lens blur per shot (px at 1080 short side at infinity): close-ups soft backgrounds, wides sharp */
export const dofAt = (id: number, f: number): { cInf: number; focus?: V3 } => {
  const t = T(f);
  if (id === 1) return { cInf: t < W.named - 1 ? 0 : 12 * seg(t, W.named - 1, W.named + 0.3), focus: TWIG };
  if (id === 2) return { cInf: 13, focus: pip(t).pos };
  if (id === 3) return { cInf: 12, focus: pip(t).pos };
  if (id === 4 || id === 5) return { cInf: 10, focus: HOME };
  if (id === 6) return { cInf: 9, focus: [HOME[0], 0, CUT_Z] };
  if (id === 7) return { cInf: 6 * (1 - seg(t, VO.L7, VO.L7 + 2)) };
  if (id === 8) return { cInf: t > W.acorns - 1 ? 9 : 0 };
  return { cInf: 0 };
};
export const fadeOut = (f: number) => smooth((f - (TOTAL - 36)) / 36);
