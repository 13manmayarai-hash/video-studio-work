// Under the bed · THE WORLD: the bedroom + its light (late afternoon sun through the left window, a cool fill, the warm lamp)
// + the small props that change from shot to shot (the notes, the phone, his big feet). Metres; characters hang in `chars` (1 unit = 1 D).
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { mountLight, palette } from "../../kit/light";
import { inkOutline, INK } from "../../kit/ink";
import { applySiteLight, type Lamp } from "../../kit/character/paint";
import { Builder } from "../../kit/builder";
import { buildRoom, noteProp, heldNote, NOTE_1, NOTE_2, NOTE_1_BACK } from "./room";
import { D_SCALE, SUN, PILLOW_HIS, bedTop, BED } from "./layout";

const flat = (c: string, rough = 0.85) => new THREE.MeshStandardMaterial({ color: c, roughness: rough, metalness: 0 });

/** the light of the room. key = the sun patch through the window; fill = the room's own bounce (cool); lamp = warm practical */
export const ROOM_LIGHT = { sun: SUN, strength: 3.4, warm: "#ffd9a6", fill: 1.25, skyCol: "#a9bde8", groundCol: "#e8cfae", env: 0.32,
  /** what the characters read: lit side colour, shaded side colour (warm against cool) and the contact shadow */
  character: { color: "#ffe2bc", ambient: "#b4a3b4", shadow: "#3f221b", strength: 0.5, length: 1.2 },   // warm evening lamp light
  /** under the bed: no sun, only the bounce from the floor */
  under: { color: "#e8cdb2", ambient: "#9a8fa6" } };

/** his two big bare feet, toes up, sticking out from under the foot of the bed, with striped pyjama legs going in */
const bigFeet = () => { const B = new Builder(), skin = flat("#f3d2ae", 0.8), toe = flat("#f6dabb", 0.8), pyj = flat("#3d5fa8", 0.9), pyj2 = flat("#e9eef8", 0.9);
  for (const s of [-1, 1]) { const x = s * 0.15;
    B.cyl(0.075, 0.75, pyj, x, 0.09, -0.3, [Math.PI / 2, 0, 0], 16); for (const z of [-0.55, -0.4, -0.25, -0.1]) B.cyl(0.077, 0.03, pyj2, x, 0.09, z, [Math.PI / 2, 0, 0], 16);
    B.ball(0.12, skin, x, 0.12, 0.13, [0.85, 1.2, 0.55]);                                   // the sole, facing the camera
    for (let k = 0; k < 5; k++) { const a = -0.9 + k * 0.45, r = k === (s > 0 ? 0 : 4) ? 0.034 : 0.024; B.ball(r, toe, x + Math.sin(a) * 0.07 * -s, 0.255 + Math.cos(a) * 0.015 - Math.abs(a) * 0.02, 0.15, [1, 1.1, 0.9]); } }
  const g = B.done(); g.userData.noInk = false; return g; };

/** a smartphone: dark body, a lit screen */
const phone = () => { const B = new Builder(); B.box(0.075, 0.15, 0.011, flat("#1c1e24", 0.35), 0, 0, 0, 0.008);
  B.box(0.066, 0.135, 0.002, new THREE.MeshStandardMaterial({ color: "#3a78d8", emissive: new THREE.Color("#5f9cff"), emissiveIntensity: 0.6 }), 0, 0, 0.006, 0); return B.done(); };

export type World = ReturnType<typeof mountWorld>;
export const mountWorld = (scene: THREE.Scene, gl: THREE.WebGLRenderer) => {
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.0;
  const P = palette("#f4ead6", "#5aa69c", "#ffb050");
  const L = mountLight(scene, gl, P, { sun: ROOM_LIGHT.sun, strength: ROOM_LIGHT.strength, fill: ROOM_LIGHT.fill, warm: ROOM_LIGHT.warm, soft: 1.4, map: 4096, skyCol: ROOM_LIGHT.skyCol, groundCol: ROOM_LIGHT.groundCol });
  const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); scene.environmentIntensity = ROOM_LIGHT.env;
  scene.background = new THREE.Color("#2a2420"); scene.fog = null;
  const room = buildRoom(); scene.add(room.root);
  inkOutline(room.root, { width: 0.012, min: 1.5, max: 4 });
  INK.color.set("#2b1a14");

  // shot props
  const top = bedTop();
  const note1 = noteProp(NOTE_1, 11); note1.scale.setScalar(1.35); note1.position.set(PILLOW_HIS.x + 0.0, top + 0.17, PILLOW_HIS.z + 0.05); note1.rotation.set(-1.05, 0, 0.12); scene.add(note1);
  const note2 = noteProp(NOTE_2, 31, "#2a2a2a"); note2.position.copy(note1.position); note2.rotation.set(-1.2, 0, -0.12); scene.add(note2);
  const held = heldNote(NOTE_1, [], 11); scene.add(held);
  const ph = phone(); scene.add(ph);
  const feet = bigFeet(); feet.scale.setScalar(1.3); feet.position.set((BED.x0 + BED.x1) / 2 - 0.08, 0, BED.z1 - 0.12); scene.add(feet);
  const chars = new THREE.Group(); chars.scale.setScalar(D_SCALE); scene.add(chars);
  const all = { note1, note2, held, ph, feet };
  const show = (on: (keyof typeof all)[]) => (Object.keys(all) as (keyof typeof all)[]).forEach((k) => { all[k].visible = on.includes(k); });

  return { room, L, chars, all, show,
    load: async () => {},
    update: (F: number, cam: THREE.PerspectiveCamera) => { L.fit(cam, 10, 3.2); room.update(F); return ROOM_LIGHT; },
    /** site light on the characters: lit side colour, shaded side colour, and the lamp when it is near (in D) */
    siteLight: (group: THREE.Object3D, under: boolean) => { const c = under ? ROOM_LIGHT.under : ROOM_LIGHT.character;
      const p = group.worldToLocal(room.lampLight.getWorldPosition(new THREE.Vector3()));
      const lamps: Lamp[] = under ? [] : [{ pos: [p.x, p.y, p.z], color: "#ffb862", strength: 0.5, reach: 2.5 / D_SCALE }];
      applySiteLight(group, { color: c.color, ambient: c.ambient, lamps }); },
  };
};
