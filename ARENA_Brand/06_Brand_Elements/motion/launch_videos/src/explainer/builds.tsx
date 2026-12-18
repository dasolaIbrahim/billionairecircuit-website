import type React from 'react';
import {AbsoluteFill} from 'remotion';
import {bezier, LINEAR, ramp, whole} from '../kit/motion';
import {mix, type Hex} from '../kit/theme';
import {C, data, easeInCubic, fit, glyphVB, GlyphPaths, Placed, POSES, shake, springPos, type Box, type Paint, type Status} from '../arena/parts';
import {DROP} from './timing';

// How each direction's mark is made, in three steps, drawn big in the middle of a 1080x1920 frame. Each build ends
// on the mark exactly as drawn in its build folder. Every value is a function of the frame.

export const W = 1080, H = 1920, CX = 540, CY = 1010;
const settle = bezier([0.16, 1, 0.3, 1]), glide = bezier([0.83, 0, 0.17, 1]), resolveE = bezier([0.25, 0.6, 0.15, 1]);
const lin = LINEAR;

export type BuildProps = {frame: number; paint: Paint};
const isLive = (f: string) => f.toUpperCase() === '#22E27A';
const at = (L: {viewBox: Box}, f: {k: number; left: number; top: number}, x: number, y: number) => ({x: f.left + (x - L.viewBox[0]) * f.k, y: f.top + (y - L.viewBox[1]) * f.k});

/** Rings that leave a live light from the drop. */
export function Rings({frame, cx, cy, r, color, from = DROP, n = 2}: {frame: number; cx: number; cy: number; r: number; color: string; from?: number; n?: number}) {
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      {Array.from({length: n}, (_, i) => from + i * 30).map(s => {
        if (frame < s) return null;
        const p = ramp(frame, [s, s + 34], [0, 1], settle);
        return <circle key={s} cx={cx} cy={cy} r={r * (1 + 2.2 * p)} fill="none" stroke={color} strokeWidth={4} opacity={0.55 * ramp(frame, [s, s + 4], [0, 1], lin) * (1 - ramp(frame, [s, s + 34], [0, 1], lin))}/>;
      })}
    </svg>
  );
}

/** A camera on a layer: scale s about a focus point that lands at the frame's centre. */
// The scale never settles on exactly 1: Chrome draws an identity transform differently (snapped to whole pixels),
// which shows as a one-frame jump at the end of a zoom.
const cam = (s: number, fx: number, fy: number): React.CSSProperties => ({transform: `translate(${CX}px, ${CY}px) scale(${s + 0.0005}) translate(${-fx}px, ${-fy}px)`, transformOrigin: '0 0'});

// ---- 1 · Court Lines: court markings, the key becomes the A, the E's arm is a lane line ----

export function CourtLines({frame, paint}: BuildProps) {
  const L = data('d1').lockup, g0 = L.glyphs[0], vb0 = glyphVB(g0);
  const big = fit(vb0, CX, CY + 30, 560, 560);
  const word = fit(L.viewBox, CX, CY, 820, 400);
  const k = ramp(frame, [290, 326], [0, 1], glide);
  const wk = word.k, w0 = at(L, word, g0.box[0], g0.box[1]);
  const aK = big.k + (wk - big.k) * k, aL = big.left + (w0.x - big.left) * k, aT = big.top + (w0.y - big.top) * k;
  // Court lines around the big A: its base is the baseline, its crossbar the free-throw line.
  const yb = big.top + big.h, cross = big.top + ((-37.5 - g0.box[1]) * big.k);
  const courtO = (1 - 0.6 * ramp(frame, [196, 230], [0, 1], lin)) * (1 - ramp(frame, [290, 310], [0, 1], lin));
  const d = (a: number, z: number) => ramp(frame, [a, z], [0, 1], resolveE);
  const outer = g0.parts[0].d;
  const fillA = ramp(frame, [198, 232], [0, 1], lin);
  const lit = ramp(frame, [DROP - 3, DROP + 6], [0, 1], lin);
  const arc = `M ${CX - 430} ${yb} A 430 430 0 0 1 ${CX + 430} ${yb}`;
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: courtO}}>
        <g fill="none" stroke={paint.ink} strokeWidth={5} strokeLinecap="round">
          <line x1={72} x2={72 + (W - 144) * d(94, 128)} y1={yb} y2={yb}/>
          <line x1={72} x2={72} y1={yb} y2={yb - 860 * d(100, 140)}/>
          <line x1={W - 72} x2={W - 72} y1={yb} y2={yb - 860 * d(100, 140)}/>
          <path d={arc} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d(110, 156)}/>
          <circle cx={CX} cy={cross} r={big.w * 0.42} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d(142, 184)} transform={`rotate(180 ${CX} ${cross})`}/>
        </g>
      </svg>
      <Placed vb={vb0} k={aK} left={aL} top={aT}>
        <path d={outer} fill={paint.ink} fillOpacity={fillA * (1 - 0)}/>
        <path d={g0.parts.slice(1).map(p => p.d).join('')} fill={paint.ground} fillOpacity={fillA}/>
        <path d={g0.parts.map(p => p.d).join('')} fill="none" stroke={paint.ink} strokeWidth={5 / aK} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d(124, 172)} opacity={1 - fillA}/>
      </Placed>
      <Placed vb={L.viewBox} k={word.k} left={word.left} top={word.top}>
        {L.glyphs.slice(1).map((g, j) => {
          const i = j + 1, s = 300 + i * 7;
          const draw = ramp(frame, [s, s + 26], [0, 1], resolveE), fill = ramp(frame, [s + 18, s + 36], [0, 1], lin);
          const ink = g.parts.filter(p => !isLive(p.fill)).map(p => p.d).join('');
          const arm = g.parts.find(p => isLive(p.fill));
          if (frame < s) return null;
          return (
            <g key={i}>
              <path d={ink} fill={paint.ink} fillOpacity={fill}/>
              <path d={ink} fill="none" stroke={paint.ink} strokeWidth={5 / word.k} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} opacity={1 - fill}/>
              {arm && <path d={arm.d} style={{fill: mix(paint.ink as Hex, paint.live as Hex, lit)}} fillOpacity={fill}/>}
            </g>
          );
        })}
      </Placed>
    </AbsoluteFill>
  );
}

// ---- 2 · Match Day: the poster slam, the two-storey a, the full stop on the drop ----

const SLAMS = [0, 1, 2, 3, 4].map(i => 100 + i * 8);
export function MatchDay({frame, paint}: BuildProps) {
  const L = data('d2').lockup, word = fit(L.viewBox, CX, CY, 820, 400);
  const g0 = L.glyphs[0];
  const slams = [...SLAMS, DROP];
  const sx = slams.reduce((a, s) => a + shake(frame - s, 10, 9 / 2, 7), 0);
  // The camera goes in on the a for step two, then back.
  const zin = ramp(frame, [194, 228], [0, 1], glide) * (1 - ramp(frame, [272, 336], [0, 1], glide));
  const a0 = at(L, word, (g0.box[0] + g0.box[2]) / 2, (g0.box[1] + g0.box[3]) / 2);
  const s = 1 + 1.35 * zin;
  const fx = CX + (a0.x - CX) * zin, fy = CY + (a0.y - CY) * zin;
  const tagO = ramp(frame, [140, 150], [0, 1], lin) * (1 - ramp(frame, [186, 196], [0, 1], lin));
  const tag = (x: number, y: number, align: 'left' | 'right', a: string, bb: string, i: number) => (
    <div style={{position: 'absolute', left: align === 'left' ? x : undefined, right: align === 'right' ? W - x : undefined, top: y, textAlign: align, color: paint.ink,
      opacity: tagO * ramp(frame, [140 + i * 3, 150 + i * 3], [0, 1], lin), transform: `translateY(${(1 - ramp(frame, [140 + i * 3, 160 + i * 3], [0, 1], settle)) * 24}px)`}}>
      <div style={{fontFamily: '"Archivo (video)", sans-serif', fontVariationSettings: "'wdth' 125, 'wght' 800", fontWeight: 800, fontSize: 32, textTransform: 'uppercase'}}>{a}</div>
      <div style={{fontFamily: '"Inter Tight (video)", sans-serif', fontSize: 30, marginTop: 4}}>{bb}</div>
    </div>
  );
  // Guides on the a: its top storey and its bowl.
  const gy = (y: number) => at(L, word, 0, y).y;
  const guideO = ramp(frame, [222, 236], [0, 1], lin) * (1 - ramp(frame, [268, 280], [0, 1], lin));
  const lines = [{y: -540, l: ''}, {y: -327, l: 'Top storey'}, {y: 12, l: 'Bowl'}];
  return (
    <AbsoluteFill style={{transform: `translateX(${sx}px)`}}>
      {tag(72, 560, 'left', 'Saturday', '7 pm kick-off', 0)}
      {tag(W - 72, 560, 'right', 'Yaba', 'Lagos', 1)}
      {tag(72, 1330, 'left', 'Five a side', 'Pitch 2', 2)}
      {tag(W - 72, 1330, 'right', '10 v 10', 'Bring a friend', 3)}
      <AbsoluteFill style={cam(s, fx, fy)}>
        <Placed vb={L.viewBox} k={word.k} left={word.left} top={word.top}>
          {L.glyphs.map((g, i) => {
            const land = slams[i];
            const p = ramp(frame, [land - 7, land], [0, 1], easeInCubic);
            const sc = 1 + 0.8 * (1 - p);
            const cx = (g.box[0] + g.box[2]) / 2, cy = (g.box[1] + g.box[3]) / 2;
            const o = ramp(frame, [land - 7, land - 4], [0, 1], lin) * (i === 0 ? 1 : 1 - 0.75 * zin);
            return <g key={i} opacity={o} transform={`translate(${cx} ${cy}) scale(${sc}) translate(${-cx} ${-cy})`}><GlyphPaths g={g} paint={paint}/></g>;
          })}
        </Placed>
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: guideO}}>
          {lines.map(({y, l}, i) => {
            const yy = gy(y), x0 = at(L, word, g0.box[0], 0).x - 40, x1 = at(L, word, g0.box[2], 0).x + 40;
            return <g key={i}>
              <line x1={x0} x2={x0 + (x1 - x0) * ramp(frame, [222 + i * 4, 240 + i * 4], [0, 1], resolveE)} y1={yy} y2={yy} stroke={paint.ink} strokeWidth={2 / s} strokeDasharray={`${6 / s} ${6 / s}`}/>
            </g>;
          })}
        </svg>
      </AbsoluteFill>
      <div style={{position: 'absolute', left: 72, top: 1330, opacity: guideO, color: paint.ink, fontFamily: '"Inter Tight (video)", sans-serif', fontSize: 32, lineHeight: 1.4}}>
        <div>Two storeys, like a printed a</div>
      </div>
    </AbsoluteFill>
  );
}
export const matchDayBlur = (f: number) => ([...SLAMS, DROP].some(s => f > s - 8 && f < s + 1) ? 6 : 1);

// ---- 3 · Pixel Scoreboard: scan on, the tiny pin face, six faces for six statuses ----

const FACE: [number, number][] = [[6, 4], [7, 4], [8, 4], [9, 4], [5, 5], [6, 5], [7, 5], [8, 5], [9, 5], [10, 5], [5, 6], [6, 6], [7, 6], [8, 6], [9, 6], [10, 6], [5, 7], [6, 7], [7, 7], [8, 7], [9, 7], [10, 7], [6, 8], [7, 8], [8, 8], [9, 8], [7, 9], [8, 9]];
export const FACES: [Status, number][] = [['booked', 300], ['full', 312], ['ask', 324], ['closed', 336], ['available', 348], ['live', DROP]];
const poseFill = (st: Status) => POSES[st].parts[0].fill;
export function PixelScoreboard({frame, paint}: BuildProps) {
  const vb: Box = [2.75, 2.75, 38.5, 44];
  const f = fit(vb, CX, CY, 620, 620);
  const cell = 2.75 * f.k, ox = f.left - 2.75 * f.k, oy = f.top - 2.75 * f.k;
  const zoom = ramp(frame, [196, 230], [0, 1], glide) * (1 - ramp(frame, [272, 298], [0, 1], glide));
  const faceC = {x: ox + 8 * cell, y: oy + 7 * cell};
  const s = 1 + 0.5 * zoom, fx = CX + (faceC.x - CX) * zoom, fy = CY + (faceC.y - CY) * zoom;
  const i0 = Math.floor(-ox / cell) - 1, i1 = Math.ceil((W - ox) / cell) + 1, j0 = Math.floor((-oy) / cell) - 1, j1 = Math.ceil((H - oy) / cell) + 1;
  const board = ramp(frame, [96, 110], [0, 1], lin);
  const dim: React.ReactElement[] = [];
  for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) {
    const wave = 0.5 + 0.5 * Math.sin(i * 0.45 + j * 0.3 - frame * 0.14);
    dim.push(<rect key={`${i}.${j}`} x={i * cell + 0.1 * cell} y={j * cell + 0.1 * cell} width={cell * 0.8} height={cell * 0.8} rx={cell * 0.12} fill={paint.ink} opacity={(0.05 + 0.05 * wave) * board}/>);
  }
  // Which face shows: the scan draws the available face, then the faces run through the statuses.
  const wf = whole(frame);
  let cur: Status = 'available', prev: Status = 'available', since = -100;
  for (const [st, t] of FACES) if (wf >= t) { prev = cur; cur = st; since = t; }
  // Scoreboard faces flip on a hard cut, the way LED boards change (planned in src/arena-d3/timing.ts).
  const xf = 1;
  const layer = (st: Status, o: number, scan: boolean) => POSES[st].cells.map(([i, j]) => {
    const t = 100 + j * 4 + i * 0.6;
    const on = scan ? ramp(frame, [t, t + 8], [0, 1], lin) : 1;
    const hot = scan ? ramp(frame, [t, t + 6], [0, 1], lin) * ramp(frame, [t + 6, t + 16], [1, 0], lin) : 0;
    const col = st === 'available' || st === 'live' ? paint.ink : poseFill(st);
    return <rect key={`${st}${i}.${j}`} x={i * cell + 0.09 * cell} y={j * cell + 0.09 * cell} width={cell * 0.82} height={cell * 0.82} rx={cell * 0.12}
      style={{fill: mix(col as Hex, C.chalk, hot * 0.6)}} opacity={on * o}/>;
  });
  const faceO = ramp(frame, [204, 214], [0, 1], lin) * (1 - ramp(frame, [262, 276], [0, 1], lin));
  const blink = 0.55 + 0.45 * Math.cos(((frame - 204) / 15) * Math.PI);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={cam(s, fx, fy)}>
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          <g transform={`translate(${ox} ${oy})`}>
            {dim}
            {frame < 300 ? layer('available', 1, true) : <>{layer(prev, 1 - xf, false)}{layer(cur, xf, false)}</>}
            {FACE.map(([i, j]) => <rect key={`f${i}.${j}`} x={i * cell + 0.09 * cell} y={j * cell + 0.09 * cell} width={cell * 0.82} height={cell * 0.82} rx={cell * 0.12}
              fill={C.chalk} opacity={faceO * 0.5 * blink}/>)}
          </g>
        </svg>
      </AbsoluteFill>
      {/* The six faces in a row: the one showing is lit. */}
      <div style={{position: 'absolute', left: 0, width: W, top: 1400, display: 'flex', justifyContent: 'center', gap: 40}}>
        {(['available', 'live', 'booked', 'full', 'ask', 'closed'] as Status[]).map((st, i) => {
          const o = ramp(frame, [296 + i * 4, 306 + i * 4], [0, 1], lin);
          const lit = frame < 300 ? 0 : st === cur ? xf : st === prev ? 1 - xf : 0;
          return <svg key={st} width={88} height={92} viewBox={POSES[st].viewBox.join(' ')} style={{opacity: o * (0.35 + 0.65 * lit), transform: `translateY(${(1 - ramp(frame, [296 + i * 4, 316 + i * 4], [0, 1], settle)) * 30}px)`}}>
            {POSES[st].parts.map((q, n) => <path key={n} d={q.d} fill={q.fill}/>)}
          </svg>;
        })}
      </div>
    </AbsoluteFill>
  );
}

// ---- 4 · Live Pin: a map pin, a stadium for a head with the pitch inside, the live light ----

const STREETS: [number, number, number, number, number][] = (() => {
  const out: [number, number, number, number, number][] = [];
  for (let k = -9; k <= 9; k++) {
    const jx = Math.sin(k * 1.7) * 40, jy = Math.cos(k * 2.3) * 40;
    out.push([k * 250 + jx, -3000, k * 250 - jx * 1.5, 3000, k % 3 === 0 ? 34 : 16]);
    out.push([-2600, k * 260 + jy, 2600, k * 260 - jy * 1.2, k % 4 === 1 ? 34 : 16]);
  }
  out.push([-2600, -2400, 2600, 2600, 44]);
  return out;
})();
const COURTS: [number, number, number][] = [[0, 0, 0], [-520, -360, 1], [540, -470, 0], [-400, 600, 1], [480, 430, 0], [100, 980, 1], [-260, -960, 0], [380, -1250, 1]];
export function MapLayer({frame, zoom, ox, oy, opacity, live, highlight = 0}: {frame: number; zoom: number; ox: number; oy: number; opacity: number; live: string; highlight?: number}) {
  const street = mix(C.night, C.chalk, 0.1), block = mix(C.night, C.chalk, 0.05);
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity}}>
      <g transform={`translate(${ox} ${oy}) scale(${zoom})`}>
        {STREETS.map(([x1, y1, x2, y2, w], i) => <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={street} strokeWidth={w} strokeLinecap="round"/>)}
        {COURTS.map(([x, y, rot], i) => {
          const w = 200, h = 120, on = i === 0 ? highlight : 0;
          return (
            <g key={i} transform={`translate(${x} ${y}) rotate(${rot ? 90 : 0})`}>
              <rect x={-w / 2 - 14} y={-h / 2 - 14} width={w + 28} height={h + 28} rx={10} fill={block}/>
              <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={4} style={{fill: mix(C.night, C.pitch, 0.55 + 0.45 * on)}} stroke={C.chalk} strokeOpacity={0.5} strokeWidth={3}/>
              <line x1={0} y1={-h / 2} x2={0} y2={h / 2} stroke={C.chalk} strokeOpacity={0.5} strokeWidth={3}/>
              <circle cx={0} cy={0} r={22} fill="none" stroke={C.chalk} strokeOpacity={0.5} strokeWidth={3}/>
              {i > 0 && <circle cx={w / 2 - 12} cy={-h / 2 + 12} r={12} fill={live} opacity={0.3 + 0.3 * Math.sin(frame * 0.18 + i * 1.3)}/>}
            </g>
          );
        })}
      </g>
    </svg>
  );
}
export function LivePin({frame, paint}: BuildProps) {
  const g = data('d4').lockup.glyphs[0], vb = glyphVB(g);
  const f = fit(vb, CX, CY, 620, 620);
  const ink = g.parts.filter(p => !isLive(p.fill)), slot = ink[2], dotP = g.parts.find(p => isLive(p.fill))!;
  const P = (x: number, y: number) => ({x: f.left + (x - vb[0]) * f.k, y: f.top + (y - vb[1]) * f.k});
  const tip = P((ink[0].box[0] + ink[0].box[2]) / 2, ink[0].box[3]);
  const head = P((ink[1].box[0] + ink[1].box[2]) / 2, (ink[1].box[1] + ink[1].box[3]) / 2);
  const dc = P((dotP.box[0] + dotP.box[2]) / 2, (dotP.box[1] + dotP.box[3]) / 2), dr = ((dotP.box[2] - dotP.box[0]) / 2) * f.k;
  const mzoom = ramp(frame, [92, 156], [0.36, 1.2], glide);
  const mapO = 1 - ramp(frame, [196, 226], [0, 1], lin);
  const drop = springPos(frame - 140, {freq: 2.0, damping: 0.5, fps: 30});
  const pinY = (1 - drop) * -(tip.y + 60);
  const zin = ramp(frame, [196, 232], [0, 1], glide) * (1 - ramp(frame, [290, 348], [0, 1], glide));
  const s = 1 + 0.7 * zin, fx = CX + (head.x - CX) * zin, fy = CY + (head.y - CY) * zin;
  const pitch = ramp(frame, [234, 248], [0, 1], lin) * (1 - ramp(frame, [304, 330], [0, 1], lin));
  const light = ramp(frame, [DROP - 3, DROP + 8], [0, 1], settle);
  const dcx = (dotP.box[0] + dotP.box[2]) / 2, dcy = (dotP.box[1] + dotP.box[3]) / 2;
  return (
    <AbsoluteFill>
      <MapLayer frame={frame} zoom={mzoom} ox={tip.x} oy={tip.y} opacity={mapO} live={paint.live} highlight={ramp(frame, [158, 170], [0, 1], lin)}/>
      <AbsoluteFill style={cam(s, fx, fy)}>
        <Placed vb={vb} k={f.k} left={f.left} top={f.top + pinY} style={{opacity: frame < 140 ? 0 : 1}}>
          <GlyphPaths g={g} paint={paint} only="ink"/>
          <path d={slot.d} style={{fill: mix(paint.ink as Hex, C.pitch, pitch)}}/>
          <g transform={`translate(${dcx} ${dcy}) scale(${light}) translate(${-dcx} ${-dcy})`}><GlyphPaths g={g} paint={paint} only="live"/></g>
        </Placed>
        <Rings frame={frame} cx={dc.x} cy={dc.y} r={dr} color={paint.live}/>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
export const livePinBlur = (f: number) => (f > 140 && f < 152 ? 6 : 1);

// ---- 5 · Convergence Crest: four teams, two semi-finals, one winner lit green ----

type R = [number, number, number, number, number, 'r' | 'd' | 'u'];
const BRACKET: R[] = [
  [1.4, 5.4, 17.2, 5.2, 100, 'r'], [1.4, 15.4, 17.2, 5.2, 110, 'r'], [1.4, 27.4, 17.2, 5.2, 120, 'r'], [1.4, 37.4, 17.2, 5.2, 130, 'r'],
  [13.4, 10.5, 5.2, 5.0, 198, 'd'], [13.4, 32.5, 5.2, 5.0, 204, 'd'],
  [18.5, 10.4, 12.1, 5.2, 214, 'r'], [18.5, 32.4, 12.1, 5.2, 220, 'r'],
  [25.4, 10.4, 5.2, 13.7, 238, 'd'], [25.4, 23.9, 5.2, 13.7, 238, 'u'],
  [30.5, 21.4, 9.1, 5.2, 300, 'r'],
];
export function ConvergenceCrest({frame, paint}: BuildProps) {
  const vb: Box = [1.4, 5.4, 45.6, 37.2];
  const f = fit(vb, CX, CY, 800, 700);
  const light = ramp(frame, [DROP - 3, DROP + 8], [0, 1], settle);
  const pan = ramp(frame, [90, 330], [220, 0], glide);
  // Each team's bar flashes as it enters; the losing pairs dim when the semis join them.
  return (
    <AbsoluteFill style={{transform: `translateX(${pan}px)`}}>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top}>
        {BRACKET.map(([x, y, w, h, a, dir], i) => {
          const p = ramp(frame, [a, a + 22], [0, 1], resolveE);
          if (p <= 0) return null;
          const e = 0.04;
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

// ---- 6 · Pin in the A: two A's with two jobs, a pin in the first, the live light in the last ----

const PIN_FALL = 216, PIN_LAND = PIN_FALL + 14;
export function PinInTheA({frame, paint}: BuildProps) {
  const L = data('d6').lockup, word = fit(L.viewBox, CX, CY, 820, 400);
  const [a0, , , , a4] = L.glyphs;
  const outer = a0.parts[0].d, pin = a0.parts[1];
  const pinFall = springPos(frame - PIN_FALL, {freq: 2.1, damping: 0.52, fps: 30});
  const pinCol = mix(paint.live as Hex, paint.ground as Hex, ramp(frame, [PIN_LAND + 10, PIN_LAND + 22], [0, 1], lin));
  const swapped = frame >= PIN_LAND + 22;
  const dotP = a4.parts.find(p => isLive(p.fill))!;
  const dotFall = ramp(frame, [DROP - 14, DROP], [0, 1], easeInCubic);
  const ctr = (g: typeof a0) => at(L, word, (g.box[0] + g.box[2]) / 2, (g.box[1] + g.box[3]) / 2);
  const c0 = ctr(a0), c4 = ctr(a4);
  // The camera: in on the first A, across to the last, then back out.
  const zin = ramp(frame, [194, 226], [0, 1], glide) * (1 - ramp(frame, [364, 390], [0, 1], glide));
  const across = ramp(frame, [290, 324], [0, 1], glide);
  const focus = {x: c0.x + (c4.x - c0.x) * across, y: c0.y + (c4.y - c0.y) * across};
  const s = 1 + 1.1 * zin, fx = CX + (focus.x - CX) * zin, fy = CY + (focus.y - CY) * zin;
  const under = (g: typeof a0, i: number) => {
    const x0 = at(L, word, g.box[0], 0).x, x1 = at(L, word, g.box[2], 0).x, y = at(L, word, 0, g.box[3]).y + 36;
    const p = ramp(frame, [150 + i * 8, 172 + i * 8], [0, 1], resolveE) * (1 - ramp(frame, [186, 196], [0, 1], lin));
    return <div key={i} style={{position: 'absolute', left: x0, top: y, width: (x1 - x0) * p, height: 12, background: paint.live}}/>;
  };
  const dcx = (dotP.box[0] + dotP.box[2]) / 2, dcy = (dotP.box[1] + dotP.box[3]) / 2;
  const dc = at(L, word, dcx, dcy);
  // Step one points at the two A's: the letters between them step back while the A's are underlined.
  const emph = ramp(frame, [136, 162], [0, 1], settle) * (1 - ramp(frame, [186, 206], [0, 1], lin));
  return (
    <AbsoluteFill style={cam(s, fx, fy)}>
      <Placed vb={L.viewBox} k={word.k} left={word.left} top={word.top}>
        {L.glyphs.map((g, i) => {
          const t = 96 + i * 5;
          const o = ramp(frame, [t, t + 6], [0, 1], lin), y = (1 - ramp(frame, [t, t + 16], [0, 1], settle)) * 40 / word.k;
          if (i === 0) return (
            <g key={i} opacity={o} transform={`translate(0 ${y})`}>
              {swapped ? <GlyphPaths g={g} paint={paint}/> : <path d={outer} fill={paint.ink}/>}
              {!swapped && frame >= PIN_FALL && <path d={pin.d} style={{fill: pinCol}} transform={`translate(0 ${(1 - pinFall) * -(word.top / word.k + 200)})`}/>}
            </g>
          );
          return (
            <g key={i} opacity={o * (i === 4 ? 1 : 1 - 0.7 * emph)} transform={`translate(0 ${y})`}>
              <GlyphPaths g={g} paint={paint} only="ink"/>
              {i === 4 && frame >= DROP - 14 && <path d={dotP.d} fill={paint.live} transform={`translate(0 ${(1 - dotFall) * -(word.top / word.k + 120)})`}/>}
            </g>
          );
        })}
      </Placed>
      {under(a0, 0)}{under(a4, 1)}
      <Rings frame={frame} cx={dc.x} cy={dc.y} r={((dotP.box[2] - dotP.box[0]) / 2) * word.k} color={paint.live}/>
    </AbsoluteFill>
  );
}
export const pinBlur = (f: number) => ((f > PIN_FALL && f < PIN_LAND + 2) || (f > DROP - 14 && f < DROP) ? 6 : 1);

// ---- 7 · Centre Light: the centre circle, seen from the floodlights, the spot lights up ----

export function CentreLight({frame, paint}: BuildProps) {
  const vb: Box = [2.5, 2.71, 43, 42.58];
  const f = fit(vb, CX, CY, 680, 680);
  const line = ramp(frame, [96, 130], [0, 1], glide);
  const ring = ramp(frame, [108, 160], [0, 1], resolveE);
  const thick = ramp(frame, [196, 236], [0.7, 10], resolveE);
  const gap = ramp(frame, [240, 272], [0, 6], resolveE);
  const lineO = 1 - ramp(frame, [240, 272], [0, 1], lin);
  const light = ramp(frame, [DROP - 3, DROP + 8], [0, 1], settle);
  const top = (480 - f.top) / f.k, bottom = (1500 - f.top) / f.k + vb[1];
  // Seen from the floodlights: the camera tilts down onto the circle as it thickens.
  const tilt = 1 - 0.25 * ramp(frame, [118, 196], [0, 1], lin) - 0.75 * ramp(frame, [196, 250], [0, 1], glide);
  return (
    <AbsoluteFill style={{transform: `perspective(1800px) rotateX(${38 * tilt * (frame < 190 ? 1 : 1)}deg)`, transformOrigin: `${CX}px ${CY}px`}}>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top}>
        <rect x={24 - 0.3} y={top + vb[1]} width={0.6} height={(bottom - top) * line} fill={paint.ink} opacity={lineO * 0.9}/>
        <circle cx={24} cy={24} r={16.5} fill="none" stroke={paint.ink} strokeWidth={thick} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - ring} transform="rotate(-90 24 24)"/>
        <rect x={24 - gap / 2} y={0} width={gap} height={48} fill={paint.ground}/>
        <circle cx={24} cy={24} r={5 * light} fill={paint.live}/>
      </Placed>
      <Rings frame={frame} cx={CX} cy={f.top + (24 - 2.71) * f.k} r={5 * f.k} color={paint.live}/>
    </AbsoluteFill>
  );
}

export const BUILDS = {CourtLines, MatchDay, PixelScoreboard, LivePin, ConvergenceCrest, PinInTheA, CentreLight};
