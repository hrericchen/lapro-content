import React from "react";
import { AbsoluteFill } from "remotion";
import { C, F } from "./theme";

/** "less volume, *faster* swims" -> orange span for the *starred* word(s). */
export const Accent: React.FC<{ text: string; color?: string }> = ({ text, color = C.orange }) => (
  <>
    {text.split(/(\*[^*]+\*)/g).map((part, i) =>
      part.startsWith("*") ? (
        <span key={i} style={{ color }}>{part.slice(1, -1)}</span>
      ) : (
        <React.Fragment key={i}>{part}</React.Fragment>
      ),
    )}
  </>
);

/** Headline wrapped in light orange parentheses, as in the reference. */
export const Paren: React.FC<{ children: React.ReactNode; size: number; open?: boolean; close?: boolean }> = ({
  children, size, open = true, close = true,
}) => (
  <span style={{ fontFamily: F.display, fontWeight: 600, fontSize: size, letterSpacing: "-0.04em", lineHeight: 0.95, color: C.ink }}>
    {open && <span style={{ color: C.orange, fontWeight: 300, marginRight: "0.02em" }}>(</span>}
    {children}
    {close && <span style={{ color: C.orange, fontWeight: 300, marginLeft: "0.02em" }}>)</span>}
  </span>
);

/** Paper ground with a faint grain and soft vignette. */
export const Paper: React.FC<{ children?: React.ReactNode; dark?: boolean }> = ({ children, dark }) => (
  <AbsoluteFill style={{ backgroundColor: dark ? C.night : C.paper }}>
    <AbsoluteFill
      style={{
        background: dark
          ? "radial-gradient(ellipse at 30% 20%, rgba(255,255,255,0.05), transparent 60%)"
          : "radial-gradient(ellipse at 70% 15%, rgba(255,255,255,0.55), transparent 55%), radial-gradient(ellipse at 20% 95%, rgba(196,182,150,0.18), transparent 60%)",
      }}
    />
    <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: dark ? 0.06 : 0.045 }}>
      <filter id="grain">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100%" height="100%" filter="url(#grain)" />
    </svg>
    {children}
  </AbsoluteFill>
);

export const Corners: React.FC<{ color?: string; inset?: number }> = ({ color = C.ink, inset = 44 }) => {
  const s = 28;
  const plus = (style: React.CSSProperties, k: string) => (
    <svg key={k} width={s} height={s} style={{ position: "absolute", ...style }}>
      <path d={`M${s / 2} 0V${s}M0 ${s / 2}H${s}`} stroke={color} strokeWidth={2} />
    </svg>
  );
  return (
    <>
      {plus({ left: inset, top: inset }, "tl")}
      {plus({ right: inset, top: inset }, "tr")}
      {plus({ left: inset, bottom: inset }, "bl")}
      {plus({ right: inset, bottom: inset }, "br")}
    </>
  );
};

export const Header: React.FC<{ text: string; color?: string; top?: number }> = ({ text, color = C.ink, top = 52 }) => (
  <div style={{ position: "absolute", top, left: 0, right: 0, textAlign: "center", fontFamily: F.body, fontWeight: 500, fontSize: 24, letterSpacing: "0.12em", color }}>
    {text}
  </div>
);

export const Footer: React.FC<{ parts: string[]; rule?: boolean; bottom?: number }> = ({ parts, rule = true, bottom = 120 }) => (
  <div style={{ position: "absolute", left: 0, right: 0, bottom, display: "flex", flexDirection: "column", alignItems: "center", gap: 26 }}>
    {rule && <div style={{ width: "75%", height: 1.5, background: C.ink }} />}
    <div style={{ fontFamily: F.body, fontSize: 40, color: C.ink, letterSpacing: "-0.01em" }}>
      {parts.map((p, i) => (
        <React.Fragment key={i}>
          {i > 0 && <span style={{ margin: "0 14px", fontWeight: 300 }}>|</span>}
          {p}
        </React.Fragment>
      ))}
    </div>
  </div>
);

/** Dry-brush orange stroke: a rough path roughened with turbulence. */
export const Brush: React.FC<{ width: number; height: number; rotate?: number; style?: React.CSSProperties; reveal?: number }> = ({
  width, height, rotate = -4, style, reveal = 1,
}) => (
  <svg width={width} height={height} viewBox="0 0 1000 200" preserveAspectRatio="none"
    style={{ position: "absolute", transform: `rotate(${rotate}deg)`, mixBlendMode: "multiply", opacity: 0.88, ...style }}>
    <defs>
      <filter id="dry" x="-5%" y="-30%" width="110%" height="160%">
        <feTurbulence type="fractalNoise" baseFrequency="0.035 0.9" numOctaves="3" seed="4" result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale="38" xChannelSelector="R" yChannelSelector="G" />
      </filter>
      <clipPath id="reveal"><rect x="0" y="0" width={1000 * reveal} height="200" /></clipPath>
    </defs>
    <g filter="url(#dry)" clipPath="url(#reveal)">
      <path d="M30 120 C 160 60, 380 52, 560 66 S 900 70, 975 92 L 968 150 C 820 140, 640 150, 470 150 S 160 168, 40 168 Z" fill={C.orange} />
      <path d="M60 100 C 300 70, 700 66, 950 84" stroke={C.orange} strokeWidth="14" fill="none" opacity="0.7" />
      <path d="M80 170 C 380 160, 640 162, 930 150" stroke={C.orange} strokeWidth="10" fill="none" opacity="0.6" />
    </g>
  </svg>
);
