import type {CSSProperties, ReactNode} from 'react';
import {Easing} from 'remotion';
import {resolve, stack, type VideoTheme} from '../../kit/theme';
import {C, data, GlyphPaths, glyphVB, Placed} from '../../arena/parts';
import baseTheme from '../../explainer/theme.json';
import metrics from './metrics.json';

// Video 3's type and marks. ARENA's one typeface is Sora: display in Sora 800 capitals, set in SVG on a baseline so
// a word's ink lands exactly where it is asked to: metrics.json (tools/metrics.py, HarfBuzz) gives every glyph's
// advance and ink bounds and the kerning, so a huge word is sized to an exact ink width with no measuring in the page.

export const THEME: VideoTheme = resolve({
  ...(baseTheme as Parameters<typeof resolve>[0]),
  color: {...(baseTheme as any).color, paper: C.night, dark: {...(baseTheme as any).color.dark, paper: C.black}},
  motion: {...(baseTheme as any).motion, blur: {whip: 6, move: 6}},
  font: {
    display: {family: 'Sora', weight: 800, fallback: 'Arial, sans-serif', src: {file: 'fonts/Sora.ttf'}, licence: 'ofl'},
    text: {family: 'Sora', weight: 400, fallback: 'Arial, sans-serif', src: {file: 'fonts/Sora.ttf'}, licence: 'ofl'},
  },
} as Parameters<typeof resolve>[0]);

export const DISPLAY = stack(THEME.font.display);
export const TEXT = stack(THEME.font.text);
export const CAPS: CSSProperties = {fontFamily: DISPLAY, fontVariationSettings: "'wght' 800", fontWeight: 800, letterSpacing: 0, fontKerning: 'normal'};

export const settle = Easing.bezier(0.16, 1, 0.3, 1);
export const glide = Easing.bezier(0.83, 0, 0.17, 1);
export const exitE = Easing.bezier(0.6, 0, 1, 0.6);
export const resolveE = Easing.bezier(0.25, 0.6, 0.15, 1);

const G = metrics.glyphs as Record<string, {adv: number; l: number; r: number}>;
const K = metrics.kern as Record<string, number>;
export const CAP = metrics.cap; // cap height, in em

/** A string's advance, and its ink from the first glyph's left edge to the last glyph's right edge, in em. */
export function em(s: string) {
  let adv = 0;
  for (let i = 0; i < s.length; i++) {
    const g = G[s[i]];
    if (!g) throw new Error(`No metrics for "${s[i]}" in "${s}": add it to tools/metrics.py`);
    adv += g.adv + (i ? K[s[i - 1] + s[i]] ?? 0 : 0);
  }
  const l = G[s[0]].l, r = G[s[s.length - 1]].r;
  return {adv, l, r, ink: adv - l - r};
}
/** The size at which a string's ink is `w` px wide. */
export const fit = (s: string, w: number) => w / em(s).ink;

/**
 * A display word in SVG: its ink's left edge at x (or its right edge, or its centre), its baseline at y. Draw it
 * inside a full-frame <svg>.
 */
export function Word({text, x, y, size, fill, align = 'left', style, opacity}: {
  text: string; x: number; y: number; size: number; fill: string; align?: 'left' | 'right' | 'center'; style?: CSSProperties; opacity?: number;
}) {
  const m = em(text);
  const left = align === 'left' ? x - m.l * size : align === 'right' ? x - (m.adv - m.r) * size : x - (m.l + m.ink / 2) * size;
  return <text x={left} y={y} fill={fill} opacity={opacity} style={{...CAPS, fontSize: size, ...style}}>{text}</text>;
}

/** A window that only shows what falls inside it: for masked reveals. Static, so blur samples share it. */
export function Mask({id, x, y, w, h, children}: {id: string; x: number; y: number; w: number; h: number; children: ReactNode}) {
  return (
    <g>
      <defs><clipPath id={id}><rect x={x} y={y} width={w} height={h}/></clipPath></defs>
      <g clipPath={`url(#${id})`}>{children}</g>
    </g>
  );
}

/** A full-frame SVG layer in frame pixels. */
export const Layer = ({children, style}: {children: ReactNode; style?: CSSProperties}) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', ...style}}>{children}</svg>
);

// ---------- the marks (src/arena/marks.json, from the D4 build files; never redrawn) ----------

const MARK = data('d4').mark;
const MVB = MARK.viewBox as [number, number, number, number];
/** The pin's tip and the live light's centre, in the mark's own units (mark.svg: the tip at 24, 46.5). */
export const TIP: [number, number] = [24, 46.5];
const LIGHT: [number, number, number] = [40.5, 5.5, 4.25];

/**
 * The pin, exactly as built: chalk ink and the live light in LIVE green. Placed by its tip at (x, y), `h` px tall.
 * `dot` (0 to 1) brings the light on, scaled about its own centre; `ring` (0 to 1) sends one pulse out of it.
 */
export function Pin({x, y, h, dot = 1, ring = 0, ink = C.chalk, opacity = 1}: {x: number; y: number; h: number; dot?: number; ring?: number; ink?: string; opacity?: number}) {
  const k = h / MVB[3];
  const left = x - (TIP[0] - MVB[0]) * k, top = y - (TIP[1] - MVB[1]) * k;
  const lx = (LIGHT[0] - MVB[0]) * k, ly = (LIGHT[1] - MVB[1]) * k;
  return (
    <div style={{position: 'absolute', left, top, width: MVB[2] * k, height: h, opacity}}>
      <Placed vb={MVB} k={k} left={0} top={0}>
        <GlyphPaths g={{parts: MARK.parts} as never} paint={{ground: 'none', ink, live: C.live}} only="ink"/>
        {dot > 0 && <g transform={`translate(${LIGHT[0]} ${LIGHT[1]}) scale(${dot}) translate(${-LIGHT[0]} ${-LIGHT[1]})`}>
          <GlyphPaths g={{parts: MARK.parts} as never} paint={{ground: 'none', ink, live: C.live}} only="live"/>
        </g>}
      </Placed>
      {ring > 0 && ring < 1 && <div style={{position: 'absolute', left: lx, top: ly, width: 0, height: 0}}>
        <div style={{position: 'absolute', left: -LIGHT[2] * k, top: -LIGHT[2] * k, width: LIGHT[2] * 2 * k, height: LIGHT[2] * 2 * k, borderRadius: '50%',
          border: `${Math.max(2, h * 0.025)}px solid ${C.live}`, boxSizing: 'border-box', transform: `scale(${1 + ring * 3.2})`, opacity: 1 - ring}}/>
      </div>}
    </div>
  );
}

/** The ARENA lockup (the build's lockup.svg) on a dark ground: chalk ink, the live light green. `show(i)` gives each
 * glyph (0 is the mark, 1 to 5 the letters) its reveal, 0 to 1: it rises into a window at its own baseline. */
export function Lockup({x, y, w, show = () => 1}: {x: number; y: number; w: number; show?: (i: number) => number}) {
  const L = data('d4').lockup, vb = L.viewBox;
  const k = w / vb[2];
  return (
    <svg viewBox={vb.join(' ')} width={vb[2] * k} height={vb[3] * k} style={{position: 'absolute', left: x, top: y, overflow: 'visible'}}>
      <defs><clipPath id="lockup-window"><rect x={vb[0] - 400} y={vb[1] - 400} width={vb[2] + 800} height={vb[3] + 400}/></clipPath></defs>
      <g clipPath="url(#lockup-window)">
        {L.glyphs.map((g, i) => {
          const p = Math.max(0, Math.min(1, show(i)));
          const gv = glyphVB(g);
          return (
            <g key={i} transform={`translate(0 ${(1 - p) * gv[3] * 1.15})`} opacity={p > 0 ? 1 : 0}>
              <GlyphPaths g={g} paint={{ground: 'none', ink: C.chalk, live: C.live}}/>
            </g>
          );
        })}
      </g>
    </svg>
  );
}
export const lockupAspect = () => {
  const vb = data('d4').lockup.viewBox;
  return vb[3] / vb[2];
};
