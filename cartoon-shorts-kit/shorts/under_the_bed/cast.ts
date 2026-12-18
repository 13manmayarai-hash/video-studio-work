// Under the bed · THE CAST: data only. Invented designs; 2-4 big saturated shapes each, at most one mark on the face.
import type { Style3 } from "../../kit/character/build";
import type { Face } from "../../kit/character/skeleton";

const SKIN_W = "#FBE3C8", SKIN_H = "#F6DCC0", SHADE: [number, number, number] = [0.84, 0.78, 0.92];
export interface CastMember { id: string; style: Style3; face: Face }

/** the WIFE: magenta cotton sari with a gold border and a gold pallu over the shoulder, long open hair with a middle parting, a red bindi, lashes, red lips, gold hoop */
export const WIFE: CastMember = {
  id: "wife",
  style: { stripeA: "#E0457B", stripeB: "#F9F0E7", bandana: "#E0457B", dots: "#FFF", skin: SKIN_W, skinShade: SHADE, width: 0.98, size: 0.96,
    clothes: [{ t: "plain", color: "#E0457B" }, { t: "band", s0: 0.0, s1: 0.16, color: "#F2B92E" }, { t: "tail", ang: 0.55, s0: 0.2, s1: 1.25, width: 0.28, color: "#F5C445" }],
    hat: null, hair: { color: "#2A1716", theta: 1.05, vol: 0.04, part: 0.32, long: { length: 0.95, flare: 0.32 } }, earring: { side: 1, color: "#F2B92E" } },
  face: { eyes: "big", mouth: "smile", mouthScale: 0.7, brows: { ang: 0.08, height: 0.02 }, eyesY: -0.06, nose: { size: 0.75, y: 0.014 }, bindi: "#D0213A", lashes: true, lips: "#C2304A" },
};
/** her face peeking from under the bed: wide eyes, small worried mouth, brows up */
export const WIFE_PEEK: Face = { eyes: "big", look: [0.25, -0.3], mouth: "o", mouthScale: 0.9, mouthOpen: 0.8, brows: { ang: 0.2, height: 0.04 }, eyesY: -0.06, nose: { size: 0.75, y: 0.014 }, bindi: "#D0213A", lashes: true, lips: "#C2304A" };

/** the HUSBAND: sky-blue shirt with white buttons and a breast pocket line, dark trousers band, side-parted hair and a mustache */
export const HUSBAND: CastMember = {
  id: "husband",
  style: { stripeA: "#3D7BD1", stripeB: "#F9F0E7", bandana: "#3D7BD1", dots: "#FFF", skin: SKIN_H, skinShade: SHADE, width: 1.08,
    clothes: [{ t: "plain", color: "#4A8BDB" }, { t: "band", s0: 0.0, s1: 0.2, color: "#33384A" }, { t: "buttons", ang: 0, s0: 0.3, s1: 1.0, n: 4, r: 0.035, color: "#F8F4EA" }],
    hat: null, hair: { color: "#22160F", theta: 0.95, spikes: 7, amp: 0.04 }, mark: { t: "mustache" } },
  face: { eyes: "moon", lid: 0.6, mouth: "smile", brows: { ang: -0.05, height: 0 }, eyesY: -0.07, nose: { size: 1.05, y: -0.012 } },
};
/** reading the note: a slow knowing smile */
export const HUSBAND_SMILE: Face = { eyes: "moon", lid: 0.6, mouth: "smile", mouthTilt: 0.08, mouthScale: 0.85, brows: { ang: 0.12, height: 0.02 }, eyesY: -0.07, nose: { size: 1.05, y: -0.012 } };
/** on the phone: a big happy grin, talking */
export const HUSBAND_GRIN: Face = { eyes: "arc", mouth: "laugh", mouthOpen: 0.7, mouthScale: 0.95, brows: { ang: 0.16, height: 0.03 }, eyesY: -0.07, nose: { size: 1.05, y: -0.012 } };
