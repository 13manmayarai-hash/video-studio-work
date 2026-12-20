// Under the bed · THE PEOPLE LAYER: only the cast (and what they hold), on a transparent background, seen from the Blender
// room's cameras, so the Blender render of the bedroom can take them in. The room is built (for its lamp) but hidden.
//   npx remotion still shorts/under_the_bed/index.ts UnderTheBedPeople out/people_2.png --frame=2 --image-format=png
import React, { useLayoutEffect, useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import { mountWorld, ROOM_LIGHT } from "./world";
import { POSES, husbandHands, faceTest } from "./acting";
import { shotCam, WIDTH, HEIGHT, D_SCALE } from "./layout";

const Inner: React.FC = () => {
  const F = useCurrentFrame(), i = Math.round(F);
  const { camera, scene, gl, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => { const w = mountWorld(scene, gl); scene.background = null; gl.setClearColor(0x000000, 0); w.room.root.visible = false; return w; }, [scene, gl]);
  const s = shotCam(F), cp = new THREE.Vector3(...s.pos), tp = new THREE.Vector3(...s.target);
  cam.position.copy(cp); cam.up.set(0, 1, 0); cam.lookAt(tp); cam.fov = s.fov; cam.near = 0.03; cam.far = 60; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const e = W.update(F, cam);
  W.show(i === 2 ? ["held"] : i === 3 ? ["ph"] : i === 4 ? ["feet"] : []);
  const hh = husbandHands(i);
  if (hh && i === 2) { const m = [(hh.R[0] + hh.L[0]) / 2, (hh.R[1] + hh.L[1]) / 2 + 0.06, (hh.R[2] + hh.L[2]) / 2].map((v) => v * D_SCALE) as [number, number, number];
    W.all.held.position.set(...m); W.all.held.rotation.set(-0.55, hh.turn + Math.PI, 0); W.all.held.scale.setScalar(1.25); }
  if (hh && i === 3) { W.all.ph.position.set(hh.R[0] * D_SCALE, hh.R[1] * D_SCALE + 0.03, hh.R[2] * D_SCALE); W.all.ph.rotation.set(0, hh.turn + 0.6, 0.25); }
  const camD = W.chars.worldToLocal(cam.position.clone()), kD: [number, number, number] = [e.sun[0], e.sun[1], e.sun[2]];
  useLayoutEffect(() => {
    const gs: THREE.Group[] = [];
    const env = (under: boolean): Env => ({ cam: [camD.x, camD.y, camD.z], light: kD, shadow: e.character.shadow, shadowStrength: under ? 0.25 : e.character.strength, shadowLength: e.character.length });
    for (const c of POSES) { const pose = c.pose(i); if (!pose) continue; const g = buildCharacter(pose, c.style, env(c.under)); W.chars.add(g); W.siteLight(g, c.under); gs.push(g); }
    for (const c of faceTest(i)) { const g = buildCharacter(c.pose, c.style, env(false)); W.chars.add(g); W.siteLight(g, false); gs.push(g); }
    invalidate();
    return () => gs.forEach((g) => { W.chars.remove(g); disposeCharacter(g); });
  });
  return null;
};

export const UnderTheBedPeople: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "transparent" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, alpha: true, stencil: false, premultipliedAlpha: false, powerPreference: "high-performance" }} camera={{ fov: 50, near: 0.03, far: 60 }}>
      <Inner />
    </ThreeCanvas>
  </AbsoluteFill>
);
void ROOM_LIGHT;
