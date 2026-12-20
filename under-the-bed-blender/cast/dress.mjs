// turns a DiceBear Open Peeps bust into our wife: sari pallu over the shoulder (gold band with a red edge) and a red bindi
import { readFileSync, writeFileSync } from "node:fs";
import { Resvg } from "@resvg/resvg-js";
const [inp, out, who] = process.argv.slice(2);
let s = readFileSync(inp, "utf8");
if (who === "wife") {
  // the sari pallu: a gold band with a red edge across the chest, from her right hip up over her left shoulder (drawn on top, under the bindi)
  const band = `<path d="M215 712 L320 712 L540 650 L500 628 Z" fill="#f2b92e" stroke="#000" stroke-width="7" stroke-linejoin="round"/><path d="M300 712 L320 712 L540 650 L528 643 Z" fill="#c8202a"/>`;
  s = s.replace(/<\/svg>$/, band + "</svg>");
  s = s.replace(/<\/svg>$/, `<circle cx="466" cy="297" r="8.5" fill="#d0213a" stroke="#000" stroke-width="2"/></svg>`);
}
// a fist in the same drawn style: skin with a thick black outline and three finger lines
const fist = (x, y, r = 0, k = 1, skin = "#b97d52") => `<g transform="translate(${x} ${y}) rotate(${r}) scale(${k})"><path d="M-44 -30 Q-46 -52 -22 -54 L30 -50 Q50 -46 48 -22 L46 26 Q44 50 18 52 L-24 50 Q-48 46 -46 20 Z" fill="${skin}" stroke="#000" stroke-width="8" stroke-linejoin="round"/><path d="M-30 -18 L34 -16 M-30 4 L34 6 M-28 26 L32 28" stroke="#000" stroke-width="6" stroke-linecap="round"/><path d="M-46 -6 Q-70 -10 -66 -36 Q-62 -52 -40 -44" fill="${skin}" stroke="#000" stroke-width="8" stroke-linejoin="round"/></g>`;
if (who === "phone") {   // phone pressed to his ear, held in his fist
  s = s.replace(/<\/svg>$/, `<g transform="translate(222 372) rotate(-14)"><rect x="-34" y="-82" width="68" height="150" rx="14" fill="#1e2128" stroke="#000" stroke-width="8"/><rect x="-24" y="-68" width="48" height="118" rx="6" fill="#4f8fe8"/></g>` + fist(214, 440, -20, 1.05) + "</svg>");
}
if (who === "note") {    // the note held up in both fists in front of his chest; we see its back, the writing faintly showing through
  const lines = [0, 1, 2, 3].map((i) => `<path d="M170 ${590 + i * 34} L520 ${590 + i * 34}" stroke="#b9cbe6" stroke-width="3"/>`).join("");
  const ghost = `<g opacity="0.18" transform="translate(690 0) scale(-1 1)"><path d="M210 600 q20 -14 40 0 t40 0 t40 0 M200 636 q24 -12 48 0 t48 0 t48 0 t48 0" stroke="#1f3c9c" stroke-width="7" fill="none"/></g>`;
  s = s.replace(/<\/svg>$/, `<g transform="rotate(-4 350 640)"><rect x="150" y="548" width="400" height="190" fill="#fdfbf4" stroke="#000" stroke-width="8" stroke-linejoin="round"/>${lines}${ghost}</g>` + fist(152, 640, 8) + fist(548, 622, -8) + "</svg>");
}
// the busts stop at the shoulders: grow the drawing down to the waist (same shirt colour, black outline down the sides),
// drawn first so everything else stays on top, so a standing character can be framed down to the waist
const torso = process.argv[5];
if (torso) {
  const [col, kind] = torso.split(":");
  s = s.replace('viewBox="0 0 704 704"', 'viewBox="0 0 704 1150"').replace(/(<mask id="viewboxMask"><rect width="704" height=")704(")/, "$11150$2");
  let body = `<path d="M80 704 Q95 930 135 1150 L585 1150 Q625 930 630 704 Z" fill="#${col}"/>`;
  if (kind === "shirt") body += [800, 900, 1000, 1100].map((y) => `<circle cx="${352 + (y - 800) * 0.02}" cy="${y}" r="13" fill="#f8f4ea" stroke="#000" stroke-width="5"/>`).join("") + `<path d="M352 715 L358 1150" stroke="#000" stroke-width="6"/>`;
  if (kind === "sari") body += `<path d="M215 712 L320 712 L250 1150 L120 1150 Z" fill="#f2b92e" stroke="#000" stroke-width="7" stroke-linejoin="round"/><path d="M300 712 L320 712 L250 1150 L232 1150 Z" fill="#c8202a"/>`;
  // the drawing's own body already continues below the old frame (arms down the sides): our shirt details go on top
  const at = s.indexOf("<g", s.indexOf("<g mask")); s = s.slice(0, at) + body.split("</path>")[0].split("/>")[0] + "/>" + s.slice(at);
  const top = body.slice(body.indexOf("/>") + 2); s = s.replace(/<\/svg>$/, top + "</svg>");
}
writeFileSync(out + ".svg", s);
writeFileSync(out + ".png", new Resvg(s, { fitTo: { mode: "width", value: 1200 } }).render().asPng());
