// The meadow as one three.js scene, in the skill's look: painted textures, two-tone world shading (shade.ts), sky by
// elevation stops, fog = horizon colour, camera-relative sun frozen per shot, lit character cards (cardshade.ts).
// A ground slab whose front face is a soil cutaway lets the camera see Pip asleep underground.
// update(id, f, cam, scene) poses everything for shot `id` at frame f (a pure function of id + f).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { ctex, rep, rng, grassHD, cloudHD } from "./paint";
import { LIGHTS, LOOK, LightKey } from "./lights";
import { TONE, CHAR, twoTone, untone } from "./shade";
import { cardShade, CARD_K } from "./cardshade";
import { NOINK } from "./ink";
import { Pool, Req, drawPip, drawTreeFace, drawSprout, drawRoot, drawLeaf, drawZ, drawSpark, drawMoon, drawDot, PIP_W, PIP_BOTTOM, PIP_STEM } from "./chars";
import { FPS, SHOTS, CUT_Z, MOTHER, SAPLING, HOME, TWIG, W, VO, camAt, pip, growth, rootGrowth, autumn, seg, smooth, V3 } from "./story";

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const lam = (p: THREE.MeshLambertMaterialParameters, lift = 1) => twoTone(new THREE.MeshLambertMaterial(p), lift);

// ---------------- painted textures ----------------
const soilTex = () => ctex("soilFace", 2048, 1024, (g, r) => {
  const W2 = 2048, H2 = 1024;
  const gr = g.createLinearGradient(0, 0, 0, H2);
  gr.addColorStop(0, "#7b4f31"); gr.addColorStop(0.08, "#8a5a37"); gr.addColorStop(0.5, "#74482c"); gr.addColorStop(1, "#5b3822");
  g.fillStyle = gr; g.fillRect(0, 0, W2, H2);
  for (let i = 0; i < 60; i++) { // soft strata blotches
    const x = r() * W2, y = 120 + r() * (H2 - 140), rx = 80 + r() * 260, ry = 14 + r() * 30;
    g.fillStyle = r() > 0.5 ? "rgba(150,104,66,0.22)" : "rgba(60,36,22,0.2)"; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }
  for (let i = 0; i < 140; i++) { // pebbles with ink rims
    const x = r() * W2, y = 140 + r() * (H2 - 160), rx = 8 + r() * 22, ry = rx * (0.55 + r() * 0.3), c = ["#a08a74", "#b59c80", "#8d7a69", "#c4ad90"][i % 4];
    g.fillStyle = c; g.strokeStyle = "rgba(36,23,38,0.85)"; g.lineWidth = 4; g.beginPath(); g.ellipse(x, y, rx, ry, r() * 3, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = "rgba(255,255,255,0.25)"; g.beginPath(); g.ellipse(x - rx * 0.3, y - ry * 0.3, rx * 0.35, ry * 0.25, 0, 0, Math.PI * 2); g.fill();
  }
  g.strokeStyle = "rgba(225,196,150,0.55)"; g.lineCap = "round";
  for (let i = 0; i < 26; i++) { // fine grass roots hanging from the turf
    let x = r() * W2, y = 70; g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(x, y);
    for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 30; y += 14 + r() * 22; g.lineTo(x, y); } g.stroke();
  }
  // turf band at the top with an ink line under it
  g.fillStyle = "#4f8f35"; g.fillRect(0, 0, W2, 46);
  for (let x = 0; x < W2; x += 9) { g.fillStyle = r() > 0.5 ? "#62a843" : "#3f7a2b"; g.fillRect(x, 40, 7, 12 + r() * 22); }
  g.fillStyle = "#241726"; g.fillRect(0, 0, W2, 5);
});
const barkTex = () => ctex("barkHD", 512, 1024, (g, r) => {
  g.fillStyle = "#7d5538"; g.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 70; i++) { const x = r() * 512, w = 6 + r() * 18; g.fillStyle = r() > 0.5 ? "rgba(52,32,22,0.35)" : "rgba(170,122,84,0.28)";
    g.beginPath(); g.moveTo(x, 0); for (let y = 0; y <= 1024; y += 64) g.lineTo(x + Math.sin(y * 0.01 + i) * 10, y); g.lineTo(x + w, 1024); g.lineTo(x + w, 0); g.fill(); }
});
const leafTex = () => ctex("leafHD", 512, 512, (g, r) => {
  g.fillStyle = "#ffffff"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) { const x = r() * 512, y = r() * 512; g.fillStyle = r() > 0.5 ? "rgba(255,255,255,0.5)" : "rgba(0,0,0,0.13)";
    g.beginPath(); g.ellipse(x, y, 10 + r() * 14, 6 + r() * 8, r() * 3, 0, Math.PI * 2); g.fill(); }
});
const snowTex = () => ctex("snowHD", 512, 512, (g, r) => {
  g.fillStyle = "#f4f6fb"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 120; i++) { g.fillStyle = r() > 0.5 ? "rgba(200,212,235,0.35)" : "rgba(255,255,255,0.6)"; g.beginPath(); g.ellipse(r() * 512, r() * 512, 20 + r() * 60, 8 + r() * 20, 0, 0, Math.PI * 2); g.fill(); }
});

// ---------------- oak builder: tapered limbs + rounded storybook canopy (smooth sphere clusters, vertex-coloured) ----------------
type Oak = { group: THREE.Group; canopy: THREE.Mesh; wood: THREE.Mesh; tips: THREE.Vector3[]; faceY: number; trunkR: number };
const limb = (a: THREE.Vector3, b: THREE.Vector3, r0: number, r1: number) => {
  const d = b.clone().sub(a), g = new THREE.CylinderGeometry(r1, r0, d.length(), 12, 1, false);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.clone().normalize()));
  g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2);
  return g;
};
const buildOak = (seed: number, H: number, palette: string[], avoid?: THREE.Vector3, extraTo?: THREE.Vector3) => {
  const r = rng(seed), parts: THREE.BufferGeometry[] = [], tips: THREE.Vector3[] = [];
  const trunkTop = V(0.15, H * 0.42, 0.05), R0 = H * 0.068;
  parts.push(limb(V(0, -0.3, 0), trunkTop, R0, R0 * 0.72));
  for (let i = 0; i < 5; i++) { // root flare
    const a = (i / 5) * Math.PI * 2 + 0.4; parts.push(limb(V(Math.cos(a) * R0 * 0.6, 0.5, Math.sin(a) * R0 * 0.6), V(Math.cos(a) * R0 * 1.9, -0.05, Math.sin(a) * R0 * 1.9), R0 * 0.45, R0 * 0.15));
  }
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + r() * 0.6, out = H * (0.2 + r() * 0.08), up = H * (0.2 + r() * 0.1);
    const b = trunkTop.clone().add(V(Math.cos(a) * out, up, Math.sin(a) * out * 0.8));
    parts.push(limb(trunkTop, b, R0 * 0.62, R0 * 0.32));
    for (let k = 0; k < 2; k++) {
      const a2 = a + (k ? 0.55 : -0.55) + (r() - 0.5) * 0.3, c = b.clone().add(V(Math.cos(a2) * H * 0.13, H * (0.08 + r() * 0.08), Math.sin(a2) * H * 0.1));
      parts.push(limb(b, c, R0 * 0.3, R0 * 0.13)); tips.push(c);
    }
  }
  if (extraTo) { const from = trunkTop.clone().add(V(0, -H * 0.06, 0)); parts.push(limb(from, extraTo, R0 * 0.42, R0 * 0.1)); }
  const wood = new THREE.Mesh(mergeGeometries(parts), lam({ map: rep(barkTex(), 2, 2) }));
  // canopy: one big rounded mass from many smooth spheres around the branch tips
  const balls: THREE.BufferGeometry[] = [], col = new THREE.Color();
  const add = (p: THREE.Vector3, rad: number) => {
    if (avoid && p.distanceTo(avoid) < rad + 0.45) return;
    const g = new THREE.IcosahedronGeometry(rad, 4); g.translate(p.x, p.y, p.z);
    col.set(palette[Math.floor(r() * palette.length)]);
    const n = g.attributes.position.count, c = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { c[i * 3] = col.r; c[i * 3 + 1] = col.g; c[i * 3 + 2] = col.b; }
    g.setAttribute("color", new THREE.BufferAttribute(c, 3)); g.deleteAttribute("uv"); balls.push(g);
  };
  for (const t of tips) add(t, H * (0.12 + r() * 0.05));
  for (let i = 0; i < 7; i++) { const a = r() * Math.PI * 2; add(trunkTop.clone().add(V(Math.cos(a) * H * 0.16, H * (0.32 + r() * 0.16), Math.sin(a) * H * 0.12)), H * (0.15 + r() * 0.05)); }
  add(trunkTop.clone().add(V(0, H * 0.48, 0)), H * 0.17);
  const canopy = new THREE.Mesh(mergeGeometries(balls), lam({ vertexColors: true, map: rep(leafTex(), 3, 3) }));
  const group = new THREE.Group(); group.add(wood, canopy);
  for (const m of [wood, canopy]) { m.castShadow = true; m.receiveShadow = true; }
  return { group, canopy, wood, tips, faceY: H * 0.25, trunkR: R0 * 0.86 } as Oak;
};
const AUTUMN = ["#e8a23a", "#d9772c", "#f0c14a", "#c95a2e", "#e08e34"];
const SUMMER = ["#5fae48", "#4f9d3f", "#6cbb52", "#468f3a", "#78c35a"];

// ---------------- cards ----------------
/** lit character card (cardShade): plane w x h metres, pivot at (px, py) of the card in [0..1] from the bottom-left */
class Card {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; dmat: THREE.MeshDepthMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D, w: number, h: number, px = 0.5, py = 0, lit = true) {
    const geo = new THREE.PlaneGeometry(w, h); geo.translate(w * (0.5 - px), h * (0.5 - py), 0);
    const blank = new THREE.Texture();
    this.mat = lit ? cardShade(new THREE.MeshLambertMaterial({ alphaTest: 0.5, side: THREE.DoubleSide })) : (new THREE.MeshBasicMaterial({ alphaTest: 0.5, side: THREE.DoubleSide }) as unknown as THREE.MeshLambertMaterial);
    this.dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(geo, this.mat); this.mesh.customDepthMaterial = this.dmat;
    this.mesh.onBeforeRender = (rr) => { const rt = rr.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : rr.domElement.height) / 1080; };
    this.mesh.receiveShadow = true; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK); this.mesh.visible = false; this.mesh.rotation.order = "YXZ";
    void blank; parent.add(this.mesh);
  }
  bind() { const t = this.r?.tex; if (t) { const first = !this.mat.map; this.mat.map = t; this.dmat.map = t; if (first) { this.mat.needsUpdate = true; this.dmat.needsUpdate = true; } } }
}

export class AcornWorld {
  root = new THREE.Group();
  private skyMat: THREE.ShaderMaterial; private sky: THREE.Mesh;
  private sun = new THREE.DirectionalLight("#fff0d6", 2.6); private hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1);
  private sunDisc: THREE.Sprite; private sunHalo: THREE.Sprite;
  private fog = new THREE.Fog(0xffffff, 25, 300);
  private clouds: THREE.Mesh[] = []; private cloudMaps: Partial<Record<LightKey, THREE.Texture[]>> = {};
  private mother: Oak; private young: Oak; private snow: THREE.Mesh; private snowLip: THREE.Mesh; private hills: THREE.Mesh;
  private pool = new Pool();
  private pipCard: Card; private motherFace: Card; private youngFace: Card; private sprout: Card; private stem!: THREE.Mesh; private rootCard: Card;
  private babies: Card[] = []; private leaves: Card[] = []; private zs: Card[] = []; private spark: Card; private moon: Card;
  private flowers: Card[] = [];
  private snowPts: THREE.Points; private rain: THREE.LineSegments; private stars: THREE.Points; private flies: THREE.Sprite[] = [];
  private shotSunCache = new Map<number, THREE.Vector3>();

  constructor() {
    const R = this.root;
    // ---- sky (5 stops by elevation, tone-map inverted) ----
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el)); gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    const disc = ctex("sunDisc", 128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "#fff"); gr.addColorStop(0.85, "#fff"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });
    const halo = ctex("sunHalo", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,255,0.6)"); gr.addColorStop(0.3, "rgba(255,255,255,0.18)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc, color: new THREE.Color(6, 4.4, 2.4), fog: false, depthWrite: false }));
    this.sunHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, fog: false, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending }));
    for (const m of [this.sunDisc, this.sunHalo]) { m.frustumCulled = false; m.layers.set(NOINK); R.add(m); }
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.hemi, this.sun, this.sun.target);
    for (let i = 0; i < 8; i++) {
      const a = -Math.PI / 2 + ((i - 3.5) / 8) * 2.2, d = 520 + (i % 3) * 70;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: false, color: new THREE.Color(1.08, 1.08, 1.08) }));
      const w = 150 + (i % 4) * 40; m.position.set(Math.cos(a) * d, 70 + (i % 4) * 30, Math.sin(a) * d); m.scale.set(w, w / 2, 1);
      m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }

    // ---- ground slab with a soil cutaway front face, far hills ----
    const grassM = lam({ map: rep(grassHD(), 60, 60) });
    const top = new THREE.Mesh(new THREE.PlaneGeometry(240, 240).rotateX(-Math.PI / 2).translate(0, 0, CUT_Z - 120), grassM);
    top.receiveShadow = true; R.add(top);
    const face = new THREE.Mesh(new THREE.PlaneGeometry(60, 5).translate(0, -2.5, CUT_Z), lam({ map: rep(soilTex(), 7.5, 1) }, 0.6));
    face.receiveShadow = true; R.add(face);
    const hillM = lam({ color: "#69a84a", map: rep(grassHD(), 18, 6) });
    const hg: THREE.BufferGeometry[] = [];
    for (const [x, z, sx, sy, sz] of [[-60, -110, 70, 16, 40], [30, -130, 80, 22, 45], [90, -95, 50, 12, 30], [-120, -80, 60, 14, 35], [0, -170, 120, 30, 50]] as number[][]) {
      const g = new THREE.SphereGeometry(1, 40, 20); g.scale(sx, sy, sz); g.translate(x, -sy * 0.15, z); hg.push(g);
    }
    this.hills = new THREE.Mesh(mergeGeometries(hg), hillM); this.hills.receiveShadow = true; R.add(this.hills);
    // bushes along the meadow (sphere clusters)
    const bush: THREE.BufferGeometry[] = [], br = rng(7);
    for (const [x, z] of [[-14, -6], [-11, -9], [9, -12], [13, -7], [18, -16], [-20, -18], [6, -22], [-7, 2.5]]) for (let k = 0; k < 4; k++) {
      const g = new THREE.IcosahedronGeometry(0.7 + br() * 0.6, 3); g.translate(x + (br() - 0.5) * 1.6, 0.45 + br() * 0.4, z + (br() - 0.5) * 1.2); g.deleteAttribute("uv"); bush.push(g);
    }
    const bushM = new THREE.Mesh(mergeGeometries(bush), lam({ color: "#4f9a3e" })); bushM.castShadow = bushM.receiveShadow = true; R.add(bushM);
    // snow (winter only)
    this.snow = new THREE.Mesh(new THREE.PlaneGeometry(240, 240).rotateX(-Math.PI / 2).translate(0, 0.05, CUT_Z - 120), lam({ map: rep(snowTex(), 40, 40) }));
    this.snow.receiveShadow = true; R.add(this.snow);
    this.snowLip = new THREE.Mesh(new THREE.BoxGeometry(60, 0.12, 0.25).translate(0, 0.02, CUT_Z - 0.1), lam({ color: "#f4f6fb" })); R.add(this.snowLip);

    // ---- the two oaks ----
    const twigLocal = V(TWIG[0] - MOTHER[0], TWIG[1] + 0.25, TWIG[2] - MOTHER[2]);
    this.mother = buildOak(11, 9.5, AUTUMN, twigLocal, twigLocal.clone().add(V(0.15, 0.05, 0)));
    this.mother.group.position.set(...MOTHER); R.add(this.mother.group);
    this.young = buildOak(23, 8.6, SUMMER); this.young.group.position.set(...SAPLING); R.add(this.young.group);

    // ---- cards ----
    this.pipCard = new Card(R, 0.5, 0.5, 0.5, (500 - PIP_BOTTOM) / 500);
    this.motherFace = new Card(R, 1.6, 0.8, 0.5, 0.5); this.youngFace = new Card(R, 1.4, 0.7, 0.5, 0.5);
    this.sprout = new Card(R, 0.3, 0.4, 0.5, 10 / 400);
    // underground stem joining Pip's cap to the sprout above the soil line (drawn on the cutaway face)
    this.stem = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: "#5aa83f" }));
    this.stem.layers.set(NOINK); R.add(this.stem); this.rootCard = new Card(R, 1.6, 1.6, 0.5, 1 - 20 / 600);
    for (let i = 0; i < 6; i++) this.babies.push(new Card(R, 0.34, 0.34, 0.5, (500 - PIP_STEM) / 500));
    for (let i = 0; i < 14; i++) this.leaves.push(new Card(R, 0.26, 0.26, 0.5, 0.5));
    for (let i = 0; i < 3; i++) this.zs.push(new Card(R, 0.16, 0.16, 0.5, 0.5, false));
    this.spark = new Card(R, 0.6, 0.6, 0.5, 0.5, false);
    this.moon = new Card(R, 1, 1, 0.5, 0.5, false);
    (this.moon.mat as unknown as THREE.MeshBasicMaterial).color = new THREE.Color(1.6, 1.6, 1.6); (this.moon.mat as unknown as THREE.MeshBasicMaterial).fog = false; this.moon.mat.toneMapped = false;
    const fr = rng(5);
    for (let i = 0; i < 40 && this.flowers.length < 26; i++) { const x = (fr() - 0.5) * 22, z = CUT_Z - 0.6 - fr() * 12; if (Math.abs(x - HOME[0]) < 1.4 && z > CUT_Z - 3) continue;
      const c = new Card(R, 0.22, 0.32, 0.5, 0); c.mesh.position.set(x, 0, z); this.flowers.push(c); }

    // ---- particles ----
    const pr = rng(3), dotT = ctex("dot", 64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "#fff"); gr.addColorStop(0.5, "#fff"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
    const pts = (n: number, f: (i: number) => [number, number, number]) => { const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(f(i), i * 3); return new THREE.BufferGeometry().setAttribute("position", new THREE.BufferAttribute(a, 3)); };
    this.snowPts = new THREE.Points(pts(900, () => [(pr() - 0.5) * 16, pr() * 8, CUT_Z - 6 + pr() * 9]), new THREE.PointsMaterial({ map: dotT, size: 0.05, transparent: true, depthWrite: false, color: "#ffffff" }));
    this.rain = new THREE.LineSegments(pts(1200, (i) => i % 2 ? [0, 0, 0] : [0, 0, 0]), new THREE.LineBasicMaterial({ color: "#cfe0f5", transparent: true, opacity: 0.55 }));
    this.stars = new THREE.Points(pts(500, () => { const a = pr() * Math.PI - Math.PI, e = 0.12 + pr() * 1.2; return [Math.cos(a) * Math.cos(e) * 800, Math.sin(e) * 800, Math.sin(a) * Math.cos(e) * 800]; }),
      new THREE.PointsMaterial({ map: dotT, size: 3.2, sizeAttenuation: false, transparent: true, depthWrite: false, color: new THREE.Color(1.6, 1.55, 1.3), fog: false }));
    for (const o of [this.snowPts, this.rain, this.stars]) { o.frustumCulled = false; o.layers.set(NOINK); R.add(o); }
    const flyT = ctex("fly", 64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,250,190,1)"); gr.addColorStop(0.25, "rgba(255,240,140,0.8)"); gr.addColorStop(1, "rgba(255,240,140,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
    for (let i = 0; i < 22; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flyT, color: new THREE.Color(3, 2.8, 1.4), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
      s.layers.set(NOINK); s.userData = { x: (pr() - 0.5) * 18, y: 0.6 + pr() * 4.5, z: CUT_Z - 2 - pr() * 8, p: pr() * 6.28, q: pr() * 6.28 }; this.flies.push(s); R.add(s); }
    void drawDot;
  }

  /** sun direction: camera-relative (az from the shot camera's forward axis at the shot's first frame), frozen per shot */
  private shotSun(id: number, L: { az: number; el: number }) {
    let v = this.shotSunCache.get(id);
    if (!v) {
      const c = camAt(id, SHOTS[id - 1].a), fwd = V(c.look[0] - c.pos[0], 0, c.look[2] - c.pos[2]).normalize(), right = V(-fwd.z, 0, fwd.x);
      const az = THREE.MathUtils.degToRad(L.az), el = THREE.MathUtils.degToRad(L.el);
      v = fwd.multiplyScalar(Math.cos(az)).add(right.multiplyScalar(Math.sin(az))).multiplyScalar(Math.cos(el)).add(V(0, Math.sin(el), 0)).normalize();
      this.shotSunCache.set(id, v);
    }
    return v;
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], key = s.light, L = LIGHTS[key], K = LOOK[key];
    // ---- camera ----
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    // ---- light rig ----
    const sunDir = this.shotSun(id, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.2 + 6, 8, key === "golden" ? 40 : 30);
    this.sun.position.copy(focus).addScaledVector(sunDir, 120); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 10; sc.far = 300; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad; CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    // ---- sky, fog, sun, clouds ----
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((d) => THREE.MathUtils.degToRad(d)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar; scene.fog = this.fog; scene.background = null;
    const showSun = key === "golden";
    this.sunDisc.visible = this.sunHalo.visible = showSun;
    if (showSun) {
      this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 700); this.sunDisc.scale.setScalar(2 * 700 * Math.tan(THREE.MathUtils.degToRad(1.9)));
      this.sunHalo.position.copy(this.sunDisc.position); this.sunHalo.scale.setScalar(2 * 700 * Math.tan(THREE.MathUtils.degToRad(22)));
      (this.sunHalo.material as THREE.SpriteMaterial).color.set(L.sunDisc).multiplyScalar(1.2);
    }
    const cl = K.cloud;
    if (cl && !this.cloudMaps[key]) this.cloudMaps[key] = [0, 1, 2, 3].map((k) => cloudHD(k + 1, cl));
    this.clouds.forEach((m, i) => {
      m.visible = !!cl; if (!cl) return;
      (m.material as THREE.MeshBasicMaterial).map = this.cloudMaps[key]![i % 4];
      const drift = (id === 7 ? 6 : 0.6) * t; m.position.x = Math.cos(-Math.PI / 2 + ((i - 3.5) / 8) * 2.2) * (520 + (i % 3) * 70) + drift;
      m.lookAt(cam.position.x, m.position.y, cam.position.z);
    });
    // ---- seasons ----
    const winter = key === "winter";
    this.snow.visible = this.snowLip.visible = winter;
    this.mother.canopy.visible = !winter;
    const mCols = this.mother.canopy.geometry.attributes.color as THREE.BufferAttribute;
    const wantAutumn = autumn(id);
    if (this.mother.canopy.userData.autumn !== wantAutumn) { // recolour the canopy once per season change
      const rr = rng(99), col = new THREE.Color(), per = new THREE.IcosahedronGeometry(1, 4).attributes.position.count;
      for (let i = 0; i < mCols.count; i++) { if (i % per === 0) col.set((wantAutumn ? AUTUMN : SUMMER)[Math.floor(rr() * 5)]); mCols.setXYZ(i, col.r, col.g, col.b); }
      mCols.needsUpdate = true; this.mother.canopy.userData.autumn = wantAutumn;
    }
    // Pip's tree
    const G = growth(t);
    const tree3D = id >= 7;
    this.young.group.visible = tree3D;
    if (tree3D) { const k = Math.max(0, Math.min(1, (G - 0.13) / 0.87)), sc2 = 0.08 + 0.92 * k; this.young.group.scale.set(sc2, sc2, sc2); }
    // flowers in spring/summer
    this.flowers.forEach((fl, i) => {
      fl.mesh.visible = id >= 5 && id <= 8; if (!fl.mesh.visible) return;
      fl.mesh.rotation.set(0, Math.atan2(cam.position.x - fl.mesh.position.x, cam.position.z - fl.mesh.position.z), Math.sin(t * 1.3 + i) * 0.06);
      fl.r = this.pool.req("flower" + (i % 4), 128, 192, (p) => { p.ol = 6; p.line([[64, 190], [62, 120], [64, 70]], "#5c9a37", 8); const col = ["#f7f3e8", "#f4d24a", "#f3a9bb", "#c9b8ff"][i % 4];
        for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; p.ell(64 + Math.cos(a) * 24, 56 + Math.sin(a) * 24, 18, 18, col, 5); } p.ell(64, 56, 13, 13, "#f2b134", 5); });
    });
    // ---- characters ----
    const P = pip(t), pc = this.pipCard;
    pc.mesh.visible = P.show && id <= 6;
    if (pc.mesh.visible) {
      const blink = (Math.floor(t * 30) % 70) < 4 && P.expr !== "sleep";
      pc.r = this.pool.req(`pip_${P.expr}_${P.arms}_${blink}`, 500, 500, (p) => drawPip(p, P.expr, P.arms, blink));
      // the card pivot is the body bottom; it hangs from the stem on the twig, and tumbles/rolls about the body centre
      const sc3 = 1 + P.squash, stem = ((PIP_BOTTOM - PIP_STEM) / 500) * 0.5, ctr = (0.5 * (PIP_BOTTOM - 290)) / 500;
      pc.mesh.scale.set(1 / Math.sqrt(sc3), sc3, 1);
      pc.mesh.rotation.set(0, 0, P.roll);
      const about = t < W.letGo ? stem : P.roll !== 0 ? ctr : 0, o = V(0, about, 0).applyAxisAngle(V(0, 0, 1), P.roll);
      pc.mesh.position.set(P.pos[0] - o.x, P.pos[1] + (t < W.letGo ? 0 : about) - o.y, P.pos[2]);
    }
    // tree faces
    const mf = this.motherFace, mood = id === 9 ? (t > W.sleepTight - 0.2 ? "sleep" : "smile") : "smile";
    mf.mesh.visible = true; mf.r = this.pool.req("mface_" + mood, 800, 400, (p) => drawTreeFace(p, mood as "smile" | "sleep"));
    mf.mesh.position.set(MOTHER[0] + 0.12, this.mother.faceY, MOTHER[2] + this.mother.trunkR * 0.98 + 0.02); mf.mesh.rotation.set(0, 0, 0);
    const yf = this.youngFace; yf.mesh.visible = tree3D && G > 0.75;
    if (yf.mesh.visible) {
      const ymood = id === 9 ? (t > W.goodnightAcorns + 0.6 ? "sleep" : "smile") : "proud";
      yf.r = this.pool.req("yface_" + ymood, 800, 400, (p) => drawTreeFace(p, ymood as "smile" | "sleep" | "proud"));
      const k = this.young.group.scale.x; yf.mesh.scale.setScalar(k);
      yf.mesh.position.set(SAPLING[0] + 0.12 * k, this.young.faceY * k, SAPLING[2] + this.young.trunkR * k * 0.98 + 0.02); yf.mesh.rotation.set(0, 0, 0);
    }
    // baby acorns hanging under the young canopy (grown tree only)
    this.babies.forEach((b, i) => {
      b.mesh.visible = G > 0.97 && i < this.young.tips.length; if (!b.mesh.visible) return;
      const tip = this.young.tips[(i * 3 + 1) % this.young.tips.length].clone().multiplyScalar(this.young.group.scale.x).add(V(...SAPLING));
      const sleeping = id === 9 && t > W.goodnightAcorns + 0.2 + i * 0.12;
      b.r = this.pool.req("baby_" + (sleeping ? "s" : "h"), 500, 500, (p) => drawPip(p, sleeping ? "sleep" : i % 2 ? "happy" : "smile", "none"));
      b.mesh.position.set(tip.x, tip.y - 1.25, tip.z + 0.9); b.mesh.rotation.set(0, Math.atan2(cam.position.x - tip.x, cam.position.z - tip.z), Math.sin(t * 1.7 + i) * 0.12);
    });
    // sprout (2D) until the 3D sapling takes over; root drawing on the soil face
    const sp = this.sprout; sp.mesh.visible = G > 0 && id <= 6;
    if (sp.mesh.visible) { const u = Math.min(1, G / 0.1), open = seg(u, 0.55, 1); const q = Math.round(u * 40), o = Math.round(open * 20);
      sp.r = this.pool.req(`sprout_${q}_${o}`, 300, 400, (p) => drawSprout(p, q / 40, o / 20)); sp.mesh.position.set(HOME[0], 0, CUT_Z + 0.02); sp.mesh.scale.setScalar(1 + 0.6 * u); sp.mesh.rotation.set(0, 0, Math.sin(t * 1.8) * 0.04); }
    { const top = HOME[1] + 0.5 * (PIP_BOTTOM - PIP_STEM) / 500 - 0.02, u = Math.min(1, G / 0.1);
      this.stem.visible = sp.mesh.visible; this.stem.scale.set(0.022 * (1 + 0.6 * u), -top, 1); this.stem.position.set(HOME[0], top / 2, CUT_Z + 0.018); }
    const rc = this.rootCard, RG = rootGrowth(t); rc.mesh.visible = RG > 0 && id >= 6;
    if (rc.mesh.visible) { const q = Math.round(RG * 60); rc.r = this.pool.req("root_" + q, 600, 600, (p) => drawRoot(p, q / 60 * 1.4)); rc.mesh.position.set(HOME[0], HOME[1] + 0.12, CUT_Z + 0.015); rc.mesh.rotation.set(0, 0, 0); rc.mesh.scale.setScalar(1 + 0.8 * G); }
    // zzz while asleep
    this.zs.forEach((z, i) => {
      const on = (id === 4 || (id === 5 && t < W.woke)) && t > VO.L4 + 0.5; z.mesh.visible = on; if (!on) return;
      const u = (t * 0.45 + i / 3) % 1; z.r = this.pool.req("z", 128, 128, drawZ);
      z.mesh.position.set(HOME[0] + 0.22 + u * 0.35 + Math.sin(u * 6) * 0.03, HOME[1] + 0.3 + u * 0.45, CUT_Z + 0.05); z.mesh.scale.setScalar(0.6 + u * 0.8); z.mesh.rotation.set(0, 0, 0.2);
      (z.mat as unknown as THREE.MeshBasicMaterial).opacity = 1;
    });
    // sparkle when the sprout pops out, and when the tree reaches full size
    const sk = this.spark, s0 = [W.sprout + 0.3, W.strong - 0.2].find((x) => t >= x && t < x + 0.6);
    sk.mesh.visible = s0 !== undefined;
    if (s0 !== undefined) { const k = Math.round(((t - s0) / 0.6) * 12) / 12; sk.r = this.pool.req("spark" + k, 256, 256, (p) => drawSpark(p, k));
      const big = s0 > W.sprout + 1; sk.mesh.position.set(HOME[0], big ? 5.5 : 0.32, big ? SAPLING[2] + 3.5 : CUT_Z + 0.06); sk.mesh.scale.setScalar(big ? 6 : 1); sk.mesh.rotation.set(0, 0, k); }
    // falling leaves (autumn shots) — they drift down and settle
    const lr = rng(41);
    this.leaves.forEach((lf, i) => {
      const t0 = 6.6 + lr() * 9, x0 = MOTHER[0] + (lr() - 0.5) * 7, z0 = MOTHER[2] + (lr() - 0.2) * 6, x1 = x0 + 2 + lr() * 4, ph = lr() * 6.28, col = ["#e8a23a", "#d9772c", "#c95a2e", "#f0c14a"][i % 4];
      lf.mesh.visible = id <= 3 && t > t0; if (!lf.mesh.visible) return;
      const u = Math.min(1, (t - t0) / 4.5);
      lf.r = this.pool.req("leaf" + col, 128, 128, (p) => drawLeaf(p, col));
      lf.mesh.position.set(x0 + (x1 - x0) * u + Math.sin(t * 2 + ph) * 0.4 * (1 - u), 6.5 * (1 - u) + 0.03, z0 + u * 2);
      lf.mesh.rotation.set(u >= 1 ? -Math.PI / 2 : Math.sin(t * 3 + ph) * 0.7, ph, u >= 1 ? ph : Math.sin(t * 2.4 + ph) * 1.2);
    });
    // moon, stars, fireflies (night)
    const night = key === "night";
    this.moon.mesh.visible = this.stars.visible = night;
    if (night) {
      this.moon.r = this.pool.req("moon", 512, 512, drawMoon);
      const md = V(0.45, 0.42, -1).normalize(); this.moon.mesh.position.copy(cam.position).addScaledVector(md, 300); this.moon.mesh.scale.setScalar(34); this.moon.mesh.lookAt(cam.position);
    }
    this.flies.forEach((s2) => {
      s2.visible = night && t > VO.L9 + 0.3; if (!s2.visible) return;
      const d = s2.userData; s2.position.set(d.x + Math.sin(t * 0.5 + d.p) * 0.8, d.y + Math.sin(t * 0.7 + d.q) * 0.4, d.z + Math.cos(t * 0.4 + d.p) * 0.6);
      const glow = 0.5 + 0.5 * Math.sin(t * 2.3 + d.q * 3); s2.scale.setScalar(0.12 + 0.12 * glow); (s2.material as THREE.SpriteMaterial).opacity = smooth(seg(t, VO.L9 + 0.3, VO.L9 + 1.6)) * (0.35 + 0.65 * glow);
    });
    // snow falling, spring rain
    this.snowPts.visible = winter;
    if (winter) { const a = this.snowPts.geometry.attributes.position as THREE.BufferAttribute, rr = rng(13);
      for (let i = 0; i < a.count; i++) { const x = (rr() - 0.5) * 16, y0 = rr() * 8, z = CUT_Z - 6 + rr() * 9, sp2 = 0.35 + rr() * 0.4; a.setXYZ(i, x + Math.sin(t + i) * 0.15, ((y0 - t * sp2) % 8 + 8) % 8 - 0.2, z); } a.needsUpdate = true; }
    const raining = id === 5 && t < W.woke + 0.6;
    this.rain.visible = raining;
    if (raining) { const a = this.rain.geometry.attributes.position as THREE.BufferAttribute, rr = rng(17);
      for (let i = 0; i < a.count; i += 2) { const x = HOME[0] + (rr() - 0.5) * 12, z = CUT_Z - 5 + rr() * 8, y0 = rr() * 7, sp2 = 7 + rr() * 3, y = ((y0 - t * sp2) % 7 + 7) % 7;
        a.setXYZ(i, x, y, z); a.setXYZ(i + 1, x - 0.02, y + 0.28, z); } a.needsUpdate = true;
      (this.rain.material as THREE.LineBasicMaterial).opacity = 0.55 * (1 - seg(t, W.woke, W.woke + 0.6)); }
    // ---- textures ----
    this.pool.flush();
    for (const cd of [pc, mf, yf, sp, rc, sk, this.moon, ...this.babies, ...this.leaves, ...this.zs, ...this.flowers]) if (cd.mesh.visible) cd.bind();
    return focus;
  }
  focusOf(v: V3) { return V(...v); }
}
