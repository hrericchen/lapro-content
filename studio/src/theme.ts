import { loadFont as loadArchivo } from "@remotion/google-fonts/Archivo";
import { loadFont as loadArchivoNarrow } from "@remotion/google-fonts/ArchivoNarrow";
import { loadFont as loadGeist } from "@remotion/google-fonts/Geist";
import { loadFont as loadGeistMono } from "@remotion/google-fonts/GeistMono";

// LAPRO brand tokens, from LAPRO/DESIGN.md + content/style-guide.md
export const C = {
  paper: "#EEEDE8",
  ink: "#15181D",
  orange: "#FF5B1F",
  orangeInk: "#C2410C",
  lane: "#1F4BFF",
  muted: "#5F6773",
  night: "#0F1316",
  listGrey: "#B9BCC2",
  line: "#D9D7D0",
};

export const F = {
  display: loadArchivo("normal", { weights: ["300", "600"], subsets: ["latin"] }).fontFamily,
  narrow: loadArchivoNarrow("normal", { weights: ["600"], subsets: ["latin"] }).fontFamily,
  body: loadGeist("normal", { weights: ["400", "500"], subsets: ["latin"] }).fontFamily,
  mono: loadGeistMono("normal", { weights: ["400", "500"], subsets: ["latin"] }).fontFamily,
};
