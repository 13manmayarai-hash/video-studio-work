import { createAvatar } from "@dicebear/core";
import { openPeeps } from "@dicebear/collection";
import { Resvg } from "@resvg/resvg-js";
import { writeFileSync } from "node:fs";
const [out, ...pairs] = process.argv.slice(2);
const o = {}; for (const p of pairs) { const [k, v] = p.split("="); o[k] = v.includes(",") || ["head","face","facialHair","accessories","skinColor","clothingColor","headContrastColor","backgroundColor"].includes(k) ? v.split(",") : v; }
if (o.facialHairProbability) o.facialHairProbability = Number(o.facialHairProbability); else o.facialHairProbability = o.facialHair ? 100 : 0;
o.accessoriesProbability = o.accessories ? 100 : 0; o.maskProbability = 0;
const svg = createAvatar(openPeeps, o).toString();
writeFileSync(out + ".svg", svg);
writeFileSync(out + ".png", new Resvg(svg, { fitTo: { mode: "width", value: 600 } }).render().asPng());
