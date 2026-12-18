// Under the bed · THE SET: one bedroom of an Indian home, late afternoon. Built once, complete; metres.
// Hero object: the tall wooden bed (a person fits in the dark gap under it). Small dense corners: the side table with the lamp,
// the window with its grill and curtains, the almirah, the wall above the bed, the floor under the bed.
import * as THREE from "three";
import { Builder } from "../../kit/builder";
import { worldMat } from "../../kit/light";
import { paintedWood, paintedMetal } from "../../kit/painted_wood";
import { ROOM, BED, bedTop, PILLOW_HERS, PILLOW_HIS, WINDOW, SIDE_TABLE, ALMIRAH, DOOR } from "./layout";
import { floorTex, sheetTex, rugTex, curtainTex, viewTex, calendarTex, clockTex, photoTex, noteTex } from "./textures";

const msh = (geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number] = [0, 0, 0], r: [number, number, number] = [0, 0, 0]) => { const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.rotation.set(...r); return m; };
const flat = (c: string, rough = 0.85) => new THREE.MeshStandardMaterial({ color: c, roughness: rough, metalness: 0 });
const tiled = (t: THREE.Texture, rx: number, ry: number) => { const q = t.clone(); q.needsUpdate = true; q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(rx, ry); return q; };

export const NOTE_1 = ["I'm leaving.", "Don't look for me."];
export const NOTE_2 = ["I'm leaving too."];
export const NOTE_1_BACK = ["Your anklet rang when you hid.", "Gone for your hot jalebis.", "Mind the spider."];

/** a folded A5 note lying on a pillow: two halves at a slight angle (the fold), handwriting up */
export const noteProp = (lines: string[], seed: number, color?: string) => { const g = new THREE.Group(), W = 0.21, H = 0.148;
  const tex = noteTex(lines, seed, { color }), m = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9, side: THREE.DoubleSide });
  const top = msh(new THREE.PlaneGeometry(W, H / 2), m), bot = msh(new THREE.PlaneGeometry(W, H / 2), m);
  const uvT = top.geometry.attributes.uv as THREE.BufferAttribute, uvB = bot.geometry.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < uvT.count; i++) { uvT.setY(i, 0.5 + uvT.getY(i) * 0.5); uvB.setY(i, uvB.getY(i) * 0.5); }
  top.position.set(0, H / 4 * Math.cos(0.32), 0); top.rotation.x = -0.32; top.position.z = -H / 4 * Math.sin(0.32);
  const pivotT = new THREE.Group(); pivotT.add(top); pivotT.position.set(0, 0, 0);
  bot.position.set(0, -H / 4, 0);
  g.add(pivotT, bot); g.userData.noInk = true; return g; };

/** a flat sheet of paper held in the hands (both sides written: the front faces the reader, the back faces out) */
export const heldNote = (front: string[], back: string[], seed: number) => { const g = new THREE.Group(), W = 0.21, H = 0.148;
  const f = msh(new THREE.PlaneGeometry(W, H), new THREE.MeshStandardMaterial({ map: noteTex(front, seed), roughness: 0.9 }));
  const b = msh(new THREE.PlaneGeometry(W, H), new THREE.MeshStandardMaterial({ map: noteTex(back.length ? back : front, seed + 9, { faint: back.length === 0 }), roughness: 0.9 }), [0, 0, -0.001], [0, Math.PI, 0]);
  g.add(f, b); g.userData.noInk = true; return g; };

export type Room = ReturnType<typeof buildRoom>;
export const buildRoom = () => {
  const root = new THREE.Group(), { x0, x1, z0, z1, H } = ROOM, W = x1 - x0, D = z1 - z0;
  const wallUp = flat("#8fcfc4", 0.9), wallLow = flat("#5aa69c", 0.85), skirt = flat("#3f6e68", 0.7), ceil = flat("#f4efe4", 0.95);
  const teak = paintedWood({ base: "#8a4f2a", metres: 0.8, width: 0.09, len: 0, nails: false, grain: 1.4, edge: 0.18, variation: 0.08, seamWidth: 0.004 });
  const teakDark = paintedWood({ base: "#5e321b", metres: 0.8, width: 0.09, len: 0, nails: false, grain: 1.2, edge: 0.14, variation: 0.06, seamWidth: 0.004 });
  const greenPaint = flat("#3f8a5e", 0.55), iron = paintedMetal("#353a44", { rough: 0.45, metal: 0.25 }), brass = paintedMetal("#d9a93e", { rough: 0.3, metal: 0.6 });

  // ---------- floor, ceiling and walls (the left wall has a hole for the window) ----------
  const floor = msh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ map: tiled(floorTex(), W / 0.8, D / 0.8), roughness: 0.38, metalness: 0.02 }), [(x0 + x1) / 2, 0, (z0 + z1) / 2], [-Math.PI / 2, 0, 0]);
  floor.receiveShadow = true; root.add(floor);
  const A = new Builder(), T = 0.12, dado = 1.0;
  A.box(W + 2 * T, T, D, ceil, (x0 + x1) / 2, H + T / 2, (z0 + z1) / 2, 0);
  // back wall (two colours: dado band below, light above) and a skirting
  A.box(W, dado, T, wallLow, (x0 + x1) / 2, dado / 2, z0 - T / 2, 0); A.box(W, H - dado, T, wallUp, (x0 + x1) / 2, dado + (H - dado) / 2, z0 - T / 2, 0);
  A.box(W, 0.03, 0.02, skirt, (x0 + x1) / 2, dado, z0 + 0.01, 0);
  // right wall with the door opening
  const dz0 = DOOR.z - DOOR.w / 2, dz1 = DOOR.z + DOOR.w / 2;
  for (const [a, b] of [[z0, dz0], [dz1, z1]] as [number, number][]) { A.box(T, dado, b - a, wallLow, x1 + T / 2, dado / 2, (a + b) / 2, 0); A.box(T, H - dado, b - a, wallUp, x1 + T / 2, dado + (H - dado) / 2, (a + b) / 2, 0); }
  A.box(T, H - DOOR.h, DOOR.w, wallUp, x1 + T / 2, DOOR.h + (H - DOOR.h) / 2, DOOR.z, 0);
  // left wall around the window
  const wz0 = WINDOW.z - WINDOW.w / 2, wz1 = WINDOW.z + WINDOW.w / 2, wy0 = WINDOW.sill, wy1 = WINDOW.sill + WINDOW.h;
  for (const [a, b] of [[z0, wz0], [wz1, z1]] as [number, number][]) { A.box(T, dado, b - a, wallLow, x0 - T / 2, dado / 2, (a + b) / 2, 0); A.box(T, H - dado, b - a, wallUp, x0 - T / 2, dado + (H - dado) / 2, (a + b) / 2, 0); }
  A.box(T, wy0, WINDOW.w, wallLow, x0 - T / 2, wy0 / 2, WINDOW.z, 0); A.box(T, H - wy1, WINDOW.w, wallUp, x0 - T / 2, wy1 + (H - wy1) / 2, WINDOW.z, 0);
  // skirting on all walls
  A.box(W, 0.09, 0.025, skirt, (x0 + x1) / 2, 0.045, z0 + 0.012, 0); A.box(0.025, 0.09, D, skirt, x0 + 0.012, 0.045, (z0 + z1) / 2, 0); A.box(0.025, 0.09, D, skirt, x1 - 0.012, 0.045, (z0 + z1) / 2, 0);
  A.box(0.02, 0.03, D, skirt, x0 + 0.01, dado, (z0 + z1) / 2, 0); A.box(0.02, 0.03, D, skirt, x1 - 0.01, dado, (z0 + z1) / 2, 0);

  // ---------- the window: green wooden frame, iron grill bars, two open shutters, a stone sill ----------
  A.box(0.16, 0.07, WINDOW.w + 0.14, greenPaint, x0 + 0.02, wy0 - 0.035, WINDOW.z, 0.01); A.box(0.16, 0.07, WINDOW.w + 0.14, greenPaint, x0 + 0.02, wy1 + 0.035, WINDOW.z, 0.01);
  for (const s of [-1, 1]) A.box(0.16, WINDOW.h + 0.14, 0.07, greenPaint, x0 + 0.02, (wy0 + wy1) / 2, WINDOW.z + s * (WINDOW.w / 2 + 0.035), 0.01);
  A.box(0.06, 0.05, WINDOW.w, greenPaint, x0 - 0.02, (wy0 + wy1) / 2 + 0.05, WINDOW.z, 0.01);   // the cross bar
  for (let k = 1; k < 9; k++) A.cyl(0.011, WINDOW.h, iron, x0 - 0.04, (wy0 + wy1) / 2, wz0 + (k / 9) * WINDOW.w, [0, 0, 0], 8);
  A.box(0.28, 0.04, WINDOW.w + 0.3, flat("#d9cdb8", 0.6), x0 + 0.08, wy0 - 0.085, WINDOW.z, 0.01);   // stone sill
  for (const s of [-1, 1]) A.at([x0 + 0.06, (wy0 + wy1) / 2, WINDOW.z + s * (WINDOW.w / 2 + 0.06)], [0, s * 1.05, 0], 1, () => {   // shutters open into the room
    A.box(0.04, WINDOW.h - 0.04, WINDOW.w / 2 - 0.02, greenPaint, 0, 0, s * (WINDOW.w / 4 - 0.01), 0.008);
    for (const y of [-0.38, 0, 0.38]) A.box(0.05, 0.3, WINDOW.w / 2 - 0.12, flat("#4f9d6e", 0.5), 0.0, y, s * (WINDOW.w / 4 - 0.01), 0.008); });
  // a potted tulsi plant and a steel tumbler on the sill
  A.cyl(0.075, 0.13, flat("#b5532f", 0.8), x0 + 0.1, wy0 - 0.0, WINDOW.z + 0.34, [0, 0, 0], 16, 0.09);
  for (let k = 0; k < 9; k++) { const a = k * 2.4; A.ball(0.045, flat("#3e8f45", 0.8), x0 + 0.1 + Math.cos(a) * 0.05, wy0 + 0.12 + (k % 3) * 0.04, WINDOW.z + 0.34 + Math.sin(a) * 0.05, [1, 0.7, 1]); }
  A.cyl(0.035, 0.11, paintedMetal("#c8ccd4", { rough: 0.18, metal: 0.8 }), x0 + 0.1, wy0 + 0.055 - 0.065, WINDOW.z - 0.36, [0, 0, 0], 16, 0.04);

  // ---------- the bed: a classic Indian palang, built so it reads as a bed from any angle ----------
  // four turned corner posts (tall at the head, waist high at the foot), a dark teak frame band, the dark gap under it,
  // a cream mattress edge, the printed sheet on top with a red piped edge, two puffy pillows, a spindle rail at the foot
  const { x0: bx0, x1: bx1, z0: bz0, z1: bz1, clear, rail, mattress } = BED, bw = bx1 - bx0, bd = bz1 - bz0, top = bedTop();
  const brassFoot = paintedMetal("#d9a93e", { rough: 0.3, metal: 0.6 });
  const post = (x: number, z: number, h: number) => { A.cyl(0.058, h, teakDark, x, h / 2, z, [0, 0, 0], 16, 0.05); A.cyl(0.07, 0.05, brassFoot, x, 0.025, z, [0, 0, 0], 16);
    for (const y of [clear * 0.3, clear * 0.7, clear + rail + mattress + 0.08]) A.ball(0.082, teakDark, x, y, z, [1, 0.62, 1]);
    A.ball(0.07, teakDark, x, h + 0.04, z); A.cyl(0.03, 0.05, teakDark, x, h + 0.1, z, [0, 0, 0], 10); A.ball(0.035, brassFoot, x, h + 0.14, z); };
  for (const x of [bx0 + 0.05, bx1 - 0.05]) { post(x, bz1 - 0.05, top + 0.3); post(x, bz0 + 0.05, clear + 1.1); }
  // the frame band all round (teak, darker than the floor), with a lighter moulding on its top edge
  A.box(bw, rail, 0.07, teak, (bx0 + bx1) / 2, clear + rail / 2, bz1 - 0.04, 0.015); A.box(0.07, rail, bd, teak, bx0 + 0.04, clear + rail / 2, (bz0 + bz1) / 2, 0.015); A.box(0.07, rail, bd, teak, bx1 - 0.04, clear + rail / 2, (bz0 + bz1) / 2, 0.015);
  const mould = paintedWood({ base: "#b0703c", metres: 0.8, width: 0.09, len: 0, nails: false, grain: 1, edge: 0.2, variation: 0.05, seamWidth: 0.004 });
  A.box(bw + 0.02, 0.025, 0.09, mould, (bx0 + bx1) / 2, clear + rail, bz1 - 0.04, 0.008); A.box(0.09, 0.025, bd, mould, bx0 + 0.04, clear + rail, (bz0 + bz1) / 2, 0.008); A.box(0.09, 0.025, bd, mould, bx1 - 0.04, clear + rail, (bz0 + bz1) / 2, 0.008);
  // foot rail: a top bar between the foot posts and seven turned spindles
  A.box(bw - 0.1, 0.06, 0.06, teakDark, (bx0 + bx1) / 2, top + 0.24, bz1 - 0.05, 0.02);
  for (let k = 1; k <= 7; k++) { const x = bx0 + 0.05 + (k / 8) * (bw - 0.1); A.cyl(0.018, top + 0.22 - (clear + rail), teak, x, (top + 0.22 + clear + rail) / 2, bz1 - 0.05, [0, 0, 0], 10); A.ball(0.03, teak, x, (top + 0.22 + clear + rail) / 2, bz1 - 0.05, [1, 1.6, 1]); }
  // head board: tall panel with a crest and three inset panels
  A.box(bw - 0.1, 0.95, 0.07, teak, (bx0 + bx1) / 2, clear + 0.62, bz0 + 0.04, 0.02); A.cyl(bw / 2 - 0.05, 0.07, teak, (bx0 + bx1) / 2, clear + 1.08, bz0 + 0.04, [Math.PI / 2, 0, 0], 40);
  for (const k of [-1, 0, 1]) A.box(0.4, 0.45, 0.02, teakDark, (bx0 + bx1) / 2 + k * 0.48, clear + 0.72, bz0 + 0.08, 0.01);
  root.add(A.done());

  const S = new Builder();
  const sheetT = sheetTex(), sheetM = (rx: number, ry: number) => new THREE.MeshStandardMaterial({ map: tiled(sheetT, rx, ry), roughness: 0.95 }), mattressM = flat("#f1e6cf", 0.95);
  const sheet = sheetM(bw / 0.42, bd / 0.42), sheetSide = sheetM(bd / 0.42, 0.1 / 0.42), sheetFoot = sheetM(bw / 0.42, 0.1 / 0.42), piping = flat("#c8343c", 0.7);
  // the mattress: a cream block whose thick edge shows between the sheet and the frame
  S.box(bw - 0.08, mattress, bd - 0.12, mattressM, (bx0 + bx1) / 2, clear + rail + mattress / 2, (bz0 + bz1) / 2, 0.05);
  // the sheet: over the top, tucked a little way down the mattress sides (the cream edge and the teak band stay visible)
  S.box(bw - 0.05, 0.025, bd - 0.1, sheet, (bx0 + bx1) / 2, top + 0.005, (bz0 + bz1) / 2, 0.012);
  S.box(0.012, 0.1, bd - 0.12, sheetSide, bx0 + 0.018, top - 0.045, (bz0 + bz1) / 2, 0); S.box(0.012, 0.1, bd - 0.12, sheetSide, bx1 - 0.018, top - 0.045, (bz0 + bz1) / 2, 0);
  S.box(bw - 0.06, 0.1, 0.012, sheetFoot, (bx0 + bx1) / 2, top - 0.045, bz1 - 0.065, 0);
  for (const x of [bx0 + 0.018, bx1 - 0.018]) S.box(0.02, 0.018, bd - 0.12, piping, x, top - 0.095, (bz0 + bz1) / 2, 0.006);
  S.box(bw - 0.06, 0.018, 0.02, piping, (bx0 + bx1) / 2, top - 0.095, bz1 - 0.065, 0.006);
  // the dark underside: slats under the mattress and a plank closing the gap under the headboard
  S.box(bw - 0.08, 0.025, bd - 0.12, flat("#3a2416", 0.9), (bx0 + bx1) / 2, clear + 0.012, (bz0 + bz1) / 2, 0);
  S.box(bw - 0.1, clear, 0.03, flat("#3a2416", 0.9), (bx0 + bx1) / 2, clear / 2, bz0 + 0.05, 0);
  // a thick folded quilt at the foot (indigo with a red edge)
  S.box(bw - 0.16, 0.09, 0.42, flat("#2f4f9c", 0.95), (bx0 + bx1) / 2, top + 0.06, bz1 - 0.45, 0.04); S.box(bw - 0.15, 0.025, 0.43, flat("#c8343c", 0.9), (bx0 + bx1) / 2, top + 0.025, bz1 - 0.45, 0.01);
  // two puffy pillows: hers white with a pink piped edge, his sky blue with a navy edge
  const pill = flat("#fdf8ee", 0.95), pillHis = flat("#9dbfe9", 0.95);
  for (const [P, m, e] of [[PILLOW_HERS, pill, flat("#e0457b", 0.7)], [PILLOW_HIS, pillHis, flat("#27409a", 0.7)]] as const) {
    S.box(0.6, 0.15, 0.38, m, P.x, top + 0.085, P.z, 0.07); S.box(0.62, 0.02, 0.4, e, P.x, top + 0.085, P.z, 0.01); }
  // ---------- under the bed: a steel trunk on the far side, a shoe box, dust balls ----------
  S.box(0.75, 0.32, 0.5, paintedMetal("#4c6a96", { rough: 0.4, metal: 0.3 }), bx1 - 0.48, 0.16, bz0 + 0.55, 0.02);
  S.box(0.78, 0.04, 0.52, paintedMetal("#3a5480", { rough: 0.4, metal: 0.3 }), bx1 - 0.48, 0.33, bz0 + 0.55, 0.01);
  S.box(0.34, 0.14, 0.22, flat("#e0a64a", 0.8), bx1 - 0.3, 0.07, bz0 + 1.25, 0.01);
  for (const [x, z, r] of [[bx0 + 0.3, bz0 + 0.4, 0.035], [bx0 + 1.1, bz1 - 0.35, 0.03], [bx0 + 0.15, bz1 - 0.7, 0.025], [bx0 + 0.75, bz0 + 1.05, 0.03]]) S.ball(r, flat("#b4ada4", 1), x, r * 0.7, z, [1.3, 0.7, 1]);

  // ---------- side table (right of the bed) with the lamp, a steel glass, his scooter keys ----------
  const st = SIDE_TABLE;
  S.box(st.w, 0.04, st.d, teak, st.x, st.h, st.z, 0.01); S.box(st.w - 0.04, 0.16, st.d - 0.04, teak, st.x, st.h - 0.11, st.z, 0.01);
  S.box(0.12, 0.05, 0.01, brass, st.x, st.h - 0.11, st.z + st.d / 2 - 0.01, 0.005);
  for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) S.cyl(0.02, st.h - 0.02, teakDark, st.x + dx * (st.w / 2 - 0.04), (st.h - 0.02) / 2, st.z + dz * (st.d / 2 - 0.04), [0, 0, 0], 10);
  S.cyl(0.07, 0.03, brass, st.x - 0.1, st.h + 0.035, st.z - 0.05, [0, 0, 0], 20); S.cyl(0.018, 0.3, brass, st.x - 0.1, st.h + 0.2, st.z - 0.05, [0, 0, 0], 10);
  S.cyl(0.032, 0.1, paintedMetal("#c8ccd4", { rough: 0.15, metal: 0.85 }), st.x + 0.13, st.h + 0.07, st.z + 0.08, [0, 0, 0], 16, 0.037);
  // keys: a ring, two keys and a red tag
  S.put(new THREE.TorusGeometry(0.018, 0.003, 6, 18), brass, [st.x + 0.04, st.h + 0.024, st.z + 0.12], [Math.PI / 2, 0, 0]);
  S.box(0.055, 0.004, 0.014, paintedMetal("#bfc4cc", { metal: 0.8, rough: 0.25 }), st.x + 0.08, st.h + 0.024, st.z + 0.13, 0.001, [0, 0.4, 0]);
  S.box(0.05, 0.004, 0.012, brass, st.x + 0.07, st.h + 0.024, st.z + 0.1, 0.001, [0, -0.5, 0]);
  S.box(0.045, 0.006, 0.03, flat("#d63a3a", 0.6), st.x + 0.0, st.h + 0.025, st.z + 0.15, 0.003, [0, 0.3, 0]);

  // ---------- almirah (steel cupboard) with a mirror door, a suitcase on top ----------
  const al = ALMIRAH, steel = paintedMetal("#7fa597", { rough: 0.35, metal: 0.25 });
  S.box(al.w, al.h, al.d, steel, al.x, al.h / 2 + 0.04, al.z, 0.02); S.box(al.w - 0.02, 0.04, al.d - 0.02, paintedMetal("#5b7a6f"), al.x, 0.02, al.z, 0.005);
  S.box(0.006, al.h - 0.1, 0.01, paintedMetal("#4b6a5f"), al.x, al.h / 2 + 0.04, al.z + al.d / 2 + 0.003, 0);
  S.box(0.3, 1.1, 0.008, paintedMetal("#cfe4ee", { rough: 0.05, metal: 0.9 }), al.x - 0.2, al.h / 2 + 0.15, al.z + al.d / 2 + 0.005, 0.004);
  S.box(0.02, 0.18, 0.03, brass, al.x + 0.06, al.h / 2 + 0.05, al.z + al.d / 2 + 0.02, 0.008);
  S.box(0.62, 0.22, 0.42, flat("#a63a2e", 0.6), al.x, al.h + 0.15, al.z, 0.04);

  // ---------- ceiling fan above the bed (the blades turn: see `fan`) ----------
  S.cyl(0.015, 0.45, flat("#e9e4da", 0.5), (bx0 + bx1) / 2, H - 0.22, -0.8, [0, 0, 0], 8); S.cyl(0.11, 0.12, flat("#e9e4da", 0.4), (bx0 + bx1) / 2, H - 0.5, -0.8, [0, 0, 0], 24);
  // ---------- the door frame (the door stands half open towards the corridor) ----------
  for (const s of [-1, 1]) S.box(0.14, DOOR.h + 0.08, 0.08, teak, x1 - 0.03, (DOOR.h + 0.08) / 2, DOOR.z + s * (DOOR.w / 2 + 0.04), 0.01);
  S.box(0.14, 0.08, DOOR.w + 0.16, teak, x1 - 0.03, DOOR.h + 0.04, DOOR.z, 0.01);
  S.at([x1, 0, DOOR.z - DOOR.w / 2], [0, -1.15, 0], 1, () => { S.box(0.045, DOOR.h - 0.02, DOOR.w - 0.03, teak, 0, DOOR.h / 2, DOOR.w / 2, 0.01);
    for (const y of [0.55, 1.45]) S.box(0.06, 0.6, DOOR.w - 0.25, teakDark, 0, y, DOOR.w / 2, 0.01); S.ball(0.025, brass, -0.05, 1.0, DOOR.w - 0.1); });
  S.box(0.08, 0.12, 0.02, flat("#f4f1ea", 0.5), x1 - 0.012, 1.25, DOOR.z - DOOR.w / 2 - 0.25, 0.004, [0, Math.PI / 2, 0]);   // switchboard
  root.add(S.done());
  // the hollow under the bed is dim: a dark see-through volume (the bed blocks the room's light; the fill light alone would leave it bright)
  const hollow = msh(new THREE.BoxGeometry(bw - 0.04, clear - 0.005, bd - 0.22), new THREE.MeshBasicMaterial({ color: "#24160f", transparent: true, opacity: 0.42, depthWrite: false }),
    [(bx0 + bx1) / 2, clear / 2, (bz0 + bz1) / 2 - 0.05]); hollow.userData.noInk = true; hollow.renderOrder = 1; root.add(hollow);

  // ---------- flat painted things on walls and floor ----------
  const pic = (tex: THREE.Texture, w: number, h: number, p: [number, number, number], r: [number, number, number], frame?: string) => {
    const g = new THREE.Group(); g.position.set(...p); g.rotation.set(...r);
    const face = msh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 }), [0, 0, 0.012]); g.add(face);
    if (frame) { const F = new Builder(), fm = flat(frame, 0.45); F.box(w + 0.06, 0.035, 0.025, fm, 0, h / 2 + 0.017, 0, 0.005); F.box(w + 0.06, 0.035, 0.025, fm, 0, -h / 2 - 0.017, 0, 0.005);
      F.box(0.035, h, 0.025, fm, -w / 2 - 0.017, 0, 0, 0.005); F.box(0.035, h, 0.025, fm, w / 2 + 0.017, 0, 0, 0.005); g.add(F.done()); }
    root.add(g); return g; };
  pic(photoTex(), 0.56, 0.42, [(bx0 + bx1) / 2, 2.15, z0 + 0.01], [0, 0, 0], "#d9a93e");
  pic(calendarTex(), 0.34, 0.51, [x0 + 0.01, 1.75, -1.45], [0, Math.PI / 2, 0]);
  const clock = pic(clockTex(), 0.32, 0.32, [1.9, 2.25, z0 + 0.01], [0, 0, 0]); clock.children[0].scale.setScalar(1);
  const rug = msh(new THREE.PlaneGeometry(1.1, 1.65), new THREE.MeshStandardMaterial({ map: rugTex(), roughness: 0.98 }), [1.6, 0.004, -0.2], [-Math.PI / 2, 0, 0.08]); rug.receiveShadow = true; root.add(rug);
  // the view out of the window: a painted backdrop 3 m outside, lit by itself
  const view = msh(new THREE.PlaneGeometry(4.2, 4.2), new THREE.MeshBasicMaterial({ map: viewTex(), toneMapped: false }), [x0 - 2.4, 1.7, WINDOW.z], [0, Math.PI / 2, 0]); view.userData.noInk = true; root.add(view);

  // ---------- slippers: hers (pink) by the bed, his (brown) on the rug ----------
  const slipper = (col: string, strap: string, p: [number, number, number], ry: number) => { const B = new Builder();
    B.box(0.1, 0.022, 0.25, flat(col, 0.7), 0, 0.011, 0, 0.01); B.box(0.105, 0.035, 0.03, flat(strap, 0.6), 0, 0.03, 0.05, 0.012, [0.2, 0, 0]);
    const g = B.done(); g.position.set(...p); g.rotation.y = ry; root.add(g); return g; };
  const slippers = [slipper("#f48fb1", "#e0457b", [-0.82, 0, 0.18], 0.3), slipper("#f48fb1", "#e0457b", [-0.68, 0, 0.24], 0.12), slipper("#8a5a3a", "#5a3520", [1.45, 0.005, 0.15], -0.2), slipper("#8a5a3a", "#5a3520", [1.62, 0.005, 0.2], -0.4)];

  // ---------- curtains (sway with the breeze), lamp shade (glows), fan blades (turn) ----------
  const cmat = new THREE.MeshStandardMaterial({ map: curtainTex(), roughness: 0.95, side: THREE.DoubleSide });
  const curtains = [-1, 1].map((s) => { const geo = new THREE.PlaneGeometry(0.42, 1.75, 24, 1), p = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) p.setZ(i, 0.035 * Math.sin(p.getX(i) * 38));
    geo.computeVertexNormals(); const m = msh(geo, cmat); m.castShadow = true; const g = new THREE.Group(); m.position.y = -0.875; g.add(m);
    g.position.set(x0 + 0.13, wy1 + 0.2, WINDOW.z + s * (WINDOW.w / 2 + 0.28)); g.rotation.y = Math.PI / 2; root.add(g); return g; });
  A.cyl(0.012, WINDOW.w + 1.0, brass, x0 + 0.13, wy1 + 0.21, WINDOW.z, [Math.PI / 2, 0, 0], 8); root.add(A.done());
  const shadeM = new THREE.MeshStandardMaterial({ color: "#fff1d0", emissive: new THREE.Color("#ffc46a"), emissiveIntensity: 0.9, roughness: 0.9, side: THREE.DoubleSide });
  const shade = msh(new THREE.CylinderGeometry(0.1, 0.16, 0.2, 28, 1, true), shadeM, [st.x - 0.1, st.h + 0.4, st.z - 0.05]); root.add(shade);
  const lampLight = new THREE.PointLight("#ffb862", 1.6, 3.5, 2); lampLight.position.set(st.x - 0.1, st.h + 0.36, st.z - 0.05); root.add(lampLight);
  const fan = new THREE.Group(); fan.position.set((bx0 + bx1) / 2, H - 0.55, -0.8); const bm = flat("#e9e4da", 0.5);
  for (let k = 0; k < 3; k++) { const b = msh(new THREE.BoxGeometry(0.62, 0.01, 0.11), bm, [0.38 * Math.cos(k * 2.094), 0, 0.38 * Math.sin(k * 2.094)], [0, -k * 2.094, 0.06]); fan.add(b); } root.add(fan);

  root.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && !m.userData.isInk) m.receiveShadow = true; });
  return { root, curtains, fan, lampLight, shade, slippers,
    /** living things, a pure function of the frame: the fan turns, the curtains breathe with the breeze */
    update: (F: number) => { fan.rotation.y = F * 0.22; curtains.forEach((c, i) => { c.rotation.x = 0.04 * Math.sin(F * 0.07 + i * 1.7); c.rotation.z = 0.025 * Math.sin(F * 0.05 + i); }); } };
};
