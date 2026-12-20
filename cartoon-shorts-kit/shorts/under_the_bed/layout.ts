// Under the bed · LAYOUT: where things are and when, as plain numbers (no three.js). Metres; x = to the right of the room,
// y = up from the floor, z = towards the front of the room (the camera side). The bed's head is against the back wall.
// Characters work in D (head width): 1 D = D_SCALE m. A standing character is ~3.3 D = 1.65 m.
export const FPS = 30, WIDTH = 1080, HEIGHT = 1920;
export const D_SCALE = 0.5;
export const m2D = (m: number) => m / D_SCALE;

/** the room: walls at x0/x1 (left/right), back wall at z0, ceiling at H. No front wall: cameras never look at the front. */
export const ROOM = { x0: -2.2, x1: 2.8, z0: -1.9, z1: 2.8, H: 3.0 };
/** the bed: a tall old wooden bed (palang) so a person fits under it. Gap under the side rail = clear. */
export const BED = { x0: -0.6, x1: 1.0, z0: -1.85, z1: 0.2, clear: 0.62, rail: 0.13, mattress: 0.2 };
export const bedTop = () => BED.clear + BED.rail + BED.mattress;   // top of the mattress
export const PILLOW_HERS = { x: -0.17, z: -1.5 }, PILLOW_HIS = { x: 0.57, z: -1.5 };
/** window in the left wall: centre z, sill height, width, height */
export const WINDOW = { z: -0.55, sill: 0.95, w: 1.15, h: 1.3 };
export const SIDE_TABLE = { x: 1.38, z: -1.62, w: 0.5, d: 0.42, h: 0.62 };
export const ALMIRAH = { x: 2.32, z: -1.58, w: 0.86, d: 0.55, h: 1.95 };
export const DOOR = { z: 0.9, w: 0.95, h: 2.15 };

/** sun direction (towards the sun): low late-afternoon sun outside the left window */
export const SUN: [number, number, number] = [-0.88, 0.36, 0.3];

export type Shot = { pos: [number, number, number]; target: [number, number, number]; fov: number; roll: number };

/** the five set stills (one frame each) for the look check, before anything moves */
export const STILLS = [
  // 0-4 match the Blender room's cameras (Blender (x, y, z) = kit (x, -z, y)); the kit renders only the people for them
  // 0 · shot 1 (hook): the folded goodbye note on his pillow, from above the bed
  { id: "note_on_pillow", cam: { pos: [1.12, 1.48, -0.6], target: [0.55, 0.98, -1.42], fov: 50, roll: 0 } as Shot },
  // 1 · shot 1b: her face peeking out of the dark gap under the foot of the bed, camera on the floor
  { id: "her_peek", cam: { pos: [0.5, 0.52, 1.45], target: [0.2, 0.5, 0.0], fov: 56, roll: 0 } as Shot },
  // 2 · shot 4: he reads the note
  { id: "he_reads", cam: { pos: [1.12, 1.46, 0.38], target: [1.45, 1.38, -0.72], fov: 46, roll: 0 } as Shot },
  // 3 · shot 6: he grins into the phone
  { id: "phone_call", cam: { pos: [0.35, 1.5, 0.05], target: [1.48, 1.42, -0.7], fov: 44, roll: 0 } as Shot },
  // 4 · shot 11: next morning, two big feet out from under the bed
  { id: "his_feet", cam: { pos: [0.75, 1.05, 1.75], target: [0.2, 0.5, -0.3], fov: 56, roll: 0 } as Shot },
  // 5 · 6 · face checks (not for the video): each character three times, head turned left, straight, right
  { id: "face_check_wife", cam: { pos: [0.3, 1.15, 4.9], target: [0.3, 1.05, 0.9], fov: 46, roll: 0 } as Shot },
  { id: "face_check_husband", cam: { pos: [0.3, 1.25, 4.9], target: [0.3, 1.15, 0.9], fov: 46, roll: 0 } as Shot },
  // 7 · face test in the Blender room: the two of them side by side in front of the bed, at head height
  { id: "face_test", cam: { pos: [0.3, 1.42, 2.3], target: [0.3, 1.32, 0.75], fov: 30, roll: 0 } as Shot },
];
export const FRAMES = STILLS.length;
export const shotCam = (F: number): Shot => STILLS[Math.max(0, Math.min(STILLS.length - 1, Math.round(F)))].cam;

/** where the husband stands for stills 2 and 3 (m), beside the bed on its right */
export const HUSBAND_AT: [number, number] = [1.45, -0.72];
/** where her face comes out from under the foot of the bed (m, x/z). Her body lies under the bed: only the head, the
 *  shoulders and the hands are above the floor (the rest of the card sits below the floor plane, out of sight). */
export const WIFE_FACE: [number, number] = [0.12, 0.08];
/** height of her head's centre above the floor (m): chin almost on the floor, under the foot rail */
export const WIFE_HEAD_Y = 0.3;
