import type React from 'react';
import type {ReactNode} from 'react';
import {stack, type Face, type VideoTheme} from '../../kit/theme';
import {THEME as BASE} from '../../explainer/video';

// ARENA's one typeface: Sora (public/fonts/Sora.ttf, variable wght 100-800, OFL). Display is Sora 800 in capitals,
// text is Sora 400 with 600 for UI labels. The shared explainer theme still names the old faces, so this video
// keeps its own copy of the theme with Sora in both roles.

const SORA: Face = {family: 'Sora', fallback: 'Arial, sans-serif', src: {file: 'fonts/Sora.ttf'}, licence: 'ofl'};

export const THEME: VideoTheme = {...BASE, font: {display: {...SORA, weight: 800}, text: {...SORA, weight: 400}, mono: BASE.font.mono}};
export const TEXT = stack(THEME.font.text);
export const DISPLAY = stack(THEME.font.display);
/** Display type: Sora ExtraBold, set in capitals by the copy itself. */
export const WIDE: React.CSSProperties = {fontFamily: DISPLAY, fontWeight: 800, letterSpacing: 0};

// Sora has no naira sign (U+20A6). Rather than fall back to another face mid-word, the sign is drawn as Sora's own N
// with two bars across it, measured from the font: N's ink box per weight, bars at 37% and 63% of the cap height
// (0.73 em), each a little lighter than the weight's horizontal strokes. In a box 1 em tall (line-height 1) the
// baseline sits 0.84 em down (ascent 0.97, descent 0.29).
const N_INK: Record<number, [number, number, number]> = {400: [0.106, 0.743, 0.05], 600: [0.09, 0.777, 0.065], 800: [0.074, 0.811, 0.085]};

export function Naira({weight = 600}: {weight?: 400 | 600 | 800}) {
  const [x0, x1, t] = N_INK[weight];
  const bar = (c: number): React.CSSProperties => ({position: 'absolute', left: `${x0 - 0.07}em`, width: `${x1 - x0 + 0.14}em`, top: `${c - t / 2}em`,
    height: `${t}em`, background: 'currentColor'});
  return (
    <span style={{position: 'relative', display: 'inline-block', lineHeight: 1}}>
      N<span style={bar(0.84 - 0.27)}/><span style={bar(0.84 - 0.46)}/>
    </span>
  );
}

/** A string with every ₦ drawn by `Naira`, wrapped in one span so flex layouts keep its spaces. */
export function nr(s: string, weight: 400 | 600 | 800 = 600): ReactNode {
  if (!s.includes('₦')) return s;
  const parts = s.split('₦');
  return <span>{parts.map((p, i) => <span key={i}>{i > 0 && <Naira weight={weight}/>}{p}</span>)}</span>;
}
