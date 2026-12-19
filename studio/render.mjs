// Render one post folder: carousel slides (PNG) and/or reel (MP4).
//
//   node render.mjs ../content/posts/2026-12-19/taper-week [--only carousel|reel]
//
// Carousel: reads carousel.json, copies its illustration into public/<slug>/,
//           writes slides/01.png ... into the post folder.
// Reel:     needs props/<slug>.reel.json from execution/build_reel.py,
//           writes reel.mp4 into the post folder.
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const postDir = path.resolve(process.argv[2] ?? "");
const only = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1] : null;
if (!fs.existsSync(postDir)) throw new Error(`post folder not found: ${postDir}`);

const serveUrl = await bundle({ entryPoint: path.join(here, "src/index.ts"), publicDir: path.join(here, "public") });

const carouselFile = path.join(postDir, "carousel.json");
if (fs.existsSync(carouselFile) && only !== "reel") {
  const c = JSON.parse(fs.readFileSync(carouselFile, "utf8"));
  const pub = path.join(here, "public", c.slug);
  fs.mkdirSync(pub, { recursive: true });
  for (const s of c.slides) {
    if (s.illustration) fs.copyFileSync(path.join(here, "../content/assets/derived", s.illustration), path.join(pub, s.illustration));
  }
  const out = path.join(postDir, "slides");
  fs.mkdirSync(out, { recursive: true });
  for (const [i, slide] of c.slides.entries()) {
    const inputProps = { header: c.header, slug: c.slug, slide };
    const composition = await selectComposition({ serveUrl, id: "CarouselSlide", inputProps });
    const file = path.join(out, `${String(i + 1).padStart(2, "0")}.png`);
    await renderStill({ composition, serveUrl, output: file, inputProps, imageFormat: "png" });
    console.log("slide ->", file);
  }
}

const reelFile = path.join(postDir, "reel.json");
if (fs.existsSync(reelFile) && only !== "carousel") {
  const { slug } = JSON.parse(fs.readFileSync(reelFile, "utf8"));
  const propsFile = path.join(here, "props", `${slug}.reel.json`);
  if (!fs.existsSync(propsFile)) throw new Error(`run execution/build_reel.py first: ${propsFile} missing`);
  const inputProps = JSON.parse(fs.readFileSync(propsFile, "utf8"));
  const composition = await selectComposition({ serveUrl, id: "Reel", inputProps });
  const file = path.join(postDir, "reel.mp4");
  let last = -1;
  await renderMedia({
    composition, serveUrl, codec: "h264", outputLocation: file, inputProps, crf: 18, audioCodec: "aac",
    onProgress: ({ progress }) => { const p = Math.floor(progress * 10); if (p !== last) { last = p; console.log(`reel ${p * 10}%`); } },
  });
  console.log("reel ->", file);
}
