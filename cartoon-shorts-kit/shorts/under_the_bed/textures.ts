// Under the bed · painted canvas textures: floor tiles, bedsheet print, rug, curtains, the view out of the window,
// the handwritten notes, the calendar, the clock and the wedding photo. Clean shapes and flat colour, no photo noise.
import * as THREE from "three";

const rnd = (s: number) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
export const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void, repeat = false) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d")!; draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };

/** floor: cream and terracotta mosaic tiles (40 cm) with chips and grout lines; one repeat = 2 x 2 tiles */
export const floorTex = () => canvasTex(512, 512, (g, W) => { const r = rnd(7), T = W / 2;
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
    const dark = (i + j) % 2 === 1; g.fillStyle = dark ? "#c8714c" : "#efdcbc"; g.fillRect(i * T, j * T, T, T);
    for (let k = 0; k < 140; k++) { const s = 2 + r() * 5; g.fillStyle = dark ? ["#b25d3c", "#d9865e", "#a9533a"][k % 3] : ["#e2c9a1", "#f6e8cf", "#d6b993", "#c9a07c"][k % 4];
      g.fillRect(i * T + r() * (T - s), j * T + r() * (T - s), s, s * (0.6 + r() * 0.8)); } }
  g.strokeStyle = "#8e6a52"; g.lineWidth = 5; for (let k = 0; k <= 2; k++) { g.beginPath(); g.moveTo(k * T, 0); g.lineTo(k * T, W); g.stroke(); g.beginPath(); g.moveTo(0, k * T); g.lineTo(W, k * T); g.stroke(); }
}, true);

/** bedsheet: a hand block print, white ground with red and mustard flowers and a border band (one repeat ~ 0.5 m) */
export const sheetTex = () => canvasTex(512, 512, (g, W) => { g.fillStyle = "#fbf3e4"; g.fillRect(0, 0, W, W);
  const flower = (x: number, y: number, R: number, c1: string, c2: string) => { g.fillStyle = c1;
    for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2; g.beginPath(); g.ellipse(x + Math.cos(a) * R * 0.55, y + Math.sin(a) * R * 0.55, R * 0.42, R * 0.26, a, 0, 7); g.fill(); }
    g.fillStyle = c2; g.beginPath(); g.arc(x, y, R * 0.28, 0, 7); g.fill(); };
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const x = (i + 0.5 + (j % 2) * 0.5) * (W / 4), y = (j + 0.5) * (W / 4);
    flower(x % W, y, 34, (i + j) % 2 ? "#d8343f" : "#e9a521", "#2d5aa8"); flower((x + W / 8) % W, y + W / 8, 12, "#2f8f6b", "#d8343f"); }
}, true);

/** rug: deep red with a navy and mustard border and a central medallion */
export const rugTex = () => canvasTex(512, 768, (g, W, H) => { g.fillStyle = "#a8282f"; g.fillRect(0, 0, W, H);
  g.fillStyle = "#1f3a6e"; g.fillRect(18, 18, W - 36, H - 36); g.fillStyle = "#b8303a"; g.fillRect(52, 52, W - 104, H - 104);
  g.strokeStyle = "#f0b93a"; g.lineWidth = 8; g.strokeRect(36, 36, W - 72, H - 72);
  g.fillStyle = "#f0b93a"; for (let k = 0; k < 14; k++) { const y = 60 + k * ((H - 120) / 13); for (const x of [36, W - 36]) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); } }
  g.save(); g.translate(W / 2, H / 2); for (let k = 0; k < 8; k++) { g.rotate(Math.PI / 4); g.fillStyle = k % 2 ? "#f0b93a" : "#1f3a6e"; g.beginPath(); g.ellipse(0, 70, 26, 70, 0, 0, 7); g.fill(); }
  g.fillStyle = "#f7e6c4"; g.beginPath(); g.arc(0, 0, 34, 0, 7); g.fill(); g.restore(); });

/** curtains: mustard cotton with thin white stripes */
export const curtainTex = () => canvasTex(256, 256, (g, W) => { g.fillStyle = "#e9b23a"; g.fillRect(0, 0, W, W);
  g.fillStyle = "#f8e7bd"; for (let x = 0; x < W; x += 32) g.fillRect(x + 12, 0, 5, W); g.fillStyle = "#c98f22"; for (let x = 0; x < W; x += 32) g.fillRect(x + 22, 0, 2, W); }, true);

/** the view out of the window: late afternoon sky, the neighbours' flat roofs with a water tank, a coconut palm and wires */
export const viewTex = () => canvasTex(1024, 1024, (g, W, H) => {
  const sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, "#5f9fe0"); sky.addColorStop(0.5, "#a9cdee"); sky.addColorStop(0.78, "#ffe0b0"); sky.addColorStop(1, "#ffcf96");
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  g.fillStyle = "rgba(255,255,255,0.85)"; for (const [x, y, s] of [[200, 210, 1], [690, 140, 0.8], [520, 330, 0.6]]) { g.beginPath(); for (const [dx, dy, r] of [[0, 0, 60], [55, -20, 50], [105, 5, 45], [-50, 10, 40]]) g.arc(x + dx * s, y + dy * s, r * s, 0, 7); g.fill(); }
  // far roofs
  g.fillStyle = "#e7b7a0"; g.fillRect(0, 640, 380, 400); g.fillStyle = "#c9d6c2"; g.fillRect(360, 600, 300, 440); g.fillStyle = "#f2d6a2"; g.fillRect(640, 680, 400, 360);
  g.fillStyle = "#b98670"; g.fillRect(0, 630, 380, 18); g.fillStyle = "#9fb19a"; g.fillRect(360, 590, 300, 18); g.fillStyle = "#cfae78"; g.fillRect(640, 670, 400, 18);
  // windows on them
  g.fillStyle = "#4d6a8c"; for (const [x, y] of [[60, 720], [200, 720], [420, 690], [540, 690], [720, 760], [880, 760]]) { g.fillRect(x, y, 70, 90); }
  // black water tank on a roof
  g.fillStyle = "#2c2f36"; g.fillRect(470, 500, 120, 100); g.beginPath(); g.ellipse(530, 500, 60, 14, 0, 0, 7); g.fill();
  // coconut palm
  g.strokeStyle = "#7a5a3a"; g.lineWidth = 22; g.beginPath(); g.moveTo(850, 1024); g.quadraticCurveTo(820, 700, 860, 380); g.stroke();
  g.fillStyle = "#3e8a3e"; for (let k = 0; k < 8; k++) { g.save(); g.translate(860, 380); g.rotate(-1.4 + k * 0.42); g.beginPath(); g.ellipse(110, 0, 120, 22, 0.25, 0, 7); g.fill(); g.restore(); }
  // electric wires
  g.strokeStyle = "#2c2a2e"; g.lineWidth = 3; for (const y of [300, 330]) { g.beginPath(); g.moveTo(0, y); g.quadraticCurveTo(W / 2, y + 70, W, y - 10); g.stroke(); }
});

/** handwriting: each letter a little rotated and shifted (a fixed seed), blue ballpoint ink on lined paper */
const hand = (g: CanvasRenderingContext2D, text: string, x: number, y: number, size: number, seed: number, color = "#1f3c9c") => { const r = rnd(seed); g.fillStyle = color;
  g.font = `italic 600 ${size}px "DejaVu Serif", "Liberation Serif", serif`; let cx = x;
  for (const ch of text) { g.save(); g.translate(cx, y + (r() - 0.5) * size * 0.08); g.rotate((r() - 0.5) * 0.12 - 0.06); g.fillText(ch, 0, 0); g.restore(); cx += g.measureText(ch).width * (0.94 + r() * 0.08); } };
const paper = (g: CanvasRenderingContext2D, W: number, H: number) => { g.fillStyle = "#fdfbf4"; g.fillRect(0, 0, W, H);
  g.strokeStyle = "#a9c4e8"; g.lineWidth = 3; for (let y = 120; y < H; y += 96) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  g.strokeStyle = "#e7a0a0"; g.beginPath(); g.moveTo(80, 0); g.lineTo(80, H); g.stroke(); };
/** a note (A5 sheet, 1024 x 724): lines of handwriting; `faint` = the writing seen through the back of the sheet */
export const noteTex = (lines: string[], seed: number, o: { color?: string; faint?: boolean } = {}) => canvasTex(1024, 724, (g, W, H) => { paper(g, W, H);
  if (o.faint) { g.save(); g.globalAlpha = 0.16; g.translate(W, 0); g.scale(-1, 1); lines.forEach((l, i) => hand(g, l, 120, 205 + i * 96, 74, seed, o.color)); g.restore(); return; }
  lines.forEach((l, i) => hand(g, l, 120, 205 + i * 96, 74, seed + i, o.color)); });

/** the calendar on the wall: a big month name in bold English, the days grid, a temple picture on top */
export const calendarTex = () => canvasTex(512, 768, (g, W, H) => { g.fillStyle = "#fff8ec"; g.fillRect(0, 0, W, H);
  const sk = g.createLinearGradient(0, 0, 0, 330); sk.addColorStop(0, "#ff9a3c"); sk.addColorStop(1, "#ffd36e"); g.fillStyle = sk; g.fillRect(0, 0, W, 330);
  g.fillStyle = "#c8452a"; g.beginPath(); g.moveTo(150, 300); g.lineTo(256, 90); g.lineTo(362, 300); g.fill(); g.fillStyle = "#f6f0e0"; g.fillRect(200, 220, 112, 80);
  g.fillStyle = "#c8202a"; g.font = "900 78px Arial Black, Arial, sans-serif"; g.textAlign = "center"; g.fillText("DECEMBER", W / 2, 410);
  g.fillStyle = "#333"; g.font = "700 36px Arial, sans-serif"; for (let d = 1; d <= 31; d++) { const i = (d + 1) % 7, j = Math.floor((d + 1) / 7); g.fillStyle = i === 0 ? "#c8202a" : "#333"; g.fillText(String(d), 50 + i * 69, 470 + j * 58); } });

/** wall clock face: white dial, numbers, hands at 5:20 */
export const clockTex = () => canvasTex(512, 512, (g, W) => { const c = W / 2; g.fillStyle = "#fffaf0"; g.beginPath(); g.arc(c, c, 250, 0, 7); g.fill();
  g.fillStyle = "#222"; g.font = "700 56px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  for (let k = 1; k <= 12; k++) { const a = (k / 12) * Math.PI * 2; g.fillText(String(k), c + Math.sin(a) * 190, c - Math.cos(a) * 190); }
  g.lineCap = "round"; g.strokeStyle = "#222"; g.lineWidth = 18; const ah = ((5 + 20 / 60) / 12) * Math.PI * 2; g.beginPath(); g.moveTo(c, c); g.lineTo(c + Math.sin(ah) * 110, c - Math.cos(ah) * 110); g.stroke();
  g.lineWidth = 12; const am = (20 / 60) * Math.PI * 2; g.beginPath(); g.moveTo(c, c); g.lineTo(c + Math.sin(am) * 165, c - Math.cos(am) * 165); g.stroke();
  g.fillStyle = "#d32f2f"; g.beginPath(); g.arc(c, c, 16, 0, 7); g.fill(); });

/** the framed wedding photo above the bed, drawn in the show's own flat style: two round heads, a garland, a red backdrop */
export const photoTex = () => canvasTex(512, 384, (g, W, H) => { g.fillStyle = "#b8233a"; g.fillRect(0, 0, W, H); g.fillStyle = "#e9a521"; for (let x = 20; x < W; x += 40) { g.beginPath(); g.arc(x, 24, 12, 0, 7); g.fill(); }
  for (const [x, hair, cloth] of [[180, "#241512", "#e8e0d0"], [330, "#241512", "#e0457b"]] as const) { g.fillStyle = cloth; g.beginPath(); g.ellipse(x, 330, 90, 120, 0, 0, 7); g.fill();
    g.fillStyle = "#f6d6b4"; g.beginPath(); g.arc(x, 170, 62, 0, 7); g.fill(); g.fillStyle = hair; g.beginPath(); g.arc(x, 150, 64, Math.PI, 0); g.fill();
    g.fillStyle = "#2a1a1a"; for (const s of [-1, 1]) { g.beginPath(); g.arc(x + s * 22, 178, 6, 0, 7); g.fill(); } g.strokeStyle = "#2a1a1a"; g.lineWidth = 5; g.beginPath(); g.arc(x, 196, 18, 0.2, Math.PI - 0.2); g.stroke(); }
  g.fillStyle = "#f4f0e4"; for (let k = 0; k < 16; k++) { const t = k / 15; g.beginPath(); g.arc(150 + t * 210, 250 + Math.sin(t * Math.PI) * 60, 12, 0, 7); g.fill(); } });
