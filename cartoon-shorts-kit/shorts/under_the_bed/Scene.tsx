// Under the bed · THE SET STILLS: five frames, one per key shot, to approve the set and the cast before anything moves.
//   npx remotion still shorts/under_the_bed/index.ts UnderTheBedStills out/still_1.png --frame=1
import React, { useLayoutEffect, useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import { mountWorld } from "./world";
import { POSES, husbandHands, faceCheck } from "./acting";
import { shotCam, WIDTH, HEIGHT, D_SCALE } from "./layout";

const Inner: React.FC = () => {
  const F = useCurrentFrame(), i = Math.round(F);
  const { camera, scene, gl, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => mountWorld(scene, gl), [scene, gl]);
  const s = shotCam(F), cp = new THREE.Vector3(...s.pos), tp = new THREE.Vector3(...s.target);
  const fwd = tp.clone().sub(cp).normalize(), up = new THREE.Vector3(0, 1, 0).applyAxisAngle(fwd, THREE.MathUtils.degToRad(s.roll));
  cam.position.copy(cp); cam.up.copy(up); cam.lookAt(tp); cam.fov = s.fov; cam.near = 0.03; cam.far = 60; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const e = W.update(F, cam);

  // props of this still
  W.show(i === 0 ? ["note1"] : i === 2 ? ["held"] : i === 3 ? ["ph"] : i === 4 ? ["note2", "feet"] : []);
  const hh = husbandHands(i);
  if (hh && i === 2) { const m = [(hh.R[0] + hh.L[0]) / 2, (hh.R[1] + hh.L[1]) / 2 + 0.06, (hh.R[2] + hh.L[2]) / 2].map((v) => v * D_SCALE) as [number, number, number];
    W.all.held.position.set(...m); W.all.held.rotation.set(-0.55, hh.turn + Math.PI, 0); W.all.held.scale.setScalar(1.25); }
  if (hh && i === 3) { W.all.ph.position.set(hh.R[0] * D_SCALE, hh.R[1] * D_SCALE + 0.03, hh.R[2] * D_SCALE); W.all.ph.rotation.set(0, hh.turn + 0.6, 0.25); }

  const camD = W.chars.worldToLocal(cam.position.clone()), kD: [number, number, number] = [e.sun[0], e.sun[1], e.sun[2]];
  useLayoutEffect(() => {
    const gs: THREE.Group[] = [];
    for (const c of POSES) { const pose = c.pose(i); if (!pose) continue;
      const env: Env = { cam: [camD.x, camD.y, camD.z], light: kD, shadow: e.character.shadow, shadowStrength: c.under ? 0.25 : e.character.strength, shadowLength: e.character.length };
      const g = buildCharacter(pose, c.style, env); W.chars.add(g); W.siteLight(g, c.under); gs.push(g); }
    for (const c of faceCheck(i)) { const env: Env = { cam: [camD.x, camD.y, camD.z], light: kD, shadow: e.character.shadow, shadowStrength: e.character.strength, shadowLength: e.character.length };
      const g = buildCharacter(c.pose, c.style, env); W.chars.add(g); W.siteLight(g, false); gs.push(g); }
    invalidate();
    return () => gs.forEach((g) => { W.chars.remove(g); disposeCharacter(g); });
  });
  return null;
};

export const UnderTheBedStills: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#2a2420" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 50, near: 0.03, far: 60 }}>
      <Inner />
    </ThreeCanvas>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 75% at 50% 48%, rgba(0,0,0,0) 60%, rgba(30,15,10,0.3) 100%)", pointerEvents: "none" }} />
  </AbsoluteFill>
);
