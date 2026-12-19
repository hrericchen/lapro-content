import React from "react";
import {
  AbsoluteFill, Audio, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import { Paper } from "./parts";
import { C, F } from "./theme";

type Cap = { text: string; from: number; duration: number };
type Fx = { src: string; at: number };
type Seg = {
  kind: "hook" | "kinetic" | "list" | "proof" | "app" | "end";
  from: number; duration: number; vo: string; sfx: Fx[];
  footage?: string | { src: string; trim: number; from: number; duration: number }[];
  trim?: number; title?: string; ground?: "paper" | "night";
  words?: Cap[]; items?: string[]; steps?: number[]; captions?: Cap[];
  source?: string; screenshot?: string; note?: string; line?: string; url?: string;
};
type Music = { src: string; trimBefore: number; volume: number };
export type ReelProps = { fps: number; durationInFrames: number; segments: Seg[]; music?: Music };

const SAFE_BOTTOM = 380; // keep clear of Instagram's UI
const bw: React.CSSProperties = { filter: "grayscale(1) contrast(1.12) brightness(0.82)" };

const Footage: React.FC<{ src: string; trim: number }> = ({ src, trim }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const scale = interpolate(f, [0, durationInFrames], [1.04, 1.12]);
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <OffthreadVideo src={staticFile(src)} startFrom={trim} muted
        style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})`, ...bw }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.35), rgba(0,0,0,0) 40%, rgba(0,0,0,0.45))" }} />
    </AbsoluteFill>
  );
};

const Captions: React.FC<{ caps: Cap[]; color?: string; top?: number; size?: number }> = ({ caps, color = "#fff", top = 1250, size = 50 }) => {
  const f = useCurrentFrame();
  const cur = caps.find((c) => f >= c.from && f < c.from + c.duration) ?? (f >= (caps.at(-1)?.from ?? 0) ? caps.at(-1) : undefined);
  if (!cur) return null;
  const o = interpolate(f - cur.from, [0, 4], [0, 1], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", top, left: 80, right: 80, textAlign: "center", fontFamily: F.body, fontWeight: 500, fontSize: size, color, opacity: o, textShadow: color === "#fff" ? "0 2px 18px rgba(0,0,0,0.6)" : "none" }}>
      {cur.text}
    </div>
  );
};

const Hook: React.FC<{ s: Seg }> = ({ s }) => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, 8], [24, 0], { extrapolateRight: "clamp" });
  return (
    <>
      <Footage src={s.footage as string} trim={s.trim ?? 0} />
      <div style={{ position: "absolute", top: 520, left: 90, right: 90, textAlign: "center", transform: `translateY(${y}px)`, fontFamily: F.display, fontWeight: 600, fontSize: 92, lineHeight: 1.02, letterSpacing: "-0.035em", color: "#fff", textShadow: "0 4px 30px rgba(0,0,0,0.5)" }}>
        {s.title}
      </div>
    </>
  );
};

const Kinetic: React.FC<{ s: Seg }> = ({ s }) => {
  const f = useCurrentFrame();
  const w = s.words!.find((x) => f >= x.from && f < x.from + x.duration) ?? s.words!.at(-1)!;
  const o = interpolate(f - w.from, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  const size = w.text.length > 8 ? 150 : 230;
  return (
    <Paper dark={s.ground === "night"}>
      <div style={{ position: "absolute", top: 760, width: "100%", textAlign: "center", opacity: o, fontFamily: F.display, fontWeight: 600, fontSize: size, letterSpacing: "-0.045em", color: s.ground === "night" ? "#fff" : C.ink }}>
        {w.text.split(/(\d[\d–%]*%?)/).map((p, i) => (/\d/.test(p) ? <span key={i} style={{ color: C.orange }}>{p}</span> : p))}
      </div>
    </Paper>
  );
};

const List: React.FC<{ s: Seg }> = ({ s }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const steps = s.steps!;
  let active = 0;
  steps.forEach((st, i) => { if (f >= st) active = i; });
  const row = 130;
  const p = spring({ frame: f - steps[active], fps, config: { damping: 200 }, durationInFrames: 10 });
  const offset = (active - 1 + p) * row; // scroll as we go
  return (
    <Paper>
      <div style={{ position: "absolute", top: 820 - offset + row, left: 150, right: 60 }}>
        {s.items!.map((it, i) => {
          const on = i === active;
          return (
            <div key={i} style={{ height: row, display: "flex", alignItems: "center", gap: 28, fontFamily: F.display, fontWeight: 600, fontSize: 96, letterSpacing: "-0.04em", color: on ? C.ink : C.listGrey, transform: `scale(${on ? 1.08 : 1})`, transformOrigin: "left center" }}>
              <span style={{ width: 26, height: 26, borderRadius: 13, background: on ? C.orange : "transparent", flex: "none" }} />
              {it}
            </div>
          );
        })}
      </div>
    </Paper>
  );
};

const Proof: React.FC<{ s: Seg }> = ({ s }) => (
  <>
    {(s.footage as { src: string; trim: number; from: number; duration: number }[]).map((c, i) => (
      <Sequence key={i} from={c.from} durationInFrames={c.duration}>
        <Footage src={c.src} trim={c.trim} />
      </Sequence>
    ))}
    {s.captions && <Captions caps={s.captions} size={64} top={1180} />}
  </>
);

const App: React.FC<{ s: Seg }> = ({ s }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f, fps, config: { damping: 18, mass: 0.7 } });
  return (
    <Paper dark>
      <div style={{ position: "absolute", top: 190, left: 230, width: 620, height: 1060, borderRadius: 56, overflow: "hidden", border: "10px solid #23282F", transform: `scale(${0.9 + 0.1 * p})`, opacity: p, boxShadow: "0 30px 80px rgba(0,0,0,0.5)" }}>
        <Img src={staticFile(s.screenshot!)} style={{ width: "100%", objectFit: "cover", objectPosition: "top" }} />
      </div>
      {s.captions && <Captions caps={s.captions} top={1330} size={56} />}
    </Paper>
  );
};

const End: React.FC<{ s: Seg }> = ({ s }) => {
  const f = useCurrentFrame();
  const o1 = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  const o2 = interpolate(f, [14, 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Paper dark>
      <div style={{ position: "absolute", top: 800, width: "100%", textAlign: "center", opacity: o1, fontFamily: F.display, fontWeight: 600, fontSize: 76, letterSpacing: "-0.035em", color: "#fff" }}>{s.line}</div>
      <div style={{ position: "absolute", top: 920, width: "100%", textAlign: "center", opacity: o2, fontFamily: F.body, fontWeight: 500, fontSize: 44, color: C.orange, letterSpacing: "0.02em" }}>{s.url}</div>
    </Paper>
  );
};

const MusicBed: React.FC<{ m: Music; total: number }> = ({ m, total }) => (
  // Licensed bed under the voice: 0.5 s fade in, 1 s fade out, looped if the track is shorter than the reel.
  <Audio src={staticFile(m.src)} trimBefore={m.trimBefore} loop
    volume={(f) => m.volume * interpolate(f, [0, 15, total - 30, total], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
);

export const Reel: React.FC<ReelProps> = ({ segments, music, durationInFrames }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    {music && <MusicBed m={music} total={durationInFrames} />}
    {segments.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.duration} name={`${i}-${s.kind}`}>
        {s.kind === "hook" && <Hook s={s} />}
        {s.kind === "kinetic" && <Kinetic s={s} />}
        {s.kind === "list" && <List s={s} />}
        {s.kind === "proof" && <Proof s={s} />}
        {s.kind === "app" && <App s={s} />}
        {s.kind === "end" && <End s={s} />}
        <Audio src={staticFile(s.vo)} volume={1} />
        {s.sfx.map((fx, j) => (
          <Sequence key={j} from={fx.at} layout="none">
            <Audio src={staticFile(fx.src)} volume={0.2} />
          </Sequence>
        ))}
      </Sequence>
    ))}
  </AbsoluteFill>
);
