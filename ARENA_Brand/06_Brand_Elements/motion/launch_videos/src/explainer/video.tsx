import type React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {useThemeFonts} from '../kit/fonts';
import {bezier, LINEAR, Push, ramp, whole} from '../kit/motion';
import {type Scene, Scenes} from '../kit/shot';
import {type Cue, Soundtrack} from '../kit/soundtrack';
import {resolve, stack, type VideoTheme} from '../kit/theme';
import {Badge, C, data, fit, glyphVB, GlyphPaths, type Paint, Placed, POSES, RAW, type Status} from '../arena/parts';
import {CX, CY, H, MapLayer, W} from './builds';
import type {Direction} from './directions';
import themeJson from './theme.json';
import {CARD_AT, COUNT_AT, END, FRAMES, INFO_AT, NOTIFY_AT, PINS_AT, SCENES, STATUS_AT, STATUS_LEN, STEPS3} from './timing';

// The ARENA explainer reels, 1080x1920: a game near you (hook), how the mark is made in three steps (build), the mark
// on the phone (home screen and a notification), on the map with its statuses, the six statuses, and the lockup.
// Safe zone for Reels and TikTok: nothing that matters above y 220, below y 1540, or within 60 of the sides.

export const THEME: VideoTheme = resolve(themeJson as Parameters<typeof resolve>[0]);
const T = THEME;
export const settle = bezier(T.motion.ease.settle), glide = bezier(T.motion.ease.glide), exitE = bezier(T.motion.ease.exit);
export const TEXT = stack(T.font.text), DISPLAY = stack(T.font.display);
export const WIDE: React.CSSProperties = {fontFamily: DISPLAY, fontVariationSettings: "'wdth' 125, 'wght' 800", fontWeight: 800, letterSpacing: 0};
export const M = 72; // side margin, inside the 60 px safe edge
export const CAP_Y = 304; // below the ~220 px that Reels and TikTok cover with their top UI

// ---------- captions: big, all caps, a word at a time ----------

/** Lines of all-caps display type. Each word rises into place, then the block leaves upward. A word in {braces}
 * keeps its own case. */
export function Lines({lines, from, to, frame, x = M, y = CAP_Y, size = T.type.caption.size, color, align = 'left'}: {
  lines: string[]; from: number; to: number; frame: number; x?: number; y?: number; size?: number; color: string; align?: 'left' | 'center';
}) {
  if (frame < from - 1 || frame > to + 16) return null;
  let n = 0;
  return (
    <div style={{position: 'absolute', left: align === 'left' ? x : 0, width: align === 'left' ? W - 2 * x : W, top: y, textAlign: align, color, fontSize: size, lineHeight: T.type.caption.leading, ...WIDE}}>
      {lines.map((line, li) => (
        <div key={li} style={{whiteSpace: 'nowrap'}}>
          {line.split(' ').map((w, wi) => {
            const k = n++;
            const a = from + k * 2;
            const p = ramp(frame, [a, a + 12], [0, 1], settle);
            const out = ramp(frame, [to + k, to + k + 7], [0, 1], exitE);
            const o = Math.min(ramp(frame, [a, a + 4], [0, 1], LINEAR), 1 - ramp(frame, [to + k, to + k + 7], [0, 1], LINEAR));
            const raw = /^\{.*\}$/.test(w);
            return (
              <span key={wi} style={{display: 'inline-block', marginRight: '0.26em', opacity: o, textTransform: raw ? 'none' : 'uppercase',
                transform: `translateY(${(1 - p) * size * 0.5 - out * size * 0.3}px)`}}>{raw ? w.slice(1, -1) : w}</span>
            );
          })}
        </div>
      ))}
    </div>
  );
}

// ---------- shared parts ----------

/** The mark on its tile: the app icon. The mark keeps to 54% of the tile, so it never crowds the edge. */
export function Tile({id, size, paint, pose}: {id: string; size: number; paint: Paint; pose?: Status}) {
  const g = data(id).lockup.glyphs[0];
  if (pose) {
    const p = POSES[pose];
    const f = fit(p.viewBox, size / 2, size / 2, size * 0.58, size * 0.58);
    return (
      <div style={{position: 'relative', width: size, height: size, borderRadius: size * 0.225, background: paint.ground, flex: 'none'}}>
        <Placed vb={p.viewBox} k={f.k} left={f.left} top={f.top}>{p.parts.map((q, i) => <path key={i} d={q.d} fill={q.fill === '#B8FF2C' ? paint.ink : q.fill}/>)}</Placed>
      </div>
    );
  }
  const vb = glyphVB(g), f = fit(vb, size / 2, size / 2, size * 0.54, size * 0.54);
  return (
    <div style={{position: 'relative', width: size, height: size, borderRadius: size * 0.225, background: paint.ground, flex: 'none'}}>
      <Placed vb={vb} k={f.k} left={f.left} top={f.top}><GlyphPaths g={g} paint={paint}/></Placed>
    </div>
  );
}

/** A status badge sitting on a tile's top-right corner, with a ring cut out in the ground behind it. */
export function CornerBadge({status, size, ring, style}: {status: Status; size: number; ring: string; style?: React.CSSProperties}) {
  const r = size * 0.14;
  return (
    <div style={{position: 'absolute', width: size + 2 * r, height: size + 2 * r, borderRadius: '50%', background: ring, padding: r, boxSizing: 'border-box', ...style}}>
      <Badge status={status} size={size}/>
    </div>
  );
}

/** A sport pin (Live Pin's map pins, from 06_Brand_Elements/icons/pins_by_sport), cropped to the pin. Its live light
 * is left out: the status badge takes that spot on the head's top-right. */
const SPORT_VB = [2, -2, 48, 52];
export function SportPin({sport, size}: {sport: string; size: number}) {
  const s = RAW.sports[sport] as {parts: {fill: string; d: string}[]};
  return (
    <svg width={size} height={size * SPORT_VB[3] / SPORT_VB[2]} viewBox={SPORT_VB.join(' ')} style={{display: 'block', overflow: 'visible'}}>
      {s.parts.filter(p => p.fill.toUpperCase() !== '#22E27A').map((p, i) => <path key={i} d={p.d} fill={p.fill}/>)}
    </svg>
  );
}
/** Where the live light sits on a sport pin drawn at a size, in px from its top-left. */
export const sportLight = (size: number) => [(40.5 - SPORT_VB[0]) * size / SPORT_VB[2], (5.5 - SPORT_VB[1]) * size / SPORT_VB[2]];

const STATUS_TEXT: Record<Status, [string, string]> = {
  live: ['Live', 'People are playing now'], available: ['Available', 'You can book a slot'], booked: ['Booked', 'Your slot is confirmed'],
  full: ['Full', 'No slots left today'], ask: ['Ask', 'Ask the venue owner'], closed: ['Closed', 'This arena is closed'],
};
const ORDER: Status[] = ['live', 'available', 'booked', 'full', 'ask', 'closed'];

// ---------- hook ----------

function Roll({frame, ticks, first, size}: {frame: number; ticks: readonly number[]; first: number; size: number}) {
  const f = whole(frame);
  const n = ticks.filter(t => f >= t).length;
  const last = n ? ticks[n - 1] : -1e9;
  const p = ramp(frame, [last, last + 8], [0, 1], settle);
  return (
    <span style={{position: 'relative', display: 'inline-block', width: '0.84em', height: '1.1em', overflow: 'hidden', verticalAlign: 'bottom', fontSize: size, ...WIDE, color: C.black, fontVariantNumeric: 'tabular-nums'}}>
      {n > 0 && <span style={{position: 'absolute', right: 0, top: 0, transform: `translateY(${-p * size}px)`, opacity: 1 - p}}>{first + n - 1}</span>}
      <span style={{position: 'absolute', right: 0, top: 0, transform: `translateY(${n > 0 ? (1 - p) * size : 0}px)`, opacity: n > 0 ? p : 1}}>{first + n}</span>
    </span>
  );
}

function Hook({frame, dir}: {frame: number; dir: Direction}) {
  const push = ramp(frame, [-10, SCENES.hook[1] + 6], [1.0, 1.12], LINEAR);
  const cardP = ramp(frame, [CARD_AT, CARD_AT + 16], [0, 1], settle);
  return (
    <AbsoluteFill>
      <Push scale={push} max={1.12} origin={[W * 0.45, H * 0.55]} style={{left: 0, top: 0}}>
        <div style={{position: 'relative', width: W, height: H, background: C.black}}>
          <Img src={staticFile('arena/court-dusk.jpg')} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, objectFit: 'cover', objectPosition: '24% 50%',
            filter: 'grayscale(1) contrast(1.15) brightness(1.05)'}}/>
          <div style={{position: 'absolute', inset: 0, background: C.pitch, mixBlendMode: 'multiply'}}/>
          <div style={{position: 'absolute', inset: 0, background: C.night, mixBlendMode: 'screen', opacity: 0.55}}/>
        </div>
      </Push>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 640, background: `linear-gradient(${C.black}d9, ${C.black}00)`}}/>
      <div style={{position: 'absolute', left: M, top: CAP_Y - 52, fontFamily: TEXT, fontSize: 30, color: C.chalk, opacity: 0.8 * ramp(frame, [0, 8], [0, 1], LINEAR)}}>Direction {dir.n}</div>
      <Lines lines={['Find a game', 'near you']} from={2} to={SCENES.hook[1] - 6} frame={frame} color={C.chalk}/>
      <div style={{position: 'absolute', left: M, top: 1310, width: W - 2 * M, height: 196, borderRadius: 40, background: C.chalk, display: 'flex', alignItems: 'center',
        padding: '0 40px', gap: 28, boxSizing: 'border-box', opacity: ramp(frame, [CARD_AT, CARD_AT + 5], [0, 1], LINEAR), transform: `translateY(${(1 - cardP) * 60}px)`}}>
        <Badge status="live" size={84}/>
        <div style={{flex: 1, minWidth: 0}}>
          <div style={{...WIDE, fontSize: 36, color: C.black, textTransform: 'uppercase'}}>Yaba Court</div>
          <div style={{fontFamily: TEXT, fontSize: 30, color: T.color.muted, marginTop: 8}}>Live now, 1.2 km away</div>
        </div>
        <div style={{textAlign: 'right'}}>
          <Roll frame={frame} ticks={COUNT_AT} first={6} size={64}/>
          <div style={{fontFamily: TEXT, fontSize: 28, color: T.color.muted}}>playing</div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- build: three steps ----------

function Build({frame, dir}: {frame: number; dir: Direction}) {
  const p = dir.hero;
  const B = dir.Build;
  const cam = ramp(frame, [SCENES.build[0] - 6, SCENES.build[1]], [1.0, 1.14], LINEAR);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: -400, top: -40, width: W + 800, height: H + 80, background: p.ground}}/>
      <Push scale={cam} max={1.14} origin={[CX, CY]} style={{left: 0, top: 0}}>
        <div style={{position: 'relative', width: W, height: H}}><B frame={frame} paint={p}/></div>
      </Push>
      {STEPS3.map(([a, z], i) => <Lines key={i} lines={dir.steps[i]} from={a + (i === 0 ? 4 : 2)} to={z - 8} frame={frame} color={p.ink === C.pixel ? C.chalk : p.ink}/>)}
    </AbsoluteFill>
  );
}

// ---------- phone: the home screen, then a notification ----------

function Phone({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.phone;
  const iconP = ramp(frame, [a, a + 24], [0, 1], settle);
  const s = 1.5 - 0.5 * iconP;
  const size = 300;
  const n = ramp(frame, [NOTIFY_AT, NOTIFY_AT + 16], [0, 1], settle);
  const badge = ramp(frame, [NOTIFY_AT + 8, NOTIFY_AT + 14], [0, 1], settle);
  const drift = ramp(frame, [a, z], [0, 1], LINEAR);
  return (
    <AbsoluteFill style={{background: C.chalk}}>
      <Push scale={ramp(frame, [a - 6, z], [1.0, 1.14], LINEAR)} max={1.14} origin={[CX, CY]} style={{left: 0, top: 0}}>
      <div style={{position: 'relative', width: W, height: H}}>
      <div style={{position: 'absolute', left: CX - size / 2, top: CY + 40 - size / 2 - 20 * drift, width: size, transform: `scale(${s})`, transformOrigin: '50% 50%'}}>
        <Tile id={dir.id} size={size} paint={dir.icon} pose={dir.pixel ? 'available' : undefined}/>
        {!dir.pixel && <CornerBadge status="live" size={92} ring={C.chalk} style={{right: -40, top: -40, transform: `scale(${badge})`, opacity: badge > 0 ? 1 : 0}}/>}
        {dir.pixel && <div style={{position: 'absolute', left: 0, top: 0, opacity: badge}}><Tile id={dir.id} size={size} paint={dir.icon} pose="live"/></div>}
        <div style={{textAlign: 'center', fontFamily: TEXT, fontWeight: 500, fontSize: 36, color: C.black, marginTop: 24}}>ARENA</div>
      </div>
      </div>
      </Push>
      <Lines lines={['On your', 'home screen']} from={a + 3} to={NOTIFY_AT - 4} frame={frame} color={C.black}/>
      <Lines lines={['When a game', 'is on']} from={NOTIFY_AT + 4} to={z - 6} frame={frame} color={C.black}/>
      {/* The notification drops in from the top of the phone, outside the push so it keeps its margins. */}
      <div style={{position: 'absolute', left: M, width: W - 2 * M, top: 560 - (1 - n) * 460, opacity: ramp(frame, [NOTIFY_AT, NOTIFY_AT + 6], [0, 1], LINEAR),
        background: '#FFFFFF', borderRadius: 44, padding: 32, boxSizing: 'border-box', display: 'flex', gap: 28, alignItems: 'flex-start',
        boxShadow: '0 12px 32px rgba(10,11,10,0.10)', border: `1px solid ${T.color.hair}`}}>
        <Tile id={dir.id} size={96} paint={dir.icon} pose={dir.pixel ? 'live' : undefined}/>
        <div style={{flex: 1}}>
          <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: TEXT, fontSize: 28, color: T.color.muted}}>
            <span style={{fontWeight: 600, color: C.black}}>ARENA</span><span>now</span>
          </div>
          <div style={{fontFamily: TEXT, fontWeight: 600, fontSize: 36, color: C.black, marginTop: 6}}>Yaba Court is live</div>
          <div style={{fontFamily: TEXT, fontSize: 32, color: T.color.muted, marginTop: 4}}>8 playing. 2 slots left at 7 pm</div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- map: the mark on the map, with its statuses ----------

const PINS: {x: number; y: number; st: Status; sport: string}[] = [
  {x: 250, y: 600, st: 'live', sport: 'basketball'}, {x: 790, y: 560, st: 'available', sport: 'football'}, {x: 560, y: 880, st: 'booked', sport: 'tennis'},
  {x: 250, y: 1130, st: 'full', sport: 'padel'}, {x: 820, y: 1110, st: 'ask', sport: 'volleyball'}, {x: 560, y: 1380, st: 'closed', sport: 'swimming'},
];
const markerPaint: Paint = {ground: C.chalk, ink: C.black, live: C.live, dot: C.pitch};

function MapScene({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.map;
  const zoom = ramp(frame, [a - 6, z], [0.82, 0.92], LINEAR);
  const size = 150;
  return (
    <AbsoluteFill style={{background: C.night}}>
      <MapLayer frame={frame} zoom={zoom} ox={CX + 120} oy={CY - 80} opacity={1} live={C.live}/>
      {PINS.map((p, i) => {
        const t = PINS_AT + i * 5;
        const y = (1 - ramp(frame, [t, t + 14], [0, 1], settle)) * -70;
        const o = ramp(frame, [t, t + 5], [0, 1], LINEAR);
        const bp = ramp(frame, [t + 8, t + 16], [0, 1], settle);
        return (
          <div key={i} style={{position: 'absolute', left: p.x - size / 2, top: p.y - size / 2 + y, opacity: o}}>
            {dir.sportPins ? <SportPin sport={p.sport} size={size}/> : <Tile id={dir.id} size={size} paint={dir.pixel ? dir.icon : markerPaint} pose={dir.pixel ? p.st : undefined}/>}
            {dir.sportPins && (() => { const [lx, ly] = sportLight(size); const d = 54 * 1.28; return <CornerBadge status={p.st} size={54} ring={C.night} style={{left: lx - d / 2, top: ly - d / 2, transform: `scale(${bp})`}}/>; })()}
            {!dir.pixel && !dir.sportPins && <CornerBadge status={p.st} size={54} ring={C.night} style={{right: -26, top: -26, transform: `scale(${bp})`}}/>}
          </div>
        );
      })}
      <Lines lines={['On the map']} from={a + 3} to={z - 6} frame={frame} color={C.chalk}/>
    </AbsoluteFill>
  );
}

// ---------- status: one mark, six statuses ----------

/** The status tile dips a little around each change, smoothly, so the swap reads as a beat. */
function dip(frame: number) {
  for (let k = 1; k < 6; k++) {
    const d = frame - (STATUS_AT + k * STATUS_LEN);
    if (d > -4 && d < 10) return 1 - 0.04 * Math.sin((Math.PI * (d + 4)) / 14);
  }
  return 1;
}

function StatusScene({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.status;
  const size = 420;
  const wf = whole(frame);
  let i = 0;
  for (let k = 0; k < 6; k++) if (wf >= STATUS_AT + k * STATUS_LEN) i = k;
  const since = STATUS_AT + i * STATUS_LEN;
  const xf = frame < STATUS_AT ? 1 : ramp(frame, [since, since + 8], [0, 1], LINEAR);
  // The pixel faces flip on a hard cut, like the scoreboard they come from; badges fade.
  const fx = dir.pixel ? 1 : xf;
  const prev = ORDER[Math.max(0, i - 1)], cur = ORDER[i];
  const pop = frame < STATUS_AT ? ramp(frame, [a, a + 14], [0, 1], settle) : 1;
  const ty = (1 - ramp(frame, [since + 4, since + 14], [0, 1], settle)) * 24;
  const tileY = 600;
  return (
    <AbsoluteFill style={{background: C.chalk}}>
      <Push scale={ramp(frame, [a - 6, z], [1.0, 1.12], LINEAR)} max={1.12} origin={[CX, tileY + size / 2]} style={{left: 0, top: 0}}>
      <div style={{position: 'relative', width: W, height: H}}>
      <div style={{position: 'absolute', left: CX - size / 2, top: tileY, width: size, height: size, transform: `scale(${(0.9 + 0.1 * pop) * dip(frame)})`, opacity: pop}}>
        {dir.pixel ? <>
          <div style={{position: 'absolute', inset: 0, opacity: 1 - fx}}><Tile id={dir.id} size={size} paint={dir.icon} pose={prev}/></div>
          <div style={{position: 'absolute', inset: 0, opacity: fx}}><Tile id={dir.id} size={size} paint={dir.icon} pose={cur}/></div>
        </> : <>
          <Tile id={dir.id} size={size} paint={dir.icon}/>
          <CornerBadge status={prev} size={130} ring={C.chalk} style={{right: -56, top: -56, opacity: 1 - xf}}/>
          <CornerBadge status={cur} size={130} ring={C.chalk} style={{right: -56, top: -56, opacity: xf}}/>
        </>}
      </div>
      {(i > 0 ? [prev, cur] : [cur]).map((st, k, all) => {
        const mine = k === all.length - 1;
        const o = frame < STATUS_AT || i === 0 ? pop : mine ? ramp(frame, [since + 4, since + 10], [0, 1], LINEAR) : 1 - ramp(frame, [since, since + 4], [0, 1], LINEAR);
        return (
          <div key={st} style={{position: 'absolute', left: 0, width: W, top: tileY + size + 72, textAlign: 'center', opacity: o, transform: `translateY(${mine ? ty : -16 * ramp(frame, [since, since + 4], [0, 1], LINEAR)}px)`}}>
            <div style={{...WIDE, fontSize: 64, color: C.black, textTransform: 'uppercase'}}>{STATUS_TEXT[st][0]}</div>
            <div style={{fontFamily: TEXT, fontSize: 34, color: T.color.muted, marginTop: 12}}>{STATUS_TEXT[st][1]}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 0, width: W, top: 1400, display: 'flex', justifyContent: 'center', gap: 36}}>
        {ORDER.map((st, k) => {
          const o = ramp(frame, [a + 6 + k * 3, a + 14 + k * 3], [0, 1], LINEAR);
          const on = k === i ? ramp(frame, [since, since + 5], [0.3, 1], LINEAR) : k === i - 1 ? ramp(frame, [since, since + 5], [1, 0.3], LINEAR) : 0.3;
          return <div key={st} style={{opacity: o * on}}>{dir.pixel ? <svg width={72} height={75} viewBox={POSES[st].viewBox.join(' ')}>{POSES[st].parts.map((q, n) => <path key={n} d={q.d} fill={q.fill === '#B8FF2C' ? C.black : q.fill}/>)}</svg> : <Badge status={st} size={72}/>}</div>;
        })}
      </div>
      </div>
      </Push>
      <Lines lines={['One mark', 'six statuses']} from={a + 3} to={z - 4} frame={frame} color={C.black}/>
    </AbsoluteFill>
  );
}

// ---------- end card ----------

function EndCard({frame, dir}: {frame: number; dir: Direction}) {
  const p = dir.end;
  const dark = p.ground === C.black;
  const ink = p.ink, muted = dark ? T.color.dark.muted : T.color.muted, hair = dark ? T.color.dark.hair : T.color.hair;
  const L = data(dir.id).lockup;
  const EM = 124; // 72 px from the edge once the 1.12 push has grown the card
  const f = fit(L.viewBox, CX, dir.variants ? 560 : 700, W - 2 * EM, 220);
  const cam = ramp(frame, [END - 6, FRAMES], [1.0, 1.12], LINEAR);
  const rise = (t: number): React.CSSProperties => ({opacity: ramp(frame, [t, t + 6], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + 16], [0, 1], settle)) * 24}px)`});
  const rule = ramp(frame, [INFO_AT - 6, INFO_AT + 14], [0, 1], glide);
  const lights = L.glyphs.flatMap(g => g.parts.filter(q => q.fill.toUpperCase() === '#22E27A' && Math.abs((q.box[2] - q.box[0]) - (q.box[3] - q.box[1])) < 0.2 * (q.box[2] - q.box[0])));
  const top = dir.variants ? 1060 : 980;
  const v72 = RAW.d7_2 as {viewBox: [number, number, number, number]; parts: {fill: string; d: string}[]};
  return (
    <AbsoluteFill style={{background: p.ground}}>
      <Push scale={cam} max={1.12} origin={[CX, 760]} style={{left: 0, top: 0}}>
        <div style={{position: 'relative', width: W, height: H}}>
          <Placed vb={L.viewBox} k={f.k} left={f.left} top={f.top}>
            {L.glyphs.map((g, i) => {
              const t = END + (i === 0 ? 0 : 3 + i * 2);
              const o = ramp(frame, [t, t + 6], [0, 1], LINEAR);
              const y = (1 - ramp(frame, [t, t + 16], [0, 1], settle)) * (30 / f.k);
              return <g key={i} opacity={o} transform={`translate(0 ${y})`}><GlyphPaths g={g} paint={i === 0 && p.mark ? p.mark : p}/></g>;
            })}
          </Placed>
          <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
            {lights.flatMap((q, n) => [0, 1].map(i => {
              const s = END + 10 + i * 30;
              const pr = ramp(frame, [s, s + 34], [0, 1], settle);
              const cx = f.left + ((q.box[0] + q.box[2]) / 2 - L.viewBox[0]) * f.k, cy = f.top + ((q.box[1] + q.box[3]) / 2 - L.viewBox[1]) * f.k, r = ((q.box[2] - q.box[0]) / 2) * f.k;
              return frame < s ? null : <circle key={`${n}.${i}`} cx={cx} cy={cy} r={r * (1 + 2 * pr)} fill="none" stroke={C.pitch} strokeWidth={3} opacity={0.6 * ramp(frame, [s, s + 4], [0, 1], LINEAR) * (1 - ramp(frame, [s, s + 34], [0, 1], LINEAR))}/>;
            }))}
          </svg>
          {dir.variants && (
            <div style={{position: 'absolute', left: EM, top: 760, display: 'flex', gap: 48, ...rise(END + 8)}}>
              {[{label: '7.1 Split', el: <Tile id={dir.id} size={150} paint={dir.icon}/>},
                {label: '7.2 Solid', el: (
                  <div style={{width: 150, height: 150, borderRadius: 150 * 0.225, background: dir.icon.ground, position: 'relative'}}>
                    {(() => { const vf = fit(v72.viewBox, 75, 75, 81, 81); return <Placed vb={v72.viewBox} k={vf.k} left={vf.left} top={vf.top}>{v72.parts.map((q, i) => <path key={i} d={q.d} fill={q.fill.toUpperCase() === '#22E27A' ? C.live : C.chalk}/>)}</Placed>; })()}
                  </div>)}].map(v => (
                <div key={v.label} style={{display: 'flex', alignItems: 'center', gap: 24}}>
                  {v.el}<div style={{fontFamily: TEXT, fontSize: 32, color: ink}}>{v.label}</div>
                </div>
              ))}
            </div>
          )}
          <div style={{position: 'absolute', left: EM, top, width: (W - 2 * EM) * rule, height: 2, background: hair}}/>
          <div style={{position: 'absolute', left: EM, top: top + 40, ...rise(INFO_AT)}}>
            <div style={{fontFamily: TEXT, fontSize: 34, color: muted}}>Direction {dir.n}</div>
          </div>
          <div style={{position: 'absolute', left: EM, top: top + 92, width: W - 2 * EM, ...rise(INFO_AT + 4)}}>
            <div style={{...WIDE, fontSize: 68, color: ink, textTransform: 'uppercase', lineHeight: 1.08}}>{dir.name}</div>
          </div>
          <div style={{position: 'absolute', left: EM, top: top + (dir.name.length > 14 ? 270 : 196), width: W - 2 * EM, ...rise(INFO_AT + 8)}}>
            <div style={{fontFamily: TEXT, fontSize: 36, lineHeight: 1.35, color: muted, textWrap: 'pretty'} as React.CSSProperties}>{dir.line}</div>
          </div>
          <div style={{position: 'absolute', left: EM, top: 1400, ...rise(INFO_AT + 14)}}>
            <div style={{fontFamily: TEXT, fontSize: 28, color: muted}}>Designed by Prodoktiv</div>
          </div>
        </div>
      </Push>
    </AbsoluteFill>
  );
}

// ---------- the composition ----------

export function makeExplainer(dir: Direction, sfx: Cue[]) {
  const scenes: Scene[] = [
    {name: 'Hook', from: SCENES.hook[0], to: SCENES.hook[1], dark: true, draw: f => <Hook frame={f} dir={dir}/>, whipIn: false},
    {name: 'Build', from: SCENES.build[0], to: SCENES.build[1], dark: true, draw: f => <Build frame={f} dir={dir}/>, blur: dir.blur},
    {name: 'Phone', from: SCENES.phone[0], to: SCENES.phone[1], draw: f => <Phone frame={f} dir={dir}/>},
    {name: 'Map', from: SCENES.map[0], to: SCENES.map[1], dark: true, draw: f => <MapScene frame={f} dir={dir}/>},
    {name: 'Status', from: SCENES.status[0], to: SCENES.status[1], draw: f => <StatusScene frame={f} dir={dir}/>},
    {name: 'End', from: SCENES.end[0], to: SCENES.end[1], dark: dir.end.ground === C.black, draw: f => <EndCard frame={f} dir={dir}/>, whipOut: false},
  ];
  const id = `arena-${dir.id}`;
  const Video = () => {
    useThemeFonts(T);
    return (
      <AbsoluteFill style={{background: T.color.paper}}>
        <style>{'*{transition:none!important;animation:none!important}'}</style>
        <Scenes theme={T} scenes={scenes}/>
        <Soundtrack name={id} sfx={sfx}/>
      </AbsoluteFill>
    );
  };
  return {id, component: Video, durationInFrames: FRAMES, fps: T.frame.fps, width: W, height: H};
}
