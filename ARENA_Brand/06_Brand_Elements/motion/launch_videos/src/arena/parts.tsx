import type {CSSProperties, ReactNode} from 'react';
import {Easing} from 'remotion';
import marksJson from './marks.json';

// Shared ARENA parts: the brand colours, the build SVGs as React (from marks.json, written by
// tools/extract_marks.py), the status badges (tools/r2_tokens.py, badge()), the pixel poses and the app icon tile.

export const C = {
  black: '#0A0B0A', night: '#0F3B2B', pitch: '#1F9D63', live: '#22E27A', chalk: '#F3F1EA', mint: '#DDEFE4',
  pixel: '#B8FF2C',
  // Status colours: only inside the status system.
  full: '#F5A524', ask: '#8A918D', closed: '#E5484D',
} as const;

export type Box = [number, number, number, number];
type Part = {d: string; fill: string; box: Box};
export type Glyph = {box: Box; parts: Part[]};
export type Lockup = {viewBox: Box; glyphs: Glyph[]};
type DirData = {folder: string; title: string; idea: string; kind: string; mark: {viewBox: Box; parts: {fill: string; d: string}[]}; lockup: Lockup};
type Pose = {viewBox: Box; parts: {fill: string; d: string}[]; cells: [number, number][]};

const M = marksJson as unknown as Record<string, DirData> & {poses: Record<string, Pose>};
export const data = (id: string) => M[id] as DirData;
export const POSES = M.poses;

/** Colours for drawing a build SVG: its black becomes `ink`, its live green `live`, its pitch green `dot`. */
export type Paint = {ink: string; live: string; ground: string; dot?: string};
export const paintOf = (fill: string, p: Paint) => {
  const f = fill.toUpperCase();
  // Match Day's full stop is pitch green on light grounds and live green on dark ones.
  if (f === '#1F9D63') return p.dot ?? p.live;
  return f === '#22E27A' ? p.live : p.ink;
};

/** One glyph's parts, grouped by colour so holes keep their winding. */
export function GlyphPaths({g, paint, style, only}: {g: Glyph; paint: Paint; style?: CSSProperties; only?: 'ink' | 'live'}) {
  const byFill = new Map<string, string>();
  for (const p of g.parts) {
    const col = paintOf(p.fill, paint);
    if (only === 'ink' && p.fill.toUpperCase() === '#22E27A') continue;
    if (only === 'live' && p.fill.toUpperCase() !== '#22E27A') continue;
    byFill.set(col + '|' + p.fill, (byFill.get(col + '|' + p.fill) ?? '') + p.d);
  }
  return <g style={style}>{[...byFill].map(([k, d]) => <path key={k} d={d} fill={k.split('|')[0]}/>)}</g>;
}

/** A box fitted into another, centred, keeping its aspect. Returns the scale and the top-left. */
export function fit(src: Box, cx: number, cy: number, w: number, h: number) {
  const k = Math.min(w / src[2], h / src[3]);
  return {k, left: cx - (src[2] * k) / 2, top: cy - (src[3] * k) / 2, w: src[2] * k, h: src[3] * k};
}

/** An SVG placed so its viewBox `vb` lands at (left, top) at scale k. */
export function Placed({vb, k, left, top, children, style}: {vb: Box; k: number; left: number; top: number; children: ReactNode; style?: CSSProperties}) {
  return (
    <svg viewBox={vb.join(' ')} width={vb[2] * k} height={vb[3] * k} style={{position: 'absolute', left, top, overflow: 'visible', ...style}}>
      {children}
    </svg>
  );
}

/** The glyph's own box as a viewBox. */
export const glyphVB = (g: Glyph): Box => [g.box[0], g.box[1], g.box[2] - g.box[0], g.box[3] - g.box[1]];

/** The app icon: the mark on its tile, the mark kept to 54% of the tile so it never crowds the edge. */
export function IconTile({id, size, paint, radius = 0.225, style}: {id: string; size: number; paint: Paint; radius?: number; style?: CSSProperties}) {
  const g = data(id).lockup.glyphs[0];
  const vb = glyphVB(g);
  const f = fit(vb, size / 2, size / 2, size * 0.54, size * 0.54);
  return (
    <div style={{position: 'relative', width: size, height: size, borderRadius: size * radius, background: paint.ground, overflow: 'hidden', flex: 'none', ...style}}>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top}><GlyphPaths g={g} paint={paint}/></Placed>
    </div>
  );
}

// ---- status badges (tools/r2_tokens.py) ----

export type Status = 'live' | 'available' | 'booked' | 'full' | 'ask' | 'closed';
const STATUS: Record<Status, {fill: string; glyph: string | null; outline: boolean}> = {
  live: {fill: C.live, glyph: 'pulse', outline: false},
  available: {fill: C.pitch, glyph: null, outline: true},
  booked: {fill: C.pitch, glyph: 'tick', outline: false},
  full: {fill: C.full, glyph: 'bars', outline: false},
  ask: {fill: C.ask, glyph: 'ask', outline: false},
  closed: {fill: C.closed, glyph: 'closed', outline: false},
};

function BadgeGlyph({kind, col}: {kind: string; col: string}) {
  const cx = 12, cy = 12, w = 2.4;
  if (kind === 'pulse') return <><circle cx={cx} cy={cy} r={2.6} fill={col}/><circle cx={cx} cy={cy} r={6.2} fill="none" stroke={col} strokeWidth={1.9}/></>;
  if (kind === 'tick') return <path d={`M${cx - 5} ${cy + 0.2} L${cx - 1.4} ${cy + 3.6} L${cx + 5.2} ${cy - 3.6}`} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round"/>;
  if (kind === 'bars') return <>{[0, 1, 2].map(i => <rect key={i} x={cx - 5.6 + i * 4.2} y={cy + 4.6 - (3 + i * 2.6)} width={2.6} height={3 + i * 2.6} rx={0.8} fill={col}/>)}</>;
  if (kind === 'ask') return <><path d={`M${cx - 3.2} ${cy - 2.6} a3.3 3.3 0 1 1 4.6 3.0 c-1.2 0.6 -1.4 1.2 -1.4 2.4`} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round"/><circle cx={cx} cy={cy + 5.4} r={1.35} fill={col}/></>;
  if (kind === 'closed') return <path d={`M${cx - 5} ${cy} H${cx + 5}`} stroke={col} strokeWidth={w * 1.15} strokeLinecap="round"/>;
  return null;
}

export function Badge({status, size, style}: {status: Status; size: number; style?: CSSProperties}) {
  const s = STATUS[status];
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{display: 'block', overflow: 'visible', flex: 'none', ...style}}>
      {s.outline ? <circle cx={12} cy={12} r={10.4} fill="none" stroke={s.fill} strokeWidth={3.2}/> : <circle cx={12} cy={12} r={12} fill={s.fill}/>}
      {s.glyph && <BadgeGlyph kind={s.glyph} col={C.black}/>}
    </svg>
  );
}

/** The pixel direction's status poses: the pin changes face per status. */
export function PoseIcon({status, size, style}: {status: Status; size: number; style?: CSSProperties}) {
  const p = POSES[status];
  return (
    <svg width={size} height={size * (p.viewBox[3] / p.viewBox[2])} viewBox={p.viewBox.join(' ')} style={{display: 'block', overflow: 'visible', flex: 'none', ...style}}>
      {p.parts.map((q, i) => <path key={i} d={q.d} fill={q.fill}/>)}
    </svg>
  );
}

// ---- motion helpers ----

/** A damped spring's position from 0 to 1, as a closed form of time in frames: for one thing's position only. */
export function springPos(t: number, {freq = 2.2, damping = 0.55, fps = 60} = {}) {
  if (t <= 0) return 0;
  const w = 2 * Math.PI * freq, z = damping, s = t / fps;
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * s) * (Math.cos(wd * s) + ((z * w) / wd) * Math.sin(wd * s));
}

/** A shake from rest: a decaying sine, so it starts at zero displacement. */
export const shake = (t: number, amp: number, freq = 9, decay = 7) => (t <= 0 ? 0 : amp * Math.sin(2 * Math.PI * freq * (t / 60)) * Math.exp(-decay * (t / 60)));

export const easeInCubic = Easing.bezier(0.55, 0, 0.9, 0.45);
export const RAW = M as any;
