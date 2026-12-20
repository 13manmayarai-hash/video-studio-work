// Under the bed · THE ACTING: each character's pose as a pure function of the frame (here: of the still being shot). Units D.
import { local, DIM, type Pose3, type V3, type Face } from "../../kit/character/skeleton";
import { WIFE, WIFE_PEEK, HUSBAND, HUSBAND_SMILE, HUSBAND_GRIN } from "./cast";
import type { Style3 } from "../../kit/character/build";
import { HUSBAND_AT, WIFE_FACE, WIFE_HEAD_Y, STILLS, m2D } from "./layout";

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
  const at = D2(HUSBAND_AT), turn = towards(at, camOf(i)) + (i === 2 ? 0.1 : -0.15);
  if (i === 2) return stance({ at, turn, weight: 1, open: 0.05, lean: [0, 0.03], head: { turn: -0.05, tilt: 0.1 },
    handR: [0.22, 0.62, 0.66], handL: [-0.22, 0.62, 0.66], elbowR: dl(turn, 1, -0.6, -0.2), elbowL: dl(turn, -1, -0.6, -0.2), face: { ...HUSBAND_SMILE } });
  return stance({ at, turn, weight: -1, open: 0.12, lean: [0, -0.04], head: { turn: 0.2, tilt: -0.1 },
    handR: [0.52, 1.58, 0.12], handL: [-0.55, 0.42, 0.15], elbowR: dl(turn, 1, -0.4, -0.2), elbowL: dl(turn, -1, -0.2, -0.3), face: { ...HUSBAND_GRIN } });
}
/** where his hands hold the note (still 2) and the phone (still 3), in D, for the props */
export const husbandHands = (i: number) => { const p = husbandPose(i); return p ? { R: p.handR, L: p.handL, turn: p.turn } : null; };

/** the wife (still 1): lying on her belly under the bed. The card stands upright (face to camera) with its hips sunk below
 *  the floor, so only her head, shoulders and hands show at floor level, chin just above the tiles, hands flat beside her face. */
export function wifePose(i: number): Pose3 | null {
  if (i !== 1) return null;
  const f = D2(WIFE_FACE), headC = m2D(WIFE_HEAD_Y), hipsY = headC - (DIM.chin + DIM.headH / 2), turn = towards(f, camOf(1));
  const h: V3 = [f[0], hipsY, f[1] - 0.05];
  return { hips: h, turn, lean: [0, 0], head: { turn: 0, tilt: -0.04 },
    footR: { p: [h[0] + 0.25, hipsY - 1.15, h[2]], heading: turn }, footL: { p: [h[0] - 0.25, hipsY - 1.15, h[2]], heading: turn },
    handR: local([f[0], 0.08, f[1]], turn, 0.46, 0, 0.36), handL: local([f[0], 0.08, f[1]], turn, -0.46, 0, 0.36),
    elbowPoleR: dl(turn, 1, 0, -1), elbowPoleL: dl(turn, -1, 0, -1), face: { ...WIFE_PEEK } };
}

export const POSES = [
  { id: "wife", pose: wifePose, style: WIFE.style, under: true },
  { id: "husband", pose: husbandPose, style: HUSBAND.style, under: false },
];

/** face checks (stills 5 and 6): the same character three times, head turned −0.3, 0, +0.3 rad, with three of its faces */
export function faceCheck(i: number): { pose: Pose3; style: Style3 }[] {
  if (i !== 5 && i !== 6) return [];
  const C = i === 5 ? WIFE : HUSBAND, faces = i === 5 ? [WIFE.face, WIFE_PEEK, WIFE.face] : [HUSBAND_SMILE, HUSBAND.face, HUSBAND_GRIN];
  return [-0.3, 0, 0.3].map((ht, k) => { const at = D2([-0.3 + k * 0.6, 0.9]), turn = towards(at, camOf(i));
    return { style: C.style, pose: stance({ at, turn, weight: k % 2 ? -1 : 1, head: { turn: ht, tilt: 0 }, handR: [0.5, 0.35, 0.1], handL: [-0.5, 0.35, 0.1], face: { ...faces[k] } }) }; });
}

/** face test (still 7): the wife and the husband side by side in front of the bed, facing the camera, at rest */
export function faceTest(i: number): { pose: Pose3; style: Style3 }[] {
  if (i !== 7) return [];
  return [{ C: WIFE, x: -0.05, ht: 0.12, w: 1 as const }, { C: HUSBAND, x: 0.62, ht: -0.12, w: -1 as const }].map(({ C, x, ht, w }) => {
    const at = D2([x, 0.45]), turn = towards(at, camOf(7));
    return { style: C.style, pose: stance({ at, turn, weight: w, head: { turn: ht, tilt: 0.02 }, handR: [0.42, 0.4, 0.12], handL: [-0.42, 0.4, 0.12], face: { ...C.face } }) }; });
}
