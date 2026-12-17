// Under the bed · THE ACTING: each character's pose as a pure function of the frame (here: of the still being shot). Units D.
import { local, DIM, type Pose3, type V3, type Face } from "../../kit/character/skeleton";
import { WIFE, WIFE_PEEK, HUSBAND, HUSBAND_SMILE, HUSBAND_GRIN } from "./cast";
import { HUSBAND_AT, WIFE_HIPS, STILLS, m2D } from "./layout";

const D2 = (p: [number, number]): [number, number] => [m2D(p[0]), m2D(p[1])];
const towards = (p: [number, number], q: [number, number]) => Math.atan2(q[0] - p[0], q[1] - p[1]);
const dl = (turn: number, right: number, up: number, front: number): V3 => local([0, 0, 0], turn, right, up, front);

type Stance = { at: [number, number]; turn: number; weight?: 1 | -1; open?: number; lean?: [number, number]; bend?: [number, number]; head?: Pose3["head"];
  handR: V3; handL: V3; handRAt?: V3; handLAt?: V3; elbowR?: V3; elbowL?: V3; face: Face };
const FREE_TOE = 0.45, FREE_TOE_LIFT = DIM.foot * Math.sin(FREE_TOE);
/** a resting stance: weight on one leg, the free foot on its toe (copied from the kit's example) */
export function stance(o: Stance): Pose3 {
  const g = o.turn, w = o.weight ?? 1, c = local([o.at[0], 1.21, o.at[1]], g, 0.1 * w, 0, 0), floor: V3 = [o.at[0], 0.034, o.at[1]];
  const support = { p: local(floor, g, 0.3 * w, 0, 0), heading: g - 0.6 * w }, free = { p: local(floor, g, -(0.36 + (o.open ?? 0)) * w, FREE_TOE_LIFT, 0.22), heading: g + 0.55 * w, toe: FREE_TOE };
  const kneeA = dl(g, 0.9 * w, 0, 0.45), kneeB = dl(g, -0.25 * w, 0, 1);
  return { hips: c, turn: g, lean: o.lean, bend: o.bend, head: o.head, footR: w > 0 ? support : free, footL: w > 0 ? free : support, kneePoleR: w > 0 ? kneeA : kneeB, kneePoleL: w > 0 ? kneeB : kneeA,
    handR: o.handRAt ?? local(c, g, ...o.handR), handL: o.handLAt ?? local(c, g, ...o.handL), elbowPoleR: o.elbowR, elbowPoleL: o.elbowL, face: o.face };
}

const camOf = (i: number): [number, number] => { const p = STILLS[i].cam.pos; return [m2D(p[0]), m2D(p[2])]; };

/** the husband: still 2 reads the note (both hands hold it at the chest), still 3 phone at his ear with a grin */
export function husbandPose(i: number): Pose3 | null {
  if (i !== 2 && i !== 3) return null;
  const at = D2(HUSBAND_AT), turn = towards(at, camOf(i)) + (i === 2 ? 0.35 : -0.2);
  if (i === 2) return stance({ at, turn, weight: 1, open: 0.05, lean: [0, 0.03], head: { turn: -0.15, tilt: 0.12 },
    handR: [0.24, 0.98, 0.5], handL: [-0.24, 0.98, 0.5], elbowR: dl(turn, 1, -0.6, -0.2), elbowL: dl(turn, -1, -0.6, -0.2), face: { ...HUSBAND_SMILE } });
  return stance({ at, turn, weight: -1, open: 0.12, lean: [0, -0.04], head: { turn: 0.2, tilt: -0.1 },
    handR: [0.52, 1.58, 0.12], handL: [-0.55, 0.42, 0.15], elbowR: dl(turn, 1, -0.4, -0.2), elbowL: dl(turn, -1, -0.2, -0.3), face: { ...HUSBAND_GRIN } });
}
/** where his hands hold the note (still 2) and the phone (still 3), in D, for the props */
export const husbandHands = (i: number) => { const p = husbandPose(i); return p ? { R: p.handR, L: p.handL, turn: p.turn } : null; };

/** the wife (still 1): lying on her belly under the bed, chin on her hands, face out at the foot of the bed */
export function wifePose(i: number): Pose3 | null {
  if (i !== 1) return null;
  const hips = D2(WIFE_HIPS), turn = 0, h: V3 = [hips[0], 0.36, hips[1]], lean = 1.38;
  // head comes forward along the spine: ~1.5 D from the hips. Hands flat on the floor in front of her face
  const fz = h[2] + 1.5 * Math.sin(lean) + 0.18;
  return { hips: h, turn, lean: [0, lean], bend: [0, -0.05],
    head: { turn: 0, tilt: -0.08 },
    footR: { p: [h[0] + 0.25, 0.08, h[2] - 1.6], heading: Math.PI, toe: 0.2 }, footL: { p: [h[0] - 0.25, 0.08, h[2] - 1.5], heading: Math.PI, toe: 0.2 },
    kneePoleR: [0, 1, 0], kneePoleL: [0, 1, 0],
    handR: [h[0] + 0.42, 0.08, fz], handL: [h[0] - 0.42, 0.08, fz], elbowPoleR: [1, 0.6, 0], elbowPoleL: [-1, 0.6, 0],
    face: { ...WIFE_PEEK } };
}

export const POSES = [
  { id: "wife", pose: wifePose, style: WIFE.style, under: true },
  { id: "husband", pose: husbandPose, style: HUSBAND.style, under: false },
];
