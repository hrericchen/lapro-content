import React from "react";
import { C } from "./theme";

// Etched-style icons drawn in-house: ink outlines + diagonal hatching.
const Hatch: React.FC<{ id: string }> = ({ id }) => (
  <pattern id={id} width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
    <line x1="0" y1="0" x2="0" y2="7" stroke={C.ink} strokeWidth="2.2" />
  </pattern>
);

const paths: Record<string, (h: string) => React.ReactNode> = {
  stopwatch: (h) => (
    <>
      <circle cx="60" cy="68" r="40" fill={`url(#${h})`} stroke={C.ink} strokeWidth="4" />
      <circle cx="60" cy="68" r="28" fill={C.paper} stroke={C.ink} strokeWidth="3" />
      <path d="M60 68 L60 48 M60 68 L74 76" stroke={C.ink} strokeWidth="4" strokeLinecap="round" />
      <rect x="50" y="14" width="20" height="10" fill={C.ink} />
      <path d="M92 34 L100 26" stroke={C.ink} strokeWidth="5" strokeLinecap="round" />
    </>
  ),
  trophy: (h) => (
    <>
      <path d="M34 18 H86 V44 C86 66 74 78 60 78 C46 78 34 66 34 44 Z" fill={`url(#${h})`} stroke={C.ink} strokeWidth="4" />
      <path d="M34 26 H18 C18 46 26 54 38 56 M86 26 H102 C102 46 94 54 82 56" fill="none" stroke={C.ink} strokeWidth="4" />
      <path d="M54 78 V92 H66 V78" fill="none" stroke={C.ink} strokeWidth="4" />
      <rect x="38" y="92" width="44" height="14" fill={`url(#${h})`} stroke={C.ink} strokeWidth="4" />
    </>
  ),
  flag: (h) => (
    <>
      <path d="M8 22 Q 60 34 112 22" fill="none" stroke={C.ink} strokeWidth="3" />
      {[0, 1, 2, 3, 4].map((i) => (
        <path key={i} d={`M${16 + i * 21} ${25 + (i === 2 ? 3 : i % 2)} l9 0 l-4.5 22 z`} fill={i % 2 ? C.paper : `url(#${h})`} stroke={C.ink} strokeWidth="2.5" />
      ))}
      <path d="M8 22 V108 M112 22 V108" stroke={C.ink} strokeWidth="4" />
    </>
  ),
  lanes: (h) => (
    <>
      {[20, 50, 80].map((y) => (
        <g key={y}>
          {Array.from({ length: 9 }).map((_, i) => (
            <ellipse key={i} cx={14 + i * 12} cy={y + 10} rx="6" ry="8" fill={i % 3 === 0 ? `url(#${h})` : C.paper} stroke={C.ink} strokeWidth="2.5" />
          ))}
        </g>
      ))}
    </>
  ),
  calendar: (h) => (
    <>
      <rect x="16" y="24" width="88" height="80" rx="6" fill={C.paper} stroke={C.ink} strokeWidth="4" />
      <rect x="16" y="24" width="88" height="20" fill={`url(#${h})`} stroke={C.ink} strokeWidth="4" />
      <path d="M38 14 V32 M82 14 V32" stroke={C.ink} strokeWidth="5" strokeLinecap="round" />
      {[0, 1, 2].map((r) => [0, 1, 2, 3].map((c) => (
        <rect key={`${r}${c}`} x={26 + c * 19} y={52 + r * 16} width="11" height="9" fill={(r + c) % 3 ? `url(#${h})` : C.ink} />
      )))}
    </>
  ),
  pencil: (h) => (
    <>
      <path d="M24 96 L34 70 L88 16 L104 32 L50 86 Z" fill={`url(#${h})`} stroke={C.ink} strokeWidth="4" strokeLinejoin="round" />
      <path d="M24 96 L34 70 L50 86 Z" fill={C.paper} stroke={C.ink} strokeWidth="4" strokeLinejoin="round" />
      <path d="M78 26 L94 42" stroke={C.ink} strokeWidth="4" />
    </>
  ),
  chat: (h) => (
    <>
      <path d="M14 22 H106 V80 H52 L30 100 V80 H14 Z" fill={`url(#${h})`} stroke={C.ink} strokeWidth="4" strokeLinejoin="round" />
      <rect x="28" y="38" width="64" height="8" fill={C.paper} />
      <rect x="28" y="54" width="44" height="8" fill={C.paper} />
    </>
  ),
};

export const Icon: React.FC<{ name: string; size?: number; style?: React.CSSProperties }> = ({ name, size = 120, style }) => {
  const id = `h-${name}`;
  const draw = paths[name] ?? paths.stopwatch;
  return (
    <svg width={size} height={size} viewBox="0 0 120 120" style={style}>
      <defs><Hatch id={id} /></defs>
      {draw(id)}
    </svg>
  );
};
