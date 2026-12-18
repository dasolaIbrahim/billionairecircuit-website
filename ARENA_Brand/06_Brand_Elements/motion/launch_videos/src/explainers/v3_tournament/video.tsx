import type {CSSProperties, ReactNode} from 'react';
import {AbsoluteFill, Audio, staticFile} from 'remotion';
import {useThemeFonts} from '../../kit/fonts';
import {LINEAR, ramp, whole} from '../../kit/motion';
import {type Scene, Scenes} from '../../kit/shot';
import {mix} from '../../kit/theme';
import {C, data} from '../../arena/parts';

const LOCKUP_VB = data('d4').lockup.viewBox;
import {Face, PHOTOS, type Photo} from '../../product/photos';
import {AREAS, BRIDGE, keys, type P, ROADS, ROUTE, SHORE, spline, STOP, STREETS} from './geo';
import * as T from './timing';
import {CAP, em, exitE, fit, glide, Layer, Lockup, lockupAspect, Mask, Pin, resolveE, settle, TEXT, THEME, CAPS, Word} from './type';

// ARENA explainer 03: run your own tournament. Kinetic type and line drawing on Night: huge Sora capitals on the
// beat, a chalk map of Lagos the pin travels across, twenty players pinged, Saturday set, a bracket that draws
// itself as the scores land, the pin on the champion, the share card and the end card.
// Safe zone for Reels and TikTok: everything that matters between y 260 and 1540, at least 72 px from the sides.

const W = 1080, M = 72, MW = W - 2 * M; // margin and measure
const LINE = C.chalk, FAINT = 'rgba(243,241,234,0.38)', DIM = 'rgba(243,241,234,0.55)';

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
/** Draw-on for a path with pathLength 1: 0 hidden, 1 drawn. */
const draw = (p: number): {pathLength: number; strokeDasharray: string; strokeDashoffset: number} => ({pathLength: 1, strokeDasharray: '1 1', strokeDashoffset: 1 - clamp01(p)});
const fadeIn = (f: number, t: number, len = 5) => ramp(f, [t, t + len], [0, 1], LINEAR);

/** A camera: the content point `f` shown at screen point `at`, at scale `s`. Laid out with CSS zoom at `max` and only
 * ever shrunk by the transform, with a 0.02 degree rotation, so Chrome rasterises it the same way on every frame. */
function Cam({f, at, s, max, children}: {f: P; at: P; s: number; max: number; children: ReactNode}) {
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 0, height: 0, transformOrigin: '0 0',
      transform: `translate(${at[0] - f[0] * s}px, ${at[1] - f[1] * s}px) rotate(0.02deg) scale(${s / max})`}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, zoom: max}}>{children}</div>
    </div>
  );
}
const toScreen = (p: P, f: P, at: P, s: number): P => [at[0] + (p[0] - f[0]) * s, at[1] + (p[1] - f[1]) * s];

/** A word rising into its own window (a masked reveal), and leaving upward through it. */
function Riser({id, text, x, y, size, fill, frame, inAt, outAt, align = 'left', from = 'below', len = 10, pad = 0.14}: {
  id: string; text: string; x: number; y: number; size: number; fill: string; frame: number; inAt: number; outAt?: number;
  align?: 'left' | 'right' | 'center'; from?: 'below' | 'right' | 'left'; len?: number; pad?: number;
}) {
  if (frame < inAt - 1) return null;
  if (outAt !== undefined && frame > outAt + len + 2) return null;
  const cap = CAP * size;
  const p = ramp(frame, [inAt, inAt + len], [0, 1], settle);
  const o = outAt === undefined ? 0 : ramp(frame, [outAt, outAt + len], [0, 1], exitE);
  let dx = 0, dy = 0;
  if (from === 'below') dy = (1 - p) * cap * 1.25;
  if (from === 'right') dx = (1 - p) * (W + 40);
  if (from === 'left') dx = -(1 - p) * (W + 40);
  dy -= o * cap * 1.3;
  return (
    <Mask id={id} x={-200} y={y - cap * (1 + pad)} w={W + 400} h={cap * (1 + 2 * pad)}>
      <g transform={`translate(${dx} ${dy})`}><Word text={text} x={x} y={y} size={size} fill={fill} align={align}/></g>
    </Mask>
  );
}

/** Band words at the top of a scene: each fills the measure and pushes the last one out to the left, a frame's
 * width apart, so the two never overlap. */
const BAND_LEN = 10;
function Band({words, frame, y = 486}: {id?: string; words: {text: string; at: number; fill?: string}[]; frame: number; y?: number}) {
  return (
    <>
      {words.map((w, i) => {
        const next = words[i + 1]?.at;
        if (frame < w.at - 1 || (next !== undefined && frame > next + BAND_LEN + 1)) return null;
        const pin = ramp(frame, [w.at, w.at + BAND_LEN], [0, 1], settle);
        const pout = next === undefined ? 0 : ramp(frame, [next, next + BAND_LEN], [0, 1], settle);
        const dx = (1 - pin) * W - pout * W;
        return (
          <g key={i} transform={`translate(${dx} 0)`}>
            <Word text={w.text} x={M} y={y} size={Math.min(fit(w.text, MW), 260)} fill={w.fill ?? C.chalk}/>
          </g>
        );
      })}
    </>
  );
}
/** Frames a band is moving, for the blur. */
const bandMoves = (ats: number[]): [number, number][] => ats.map(t => [t, t + BAND_LEN - 2]);

// ---------- 1 + 2 · the hook, then the map ----------

const HOOK = ['RUN', 'YOUR', 'OWN', 'TOURNAMENT'];
const HOOK_GAP = 40;
const HOOK_LINES = (() => {
  let top = 336;
  return HOOK.map(w => {
    const size = fit(w, MW), cap = CAP * size;
    const line = {w, size, base: top + cap};
    top += cap + HOOK_GAP;
    return line;
  });
})();
const RULE_Y = HOOK_LINES[3].base + 48;
const PIN_H = 176, PIN_REST: P = [540, 1468];

const R = spline(ROUTE);
/** Frames the pin leaves each stop and arrives at the next. */
const LEGS = [0, 1, 2].map(i => ({from: i, to: i + 1, go: T.LIGHT_AT[i] + 2, land: T.LIGHT_AT[i + 1] - 2}));
/** How far along the route the pin is, in px. */
function routeAt(frame: number) {
  let d = 0;
  for (const g of LEGS) {
    const a = R.knots[STOP[g.from]], z = R.knots[STOP[g.to]];
    if (frame >= g.go) d = a + (z - a) * ramp(frame, [g.go, g.land], [0, 1], glide);
  }
  return d;
}
const MAP_ANCHOR: P = [540, 1060];
function mapCam(frame: number): {f: P; s: number} {
  const L = T.LIGHT_AT;
  const ks: [number, number, number, number][] = [ // frame, fx, fy, s
    [T.MAP_AT, 257, 760, 1.5], [L[0], 257, 780, 1.46], [L[1], 252, 1000, 1.4], [L[2], 300, 1050, 1.34], [L[3], 600, 1170, 1.12],
    [L[3] + 26, 540, 1040, 1.0], [T.SCENES.open[1], 540, 1032, 0.97],
  ];
  return {f: [keys(frame, ks.map(k => [k[0], k[1]])), keys(frame, ks.map(k => [k[0], k[2]]))], s: keys(frame, ks.map(k => [k[0], k[3]]))};
}

function MapLines({frame}: {frame: number}) {
  const a = T.MAP_AT;
  const lit = (i: number) => T.LIGHT_AT[i];
  return (
    <Layer>
      {STREETS.map((d, i) => <path key={`t${i}`} d={d} fill="none" stroke="rgba(243,241,234,0.2)" strokeWidth={1.5} strokeLinecap="round" {...draw(ramp(frame, [a + 10 + i * 2, a + 46 + i * 2], [0, 1], settle))}/>)}
      {ROADS.map((d, i) => <path key={`r${i}`} d={d} fill="none" stroke={FAINT} strokeWidth={2} strokeLinecap="round" {...draw(ramp(frame, [a + 6 + i * 4, a + 40 + i * 4], [0, 1], settle))}/>)}
      {SHORE.map((d, i) => <path key={`s${i}`} d={d} fill="none" stroke={LINE} strokeWidth={3} strokeLinecap="round" {...draw(ramp(frame, [a + i * 5, a + 44 + i * 5], [0, 1], settle))}/>)}
      <path d={BRIDGE} fill="none" stroke={LINE} strokeWidth={5} strokeLinecap="round" strokeDasharray="1 1" pathLength={1} strokeDashoffset={1 - ramp(frame, [a + 20, a + 50], [0, 1], settle)}/>
      <text x={720} y={990} fill={FAINT} style={{fontFamily: TEXT, fontSize: 26, fontWeight: 400}} opacity={fadeIn(frame, a + 30, 10)}>Lagos Lagoon</text>
      <text x={700} y={1432} fill={FAINT} style={{fontFamily: TEXT, fontSize: 26, fontWeight: 400}} opacity={fadeIn(frame, a + 36, 10)}>Atlantic</text>
      {/* the route, drawn in LIVE green behind the pin */}
      <path d={R.d} fill="none" stroke={C.live} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" pathLength={R.total}
        strokeDasharray={`${R.total} ${R.total}`} strokeDashoffset={R.total - routeAt(frame)}/>
      {AREAS.map((ar, i) => {
        const t = lit(i);
        const ring = ramp(frame, [t, t + 22], [0, 1], LINEAR);
        const on = ramp(frame, [t, t + 6], [0, 1], LINEAR);
        const labelX = ar.label === 'right' ? ar.at[0] + 26 : ar.at[0] - 26;
        return (
          <g key={ar.name} opacity={fadeIn(frame, a + 14 + i * 4, 8)}>
            <circle cx={ar.at[0]} cy={ar.at[1]} r={10} fill={on > 0 ? mix(C.chalk as any, C.live as any, on) : C.chalk}/>
            {ring > 0 && ring < 1 && <circle cx={ar.at[0]} cy={ar.at[1]} r={10 + ring * 46} fill="none" stroke={C.live} strokeWidth={4} opacity={1 - ring}/>}
            <text x={labelX} y={ar.at[1] + 10} textAnchor={ar.label === 'right' ? 'start' : 'end'} fill={on > 0 ? C.chalk : DIM}
              style={{fontFamily: TEXT, fontSize: 30, fontWeight: 600}}>{ar.name}</text>
          </g>
        );
      })}
    </Layer>
  );
}

function Open({frame}: {frame: number}) {
  const cam = mapCam(frame);
  const camMax = 1.5;
  // The pin: drops under the stack, waits, glides into the map at Ikeja and rides the route.
  const drop = ramp(frame, [T.PIN_DROP, T.PIN_LAND], [0, 1], Easing2.in);
  const routeScreen = toScreen(R.pointAt(routeAt(frame)), cam.f, MAP_ANCHOR, cam.s);
  const go = ramp(frame, [T.STACK_OUT, T.STACK_OUT + 26], [0, 1], glide);
  let pin: P = frame < T.PIN_LAND ? [PIN_REST[0], -200 + (PIN_REST[1] + 200) * drop] : PIN_REST;
  if (go > 0) pin = [PIN_REST[0] + (routeScreen[0] - PIN_REST[0]) * go, PIN_REST[1] + (routeScreen[1] - PIN_REST[1]) * go];
  const pinH = PIN_H + (116 - PIN_H) * go;
  // a landing nudge, from rest: the pin settles 10 px after it touches down
  const bump = frame >= T.PIN_LAND ? Math.sin(Math.min(1, (frame - T.PIN_LAND) / 8) * Math.PI) * 10 * (1 - go) : 0;
  const dot = ramp(frame, [T.DOT_AT, T.DOT_AT + 8], [0, 1], settle);
  const ring = ramp(frame, [T.DOT_AT, T.DOT_AT + 20], [0, 1], LINEAR);
  const ring2 = ramp(frame, [T.LIGHT_AT[3], T.LIGHT_AT[3] + 20], [0, 1], LINEAR);
  const rule = ramp(frame, [T.RULE_AT, T.RULE_AT + 14], [0, 1], settle) - ramp(frame, [T.STACK_OUT + 4, T.STACK_OUT + 16], [0, 1], exitE);
  const L = T.LIGHT_AT;
  return (
    <AbsoluteFill style={{background: C.night}}>
      {frame >= T.MAP_AT - 1 && <AbsoluteFill style={{clipPath: 'inset(540px 0 0 0)'}}><Cam f={cam.f} at={MAP_ANCHOR} s={cam.s} max={camMax}><MapLines frame={frame}/></Cam></AbsoluteFill>}
      <Layer>
        {HOOK_LINES.map((l, i) => (
          <Riser key={l.w} id={`hook-${i}`} text={l.w} x={M} y={l.base} size={l.size} fill={i === 3 ? C.live : C.chalk} frame={frame}
            inAt={T.WORDS_AT[i] - 3} outAt={T.STACK_OUT + i * 3} from={i === 3 ? 'right' : 'below'} len={i === 3 ? 12 : 10}/>
        ))}
        {rule > 0 && <line x1={M} x2={M + MW * clamp01(rule)} y1={RULE_Y} y2={RULE_Y} stroke={C.chalk} strokeWidth={4} strokeLinecap="round"/>}
        <Band id="area" frame={frame} words={[
          {text: 'IKEJA', at: L[0] - 4}, {text: 'SURULERE', at: L[1] - 4}, {text: 'YABA', at: L[2] - 4}, {text: 'LEKKI', at: L[3] - 4},
          {text: '4 TEAMS', at: T.TEAMS_AT - 4, fill: C.live},
        ]}/>
      </Layer>
      {frame >= T.PIN_DROP && <Pin x={pin[0]} y={pin[1] - bump} h={pinH} dot={dot} ring={ring > 0 && ring < 1 ? ring : ring2}/>}
    </AbsoluteFill>
  );
}
const Easing2 = {in: (t: number) => t * t * t};

// ---------- 3 · invite: four teams, twenty players ----------

const TEAMS = ['IKEJA', 'SURULERE', 'YABA', 'LEKKI'];
const LANE_Y = 724, LANE_H = 172, DOT_R = 34;
const DOT_X = [0, 1, 2, 3, 4].map(j => 572 + j * 100);

function Digit({id, frame, x, y, size, value, changedAt, fill}: {id: string; frame: number; x: number; y: number; size: number; value: [string, string]; changedAt: number; fill: string}) {
  const p = ramp(frame, [changedAt, changedAt + 5], [0, 1], settle);
  const cap = CAP * size;
  return (
    <Mask id={id} x={x - 20} y={y - cap * 1.12} w={size * 0.9} h={cap * 1.24}>
      {p < 1 && <g transform={`translate(0 ${-p * cap * 1.2})`}><Word text={value[0]} x={x} y={y} size={size} fill={fill}/></g>}
      <g transform={`translate(0 ${(1 - p) * cap * 1.2})`}><Word text={value[1]} x={x} y={y} size={size} fill={fill}/></g>
    </Mask>
  );
}

function Invite({frame}: {frame: number}) {
  const [a, z] = T.SCENES.invite;
  const pingT = (k: number) => T.PING_AT + Math.round(k * T.PING_GAP);
  const fw = whole(frame);
  const n = Array.from({length: 20}, (_, k) => pingT(k)).filter(t => fw >= t).length;
  const lastAt = n ? pingT(n - 1) : a;
  const tensAt = n >= 20 ? pingT(19) : n >= 10 ? pingT(9) : a;
  const pad = (v: number) => String(Math.max(0, v)).padStart(2, '0');
  const all = ramp(frame, [T.ALL_IN, T.ALL_IN + 8], [0, 1], LINEAR);
  const numFill = all > 0 ? mix(C.chalk as any, C.live as any, all) : C.chalk;
  const S = 400, cap = CAP * S, base = 312 + cap;
  const cell = (Math.max(...'0123456789'.split('').map(c => em(c).ink)) + 0.06) * S;
  const labelX = M + cell * 2 + 30;
  const labelS = Math.min(64, fit('PLAYERS', W - M - labelX));
  const cs = ramp(frame, [a - 4, z], [1.05, 1.0], LINEAR);
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Cam f={[540, 1000]} at={[540, 1000]} s={cs} max={1.05}>
        <Layer>
          {/* the counter: players in */}
          <Digit id="cnt-0" frame={frame} x={M} y={base} size={S} value={[pad(n - 10)[0], pad(n)[0]]} changedAt={tensAt} fill={numFill}/>
          <Digit id="cnt-1" frame={frame} x={M + cell} y={base} size={S} value={[pad(n - 1)[1], pad(n)[1]]} changedAt={lastAt} fill={numFill}/>
          <Riser id="pl-1" text="PLAYERS" x={labelX} y={base - CAP * labelS - 22} size={labelS} fill={C.chalk} frame={frame} inAt={a + 2}/>
          <Riser id="pl-2" text="IN" x={labelX} y={base} size={labelS} fill={C.live} frame={frame} inAt={a + 5}/>
          {/* four lanes, a team each, five players a lane */}
          {TEAMS.map((t, i) => {
            const y = LANE_Y + i * LANE_H, mid = y + LANE_H / 2;
            return (
              <g key={t}>
                <line x1={M} x2={M + MW * ramp(frame, [a + i * 3, a + 18 + i * 3], [0, 1], settle)} y1={y} y2={y} stroke={FAINT} strokeWidth={2}/>
                <Riser id={`team-${i}`} text={t} x={M} y={mid + CAP * 52 / 2} size={52} fill={C.chalk} frame={frame} inAt={a + 2 + i * 3} from="left" len={12}/>
                {DOT_X.map((x, j) => {
                  const k = i * 5 + j, t0 = pingT(k);
                  const ring = ramp(frame, [t0 - 8, t0 + 10], [0, 1], LINEAR);
                  const fill = ramp(frame, [t0, t0 + 6], [0, 1], settle);
                  const tick = ramp(frame, [t0 + 2, t0 + 9], [0, 1], settle);
                  return (
                    <g key={j} opacity={fadeIn(frame, a + 6 + i * 3 + j, 6)}>
                      <circle cx={x} cy={mid} r={DOT_R} fill="none" stroke={DIM} strokeWidth={3}/>
                      {ring > 0 && ring < 1 && <circle cx={x} cy={mid} r={DOT_R + ring * 40} fill="none" stroke={C.live} strokeWidth={4} opacity={1 - ring}/>}
                      {fill > 0 && <circle cx={x} cy={mid} r={DOT_R * (0.5 + 0.5 * fill)} fill={C.live} opacity={Math.min(1, fill * 2)}/>}
                      {tick > 0 && <path d={`M ${x - 14} ${mid + 1} L ${x - 4} ${mid + 11} L ${x + 15} ${mid - 10}`} fill="none" stroke={C.black} strokeWidth={6}
                        strokeLinecap="round" strokeLinejoin="round" {...draw(tick)}/>}
                    </g>
                  );
                })}
              </g>
            );
          })}
          <line x1={M} x2={M + MW * ramp(frame, [a + 12, a + 30], [0, 1], settle)} y1={LANE_Y + 4 * LANE_H} y2={LANE_Y + 4 * LANE_H} stroke={FAINT} strokeWidth={2}/>
        </Layer>
      </Cam>
    </AbsoluteFill>
  );
}

// ---------- 4 · Saturday ----------

const DAYS = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];

function Sat({frame}: {frame: number}) {
  const [a, z] = T.SCENES.sat;
  const sz = fit('SATURDAY', MW), base = 700;
  const slab = ramp(frame, [T.SLAB_AT, T.SLAB_AT + 10], [0, 1], settle);
  const pmS = fit('4 PM', MW - 40), pmBase = 760 + (440 + CAP * pmS) / 2;
  const ring = ramp(frame, [T.RING_AT, T.RING_AT + 12], [0, 1], settle);
  const dayS = 60, dayY = 400, col = MW / 7;
  const cs = ramp(frame, [a - 4, z + 4], [1.0, 1.025], LINEAR);
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Cam f={[540, 960]} at={[540, 960]} s={cs} max={1.025}>
        <Layer>
          {DAYS.map((d, i) => (
            <g key={i} opacity={fadeIn(frame, a - 2 + i, 4)}>
              <Word text={d} x={M + col * (i + 0.5)} y={dayY} size={dayS} fill={i === 5 ? C.chalk : FAINT} align="center"/>
            </g>
          ))}
          <circle cx={M + col * 5.5} cy={dayY - CAP * dayS / 2} r={58} fill="none" stroke={C.live} strokeWidth={6} strokeLinecap="round"
            transform={`rotate(-90 ${M + col * 5.5} ${dayY - CAP * dayS / 2})`} {...draw(ring)}/>
          <Riser id="sat" text="SATURDAY" x={M} y={base} size={sz} fill={C.chalk} frame={frame} inAt={T.SAT_AT - 3}/>
          {/* the slab: LIVE green, black type, wiping in from the left */}
          <defs><clipPath id="slab"><rect x={0} y={760} width={W * slab} height={440}/></clipPath></defs>
          <g clipPath="url(#slab)">
            <rect x={0} y={760} width={W} height={440} fill={C.live}/>
            <g transform={`translate(${-(1 - slab) * 260} 0)`}><Word text="4 PM" x={M + 20} y={pmBase} size={pmS} fill={C.black}/></g>
          </g>
          <text x={M} y={1288} fill={C.chalk} opacity={fadeIn(frame, T.SLAB_AT + 8, 6)} style={{fontFamily: TEXT, fontSize: 40, fontWeight: 400}}
            transform={`translate(0 ${(1 - ramp(frame, [T.SLAB_AT + 8, T.SLAB_AT + 22], [0, 1], settle)) * 24})`}>5-a-side at Yaba · 4 teams · 20 players</text>
        </Layer>
      </Cam>
    </AbsoluteFill>
  );
}

// ---------- 5 + 6 · the bracket, and the champion ----------

type Slot = {x: number; y: number; w: number; h: number};
const SH = 112;
const S1: Slot[] = [{x: M, y: 600, w: 440, h: SH}, {x: M, y: 736, w: 440, h: SH}, {x: M, y: 1040, w: 440, h: SH}, {x: M, y: 1176, w: 440, h: SH}];
const F: Slot[] = [{x: 584, y: 668, w: 424, h: SH}, {x: 584, y: 1108, w: 424, h: SH}];
const CH: Slot = {x: 584, y: 888, w: 424, h: SH};
const mid = (s: Slot): P => [s.x + s.w / 2, s.y + s.h / 2];
const FACE: Record<string, Photo> = {IKEJA: PHOTOS.phoneSmile, SURULERE: PHOTOS.hoopHold, YABA: PHOTOS.hoopDribble, LEKKI: PHOTOS.phoneWall};
// semi 1: Ikeja 4-2 Surulere; semi 2: Yaba 3-1 Lekki; final: Ikeja 3-2 Yaba
const MATCHES = [
  {a: 0, b: 1, sa: '4', sb: '2', slots: [S1[0], S1[1]], next: F[0], winner: 'IKEJA', path: (): string => `M ${S1[0].x + S1[0].w} ${mid(S1[0])[1]} H 548 V ${mid(F[0])[1]} H ${F[0].x}`},
  {a: 2, b: 3, sa: '3', sb: '1', slots: [S1[2], S1[3]], next: F[1], winner: 'YABA', path: (): string => `M ${S1[2].x + S1[2].w} ${mid(S1[2])[1]} H 548 V ${mid(F[1])[1]} H ${F[1].x}`},
  {a: 0, b: 2, sa: '3', sb: '2', slots: [F[0], F[1]], next: CH, winner: 'IKEJA', path: (): string => `M 796 ${F[0].y + SH} V ${CH.y}`},
];
const NAMES = ['IKEJA', 'SURULERE', 'YABA', 'LEKKI'];
const SCORE_S = 52, NAME_S = 34;

/** A slot: a line-drawn box, a face cut-out, the team's name. */
function SlotBox({s, frame, at, name, dim = 0, hot = 0, id}: {s: Slot; frame: number; at: number; name?: string; dim?: number; hot?: number; id: string}) {
  const o = 1 - 0.62 * dim;
  const stroke = hot > 0 ? mix(C.chalk as any, C.live as any, hot) : C.chalk;
  const r = 28;
  const d = `M ${s.x + r} ${s.y} H ${s.x + s.w - r} A ${r} ${r} 0 0 1 ${s.x + s.w} ${s.y + r} V ${s.y + s.h - r} A ${r} ${r} 0 0 1 ${s.x + s.w - r} ${s.y + s.h} H ${s.x + r} A ${r} ${r} 0 0 1 ${s.x} ${s.y + s.h - r} V ${s.y + r} A ${r} ${r} 0 0 1 ${s.x + r} ${s.y} Z`;
  return (
    <g opacity={o}>
      <path d={d} fill="none" stroke={stroke} strokeWidth={3} {...draw(ramp(frame, [at, at + 16], [0, 1], settle))}/>
      {name && <Riser id={id} text={name} x={s.x + 112} y={s.y + s.h / 2 + CAP * NAME_S / 2} size={NAME_S} fill={C.chalk} frame={frame} inAt={at + 8} len={8}/>}
    </g>
  );
}

function Bracket({frame}: {frame: number}) {
  const [a, z] = T.SCENES.bracket;
  const at = T.DRAW_AT;
  const M3 = T.MATCH_AT;
  const champ = ramp(frame, [T.CHAMP_PIN - 10, z + 4], [0, 1], LINEAR);
  const cs = keys(frame, [[a, 1.0], [T.CHAMP_PIN - 8, 1.0], [z, 1.3]]);
  const cf: P = [keys(frame, [[a, 540], [T.CHAMP_PIN - 8, 540], [z, 796]]), keys(frame, [[a, 944], [T.CHAMP_PIN - 8, 944], [z, 930]])];
  const camAt: P = [540, 1000];
  // the big score of each match, and where its digits go
  const bigS = 380, bigY = 1120;
  const losers = [ramp(frame, [M3[0] + T.ADVANCE, M3[0] + T.ADVANCE + 8], [0, 1], LINEAR), ramp(frame, [M3[1] + T.ADVANCE, M3[1] + T.ADVANCE + 8], [0, 1], LINEAR)];
  const fLoser = ramp(frame, [M3[2] + T.ADVANCE, M3[2] + T.ADVANCE + 8], [0, 1], LINEAR);
  const busy = Math.max(...M3.map(t => ramp(frame, [t - 2, t + 3], [0, 1], LINEAR) * (1 - ramp(frame, [t + T.FLY, t + T.FLY + 10], [0, 1], LINEAR))));
  const back = 1 - 0.75 * busy; // the bracket steps back while a score fills the frame
  const champDim = 1 - 0.6 * champ;
  const col1 = 1 - ramp(frame, [T.CHAMP_PIN - 8, T.CHAMP_PIN + 16], [0, 1], LINEAR); // the semis leave the frame as the camera goes in
  const pinDrop = ramp(frame, [T.CHAMP_PIN - 12, T.CHAMP_PIN], [0, 1], Easing2.in);
  const pinXY: P = [CH.x + CH.w - 70, CH.y];
  const pinScreen = toScreen(pinXY, cf, camAt, cs);
  const pinH = 100 * cs;
  const dot = ramp(frame, [T.CHAMP_PIN + 4, T.CHAMP_PIN + 12], [0, 1], settle);
  const pulse = (frame - T.CHAMP_PIN - 4) % 24 / 24;
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Cam f={cf} at={camAt} s={cs} max={1.3}>
        <div style={{position: 'absolute', inset: 0, opacity: back}}>
          <Layer>
            {/* connectors, faint */}
            <g stroke={FAINT} strokeWidth={3} fill="none" opacity={champDim}>
              {MATCHES.map((m, i) => <path key={i} d={m.path()} opacity={i < 2 ? col1 : 1} {...draw(ramp(frame, [at + 14 + i * 4, at + 34 + i * 4], [0, 1], settle))}/>)}
              <path d={`M 796 ${F[1].y} V ${CH.y + SH}`} {...draw(ramp(frame, [at + 26, at + 40], [0, 1], settle))}/>
            </g>
            <g opacity={col1}>{S1.map((s, i) => <SlotBox key={i} id={`s1-${i}`} s={s} frame={frame} at={at + i * 3} name={NAMES[i]}
              dim={i === 1 ? losers[0] : i === 3 ? losers[1] : 0}/>)}</g>
            <SlotBox id="f-0" s={F[0]} frame={frame} at={at + 18} name={frame >= M3[0] + T.ADVANCE + 10 ? 'IKEJA' : undefined} dim={champ * 0.6}/>
            <SlotBox id="f-1" s={F[1]} frame={frame} at={at + 21} name={frame >= M3[1] + T.ADVANCE + 10 ? 'YABA' : undefined} dim={Math.max(fLoser, champ)}/>
            <SlotBox id="ch" s={CH} frame={frame} at={at + 24} name={frame >= M3[2] + T.ADVANCE + 10 ? 'IKEJA' : undefined} hot={ramp(frame, [T.CHAMP_PIN, T.CHAMP_PIN + 10], [0, 1], LINEAR)}/>
            {/* the winners' road, in LIVE green */}
            {MATCHES.map((m, i) => <path key={i} d={m.path()} opacity={i < 2 ? Math.max(col1, 0.0) : 1} fill="none" stroke={C.live} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round"
              {...draw(ramp(frame, [M3[i] + T.ADVANCE, M3[i] + T.ADVANCE + 14], [0, 1], settle))}/>)}
            {/* the digits that landed in their slots */}
            {MATCHES.map((m, i) => [m.sa, m.sb].map((d, j) => {
              const s = m.slots[j];
              const t0 = M3[i] + T.FLY, p = ramp(frame, [t0, t0 + 12], [0, 1], glide);
              if (p < 1) return null;
              const won = j === 0;
              if (i < 2 && col1 <= 0) return null;
              return <Word key={`${i}${j}`} opacity={i < 2 ? col1 : 1} text={d} x={s.x + s.w - 28} y={s.y + s.h / 2 + CAP * SCORE_S / 2} size={SCORE_S} fill={won ? C.live : C.chalk} align="right"/>;
            }))}
          </Layer>
          {/* face cut-outs in the slots */}
          <div style={{position: 'absolute', inset: 0, opacity: col1}}>{S1.map((s, i) => <FaceAt key={i} s={s} photo={FACE[NAMES[i]]} frame={frame} at={at + 10 + i * 3} dim={i === 1 ? losers[0] : i === 3 ? losers[1] : 0}/>)}</div>
          {frame >= M3[0] + T.ADVANCE + 8 && <FaceAt s={F[0]} photo={FACE.IKEJA} frame={frame} at={M3[0] + T.ADVANCE + 8}/>}
          {frame >= M3[1] + T.ADVANCE + 8 && <FaceAt s={F[1]} photo={FACE.YABA} frame={frame} at={M3[1] + T.ADVANCE + 8} dim={Math.max(fLoser, champ)}/>}
          {frame >= M3[2] + T.ADVANCE + 8 && <FaceAt s={CH} photo={FACE.IKEJA} frame={frame} at={M3[2] + T.ADVANCE + 8}/>}
        </div>
      </Cam>
      <Layer>
        <Band id="br" frame={frame} words={[{text: 'SEMIS', at: a + 2}, {text: 'FINAL', at: M3[2] - 4}, {text: 'CHAMPIONS', at: T.CHAMPIONS_AT, fill: C.live}]}/>
        {/* the scores: huge, then each digit flies into its slot */}
        {MATCHES.map((m, i) => {
          const t = M3[i];
          if (frame < t - 2 || frame > t + T.FLY + 14) return null;
          const txt = `${m.sa}–${m.sb}`, e = em(txt);
          const left = 540 - (e.l + e.ink / 2) * bigS;
          const xs = [left, left + (em(m.sa + '–').adv - em('–').adv) * bigS, left + (e.adv - em(m.sb).adv) * bigS];
          const slam = ramp(frame, [t - 2, t + 6], [0, 1], settle);
          const appear = ramp(frame, [t - 2, t + 1], [0, 1], LINEAR);
          const p = ramp(frame, [t + T.FLY, t + T.FLY + 12], [0, 1], glide);
          const sc = 1.22 - 0.22 * slam;
          return (
            <g key={i} opacity={appear}>
              {[m.sa, '–', m.sb].map((ch, j) => {
                const ox = 540 + (xs[j] - 540) * sc, oy = bigY + 0 * sc;
                if (j === 1) return <g key={j} opacity={1 - p}><g transform={`translate(${ox} ${oy}) scale(${sc})`}><Word text={ch} x={0} y={0} size={bigS} fill={C.chalk} style={{}}/></g></g>;
                const s = m.slots[j === 0 ? 0 : 1];
                // the slot digit's origin, right-aligned in its slot, through the camera
                const m1 = em(ch);
                const tx = s.x + s.w - 28 - (m1.adv - m1.r) * SCORE_S, ty = s.y + s.h / 2 + CAP * SCORE_S / 2;
                const [sx, sy] = toScreen([tx, ty], cf, camAt, cs);
                const x0 = ox + 0, y0 = oy;
                const k = sc * (1 - p) + (SCORE_S * cs / bigS) * p;
                const gx = x0 + (sx - x0) * p, gy = y0 + (sy - y0) * p;
                return <g key={j} transform={`translate(${gx} ${gy}) scale(${k})`}><text x={0} y={0} fill={j === 0 ? C.live : C.chalk} style={{...CAPS, fontSize: bigS}}>{ch}</text></g>;
              })}
            </g>
          );
        })}
      </Layer>
      {frame >= T.CHAMP_PIN - 12 && <Pin x={pinScreen[0]} y={-180 + (pinScreen[1] + 180) * pinDrop} h={pinH} dot={dot}
        ring={frame >= T.CHAMP_PIN + 4 ? pulse : 0}/>}
    </AbsoluteFill>
  );
}

/** A face cut-out in a slot, popping in. */
function FaceAt({s, photo, frame, at, dim = 0}: {s: Slot; photo: Photo; frame: number; at: number; dim?: number}) {
  const p = ramp(frame, [at, at + 10], [0, 1], settle);
  return (
    <div style={{position: 'absolute', left: s.x + 16, top: s.y + (s.h - 80) / 2, opacity: ramp(frame, [at, at + 4], [0, 1], LINEAR) * (1 - 0.62 * dim), transform: `scale(${0.85 + 0.15 * p})`}}>
      <Face photo={photo} size={80} ring={C.night} ringW={3}/>
    </div>
  );
}

// ---------- 7 · the share card ----------

function Share({frame}: {frame: number}) {
  const [a, z] = T.SCENES.share;
  const up = ramp(frame, [a - 2, a + 14], [0, 1], settle);
  const cx = 120, cy = 380, cw = 840, ch = 1080;
  const ik = fit('IKEJA', cw - 96);
  const tap = frame >= T.SHARE_TAP && frame < T.SHARE_TAP + 10 ? Math.sin(((frame - T.SHARE_TAP) / 10) * Math.PI) : 0;
  const tapRing = ramp(frame, [T.SHARE_TAP, T.SHARE_TAP + 16], [0, 1], LINEAR);
  const cs = ramp(frame, [a - 4, z + 4], [1.0, 1.05], LINEAR);
  // the mini bracket on the card, in card pixels
  const mb = {x: 48, y: 560, w: 330, h: 76, gap: 16};
  const rows = [0, 1, 2, 3].map(i => mb.y + i * (mb.h + mb.gap) + (i >= 2 ? 24 : 0));
  const fx = mb.x + mb.w + 56, scoreW = em('3–2').ink * 96, lineEnd = cw - 48 - scoreW - 28, f0 = (rows[0] + rows[1] + mb.h) / 2, f1 = (rows[2] + rows[3] + mb.h) / 2;
  const d0 = ramp(frame, [a + 10, a + 26], [0, 1], settle), d1 = ramp(frame, [a + 18, a + 32], [0, 1], settle);
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Cam f={[540, 920]} at={[540, 920]} s={cs} max={1.05}>
        <div style={{position: 'absolute', left: cx, top: cy, width: cw, height: ch, borderRadius: 48, background: C.black, overflow: 'hidden',
          opacity: ramp(frame, [a - 2, a + 3], [0, 1], LINEAR), transform: `translateY(${(1 - up) * 220}px) rotate(${(1 - up) * -4}deg)`}}>
          <Lockup x={48} y={52} w={250}/>
          <div style={{position: 'absolute', right: 48, top: 56, fontFamily: TEXT, fontSize: 30, fontWeight: 400, color: DIM}}>Saturday Cup</div>
          <div style={{position: 'absolute', left: 48, right: 48, top: 140, height: 2, background: 'rgba(243,241,234,0.12)'}}/>
          <div style={{position: 'absolute', left: 48, top: 180, fontFamily: TEXT, fontSize: 34, fontWeight: 400, color: DIM}}>Champions</div>
          <svg width={cw} height={ch} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
            <Riser id="card-ik" text="IKEJA" x={48} y={250 + CAP * ik} size={ik} fill={C.live} frame={frame} inAt={a + 6}/>
            {/* mini bracket */}
            <g fill="none" strokeWidth={3}>
              {rows.map((y, i) => <rect key={i} x={mb.x} y={y} width={mb.w} height={mb.h} rx={20} stroke={i === 0 ? C.live : FAINT} pathLength={1}
                strokeDasharray="1 1" strokeDashoffset={1 - ramp(frame, [a + 8 + i * 2, a + 22 + i * 2], [0, 1], settle)}/>)}
              <path d={`M ${mb.x + mb.w} ${rows[1] + mb.h / 2} H ${fx - 30} V ${f0} M ${mb.x + mb.w} ${rows[3] + mb.h / 2} H ${fx - 30} V ${f1} M ${mb.x + mb.w} ${rows[2] + mb.h / 2} H ${fx - 30}`}
                stroke={FAINT} {...draw(d0)}/>
              <path d={`M ${mb.x + mb.w} ${rows[0] + mb.h / 2} H ${fx - 30} V ${f0} H ${fx} V ${(f0 + f1) / 2} H ${lineEnd}`} stroke={C.live} strokeWidth={6}
                strokeLinecap="round" strokeLinejoin="round" {...draw(d1)}/>
              <path d={`M ${fx - 30} ${f1} H ${fx} V ${(f0 + f1) / 2}`} stroke={FAINT} {...draw(d0)}/>
            </g>
            {rows.map((y, i) => (
              <g key={i} opacity={fadeIn(frame, a + 14 + i * 2, 5)}>
                <Word text={NAMES[i]} x={mb.x + 88} y={y + mb.h / 2 + CAP * 22 / 2} size={22} fill={i === 0 ? C.chalk : DIM}/>
                <Word text={['4', '2', '3', '1'][i]} x={mb.x + mb.w - 22} y={y + mb.h / 2 + CAP * 30 / 2} size={30} fill={i === 0 || i === 2 ? C.chalk : DIM} align="right"/>
              </g>
            ))}
            <g opacity={fadeIn(frame, a + 24, 6)}>
              <Word text="3–2" x={cw - 48} y={(f0 + f1) / 2 + CAP * 96 / 2} size={96} fill={C.chalk} align="right"/>
            </g>
          </svg>
          {rows.map((y, i) => (
            <div key={i} style={{position: 'absolute', left: mb.x + 14, top: y + (mb.h - 56) / 2, opacity: fadeIn(frame, a + 14 + i * 2, 5)}}>
              <Face photo={FACE[NAMES[i]]} size={56} ring={C.black} ringW={2}/>
            </div>
          ))}
          <div style={{position: 'absolute', left: 48, top: 452, fontFamily: TEXT, fontSize: 40, fontWeight: 600, color: C.chalk}}>Final 3–2 against Yaba</div>
          <div style={{position: 'absolute', left: 48, bottom: 56, fontFamily: TEXT, fontSize: 28, fontWeight: 400, color: DIM, lineHeight: 1.35}}>Saturday · 5-a-side<br/>20 players</div>
          <div style={{position: 'absolute', right: 48, bottom: 48, height: 96, padding: '0 48px', borderRadius: 48, background: C.live, color: C.black, fontFamily: TEXT,
            fontWeight: 600, fontSize: 34, display: 'flex', alignItems: 'center', transform: `scale(${1 - 0.03 * tap})`,
            opacity: fadeIn(frame, a + 20, 6)}}>Share</div>
          {tapRing > 0 && tapRing < 1 && <div style={{position: 'absolute', right: 48 + 90, bottom: 48 + 48 - 40, width: 80, height: 80, borderRadius: '50%',
            border: `4px solid ${C.chalk}`, boxSizing: 'border-box', opacity: 1 - tapRing, transform: `scale(${1 + tapRing * 1.6})`}}/>}
        </div>
      </Cam>
    </AbsoluteFill>
  );
}

// ---------- 8 · end card ----------

function End({frame}: {frame: number}) {
  const [a, z] = T.SCENES.end;
  const lw = 760, lh = lw * lockupAspect();
  const cs = ramp(frame, [a - 4, z], [1.0, 1.06], LINEAR);
  const show = (i: number) => ramp(frame, [a + (i === 0 ? 0 : 2 + i * 2), a + (i === 0 ? 12 : 14 + i * 2)], [0, 1], settle);
  const rise = (t: number): CSSProperties => ({opacity: ramp(frame, [t, t + 6], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + 16], [0, 1], settle)) * 28}px)`});
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Cam f={[540, 900]} at={[540, 900]} s={cs} max={1.06}>
        <Lockup x={(W - lw) / 2} y={700} w={lw} show={show}/>
        {/* the live light pulses, twice */}
        {[T.END + 12, T.END + 44].map(t => {
          const r = ramp(frame, [t, t + 24], [0, 1], LINEAR);
          if (r <= 0 || r >= 1) return null;
          const vb = LOCKUP_VB, k = lw / vb[2], d = 2 * 112.75 * k;
          return <div key={t} style={{position: 'absolute', left: (W - lw) / 2 + (-490.05 - vb[0]) * k - d / 2, top: 700 + (-830.5 - vb[1]) * k - d / 2, width: d, height: d,
            borderRadius: '50%', border: `4px solid ${C.live}`, boxSizing: 'border-box', opacity: 1 - r, transform: `scale(${1 + r * 2.6})`}}/>;
        })}
        <div style={{position: 'absolute', left: 0, width: W, top: 700 + lh + 90, textAlign: 'center', fontFamily: TEXT, fontSize: 46, fontWeight: 400, color: C.chalk, ...rise(T.INFO_AT)}}>
          Run your own tournament
        </div>
        <div style={{position: 'absolute', left: 0, width: W, top: 700 + lh + 190, display: 'flex', justifyContent: 'center', gap: 20, ...rise(T.INFO_AT + 6)}}>
          <div style={{height: 100, padding: '0 48px', borderRadius: 50, background: C.live, color: C.black, fontFamily: TEXT, fontWeight: 600, fontSize: 34, display: 'flex', alignItems: 'center'}}>Get the app</div>
          <div style={{height: 100, padding: '0 48px', borderRadius: 50, border: '2px solid rgba(243,241,234,0.4)', boxSizing: 'border-box', color: C.chalk, fontFamily: TEXT,
            fontWeight: 600, fontSize: 34, display: 'flex', alignItems: 'center'}}>Launching in Lagos</div>
        </div>
      </Cam>
    </AbsoluteFill>
  );
}

// ---------- the composition ----------

const blurOn = (ws: [number, number][]) => (f: number) => (ws.some(([a, z]) => f >= a && f < z) ? 6 : 1);

const SCENES: Scene[] = [
  {name: 'Open', from: T.SCENES.open[0], to: T.SCENES.open[1], draw: f => <Open frame={f}/>, whipIn: false, whipOut: false,
    blur: blurOn([[0, 30], [T.PIN_DROP, T.PIN_LAND + 2], [T.STACK_OUT, T.STACK_OUT + 22], ...bandMoves([...T.LIGHT_AT.map(t => t - 4), T.TEAMS_AT - 4])])},
  {name: 'Invite', from: T.SCENES.invite[0], to: T.SCENES.invite[1], draw: f => <Invite frame={f}/>, whipIn: false, whipOut: false, blur: blurOn([[T.SCENES.invite[0], T.SCENES.invite[0] + 14]])},
  {name: 'Sat', from: T.SCENES.sat[0], to: T.SCENES.sat[1], draw: f => <Sat frame={f}/>, whipIn: false, whipOut: false, blur: blurOn([[T.SCENES.sat[0], T.SLAB_AT + 10]])},
  {name: 'Bracket', from: T.SCENES.bracket[0], to: T.SCENES.bracket[1], draw: f => <Bracket frame={f}/>, whipIn: false, whipOut: false,
    blur: blurOn([...bandMoves([T.SCENES.bracket[0] + 2, T.MATCH_AT[2] - 4, T.CHAMPIONS_AT]), ...T.MATCH_AT.map(t => [t - 2, t + 4] as [number, number]), ...T.MATCH_AT.map(t => [t + T.FLY, t + T.FLY + 12] as [number, number]), [T.CHAMP_PIN - 12, T.CHAMP_PIN + 1]])},
  {name: 'Share', from: T.SCENES.share[0], to: T.SCENES.share[1], draw: f => <Share frame={f}/>, whipIn: false, whipOut: false, blur: blurOn([[T.SCENES.share[0], T.SCENES.share[0] + 12]])},
  {name: 'End', from: T.SCENES.end[0], to: T.SCENES.end[1], draw: f => <End frame={f}/>, whipIn: false, whipOut: false},
];

export const COMP_ID = 'arena-explainer-03';

export function Video() {
  useThemeFonts(THEME);
  return (
    <AbsoluteFill style={{background: C.night}}>
      <style>{'*{transition:none!important;animation:none!important}'}</style>
      <Scenes theme={THEME} scenes={SCENES}/>
      <Audio src={staticFile('explainers/03/mix.wav')}/>
    </AbsoluteFill>
  );
}
