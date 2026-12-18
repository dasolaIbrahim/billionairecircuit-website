import type React from "react";
import {AbsoluteFill} from 'remotion';
import {bezier, LINEAR, ramp, whole} from '../kit/motion';
import {mix, type Hex} from '../kit/theme';
import {C, data, easeInCubic, fit, glyphVB, GlyphPaths, Placed, POSES, shake, springPos, type Box, type Paint} from './parts';
import {b, DROP, SHRINK} from './timing';

// Each direction's signature move: how its mark builds in the mark scene, from the idea in its build.json. Each one
// ends on the mark exactly as built, so the scene can shrink it into the app icon. Every value is a function of the
// frame.

export const W = 1350, H = 1080;
/** Symbol marks fit this box in the mark scene; wordmarks are set this wide. */
export const HERO = 500, WORD_W = 1040;

const settle = bezier([0.16, 1, 0.3, 1]), glide = bezier([0.83, 0, 0.17, 1]), resolveE = bezier([0.25, 0.6, 0.15, 1]);

export type SigProps = {frame: number; paint: Paint; fade: number; hideFirst: boolean};

/** Where the symbol mark sits in the mark scene. */
export const heroMark = (id: string) => fit(glyphVB(data(id).lockup.glyphs[0]), W / 2, H / 2, HERO, HERO);
/** Where the wordmark sits in the mark scene. */
export const heroWord = (id: string) => fit(data(id).lockup.viewBox, W / 2, H / 2, WORD_W, 420);

/** Rings that leave the live light on every beat from the drop until the shrink. */
function Rings({frame, cx, cy, r, color}: {frame: number; cx: number; cy: number; r: number; color: string}) {
  const starts = [0, 1, 2, 3].map(i => DROP + i * 30).filter(s => s < SHRINK[0]);
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      {starts.map(s => {
        const p = ramp(frame, [s, s + 50], [0, 1], settle);
        const o = frame < s ? 0 : 0.55 * (1 - ramp(frame, [s, s + 50], [0, 1], LINEAR));
        return <circle key={s} cx={cx} cy={cy} r={r * (1 + 2.4 * p)} fill="none" stroke={color} strokeWidth={3} opacity={o}/>;
      })}
    </svg>
  );
}

// ---- 1 · Court Lines: court lines draw on and become the letters; the lane line lights up ----

export function CourtLines({frame, paint, fade, hideFirst}: SigProps) {
  const L = data('d1').lockup, f = heroWord('d1');
  const vb = L.viewBox;
  const guide = ramp(frame, [b(6), b(7.4)], [0, 1], glide);
  const guideOut = 1 - ramp(frame, [b(10.2), b(11.8)], [0, 1], LINEAR);
  const lines = [f.top, f.top + f.h, f.top + f.h * 0.565];
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {lines.map((y, i) => {
          const g = ramp(frame, [b(6) + i * 8, b(7.4) + i * 8], [0, 1], glide);
          return <line key={i} x1={-20} x2={-20 + (W + 40) * g} y1={y} y2={y} stroke={paint.ink} strokeWidth={4} opacity={0.5 * guideOut * fade * (guide > 0 ? 1 : 0)}/>;
        })}
      </svg>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top}>
        {L.glyphs.map((g, i) => {
          if (i === 0 && hideFirst) return null;
          const at = b(6.4) + i * 9;
          const draw = ramp(frame, [at, at + 44], [0, 1], resolveE);
          const fill = ramp(frame, [b(8.4) + i * 8, b(8.4) + i * 8 + 30], [0, 1], LINEAR);
          const ink = g.parts.filter(p => p.fill.toUpperCase() !== '#22E27A').map(p => p.d).join('');
          const arm = g.parts.find(p => p.fill.toUpperCase() === '#22E27A');
          const lit = ramp(frame, [DROP - 3, DROP + 6], [0, 1], LINEAR);
          return (
            <g key={i} opacity={i === 0 ? 1 : fade}>
              <path d={ink} fill={paint.ink} fillOpacity={fill}/>
              <path d={ink} fill="none" stroke={paint.ink} strokeWidth={2} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} opacity={1 - fill}/>
              {arm && <>
                <path d={arm.d} style={{fill: mix(paint.ink as Hex, paint.live as Hex, lit)}} fillOpacity={fill}/>
                <path d={arm.d} fill="none" stroke={paint.ink} strokeWidth={2} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} opacity={1 - fill}/>
              </>}
            </g>
          );
        })}
      </Placed>
    </AbsoluteFill>
  );
}

// ---- 2 · Match Day: the letters slam onto the poster one by one, the poster shakes on each ----

// The five letters slam on the half beats; the full stop slams down on the drop.
export const SLAMS = [...[0, 1, 2, 3, 4].map(i => b(6.5) + i * 15), DROP];

export function MatchDay({frame, paint, fade, hideFirst}: SigProps) {
  const L = data('d2').lockup, f = heroWord('d2');
  const sx = SLAMS.reduce((a, s) => a + shake(frame - s, 9), 0);
  const sy = SLAMS.reduce((a, s) => a + shake(frame - s, 6, 11, 8), 0);
  const tag = (at: number, x: number, y: number, align: 'left' | 'right', a: string, bb: string) => {
    const p = ramp(frame, [at, at + 22], [0, 1], settle);
    return (
      <div style={{position: 'absolute', left: align === 'left' ? x : undefined, right: align === 'right' ? W - x : undefined, top: y, textAlign: align,
        fontFamily: '"Inter Tight (video)", sans-serif', fontWeight: 500, fontSize: 30, lineHeight: 1.3, color: paint.ink,
        opacity: ramp(frame, [at, at + 8], [0, 1]) * fade, transform: `translateY(${(1 - p) * 30}px)`}}>
        <div style={{fontFamily: '"Archivo (video)", sans-serif', fontVariationSettings: "'wdth' 125, 'wght' 800", fontWeight: 800, textTransform: 'uppercase'}}>{a}</div><div>{bb}</div>
      </div>
    );
  };
  const rule = ramp(frame, [b(9.2), b(10)], [0, 1], resolveE);
  return (
    <AbsoluteFill style={{transform: `translate(${sx}px, ${sy}px)`}}>
      {tag(b(8.7), 150, 140, 'left', 'Saturday', '7 pm kick-off')}
      {tag(b(8.9), W - 150, 140, 'right', 'Yaba', 'Lagos')}
      {tag(b(9.1), 150, H - 140 - 78, 'left', 'Five a side', 'Pitch 2')}
      {tag(b(9.3), W - 150, H - 140 - 78, 'right', '10 v 10', 'Bring a friend')}
      <div style={{position: 'absolute', left: f.left, top: f.top + f.h + 44, width: f.w * rule, height: 8, background: paint.ink, opacity: fade}}/>
      <Placed vb={L.viewBox} k={f.k} left={f.left} top={f.top}>
        {L.glyphs.map((g, i) => {
          if (i === 0 && hideFirst) return null;
          const land = SLAMS[i];
          const p = ramp(frame, [land - 9, land], [0, 1], easeInCubic);
          const s = 1 + 0.8 * (1 - p);
          const cx = (g.box[0] + g.box[2]) / 2, cy = (g.box[1] + g.box[3]) / 2;
          const o = ramp(frame, [land - 9, land - 5], [0, 1], LINEAR);
          return <g key={i} opacity={o * (i === 0 ? 1 : fade)} transform={`translate(${cx} ${cy}) scale(${s}) translate(${-cx} ${-cy})`}><GlyphPaths g={g} paint={paint}/></g>;
        })}
      </Placed>
    </AbsoluteFill>
  );
}
export const matchDayBlur = (f: number) => (SLAMS.some(s => f > s - 10 && f < s + 1) ? 8 : 1);

// ---- 3 · Pixel Scoreboard: the pin scans on like an LED board, its live pixels blink ----

const STEP = 2.75;
export function PixelScoreboard({frame, paint, fade}: SigProps) {
  // The pose files use the 48 grid; the mark's box is the available pose's cells.
  const cells = POSES.available.cells;
  const sparkle = POSES.live.cells.filter(([i, j]) => !cells.some(([a, c]) => a === i && c === j));
  const vb: Box = [2.75, 2.75, 38.5, 44];
  const f = fit(vb, W / 2, H / 2, HERO, HERO);
  const cell = STEP * f.k;
  // The board: dim LEDs on the same grid, across the frame.
  const i0 = Math.floor((-f.left) / cell) - 2, i1 = Math.ceil((W - f.left) / cell) + 1;
  const j0 = Math.floor((-f.top) / cell) - 2, j1 = Math.ceil((H - f.top) / cell) + 1;
  const ox = f.left - 2.75 * f.k, oy = f.top - 2.75 * f.k;
  const board = ramp(frame, [b(6.6), b(7.4)], [0, 1], LINEAR) * (1 - ramp(frame, [b(11.2), b(12)], [0, 1], LINEAR));
  const gap = 1 - ramp(frame, [b(11), b(12)], [0, 1], resolveE); // the LED gaps close as it becomes the mark
  const sz = 0.8 + 0.22 * (1 - gap);
  const dim: React.ReactElement[] = [];
  for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) {
    const wave = 0.5 + 0.5 * Math.sin(i * 0.45 + j * 0.3 - frame * 0.07);
    dim.push(<rect key={`${i}.${j}`} x={i * cell + (1 - 0.8) / 2 * cell} y={j * cell + (1 - 0.8) / 2 * cell} width={cell * 0.8} height={cell * 0.8} rx={cell * 0.12}
      fill={paint.ink} opacity={(0.05 + 0.05 * wave) * board}/>);
  }
  const lit = cells.map(([i, j]) => {
    const t = b(6.7) + j * 5 + i * 0.7;
    const o = ramp(frame, [t, t + 9], [0, 1], LINEAR);
    // A hot flash as each LED comes on, settling to its level.
    const hot = ramp(frame, [t, t + 6], [0, 1], LINEAR) * ramp(frame, [t + 6, t + 20], [1, 0], LINEAR);
    return <rect key={`${i}.${j}`} x={i * cell + (1 - sz) / 2 * cell} y={j * cell + (1 - sz) / 2 * cell} width={cell * sz} height={cell * sz} rx={cell * 0.12 * gap}
      style={{fill: mix(paint.ink as Hex, C.chalk, hot * 0.6)}} opacity={o}/>;
  });
  const sp = sparkle.map(([i, j], n) => {
    const on = ramp(frame, [DROP - 2 + n * 3, DROP + 3 + n * 3], [0, 1], LINEAR);
    const ph = ((frame - DROP) % 30 + 30) % 30;
    const blink = frame < DROP + 30 ? 1 : 1 - 0.9 * Math.max(0, 1 - Math.abs(ph - 15) / 7);
    return <rect key={`s${n}`} x={i * cell + 0.1 * cell} y={j * cell + 0.1 * cell} width={cell * 0.8} height={cell * 0.8} rx={cell * 0.12} fill={paint.ink}
      opacity={on * blink * (1 - ramp(frame, [SHRINK[0], SHRINK[0] + 14], [0, 1], LINEAR))}/>;
  });
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <g transform={`translate(${ox} ${oy})`}>{dim}{lit}{sp}</g>
      </svg>
      <div style={{position: 'absolute', opacity: fade}}/>
    </AbsoluteFill>
  );
}

// ---- 4 · Live Pin: the map zooms in, the pin drops into a court, the live light switches on ----

const STREETS: [number, number, number, number, number][] = (() => {
  // A street grid around a target court at (0, 0), in map pixels; bent here and there so it isn't graph paper.
  const out: [number, number, number, number, number][] = [];
  for (let k = -7; k <= 7; k++) {
    const jx = Math.sin(k * 1.7) * 40, jy = Math.cos(k * 2.3) * 40;
    out.push([k * 260 + jx, -2200, k * 260 - jx * 1.5, 2200, k % 3 === 0 ? 34 : 16]);
    out.push([-2600, k * 240 + jy, 2600, k * 240 - jy * 1.2, k % 4 === 1 ? 34 : 16]);
  }
  out.push([-2600, -1400, 2600, 1500, 44]); // an expressway across
  return out;
})();
const COURTS: [number, number, number][] = [[0, 0, 0], [-520, -360, 1], [540, -470, 0], [-790, 380, 1], [780, 330, 0], [260, 720, 1], [-260, -860, 0], [1040, -120, 1]];

export function LivePin({frame, paint, fade}: SigProps) {
  const g = data('d4').lockup.glyphs[0];
  const f = heroMark('d4');
  const vb = glyphVB(g);
  const ink = g.parts.filter(p => p.fill.toUpperCase() !== '#22E27A');
  const tip = {x: f.left + ((ink.reduce((a, p) => a + (p.box[0] + p.box[2]) / 2, 0) / ink.length) - vb[0]) * f.k, y: f.top + (Math.max(...ink.map(p => p.box[3])) - vb[1]) * f.k};
  const dotP = g.parts.find(p => p.fill.toUpperCase() === '#22E27A')!;
  const dot = {x: f.left + ((dotP.box[0] + dotP.box[2]) / 2 - vb[0]) * f.k, y: f.top + ((dotP.box[1] + dotP.box[3]) / 2 - vb[1]) * f.k, r: ((dotP.box[2] - dotP.box[0]) / 2) * f.k};
  // The map zooms in on the court under the pin's tip.
  const zoom = ramp(frame, [b(6), b(9.4)], [0.38, 1.25], glide) * ramp(frame, [b(9.4), b(12)], [1, 1.06], LINEAR);
  const mapO = (1 - ramp(frame, [b(11.2), b(12)], [0, 1], LINEAR)) * fade;
  const drop = springPos(frame - b(8.3), {freq: 2.0, damping: 0.5});
  const pinY = (1 - drop) * -(tip.y + 60);
  const pinO = frame < b(8.3) ? 0 : 1;
  const light = ramp(frame, [DROP - 4, DROP + 10], [0, 1], settle);
  const street = mix(C.night, C.chalk, 0.1), block = mix(C.night, C.chalk, 0.05);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: mapO}}>
        <g transform={`translate(${tip.x} ${tip.y}) scale(${zoom})`}>
          {STREETS.map(([x1, y1, x2, y2, w], i) => <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={street} strokeWidth={w} strokeLinecap="round"/>)}
          {COURTS.map(([x, y, rot], i) => {
            const target = i === 0;
            const w = 200, h = 120;
            const on = target ? ramp(frame, [b(9), b(9.6)], [0, 1], LINEAR) : 0;
            return (
              <g key={i} transform={`translate(${x} ${y}) rotate(${rot ? 90 : 0})`}>
                <rect x={-w / 2 - 14} y={-h / 2 - 14} width={w + 28} height={h + 28} rx={10} fill={block}/>
                <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={4} style={{fill: mix(C.night, C.pitch, 0.55 + 0.45 * on)}} stroke={paint.ink} strokeOpacity={0.5} strokeWidth={3}/>
                <line x1={0} y1={-h / 2} x2={0} y2={h / 2} stroke={paint.ink} strokeOpacity={0.5} strokeWidth={3}/>
                <circle cx={0} cy={0} r={22} fill="none" stroke={paint.ink} strokeOpacity={0.5} strokeWidth={3}/>
                {!target && <circle cx={w / 2 - 10} cy={-h / 2 + 10} r={12} fill={paint.live} opacity={0.35 + 0.35 * Math.sin(frame * 0.09 + i * 1.3)}/>}
              </g>
            );
          })}
        </g>
      </svg>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top + pinY} style={{opacity: pinO}}>
        <GlyphPaths g={g} paint={paint} only="ink"/>
        <g transform={`translate(${(dotP.box[0] + dotP.box[2]) / 2} ${(dotP.box[1] + dotP.box[3]) / 2}) scale(${light}) translate(${-(dotP.box[0] + dotP.box[2]) / 2} ${-(dotP.box[1] + dotP.box[3]) / 2})`}>
          <GlyphPaths g={g} paint={paint} only="live"/>
        </g>
      </Placed>
      <Rings frame={frame} cx={dot.x} cy={dot.y} r={dot.r} color={paint.live}/>
    </AbsoluteFill>
  );
}
export const livePinBlur = (f: number) => (f > b(8.3) && f < b(8.3) + 22 ? 8 : 1);

// ---- 5 · Convergence Crest: the bracket draws left to right, the winner's dot lights ----

type R = [number, number, number, number, number, 'r' | 'd' | 'u']; // x y w h start(frames) grow direction
const BRACKET: R[] = [
  [1.4, 5.4, 17.2, 5.2, b(6.2), 'r'], [1.4, 15.4, 17.2, 5.2, b(6.2) + 9, 'r'], [1.4, 27.4, 17.2, 5.2, b(6.2) + 18, 'r'], [1.4, 37.4, 17.2, 5.2, b(6.2) + 27, 'r'],
  [13.4, 10.5, 5.2, 5.0, b(7.3), 'd'], [13.4, 32.5, 5.2, 5.0, b(7.3) + 4, 'd'],
  [18.5, 10.4, 12.1, 5.2, b(7.8), 'r'], [18.5, 32.4, 12.1, 5.2, b(7.8) + 4, 'r'],
  [25.4, 10.4, 5.2, 13.7, b(8.5), 'd'], [25.4, 23.9, 5.2, 13.7, b(8.5), 'u'],
  [30.5, 21.4, 9.1, 5.2, b(9.2), 'r'],
];
export function ConvergenceCrest({frame, paint}: SigProps) {
  const vb: Box = [1.4, 5.4, 45.6, 37.2];
  const f = fit(vb, W / 2, H / 2, HERO, HERO);
  const light = ramp(frame, [DROP - 4, DROP + 10], [0, 1], settle);
  // The camera follows the bracket left to right as it converges.
  const pan = ramp(frame, [b(6), b(10.4)], [260, 0], glide);
  return (
    <AbsoluteFill style={{transform: `translateX(${pan}px)`}}>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top}>
        {BRACKET.map(([x, y, w, h, at, dir], i) => {
          const p = ramp(frame, [at, at + 28], [0, 1], resolveE);
          if (p <= 0) return null;
          const e = 0.04; // overlap so neighbours never show a seam
          if (dir === 'r') return <rect key={i} x={x - e} y={y - e} width={(w + 2 * e) * p} height={h + 2 * e} fill={paint.ink}/>;
          if (dir === 'd') return <rect key={i} x={x - e} y={y - e} width={w + 2 * e} height={(h + 2 * e) * p} fill={paint.ink}/>;
          return <rect key={i} x={x - e} y={y + h + e - (h + 2 * e) * p} width={w + 2 * e} height={(h + 2 * e) * p} fill={paint.ink}/>;
        })}
        <circle cx={42} cy={24} r={5 * light} fill={paint.live}/>
      </Placed>
      <Rings frame={frame} cx={f.left + (42 - 1.4) * f.k} cy={f.top + (24 - 5.4) * f.k} r={5 * f.k} color={paint.live}/>
    </AbsoluteFill>
  );
}

// ---- 6 · Pin in the A: a pin drops into the first A, the live light lands in the last A ----

export const PIN_LAND = b(8.3);
export function PinInTheA({frame, paint, fade, hideFirst}: SigProps) {
  const L = data('d6').lockup, f = heroWord('d6');
  const [a0, , , , a4] = L.glyphs;
  const outer = a0.parts[0].d, pin = a0.parts[1];
  const pinFall = springPos(frame - b(7.4), {freq: 2.1, damping: 0.52});
  const pinCol = mix(paint.live as Hex, paint.ground as Hex, ramp(frame, [PIN_LAND + 8, PIN_LAND + 22], [0, 1], LINEAR));
  const swapped = frame >= PIN_LAND + 22;
  const dotP = a4.parts.find(p => p.fill.toUpperCase() === '#22E27A')!;
  const dotFall = ramp(frame, [DROP - 22, DROP], [0, 1], easeInCubic);
  const dcx = (dotP.box[0] + dotP.box[2]) / 2, dcy = (dotP.box[1] + dotP.box[3]) / 2;
  const rise = (i: number) => {
    const at = b(6) + i * 5;
    return {o: ramp(frame, [at, at + 8], [0, 1], LINEAR), y: (1 - ramp(frame, [at, at + 24], [0, 1], settle)) * 40};
  };
  return (
    <AbsoluteFill>
      <Placed vb={L.viewBox} k={f.k} left={f.left} top={f.top}>
        {L.glyphs.map((g, i) => {
          const r = rise(i);
          if (i === 0) {
            if (hideFirst) return null;
            return (
              <g key={i} opacity={r.o} transform={`translate(0 ${r.y / f.k})`}>
                {swapped ? <GlyphPaths g={g} paint={paint}/> : <path d={outer} fill={paint.ink}/>}
                {!swapped && frame >= b(7.4) && <path d={pin.d} style={{fill: pinCol}} transform={`translate(0 ${(1 - pinFall) * -(f.top / f.k + 110)})`}/>}
              </g>
            );
          }
          return (
            <g key={i} opacity={r.o * fade} transform={`translate(0 ${r.y / f.k})`}>
              <GlyphPaths g={g} paint={paint} only="ink"/>
              {i === 4 && frame >= DROP - 22 && <path d={dotP.d} fill={paint.live} transform={`translate(0 ${(1 - dotFall) * -(f.top / f.k + 60)})`}/>}
            </g>
          );
        })}
      </Placed>
      <div style={{opacity: fade}}>
        <Rings frame={frame} cx={f.left + (dcx - L.viewBox[0]) * f.k} cy={f.top + (dcy - L.viewBox[1]) * f.k} r={((dotP.box[2] - dotP.box[0]) / 2) * f.k} color={paint.live}/>
      </div>
    </AbsoluteFill>
  );
}
export const pinBlur = (f: number) => ((f > b(7.4) && f < PIN_LAND + 6) || (f > DROP - 22 && f < DROP) ? 8 : 1);

// ---- 7 · Centre Light: the centre circle draws, splits on the halfway line, the spot lights up ----

export function CentreLight({frame, paint}: SigProps) {
  const vb: Box = [2.5, 2.71, 43, 42.58];
  const f = fit(vb, W / 2, H / 2, HERO, HERO);
  const line = ramp(frame, [b(6), b(7.2)], [0, 1], glide);
  const ring = ramp(frame, [b(6.4), b(7.8)], [0, 1], resolveE);
  const thick = ramp(frame, [b(7.8), b(8.8)], [0.7, 10], resolveE);
  const gap = ramp(frame, [b(8.8), b(9.6)], [0, 6], resolveE);
  const lineO = 1 - ramp(frame, [b(8.8), b(9.6)], [0, 1], LINEAR);
  const light = ramp(frame, [DROP - 4, DROP + 10], [0, 1], settle);
  const top = -f.top / f.k - 4, bottom = (H - f.top) / f.k + 4;
  return (
    <AbsoluteFill>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top}>
        <rect x={24 - 0.35} y={top} width={0.7} height={(bottom - top) * line} fill={paint.ink} opacity={lineO * 0.9}/>
        <circle cx={24} cy={24} r={16.5} fill="none" stroke={paint.ink} strokeWidth={thick} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - ring}
          transform="rotate(-90 24 24)"/>
        <rect x={24 - gap / 2} y={0} width={gap} height={48} fill={paint.ground}/>
        <circle cx={24} cy={24} r={5 * light} fill={paint.live}/>
      </Placed>
      <Rings frame={frame} cx={W / 2 + (24 - 24) * f.k} cy={f.top + (24 - 2.71) * f.k} r={5 * f.k} color={paint.live}/>
    </AbsoluteFill>
  );
}

export const HEROES = {CourtLines, MatchDay, PixelScoreboard, LivePin, ConvergenceCrest, PinInTheA, CentreLight};
export {whole};
