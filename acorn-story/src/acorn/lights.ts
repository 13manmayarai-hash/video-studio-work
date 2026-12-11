// Light presets for the acorn short, in the skill's lights.ts format (sun CAMERA-RELATIVE and frozen per shot:
// az = degrees from the shot camera's forward axis, 0 = backlight, el = elevation). day / golden are the skill's
// tuned values; winter (overcast, cool, soft shadows) and night (moonlight) are new presets for this story.
type C3 = [number, number, number];
export type LightKey = "day" | "golden" | "winter" | "night";
export type LightPreset = {
  az: number; el: number;
  lit: C3; shade: C3; lift: C3; lambert: number; sideK: number; term: number;
  charTint: C3; charShade: number; charGrad: number; bodyGrad: number; sideTint: C3;
  top: string; hor: string; fog: string; fogNear: number; fogFar: number; sunDisc: string;
  sunCol: string; sunI: number; sky: string; ground: string; hemiI: number;
  bias: number; normalBias: number;
};
export const LIGHTS: Record<LightKey, LightPreset> = {
  day: {
    az: 75, el: 48,
    lit: [1.58, 1.5, 1.33], shade: [0.3, 0.29, 0.36], lift: [0.05, 0.06, 0.11], lambert: 0.35, sideK: 0.84, term: 0.2,
    charTint: [1.0, 0.94, 0.92], charShade: 0.86, charGrad: 0.07, bodyGrad: 0.2, sideTint: [0.92, 0.9, 0.96],
    top: "#3e7fd2", hor: "#b8d0ec", fog: "#b8d0ec", fogNear: 25, fogFar: 300, sunDisc: "#000000",
    sunCol: "#fff3e0", sunI: 2.8, sky: "#dcecff", ground: "#b49a78", hemiI: 0.55,
    bias: -0.00025, normalBias: 0.015,
  },
  golden: {
    az: 118, el: 15,
    lit: [1.5, 0.9, 0.5], shade: [0.34, 0.26, 0.3], lift: [0.08, 0.06, 0.1], lambert: 0.35, sideK: 0.82, term: 0.07,
    charTint: [1.0, 0.82, 0.62], charShade: 0.88, charGrad: 0.1, bodyGrad: 0.25, sideTint: [0.85, 0.8, 0.95],
    top: "#6a4f8c", hor: "#ffd08a", fog: "#efb489", fogNear: 50, fogFar: 380, sunDisc: "#ffcf9e",
    sunCol: "#ffab5e", sunI: 5.5, sky: "#d8b0b8", ground: "#8a6a60", hemiI: 0.5,
    bias: -0.0006, normalBias: 0.03,
  },
  winter: {
    az: 55, el: 32,
    lit: [1.18, 1.2, 1.28], shade: [0.46, 0.49, 0.62], lift: [0.06, 0.07, 0.12], lambert: 0.25, sideK: 0.9, term: 0.35,
    charTint: [0.96, 0.97, 1.03], charShade: 0.9, charGrad: 0.06, bodyGrad: 0.16, sideTint: [0.9, 0.92, 1.0],
    top: "#93a2ba", hor: "#dde2ea", fog: "#dde2ea", fogNear: 14, fogFar: 150, sunDisc: "#000000",
    sunCol: "#eef2ff", sunI: 2.0, sky: "#e6ecf6", ground: "#c8ccd6", hemiI: 0.6,
    bias: -0.0004, normalBias: 0.02,
  },
  night: {
    az: -50, el: 38,
    lit: [0.46, 0.56, 0.9], shade: [0.11, 0.13, 0.26], lift: [0.03, 0.04, 0.1], lambert: 0.3, sideK: 0.85, term: 0.22,
    charTint: [0.7, 0.78, 1.0], charShade: 0.9, charGrad: 0.08, bodyGrad: 0.2, sideTint: [0.82, 0.86, 1.0],
    top: "#0f1838", hor: "#33437a", fog: "#2c3a6c", fogNear: 30, fogFar: 230, sunDisc: "#000000",
    sunCol: "#bcd0ff", sunI: 1.6, sky: "#3a4a80", ground: "#1a2040", hemiI: 0.3,
    bias: -0.0004, normalBias: 0.02,
  },
};

export type WorldLook = { sky: { c: string[]; e: number[] }; sat: number; bounce: C3; cloud: { lit: string; mid: string; shade: string } | null };
export const LOOK: Record<LightKey, WorldLook> = {
  day: { sky: { c: ["#b8d0ec", "#9cbfea", "#6a9fe0", "#4f8cdb", "#3373cc"], e: [0, 3, 8, 16, 40] }, sat: 1.08, bounce: [0, 0, 0],
    cloud: { lit: "#fbf8f1", mid: "#e1e5f3", shade: "#c3cbe9" } },
  golden: { sky: { c: ["#ffc47c", "#f7ae78", "#e8967c", "#c4848e", "#8a6f8a"], e: [0, 4, 10, 20, 40] }, sat: 1.1, bounce: [0.04, 0.02, 0],
    cloud: { lit: "#ffd2a8", mid: "#f2a08f", shade: "#a98fc4" } },
  winter: { sky: { c: ["#dde2ea", "#cfd6e1", "#bcc6d6", "#a9b6c9", "#93a2ba"], e: [0, 4, 10, 20, 45] }, sat: 0.9, bounce: [0, 0, 0],
    cloud: { lit: "#eef1f6", mid: "#d5dbe6", shade: "#b6bfd0" } },
  night: { sky: { c: ["#33437a", "#2a386a", "#1f2b58", "#172248", "#0e1636"], e: [0, 4, 10, 22, 50] }, sat: 1.0, bounce: [0, 0, 0],
    cloud: null },
};
