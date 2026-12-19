import React from "react";
import { Img, staticFile } from "remotion";
import { Accent, Brush, Corners, Footer, Header, Paper, Paren } from "./parts";
import { Icon } from "./icons";
import { C, F } from "./theme";

type Stat = { value: string; accent?: boolean; icon?: string; meaning: string; source: string };
type Item = { text: string; note?: string; icon?: string };
export type Slide =
  | { kind: "cover"; kicker: string; headline: string[]; illustration: string; subline: string; footer: string[] }
  | { kind: "stats"; headline: string; stats: Stat[]; footer: string[] }
  | { kind: "list"; headline: string; items: Item[]; footer: string[] }
  | { kind: "table"; headline: string; columns: string[]; rows: string[][]; highlight?: number; footer: string[] }
  | { kind: "cta"; keyword: string; promise: string; small?: string; footer: string[] };

export type CarouselProps = { header: string; slide: Slide; slug: string };

const SignOff = () => (
  <div style={{ fontFamily: F.display, fontWeight: 600, fontSize: 46, color: C.ink, marginTop: 6 }}>
    <span style={{ color: C.orange, fontWeight: 300 }}>(</span>lapro<span style={{ color: C.orange, fontWeight: 300 }}>)</span>
  </div>
);

const Title: React.FC<{ text: string; size?: number }> = ({ text, size }) => (
  <div style={{ position: "absolute", top: 120, left: 40, right: 40, textAlign: "center" }}>
    <Paren size={size ?? (text.replace(/\*/g, "").length > 20 ? 74 : 92)}><Accent text={text} /></Paren>
    <SignOff />
  </div>
);

const Cover: React.FC<{ s: Extract<Slide, { kind: "cover" }>; slug: string }> = ({ s, slug }) => (
  <>
    <div style={{ position: "absolute", top: 118, width: "100%", textAlign: "center", fontFamily: F.display, fontWeight: 600, fontSize: 70, letterSpacing: "-0.03em", color: C.ink }}>
      {s.kicker}
    </div>
    <div style={{ position: "absolute", top: 196, width: "100%", textAlign: "center", lineHeight: 0.9 }}>
      <div><Paren size={230} close={false}><Accent text={s.headline[0]} /></Paren></div>
      <div><Paren size={230} open={false}><Accent text={s.headline[1]} /></Paren></div>
    </div>
    <div style={{ position: "absolute", top: 640, left: 20, right: 20, height: 430 }}>
      <Img src={staticFile(`${slug}/${s.illustration}`)} style={{ width: "100%", height: "100%", objectFit: "contain" }} />
      <Brush width={760} height={120} rotate={-3} style={{ left: 150, top: 150 }} />
    </div>
    <div style={{ position: "absolute", top: 1100, width: "100%", textAlign: "center", fontFamily: F.body, fontWeight: 500, fontSize: 36, color: C.orange }}>
      {s.subline}
    </div>
    <Footer parts={s.footer} rule={false} bottom={110} />
  </>
);

const Stats: React.FC<{ s: Extract<Slide, { kind: "stats" }> }> = ({ s }) => (
  <>
    <Title text={s.headline} />
    <div style={{ position: "absolute", top: 290, left: 72, right: 72, display: "flex", flexDirection: "column", gap: 26 }}>
      {s.stats.map((st, i) => (
        <div key={i} style={{ position: "relative", textAlign: "center" }}>
          <Icon name={st.icon ?? "stopwatch"} size={104} style={{ position: "absolute", top: 10, [i % 2 ? "left" : "right"]: -6 } as React.CSSProperties} />
          <div style={{ fontFamily: F.narrow, fontWeight: 600, fontSize: 124, letterSpacing: "-0.03em", lineHeight: 1, color: st.accent ? C.orange : C.ink }}>{st.value}</div>
          <div style={{ fontFamily: F.body, fontSize: 31, color: C.ink, margin: "8px 120px 0", lineHeight: 1.25 }}>{st.meaning}</div>
          <div style={{ fontFamily: F.body, fontSize: 23, color: C.muted, marginTop: 8 }}>{st.source}</div>
        </div>
      ))}
    </div>
    <Footer parts={s.footer} />
  </>
);

const List: React.FC<{ s: Extract<Slide, { kind: "list" }> }> = ({ s }) => (
  <>
    <Title text={s.headline} />
    <div style={{ position: "absolute", top: 350, left: 90, right: 90, display: "flex", flexDirection: "column", gap: 40 }}>
      {s.items.map((it, i) => (
        <div key={i} style={{ display: "flex", alignItems: "center", gap: 34, paddingBottom: 28, borderBottom: i < s.items.length - 1 ? `1.5px solid ${C.line}` : "none" }}>
          <div style={{ fontFamily: F.narrow, fontWeight: 600, fontSize: 92, color: C.orange, width: 70, lineHeight: 1 }}>{i + 1}</div>
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: F.display, fontWeight: 600, fontSize: 50, letterSpacing: "-0.03em", color: C.ink }}>{it.text}</div>
            {it.note && <div style={{ fontFamily: F.body, fontSize: 25, color: C.muted, marginTop: 6 }}>{it.note}</div>}
          </div>
          <Icon name={it.icon ?? "stopwatch"} size={100} />
        </div>
      ))}
    </div>
    <Footer parts={s.footer} />
  </>
);

const Table: React.FC<{ s: Extract<Slide, { kind: "table" }> }> = ({ s }) => (
  <>
    <Title text={s.headline} />
    <div style={{ position: "absolute", top: 400, left: 84, right: 84, fontFamily: F.mono, fontSize: 34, color: C.ink, border: `1.5px solid ${C.ink}`, borderRadius: 18, overflow: "hidden", background: "rgba(255,255,255,0.35)" }}>
      <div style={{ display: "grid", gridTemplateColumns: "1.1fr 1.5fr 1fr", padding: "22px 28px", fontFamily: F.body, fontWeight: 500, fontSize: 24, letterSpacing: "0.1em", textTransform: "uppercase", color: C.muted, borderBottom: `1.5px solid ${C.ink}` }}>
        {s.columns.map((c, i) => <div key={i}>{c}</div>)}
      </div>
      {s.rows.map((r, i) => {
        const hi = i === s.highlight;
        return (
          <div key={i} style={{ display: "grid", gridTemplateColumns: "1.1fr 1.5fr 1fr", padding: "30px 28px", background: hi ? C.orange : "transparent", color: hi ? "#fff" : C.ink, borderBottom: i < s.rows.length - 1 ? `1.5px solid ${C.line}` : "none" }}>
            <div style={{ fontWeight: 500 }}>{r[0]}</div>
            <div>{r[1]}</div>
            <div style={{ fontSize: 24, alignSelf: "center", color: hi ? "#fff" : C.muted }}>{r[2]}</div>
          </div>
        );
      })}
    </div>
    <Footer parts={s.footer} />
  </>
);

const Cta: React.FC<{ s: Extract<Slide, { kind: "cta" }> }> = ({ s }) => (
  <>
    <div style={{ position: "absolute", top: 260, width: "100%", textAlign: "center" }}>
      <div style={{ fontFamily: F.display, fontWeight: 600, fontSize: 80, letterSpacing: "-0.03em", color: C.ink }}>comment</div>
      <Paren size={240}><span style={{ color: C.orange }}>{s.keyword.toLowerCase()}</span></Paren>
    </div>
    <div style={{ position: "absolute", top: 640, left: 140, right: 140, textAlign: "center", fontFamily: F.body, fontSize: 44, lineHeight: 1.3, color: C.ink }}>{s.promise}</div>
    <Icon name="chat" size={170} style={{ position: "absolute", top: 830, left: 455 }} />
    {s.small && <div style={{ position: "absolute", top: 1040, width: "100%", textAlign: "center", fontFamily: F.body, fontSize: 25, color: C.muted }}>{s.small}</div>}
    <Footer parts={s.footer} />
  </>
);

export const CarouselSlide: React.FC<CarouselProps> = ({ header, slide, slug }) => (
  <Paper>
    <Corners />
    <Header text={header} />
    {slide.kind === "cover" && <Cover s={slide} slug={slug} />}
    {slide.kind === "stats" && <Stats s={slide} />}
    {slide.kind === "list" && <List s={slide} />}
    {slide.kind === "table" && <Table s={slide} />}
    {slide.kind === "cta" && <Cta s={slide} />}
  </Paper>
);
