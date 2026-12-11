// Characters and effect drawings for "Pip the Acorn", drawn with the skill's Canvas2D Pen (toon.ts): plum ink,
// variable-width outlines, painted crescent shading, dot eyes with no highlights, no blush.
import * as THREE from "three";
import { Pen, INK } from "./toon";
import { Expr } from "./story";
type P2 = [number, number];

// ---------------- texture pool (from the skill's cast.ts): one canvas per distinct drawing, reused across frames ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, draw: (p: Pen) => void) { const r: Req = { key: `${w}x${h}|${key}`, w, h, draw }; this.reqs.push(r); return r; }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        if (i >= 0) e = this.free.splice(i, 1)[0];
        else { const cv = document.createElement("canvas"); cv.width = r.w; cv.height = r.h; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; e = { cv, tex, w: r.w, h: r.h }; }
        const g = e.cv.getContext("2d")!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h);
        r.draw(new Pen(g)); e.tex.needsUpdate = true; this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

const rad = (d: number) => (d * Math.PI) / 180;
const ell = (cx: number, cy: number, rx: number, ry: number, n = 64): P2[] => Array.from({ length: n }, (_, i) => [cx + rx * Math.cos((i / n) * 2 * Math.PI), cy + ry * Math.sin((i / n) * 2 * Math.PI)]);
const LIGHT = rad(-130); // painted light comes from the upper left

// ---------------- Pip (500 x 500 card; body bottom at y = 455, stem top at y = 70) ----------------
export const PIP_W = 500, PIP_BOTTOM = 455, PIP_STEM = 70;
const nut = (): P2[] => { // acorn nut: wide shoulders, round belly, soft point at the bottom
  const pts: P2[] = [];
  for (let i = 0; i <= 72; i++) {
    const a = (i / 72) * 2 * Math.PI, s = Math.sin(a), c = Math.cos(a);
    const rx = 128 * (1 - 0.16 * Math.max(0, s) ** 2), ry = s > 0 ? 165 : 120;
    pts.push([250 + rx * c * (1 - 0.1 * Math.max(0, s) ** 4), 290 + ry * s]);
  }
  return pts;
};
const cap = (): P2[] => { const pts: P2[] = []; for (let i = 0; i <= 48; i++) { const a = Math.PI + (i / 48) * Math.PI; pts.push([250 + 150 * Math.cos(a), 205 + 92 * Math.sin(a)]); }
  for (let i = 0; i <= 20; i++) { const x = 400 - (i / 20) * 300; pts.push([x, 205 + 26 * Math.sin((i / 20) * Math.PI)]); } return pts; };
export const drawPip = (p: Pen, expr: Expr, arms: "none" | "up" | "wave" | "hug", blink = false, sc = 1) => {
  const g = p.g; g.save(); g.translate(250, PIP_BOTTOM); g.scale(sc, sc); g.translate(-250, -PIP_BOTTOM);
  p.ol = 11;
  // arms first (behind the body): stick limbs with ink-dot hands
  const arm = (pts: P2[]) => { p.stroke(pts, 13, INK); p.dot(pts[pts.length - 1][0], pts[pts.length - 1][1], 13); };
  if (arms === "up") { arm([[140, 300], [95, 210], [80, 130]]); arm([[360, 300], [405, 210], [420, 130]]); }
  if (arms === "wave") { arm([[138, 330], [95, 380], [92, 420]]); arm([[362, 300], [420, 235], [432, 160]]); }
  if (arms === "hug") { arm([[140, 320], [185, 380], [230, 372]]); arm([[360, 320], [315, 380], [270, 372]]); }
  const body = nut();
  p.shadedFill(body, "#cf8f4e", "#9c5f33", LIGHT, 140, 0.45, 0.85, 1.25);
  // a soft lighter belly stripe and the tip
  p.clip(body, () => { g.globalAlpha = 0.25; p.poly(ell(205, 300, 30, 95), "#f2c48d", 0); g.globalAlpha = 1; });
  p.inkRing(body, 11, rad(60), 0.5);
  // cap with scales
  const c = cap();
  p.shadedFill(c, "#8a5d36", "#5f3d22", LIGHT, 150, 0.4, 0.8, 1.2);
  p.clip(c, () => { g.strokeStyle = "rgba(40,24,14,0.55)"; g.lineWidth = 5;
    for (let r = 0; r < 4; r++) for (let k = -6; k <= 6; k++) { const x = 250 + k * 26 + (r % 2) * 13, y = 128 + r * 24; g.beginPath(); g.arc(x, y, 14, rad(20), rad(160)); g.stroke(); } });
  p.inkRing(c, 11, rad(60), 0.45);
  p.line([[252, 118], [256, 92], [268, PIP_STEM + 4]], "#5f3d22", 14);
  // face
  const ey = 292, ex = 52;
  if (expr === "sleep" || (blink && expr !== "yawn")) { p.arc(250 - ex, ey, 20, 12, 10, 170, 8); p.arc(250 + ex, ey, 20, 12, 10, 170, 8); }
  else if (expr === "yawn") { p.arc(250 - ex, ey + 4, 18, 9, 190, 350, 8); p.arc(250 + ex, ey + 4, 18, 9, 190, 350, 8); }
  else { const r = expr === "wonder" || expr === "oh" ? 16 : 14; p.dot(250 - ex, ey, r); p.dot(250 + ex, ey, r); }
  if (expr === "smile") p.arc(250, ey + 34, 30, 20, 20, 160, 8);
  if (expr === "happy") p.poly([...Array.from({ length: 13 }, (_, i): P2 => [250 + 36 * Math.cos(rad(i * 15)), ey + 34 + 30 * Math.sin(rad(i * 15))])], "#7a2f35", 8);
  if (expr === "oh") p.ell(250, ey + 50, 17, 22, "#7a2f35", 8);
  if (expr === "wonder") p.ell(250, ey + 48, 10, 12, "#7a2f35", 7);
  if (expr === "yawn") p.ell(250, ey + 52, 24, 32, "#7a2f35", 8);
  g.restore();
};

// ---------------- tree faces (800 x 400 card) ----------------
export const drawTreeFace = (p: Pen, mood: "smile" | "sleep" | "proud") => {
  p.ol = 10;
  const ey = 170;
  for (const x of [270, 530]) {
    if (mood === "sleep") p.arc(x, ey, 34, 20, 15, 165, 12);
    else { p.ell(x, ey, 26, 34, INK, 0); }
    p.arc(x, ey - (mood === "sleep" ? 46 : 64), 40, 16, 200, 340, 9); // brows
  }
  if (mood === "sleep") p.arc(400, 268, 40, 18, 20, 160, 11);
  else p.arc(400, 255, 70, 42, 20, 160, 12);
};

// ---------------- sprout (300 x 400 card; soil line at y = 390) ----------------
export const drawSprout = (p: Pen, u: number, open: number) => {
  p.ol = 7;
  const top = 390 - 300 * u;
  p.line([[150, 392], [146, (392 + top) / 2], [152, top]], "#76b74a", 16);
  if (open > 0) for (const s of [-1, 1]) {
    const L = 95 * open, ang = rad(s < 0 ? 205 : -25) + (1 - open) * s * 0.9;
    const tip: P2 = [152 + Math.cos(ang) * L, top + Math.sin(ang) * L], mid: P2 = [152 + Math.cos(ang) * L * 0.5, top + Math.sin(ang) * L * 0.5];
    const nx = -Math.sin(ang) * 26 * open, ny = Math.cos(ang) * 26 * open;
    p.poly([[152, top], [mid[0] + nx, mid[1] + ny], tip, [mid[0] - nx, mid[1] - ny]], "#8fd05a", 7);
    p.stroke([[152, top], tip], 4, "#5c9a37");
  }
};

// ---------------- root (600 x 600 card, top centre at (300, 20)) drawn up to progress u ----------------
type Br = { a: P2; b: P2; w: number; t0: number };
const ROOTS: Br[] = (() => {
  const out: Br[] = [], go = (a: P2, ang: number, len: number, w: number, d: number, t0: number, seed: number) => {
    const b: P2 = [a[0] + Math.cos(ang) * len, a[1] + Math.sin(ang) * len];
    out.push({ a, b, w, t0 });
    if (d < 4) for (const s of [-1, 1]) { const r = Math.sin(seed * 12.9898 + s * 78.233) * 43758.5453 % 1; go(b, ang + s * (0.45 + Math.abs(r) * 0.4), len * 0.68, w * 0.62, d + 1, t0 + 0.2, seed * 2 + (s > 0 ? 1 : 0)); }
  };
  go([300, 20], rad(90), 150, 20, 0, 0, 1);
  return out;
})();
export const drawRoot = (p: Pen, u: number) => {
  for (const r of ROOTS) {
    const k = Math.max(0, Math.min(1, (u - r.t0) / 0.22)); if (k <= 0) continue;
    const b: P2 = [r.a[0] + (r.b[0] - r.a[0]) * k, r.a[1] + (r.b[1] - r.a[1]) * k];
    p.ol = 4; p.line([r.a, b], "#f0dcb4", r.w);
  }
};

// ---------------- small effects ----------------
export const drawLeaf = (p: Pen, col: string) => {
  p.ol = 6;
  const pts: P2[] = [];
  for (let i = 0; i <= 24; i++) { const a = (i / 24) * 2 * Math.PI; const lobe = 1 + 0.18 * Math.cos(a * 5); pts.push([64 + 52 * Math.cos(a) * lobe, 64 + 30 * Math.sin(a) * lobe]); }
  p.poly(pts, col, 6); p.stroke([[18, 64], [112, 64]], 4, INK);
};
export const drawZ = (p: Pen) => { const g = p.g; g.font = "900 120px Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 14; g.strokeStyle = INK; g.strokeText("z", 64, 64); g.fillStyle = "#f6f0ff"; g.fillText("z", 64, 64); };
export const drawSpark = (p: Pen, k: number) => {
  const g = p.g, c = 128;
  for (let i = 0; i < 8; i++) { const a = (i / 8) * 2 * Math.PI, r0 = 30 + 40 * k, r1 = 60 + 60 * k;
    p.line([[c + Math.cos(a) * r0, c + Math.sin(a) * r0], [c + Math.cos(a) * r1, c + Math.sin(a) * r1]], "#fff3b0", 10 * (1 - k * 0.6)); }
  g.globalAlpha = 1;
};
export const drawMoon = (p: Pen) => {
  const g = p.g;
  g.fillStyle = "#fff6d6"; g.beginPath(); g.arc(256, 256, 200, 0, Math.PI * 2); g.fill();
  g.globalCompositeOperation = "destination-out"; g.beginPath(); g.arc(340, 200, 185, 0, Math.PI * 2); g.fill(); g.globalCompositeOperation = "source-over";
  p.arc(150, 250, 22, 12, 15, 165, 9, "#b89c5c"); p.arc(175, 330, 26, 14, 20, 160, 9, "#b89c5c");
};
export const drawDot = (p: Pen, col: string) => { const g = p.g, gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, col); gr.addColorStop(0.35, col); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); };
