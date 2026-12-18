import type React from 'react';
import {C, data, GlyphPaths, Placed} from '../../arena/parts';

// The Live Pin as built (04_Directions/R2/builds/D4_LivePin_4.2/build, read into src/arena/marks.json), in the two
// ways this video uses it:
// - on Black, Night or a dark screen: chalk pin, Signal live dot;
// - on Signal: Black pin, the Signal dot on a Black ring that fills the cut around it (dot radius plus the 2.25-unit
//   cut, as tools/final_mockups.py ring_mark() draws it), so the dot still reads against the green.

export const K = {
  signal: '#22E27A', black: '#0A0B0A', night: '#0F3B2B', chalk: '#F3F1EA', pitch: '#1F9D63',
  // The app's dark surfaces, stepped up from Night (cards, then chips on cards).
  card: '#164A37', raised: '#1F5843',
  muted: 'rgba(243,241,234,0.68)', faint: 'rgba(243,241,234,0.42)', hair: 'rgba(243,241,234,0.12)',
  body: '#121413', // the phone
} as const;

const DOT = 4.25, HALO = 2.25; // the live dot and its cut, in the mark's 48-unit grid

type Ink = 'dark' | 'signal';
const paintFor = (on: Ink) => (on === 'signal' ? {ground: 'none', ink: C.black, live: C.live} : {ground: 'none', ink: K.chalk, live: C.live});

/** The live dot of a glyph: its centre and radius, from the Signal part's box. */
function dotOf(parts: {fill: string; box?: number[]; d: string}[], fallback: [number, number, number]): [number, number, number] {
  const p = parts.find(q => q.fill.toUpperCase() === '#22E27A' && q.box);
  if (!p || !p.box) return fallback;
  const [x0, y0, x1, y1] = p.box;
  return [(x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2];
}

/** The full lockup, `h` tall, with its top-left at (x, y), or centred on x. `dot` scales the live dot and its ring
 * (0 to 1) so the end card can switch the light on. */
export function Lockup({on, x, y, h, center = false, dot = 1, glyphStyle}: {
  on: Ink; x: number; y: number; h: number; center?: boolean; dot?: number; glyphStyle?: (i: number) => React.CSSProperties;
}) {
  const L = data('d4').lockup, vb = L.viewBox;
  const k = h / vb[3];
  const w = vb[2] * k;
  const p = paintFor(on);
  const g0 = L.glyphs[0];
  const [cx, cy, r] = dotOf(g0.parts as never, [-490.05, -830.5, 112.75]);
  const ring = r * (DOT + HALO) / DOT;
  return (
    <Placed vb={vb} k={k} left={center ? x - w / 2 : x} top={y}>
      <GlyphPaths g={g0} paint={p} only="ink" style={glyphStyle?.(0)}/>
      <g transform={`translate(${cx} ${cy}) scale(${dot}) translate(${-cx} ${-cy})`}>
        {on === 'signal' && <circle cx={cx} cy={cy} r={ring} fill={C.black}/>}
        <GlyphPaths g={g0} paint={p} only="live"/>
      </g>
      {L.glyphs.slice(1).map((g, i) => <GlyphPaths key={i} g={g} paint={p} style={glyphStyle?.(i + 1)}/>)}
    </Placed>
  );
}

/** The mark alone, `size` tall. */
export function Pin({on, size, style}: {on: Ink; size: number; style?: React.CSSProperties}) {
  const mk = data('d4').mark, vb = mk.viewBox as [number, number, number, number];
  const k = size / vb[3];
  const p = paintFor(on);
  return (
    <div style={{position: 'relative', width: vb[2] * k, height: size, flex: 'none', ...style}}>
      <Placed vb={vb} k={k} left={0} top={0}>
        {on === 'signal' && <circle cx={40.5} cy={5.5} r={DOT + HALO} fill={C.black}/>}
        <GlyphPaths g={{box: vb, parts: mk.parts} as never} paint={p}/>
      </Placed>
    </div>
  );
}

/** The app icon: Night tile, chalk pin, Signal dot (07_Final_Assets/app-icon). */
export function AppIcon({size, style}: {size: number; style?: React.CSSProperties}) {
  const pin = size * 0.56;
  return (
    <div style={{width: size, height: size, borderRadius: size * 0.225, background: K.night, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none', ...style}}>
      <Pin on="dark" size={pin} style={{marginLeft: pin * 0.06}}/>
    </div>
  );
}
