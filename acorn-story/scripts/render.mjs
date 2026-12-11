// usage: node scripts/render.mjs <out.mp4> [concurrency]   full video render (silent; audio is muxed afterwards)
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import path from "node:path";
const [out = "out/acorn_video.mp4", conc = "4"] = process.argv.slice(2);
const browserExecutable = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const chromiumOptions = { gl: "angle" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const composition = await selectComposition({ serveUrl, id: "AcornShort", browserExecutable, chromiumOptions });
let last = 0; const t0 = Date.now();
await renderMedia({ composition, serveUrl, codec: "h264", crf: 17, outputLocation: out, concurrency: Number(conc), scale: 1,
  browserExecutable, chromiumOptions, timeoutInMilliseconds: 240000, muted: true,
  onProgress: ({ renderedFrames }) => { if (renderedFrames - last >= 50) { last = renderedFrames; console.log(`frames ${renderedFrames}/${composition.durationInFrames} ${((Date.now() - t0) / 1000).toFixed(0)}s`); } } });
console.log("DONE", out, ((Date.now() - t0) / 1000).toFixed(0) + "s");
