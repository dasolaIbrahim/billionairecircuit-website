import type React from 'react';
import type {ReactNode} from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {useThemeFonts} from '../../kit/fonts';
import {bezier, LINEAR, ramp, scramble, whole} from '../../kit/motion';
import {resolve, stack} from '../../kit/theme';
import {Badge, C, data, GlyphPaths, IconTile, Placed, springPos, type Status} from '../../arena/parts';
import {Face, type Photo, PhotoFrame, PHOTOS} from '../../product/photos';
import * as TM from './timing';

// Explainer 04, ARENA for venues: own a court that sits empty at 8 pm (hook), list it (photos, sports, price), go
// live on the map, watch the evening fill with bookings, get the Verified Arena sign, and be found by players across
// Lagos. The light variant: Chalk ground laid out like a magazine, big photos and mockups in rounded frames, calm
// slides and crossfades between pages. Signal is the one accent in each scene; status colours only on badges.
// Safe zone: everything that matters between y 260 and y 1540, and at least 72 px in from the sides.

export const THEME = resolve({
  name: 'ARENA for venues',
  preset: 'calm',
  color: {
    paper: '#F3F1EA', ink: '#0A0B0A', muted: '#5C625E', faint: '#9A9E98', hair: '#DEDCD3', well: '#EAE8E0', accent: '#22E27A', onAccent: '#0A0B0A',
    dark: {paper: '#0F3B2B', ink: '#F3F1EA', muted: '#A9BDB3', faint: '#4E6B5E', hair: '#22503E', well: '#134733', accent: '#22E27A', onAccent: '#0A0B0A'},
  },
  font: {
    display: {family: 'Sora', weight: 800, fallback: 'Arial, sans-serif', src: {file: 'fonts/Sora.ttf'}, licence: 'ofl'},
    text: {family: 'Sora', weight: 400, fallback: 'Arial, sans-serif', src: {file: 'fonts/Sora.ttf'}, licence: 'ofl'},
    mono: {family: 'Sora', weight: 400, fallback: 'Arial, sans-serif', src: {file: 'fonts/Sora.ttf'}, licence: 'ofl'},
  },
  frame: {w: 1080, h: 1920, fps: 30, scale: 1},
});
const T = THEME;
const settle = bezier([0.16, 1, 0.3, 1]), glide = bezier([0.65, 0, 0.35, 1]), easeIn = bezier([0.55, 0, 0.9, 0.45]);
const TEXT = stack(T.font.text), DISPLAY = stack(T.font.display);
// ARENA's one typeface is Sora: display in Sora 800 capitals, text in Sora 400, UI labels in 600.
const WIDE: React.CSSProperties = {fontFamily: DISPLAY, fontWeight: 800, letterSpacing: 0};

const W = 1080, H = 1920, M = 72, CW = W - 2 * M;
const HEAD_Y = 276, MEDIA_Y = 548;
const INK = C.black, MUTED = '#5C625E', CARD = '#FFFFFF', WELL = '#EFEDE6', HAIR = 'rgba(10,11,10,0.09)';
const SHADOW = '0 1px 2px rgba(10,11,10,0.04), 0 12px 32px rgba(10,11,10,0.07)';
const R = 36; // the frame radius for photos and cards

const rise = (frame: number, t: number, px = 28, len = 20): React.CSSProperties => ({
  opacity: ramp(frame, [t, t + 8], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + len], [0, 1], settle)) * px}px)`,
});
const slideIn = (frame: number, t: number, px = 80, len = 24): React.CSSProperties => ({
  opacity: ramp(frame, [t, t + 8], [0, 1], LINEAR), transform: `translateX(${(1 - ramp(frame, [t, t + len], [0, 1], settle)) * px}px)`,
});
const pop = (frame: number, t: number, from = 0.6): number => (frame < t ? from : from + (1 - from) * springPos(frame - t, {freq: 2.2, damping: 0.7, fps: 30}));
const naira = (n: number) => '₦' + String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
/** Sora has no ₦, so each ₦ is Sora's own N with two bars across it, in the same colour and weight. */
const NAIRA_BAR = (y: number): React.CSSProperties => ({position: 'absolute', left: '-0.07em', right: '-0.07em', top: `${y}em`, height: '0.075em', background: 'currentColor'});
function Nr({s}: {s: string}) {
  return <>{s.split('₦').map((part, i) => (
    <span key={i}>{i > 0 && <span style={{position: 'relative', display: 'inline-block', lineHeight: 1, margin: '0 0.04em 0 0.07em'}}>N
      <span style={NAIRA_BAR(0.84 - 0.73 * 0.64 - 0.0375)}/><span style={NAIRA_BAR(0.84 - 0.73 * 0.36 - 0.0375)}/></span>}{part}</span>
  ))}</>;
}

// ---------- images ----------

const img = (file: string, w: number, h: number, focus: [number, number]): Photo => ({file: `explainers/04/${file}`, w, h, face: [focus[0], focus[1], 0.1]});
const IMG = {
  dusk: img('court_dusk.jpg', 960, 640, [0.36, 0.5]),
  day: img('court_day.jpg', 960, 640, [0.5, 0.55]),
  sign: img('verified_sign.jpg', 1920, 2400, [0.515, 0.45]),
  billboard: img('billboard.jpg', 2400, 1600, [0.52, 0.42]),
  shelter: img('shelter_night.jpg', 1800, 2119, [0.5, 0.43]),
  phone: img('phone_app.jpg', 2400, 1600, [0.57, 0.56]),
};
/** Faces for the avatars. Never ball_team. */
const FACES: Photo[] = [PHOTOS.hoopHold, PHOTOS.phoneSmile, PHOTOS.hoopDribble, PHOTOS.phoneWall, PHOTOS.ballHead, PHOTOS.hoopNight];

// ---------- brand pieces ----------

const MARK = data('d4').mark;
const MVB = MARK.viewBox as [number, number, number, number];
const TIP: [number, number] = [24, 46.5]; // the pin's tip, in the mark's own units
const LIGHT: [number, number, number] = [40.5, 5.5, 4.25]; // the live light's centre and radius

/** The Live Pin mark exactly as built (D4 build, mark-colour.svg), its tip at (x, y), `size` px tall. With a status,
 * the live light gives way to that status's badge (the map's convention); without one it is the mark's own light. */
function Pin({x, y, size, ink = INK, status, ring}: {x: number; y: number; size: number; ink?: string; status?: Status; ring?: string}) {
  const k = size / MVB[3];
  const left = x - (TIP[0] - MVB[0]) * k, top = y - (TIP[1] - MVB[1]) * k;
  const d = Math.max(LIGHT[2] * 2 * k * 1.5, 24);
  return (
    <>
      <Placed vb={MVB} k={k} left={left} top={top}>
        <GlyphPaths g={{parts: MARK.parts} as never} paint={{ground: 'none', ink, live: C.live}} only={status ? 'ink' : undefined}/>
      </Placed>
      {status && (
        <div style={{position: 'absolute', left: left + (LIGHT[0] - MVB[0]) * k - d / 2 - 4, top: top + (LIGHT[1] - MVB[1]) * k - d / 2 - 4, padding: 4, borderRadius: '50%', background: ring}}>
          <Badge status={status} size={d}/>
        </div>
      )}
    </>
  );
}

/** The ARENA lockup, centred on x, `w` wide, its top at y. */
function Lockup({x, y, w, ink, live = C.live, frame, at}: {x: number; y: number; w: number; ink: string; live?: string; frame?: number; at?: number}) {
  const L = data('d4').lockup, vb = L.viewBox;
  const k = w / vb[2];
  // With a frame and a start, each glyph rises in turn: the mark, then A R E N A.
  const st = (i: number): React.CSSProperties => frame === undefined || at === undefined ? {} : {
    opacity: ramp(frame, [at + i * 4, at + i * 4 + 8], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [at + i * 4, at + i * 4 + 22], [0, 1], settle)) * 400}px)`};
  return (
    <Placed vb={vb} k={k} left={x - w / 2} top={y}>
      {L.glyphs.map((g, i) => <GlyphPaths key={i} g={g} paint={{ground: 'none', ink, live}} style={st(i)}/>)}
    </Placed>
  );
}

const LABEL: Record<Status, string> = {live: 'Live', available: 'Open', booked: 'Booked', full: 'Full', ask: 'Ask', closed: 'Closed'};

/** A status pill: the badge and its word. */
function Pill({status, text, size = 26, ground = CARD, border = true}: {status: Status; text?: string; size?: number; ground?: string; border?: boolean}) {
  return (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.4, height: size * 1.9, padding: `0 ${size * 0.72}px 0 ${size * 0.4}px`, borderRadius: size * 0.95,
      background: ground, boxShadow: border ? `inset 0 0 0 1.5px ${HAIR}` : 'none', fontFamily: TEXT, fontSize: size, fontWeight: 600, color: INK, whiteSpace: 'nowrap', flex: 'none'}}>
      <Badge status={status} size={size * 1.15}/>
      <span>{text ?? LABEL[status]}</span>
    </div>
  );
}

/** A black tick, for text on Signal. */
const Tick = ({size, color = INK}: {size: number; color?: string}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{display: 'block', flex: 'none'}}>
    <path d="M5 12.4 L10 17.2 L19.4 7.4" fill="none" stroke={color} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

// ---------- the page: headline, and the slow slide between pages ----------

/** A headline in Sora 800 capitals. Each word rises into place, a few frames apart. */
function Head({lines, at, frame, size = 116, y = HEAD_Y, color = INK}: {lines: string[]; at: number; frame: number; size?: number; y?: number; color?: string}) {
  let n = 0;
  return (
    <div style={{position: 'absolute', left: M, top: y, width: CW, ...WIDE, fontSize: size, lineHeight: 0.96, color, textTransform: 'uppercase'}}>
      {lines.map((line, li) => (
        <div key={li} style={{whiteSpace: 'nowrap'}}>
          {line.split(' ').map((w, wi) => {
            const a = at + n++ * 3;
            const p = ramp(frame, [a, a + 22], [0, 1], settle);
            return <span key={wi} style={{display: 'inline-block', marginRight: '0.24em', opacity: ramp(frame, [a, a + 9], [0, 1], LINEAR), transform: `translateY(${(1 - p) * size * 0.32}px)`}}>{w}</span>;
          })}
        </div>
      ))}
    </div>
  );
}

/** A page: in from the right as the last one leaves to the left, with a short dip through Chalk between them. */
function Page({frame, span: [from, to], first = false, last = false, children}: {frame: number; span: readonly [number, number]; first?: boolean; last?: boolean; children: ReactNode}) {
  if (frame < from - 4 || frame >= to + 4) return null;
  const inP = first ? 1 : ramp(frame, [from - 3, from + 18], [0, 1], settle);
  const inO = first ? 1 : ramp(frame, [from - 3, from + 9], [0, 1], LINEAR);
  const outP = last ? 0 : ramp(frame, [to - 11, to + 3], [0, 1], easeIn);
  const outO = last ? 1 : 1 - ramp(frame, [to - 10, to + 2], [0, 1], LINEAR);
  return <AbsoluteFill style={{opacity: inO * outO, transform: `translateX(${(1 - inP) * 64 - outP * 48}px)`}}>{children}</AbsoluteFill>;
}

const Card = ({x, y, w, h, children, style}: {x: number; y: number; w: number; h: number; children?: ReactNode; style?: React.CSSProperties}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: h, background: CARD, borderRadius: R, boxShadow: SHADOW, boxSizing: 'border-box', overflow: 'hidden', ...style}}>{children}</div>
);
const Label = ({children, style}: {children: ReactNode; style?: React.CSSProperties}) => (
  <div style={{fontFamily: TEXT, fontSize: 26, fontWeight: 400, color: MUTED, ...style}}>{children}</div>
);

// ---------- 1 · hook: an empty court at dusk ----------

const HOOK_SLOTS = ['6 pm', '7 pm', '8 pm', '9 pm'];

function Hook({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.hook;
  return (
    <Page frame={frame} span={TM.SCENES.hook} first>
      <Head lines={['Own a', 'court?']} at={a + 2} frame={frame} size={144}/>
      <div style={{position: 'absolute', left: M, top: 566, fontFamily: TEXT, fontSize: 52, fontWeight: 400, color: C.night, ...rise(frame, TM.DECK_AT, 20)}}>Still empty at 8 pm?</div>
      <PhotoFrame photo={IMG.dusk} w={CW} h={624} focus={[0.36, 0.52]} at={[0.42, 0.5]} radius={R} grade={false} push={ramp(frame, [a, z + 10], [1.0, 1.06], LINEAR)}
        style={{position: 'absolute', left: M, top: 664}}/>
      <div style={{position: 'absolute', left: M, top: 1312, width: CW, display: 'flex', gap: 16}}>
        {HOOK_SLOTS.map((t, i) => (
          <div key={t} style={{flex: 1, height: 112, borderRadius: 24, background: CARD, boxShadow: SHADOW, display: 'flex', alignItems: 'center', gap: 14, padding: '0 20px', boxSizing: 'border-box',
            ...rise(frame, TM.SLOTS_AT + i * 4, 24)}}>
            <Badge status="available" size={30}/>
            <div style={{fontFamily: TEXT}}>
              <div style={{fontSize: 32, fontWeight: 600, color: INK, lineHeight: 1.1}}>{t}</div>
              <div style={{fontSize: 24, color: MUTED, lineHeight: 1.2}}>Empty</div>
            </div>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', left: M, top: 1452, fontFamily: TEXT, fontSize: 28, color: MUTED, ...rise(frame, TM.SLOTS_AT + 16, 12)}}>Surulere, 7:58 pm</div>
    </Page>
  );
}

// ---------- 2 · list your court: photos, sports, price ----------

const SPORTS = ['Football', 'Basketball', 'Padel', 'Tennis'];
const NAME = 'Surulere Court';
const LIST_PHOTOS: {p: Photo; focus: [number, number]; grade: boolean}[] = [
  {p: IMG.day, focus: [0.5, 0.6], grade: false},
  {p: PHOTOS.hoopNight, focus: [0.5, 0.4], grade: true},
  {p: IMG.dusk, focus: [0.3, 0.55], grade: false},
];

function List({frame}: {frame: number}) {
  const [a] = TM.SCENES.list;
  const cx = 44, iw = CW - 2 * cx; // the card's padding and inner width
  const tw = (iw - 32) / 3;
  const press = frame >= TM.LIST_TAP && frame < TM.LIST_TAP + 10 ? Math.sin(((frame - TM.LIST_TAP) / 10) * Math.PI) : 0;
  const done = ramp(frame, [TM.LIST_TAP + 3, TM.LIST_TAP + 11], [0, 1], LINEAR);
  const price = scramble(frame, TM.PRICE_AT, '25,000', 10, 3);
  const typed = Math.max(0, Math.min(NAME.length, Math.floor((whole(frame) - TM.NAME_AT) / 1.5)));
  return (
    <Page frame={frame} span={TM.SCENES.list}>
      <Head lines={['List your', 'court']} at={a + 4} frame={frame}/>
      <Card x={M} y={MEDIA_Y} w={CW} h={928} style={{opacity: ramp(frame, [a + 6, a + 14], [0, 1], LINEAR),
        transform: `translateY(${(1 - ramp(frame, [a + 6, a + 64], [0, 1], glide)) * 72}px)`}}>
        <div style={{position: 'absolute', left: cx, top: 40}}><Label>Photos</Label></div>
        {LIST_PHOTOS.map(({p, focus, grade}, i) => (
          <div key={i} style={{position: 'absolute', left: cx + i * (tw + 16), top: 84, width: tw, height: 208, borderRadius: 20, background: WELL, overflow: 'hidden'}}>
            <div style={{position: 'absolute', left: tw / 2 - 18, top: 104 - 18, width: 36, height: 36, opacity: 1 - ramp(frame, [TM.PHOTOS_AT + i * 5, TM.PHOTOS_AT + i * 5 + 6], [0, 1], LINEAR)}}>
              <div style={{position: 'absolute', left: 16, top: 2, width: 4, height: 32, borderRadius: 2, background: '#B9BBB4'}}/>
              <div style={{position: 'absolute', left: 2, top: 16, width: 32, height: 4, borderRadius: 2, background: '#B9BBB4'}}/>
            </div>
            <div style={{position: 'absolute', inset: 0, ...slideIn(frame, TM.PHOTOS_AT + i * 5, 60, 20)}}>
              <PhotoFrame photo={p} w={tw} h={208} focus={focus} radius={20} grade={grade}/>
            </div>
          </div>
        ))}
        <div style={{position: 'absolute', left: cx, top: 332}}><Label>Court name</Label></div>
        <div style={{position: 'absolute', left: cx, top: 370, fontFamily: TEXT, fontSize: 44, fontWeight: 600, color: INK, display: 'flex', alignItems: 'center', whiteSpace: 'pre'}}>
          {NAME.slice(0, typed)}
          {typed < NAME.length + 4 && frame >= TM.NAME_AT && <span style={{display: 'inline-block', width: 3, height: 46, marginLeft: 2, background: C.night}}/>}
        </div>
        <div style={{position: 'absolute', left: cx, width: iw, top: 444, height: 1.5, background: HAIR}}/>
        <div style={{position: 'absolute', left: cx, top: 476}}><Label>Sports</Label></div>
        <div style={{position: 'absolute', left: cx, top: 516, display: 'flex', gap: 12}}>
          {SPORTS.map((s, i) => {
            const on = i < 3 ? ramp(frame, [TM.SPORTS_AT + i * 5, TM.SPORTS_AT + i * 5 + 6], [0, 1], LINEAR) : 0;
            const sc = i < 3 && frame >= TM.SPORTS_AT + i * 5 && frame < TM.SPORTS_AT + i * 5 + 10 ? 1 - 0.05 * Math.sin(((frame - TM.SPORTS_AT - i * 5) / 10) * Math.PI) : 1;
            return (
              <div key={s} style={{position: 'relative', height: 76, padding: '0 30px', borderRadius: 38, display: 'flex', alignItems: 'center', fontFamily: TEXT, fontSize: 30, fontWeight: 600,
                boxShadow: `inset 0 0 0 1.5px ${HAIR}`, background: CARD, color: INK, transform: `scale(${sc})`, overflow: 'hidden'}}>
                <div style={{position: 'absolute', inset: 0, background: C.night, opacity: on}}/>
                <span style={{position: 'relative', color: on > 0.5 ? C.chalk : INK}}>{s}</span>
              </div>
            );
          })}
        </div>
        <div style={{position: 'absolute', left: cx, width: iw, top: 628, height: 1.5, background: HAIR}}/>
        <div style={{position: 'absolute', left: cx, top: 660}}><Label>Price per hour</Label></div>
        <div style={{position: 'absolute', left: cx, top: 700, display: 'flex', alignItems: 'baseline', gap: 16, opacity: ramp(frame, [TM.PRICE_AT - 2, TM.PRICE_AT + 4], [0.25, 1], LINEAR)}}>
          <span style={{...WIDE, fontSize: 60, color: INK, fontVariantNumeric: 'tabular-nums'}}><Nr s={'₦' + price}/></span>
          <span style={{fontFamily: TEXT, fontSize: 30, color: MUTED}}>evenings from 6 pm</span>
        </div>
        <div style={{position: 'absolute', left: cx, width: iw, top: 796, height: 96, borderRadius: 48, background: C.live, transform: `scale(${1 - 0.03 * press})`,
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: TEXT, fontSize: 34, fontWeight: 600, color: INK}}>
          <span style={{position: 'absolute', opacity: 1 - done}}>List my court</span>
          <span style={{position: 'absolute', opacity: done, display: 'flex', alignItems: 'center', gap: 12}}><Tick size={36}/>Listed</span>
        </div>
      </Card>
    </Page>
  );
}

// ---------- 3 · live on the map ----------

const MW = CW, MH = 900; // the map panel
const ROADS: {d: string; w: number}[] = [
  {d: 'M -80 250 L 1040 520', w: 34}, {d: 'M 520 -60 L 448 980', w: 34},
  {d: 'M -40 90 L 1000 150', w: 16}, {d: 'M -40 690 L 1000 760', w: 16}, {d: 'M -40 900 L 1000 860', w: 16},
  {d: 'M 150 -40 L 200 980', w: 16}, {d: 'M 300 -40 L 330 980', w: 12}, {d: 'M 700 -40 L 660 980', w: 16}, {d: 'M 860 -40 L 830 980', w: 12},
  {d: 'M 330 560 C 420 600 560 600 660 640', w: 12},
];
const PARKS = [{x: 560, y: 180, w: 120, h: 110}, {x: 210, y: 720, w: 110, h: 140}, {x: 720, y: 560, w: 96, h: 110}];
const OTHERS: {x: number; y: number; st: Status}[] = [
  {x: 250, y: 220, st: 'available'}, {x: 780, y: 320, st: 'full'}, {x: 260, y: 640, st: 'live'}, {x: 600, y: 810, st: 'available'}, {x: 120, y: 470, st: 'ask'}, {x: 800, y: 700, st: 'live'},
];
const YOU: [number, number] = [470, 470]; // your court, in map units (the panel's pixels at zoom 1)
const MAP_GROUND = '#E9E6DD';

function MapPanel({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.map;
  const zoom = ramp(frame, [a, z + 8], [1.0, 1.16], glide);
  const ox = MW / 2 - YOU[0], oy = 380 - YOU[1]; // keep your pin a little above the panel's middle
  const drop = springPos(frame - TM.PIN_AT, {freq: 1.8, damping: 0.62, fps: 30});
  const dropY = frame < TM.PIN_AT ? -400 : (1 - drop) * -320;
  const pinO = ramp(frame, [TM.PIN_AT, TM.PIN_AT + 5], [0, 1], LINEAR);
  const land = TM.PIN_AT + 10;
  const rings = [land, land + 34, land + 68].map(t => (frame >= t && frame < t + 40 ? (frame - t) / 40 : -1));
  return (
    <div style={{position: 'absolute', left: M, top: MEDIA_Y, width: MW, height: MH, borderRadius: R, overflow: 'hidden', background: MAP_GROUND, boxShadow: SHADOW, ...rise(frame, a + 6, 40, 26)}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: MW, height: MH, transformOrigin: `${MW / 2}px 380px`, transform: `scale(${zoom})`}}>
        <svg width={MW} height={MH} style={{position: 'absolute', left: 0, top: 0}}>
          <g transform={`translate(${ox} ${oy})`}>
            <path d="M 980 -60 C 900 200 960 420 880 620 C 830 760 900 900 860 1100 L 1200 1100 L 1200 -60 Z" fill="#D3E2DA"/>
            {PARKS.map((p, i) => <rect key={i} x={p.x} y={p.y} width={p.w} height={p.h} rx={14} fill="#D7EBDD"/>)}
            {ROADS.map((r, i) => <path key={i} d={r.d} stroke="#FFFFFF" strokeWidth={r.w} fill="none" strokeLinecap="round"/>)}
            {/* your court's block, a pitch drawn in the brand's greens */}
            <g transform={`translate(${YOU[0]} ${YOU[1] + 52})`}>
              <rect x={-80} y={-46} width={160} height={92} rx={8} fill="#CFE6D7"/>
              <rect x={-64} y={-34} width={128} height={68} rx={4} fill="none" stroke={C.pitch} strokeWidth={3} opacity={0.55}/>
              <line x1={0} y1={-34} x2={0} y2={34} stroke={C.pitch} strokeWidth={3} opacity={0.55}/>
            </g>
          </g>
        </svg>
        {[['Yaba', 640, 96], ['Surulere', 300, 360], ['Ebute Metta', 610, 620]].map(([t, x, y]) => (
          <div key={t as string} style={{position: 'absolute', left: (x as number) + ox, top: (y as number) + oy, fontFamily: TEXT, fontSize: 24, fontWeight: 400, color: '#8C8F88'}}>{t}</div>
        ))}
        {OTHERS.map((p, i) => {
          const t = TM.COURTS_AT + i * 4;
          return (
            <div key={i} style={{position: 'absolute', left: 0, top: 0, opacity: ramp(frame, [t, t + 8], [0, 0.92], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + 16], [0, 1], settle)) * -16}px)`}}>
              <Pin x={p.x + ox} y={p.y + oy} size={64} ink={C.night} status={p.st} ring={MAP_GROUND}/>
            </div>
          );
        })}
        {/* your pin: its shadow, the live rings from its light, the mark */}
        <div style={{position: 'absolute', left: YOU[0] + ox - 34, top: YOU[1] + oy - 8, width: 68, height: 16, borderRadius: '50%', background: 'rgba(10,11,10,0.18)', opacity: pinO * drop, filter: 'blur(3px)'}}/>
        {rings.map((r, i) => r >= 0 && (
          <div key={i} style={{position: 'absolute', left: YOU[0] + ox + (LIGHT[0] - TIP[0]) * (150 / MVB[3]) - 20, top: YOU[1] + oy + (LIGHT[1] - TIP[1]) * (150 / MVB[3]) - 20,
            width: 40, height: 40, borderRadius: '50%', border: `4px solid ${C.live}`, boxSizing: 'border-box', opacity: (1 - r) * 0.9, transform: `scale(${1 + r * 2.6})`}}/>
        ))}
        <div style={{position: 'absolute', left: 0, top: 0, opacity: pinO, transform: `translateY(${dropY}px)`}}>
          <Pin x={YOU[0] + ox} y={YOU[1] + oy} size={150} ink={INK}/>
        </div>
      </div>
    </div>
  );
}

function MapScene({frame}: {frame: number}) {
  const [a] = TM.SCENES.map;
  const c = TM.CARD_AT;
  return (
    <Page frame={frame} span={TM.SCENES.map}>
      <Head lines={['Go live on', 'the map']} at={a + 4} frame={frame}/>
      <MapPanel frame={frame}/>
      <Card x={M + 28} y={1196} w={CW - 56} h={232} style={{...rise(frame, c, 60, 24), padding: 28}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 24}}>
          <PhotoFrame photo={IMG.day} w={96} h={96} focus={[0.5, 0.6]} zoom={1.5} radius={20} grade={false} style={{flex: 'none'}}/>
          <div style={{flex: 1, fontFamily: TEXT}}>
            <div style={{fontWeight: 600, fontSize: 38, color: INK}}>Surulere Court</div>
            <div style={{fontSize: 26, color: MUTED, marginTop: 4}}>Football · Basketball · Padel</div>
          </div>
          <Pill status="live" size={26}/>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, marginTop: 24}}>
          {['7 pm', '8 pm', '9 pm'].map((t, i) => <div key={t} style={rise(frame, c + 8 + i * 3, 12)}><Pill status="available" text={t} size={26}/></div>)}
          <div style={{fontFamily: TEXT, fontSize: 26, color: MUTED, marginLeft: 8, ...rise(frame, c + 18, 12)}}>open tonight</div>
        </div>
      </Card>
    </Page>
  );
}

// ---------- 4 · the evening fills ----------

const EVENING: {t: string; who: string; faces: number[]}[] = [
  {t: '6 pm', who: 'Tobi + 9', faces: [0, 1, 2]},
  {t: '7 pm', who: 'Kemi + 9', faces: [2, 3, 4]},
  {t: '8 pm', who: 'Ifeanyi + 9', faces: [4, 0, 3]},
  {t: '9 pm', who: 'Bayo + 9', faces: [1, 5, 2]},
];

function Money({frame}: {frame: number}) {
  const f = whole(frame);
  const n = TM.BOOK_AT.filter(t => f >= t).length;
  const last = n ? TM.BOOK_AT[n - 1] : -1e9;
  const p = ramp(frame, [last, last + 12], [0, 1], settle);
  const size = 48;
  const s: React.CSSProperties = {position: 'absolute', right: 0, top: 0, ...WIDE, fontSize: size, lineHeight: 1.15, color: INK, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap'};
  return (
    <div style={{position: 'relative', width: 300, height: size * 1.15, overflow: 'hidden'}}>
      {n > 0 && <div style={{...s, transform: `translateY(${-p * size}px)`, opacity: 1 - p}}><Nr s={naira((n - 1) * 25000)}/></div>}
      <div style={{...s, transform: `translateY(${n > 0 ? (1 - p) * size : 0}px)`, opacity: n > 0 ? p : 1}}><Nr s={naira(n * 25000)}/></div>
    </div>
  );
}

function Book({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.book;
  const all = ramp(frame, [TM.ALL_BOOKED, TM.ALL_BOOKED + 10], [0, 1], LINEAR);
  return (
    <Page frame={frame} span={TM.SCENES.book}>
      <Head lines={['Fill your', 'evenings']} at={a + 4} frame={frame}/>
      <div style={{position: 'absolute', left: M, top: MEDIA_Y, ...rise(frame, a + 6, 40, 26)}}>
        <PhotoFrame photo={PHOTOS.hoopNight} w={CW} h={420} focus={[0.55, 0.39]} at={[ramp(frame, [a, z + 10], [0.6, 0.42], LINEAR), ramp(frame, [a, z + 10], [0.54, 0.46], LINEAR)]} zoom={1.15}
          radius={R} push={ramp(frame, [a, z + 10], [1.0, 1.08], LINEAR)}>
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 160, background: `linear-gradient(${C.black}00, ${C.black}73)`}}/>
          <div style={{position: 'absolute', left: 24, bottom: 24, ...rise(frame, TM.BOOK_AT[3] + 6, 16)}}><Pill status="live" text="8 pm · 10 playing" size={26}/></div>
        </PhotoFrame>
      </div>
      <Card x={M} y={992} w={CW} h={492} style={rise(frame, a + 12, 40, 26)}>
        <div style={{position: 'absolute', left: 40, top: 36, fontFamily: TEXT}}>
          <div style={{fontSize: 36, fontWeight: 600, color: INK}}>Tonight</div>
          <div style={{fontSize: 26, color: MUTED, marginTop: 2}}>Surulere Court</div>
        </div>
        <div style={{position: 'absolute', right: 40, top: 34}}><Money frame={frame}/></div>
        <div style={{position: 'absolute', right: 40, top: 92, height: 40, padding: '0 18px', borderRadius: 20, background: C.live, display: 'flex', alignItems: 'center', gap: 8,
          fontFamily: TEXT, fontSize: 24, fontWeight: 600, color: INK, opacity: all, transform: `scale(${pop(frame, TM.ALL_BOOKED, 0.8)})`, transformOrigin: '100% 50%'}}>
          <Tick size={24}/>All booked
        </div>
        {EVENING.map((r, i) => {
          const at = TM.BOOK_AT[i];
          const on = ramp(frame, [at, at + 6], [0, 1], LINEAR);
          const y = 156 + i * 82;
          return (
            <div key={r.t} style={{position: 'absolute', left: 40, right: 40, top: y, height: 82, borderTop: `1.5px solid ${HAIR}`, display: 'flex', alignItems: 'center', fontFamily: TEXT}}>
              <div style={{width: 128, fontSize: 34, fontWeight: 600, color: INK}}>{r.t}</div>
              <div style={{flex: 1, position: 'relative', height: 60}}>
                <div style={{position: 'absolute', left: 0, top: 14, fontSize: 28, color: '#A3A69F', opacity: 1 - on}}>No one yet</div>
                <div style={{position: 'absolute', left: 0, top: 0, display: 'flex', alignItems: 'center', gap: 14, opacity: on}}>
                  <div style={{display: 'flex'}}>
                    {r.faces.map((fi, k) => (
                      <div key={k} style={{marginLeft: k ? -14 : 0, transform: `translateY(${(1 - ramp(frame, [at + k * 2, at + k * 2 + 14], [0, 1], settle)) * 18}px)`}}>
                        <Face photo={FACES[fi]} size={56} ring={CARD}/>
                      </div>
                    ))}
                  </div>
                  <div style={{fontSize: 28, fontWeight: 400, color: INK}}>{r.who}</div>
                </div>
              </div>
              <div style={{position: 'relative', width: 196, height: 52}}>
                <div style={{position: 'absolute', right: 0, opacity: 1 - on}}><Pill status="available" size={24}/></div>
                <div style={{position: 'absolute', right: 0, opacity: on, transform: `scale(${pop(frame, at, 0.85)})`, transformOrigin: '100% 50%'}}><Pill status="booked" size={24}/></div>
              </div>
            </div>
          );
        })}
      </Card>
    </Page>
  );
}

// ---------- 5 · get verified ----------

function Verified({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.verified;
  const t = TM.BADGE_AT;
  return (
    <Page frame={frame} span={TM.SCENES.verified}>
      <Head lines={['Get', 'verified']} at={a + 4} frame={frame}/>
      <div style={{position: 'absolute', left: M, top: MEDIA_Y, ...rise(frame, a + 6, 40, 26)}}>
        <PhotoFrame photo={IMG.sign} w={CW} h={904} focus={[0.515, 0.45]} at={[0.5, 0.42]} zoom={1.12} radius={R} grade={false} push={ramp(frame, [a, z + 10], [1.0, 1.08], LINEAR)}/>
      </div>
      <Card x={M + 40} y={1300} w={CW - 80} h={140} style={{...rise(frame, t - 4, 40, 22), display: 'flex', alignItems: 'center', gap: 24, padding: '0 32px'}}>
        <IconTile id="d4" size={84} paint={{ground: C.night, ink: C.chalk, live: C.live}}/>
        <div style={{flex: 1, fontFamily: TEXT}}>
          <div style={{fontSize: 36, fontWeight: 600, color: INK}}>Surulere Court</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 10, marginTop: 6}}>
            <div style={{width: 34, height: 34, borderRadius: 17, background: C.live, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pop(frame, t + 4, 0.3)})`}}>
              <Tick size={24}/>
            </div>
            <span style={{fontSize: 28, fontWeight: 600, color: C.night}}>Verified Arena</span>
          </div>
        </div>
      </Card>
    </Page>
  );
}

// ---------- 6 · players find you ----------

function Find({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.find;
  const t = TM.TILES_AT;
  const push = (d: number) => ramp(frame, [a, z + 10], [1.0, 1.0 + d], LINEAR);
  const half = (CW - 24) / 2;
  return (
    <Page frame={frame} span={TM.SCENES.find}>
      <Head lines={['Players', 'find you']} at={a + 4} frame={frame}/>
      <div style={{position: 'absolute', left: M, top: MEDIA_Y, ...slideIn(frame, t, 70)}}>
        <PhotoFrame photo={IMG.billboard} w={CW} h={520} focus={[0.52, 0.42]} at={[0.5, 0.48]} zoom={1.1} radius={R} grade={false} push={push(0.06)}/>
      </div>
      <div style={{position: 'absolute', left: M, top: MEDIA_Y + 544, ...slideIn(frame, t + 7, 70)}}>
        <PhotoFrame photo={IMG.shelter} w={half} h={392} focus={[0.5, 0.43]} at={[0.5, 0.5]} zoom={1.35} radius={R} grade={false} push={push(0.07)}/>
      </div>
      <div style={{position: 'absolute', left: M + half + 24, top: MEDIA_Y + 544, ...slideIn(frame, t + 13, 70)}}>
        <PhotoFrame photo={IMG.phone} w={half} h={392} focus={[0.55, 0.52]} at={[0.5, 0.5]} zoom={1.3} radius={R} grade={false} push={push(0.07)}/>
      </div>
    </Page>
  );
}

// ---------- 7 · end card ----------

function EndCard({frame}: {frame: number}) {
  const {END, FRAMES, BUTTON, LOCKUP_AT, INFO_AT} = TM;
  const panelY = 470, panelH = 960;
  const beat = frame >= BUTTON && frame < BUTTON + 14 ? Math.sin(((frame - BUTTON) / 14) * Math.PI) : 0;
  const cam = ramp(frame, [END, FRAMES], [1.0, 1.035], LINEAR);
  return (
    <Page frame={frame} span={TM.SCENES.end} last>
      <div style={{position: 'absolute', left: M, top: panelY, width: CW, height: panelH, borderRadius: 48, background: C.night, overflow: 'hidden', ...rise(frame, END, 60, 30)}}>
        <div style={{position: 'absolute', inset: 0, transform: `scale(${cam})`, transformOrigin: '50% 40%'}}>
          <div style={{position: 'absolute', left: 0, top: 0}}>
            <Lockup x={CW / 2} y={250} w={660} ink={C.chalk} frame={frame} at={LOCKUP_AT}/>
          </div>
          <div style={{position: 'absolute', left: 0, width: CW, top: 440, textAlign: 'center', fontFamily: TEXT, fontSize: 52, fontWeight: 400, color: C.chalk, ...rise(frame, LOCKUP_AT + 10, 20)}}>for venues</div>
          <div style={{position: 'absolute', left: 0, width: CW, top: 600, display: 'flex', justifyContent: 'center', gap: 16, ...rise(frame, INFO_AT, 24)}}>
            <div style={{height: 100, padding: '0 44px', borderRadius: 50, background: C.live, color: INK, fontFamily: TEXT, fontWeight: 600, fontSize: 34, display: 'flex', alignItems: 'center',
              transform: `scale(${1 - 0.03 * beat})`}}>List your court</div>
            <div style={{height: 100, padding: '0 40px', borderRadius: 50, boxShadow: 'inset 0 0 0 2px rgba(243,241,234,0.35)', color: C.chalk, fontFamily: TEXT, fontWeight: 600, fontSize: 34,
              display: 'flex', alignItems: 'center'}}>Launching in Lagos</div>
          </div>
        </div>
      </div>
    </Page>
  );
}

// ---------- the composition ----------

export const SOUND = 'explainers/04/mix.wav';

export function Video() {
  useThemeFonts(T);
  return <Frame/>;
}

function Frame() {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: T.color.paper}}>
      <style>{'*{transition:none!important;animation:none!important}'}</style>
      <Hook frame={frame}/>
      <List frame={frame}/>
      <MapScene frame={frame}/>
      <Book frame={frame}/>
      <Verified frame={frame}/>
      <Find frame={frame}/>
      <EndCard frame={frame}/>
      <Audio src={staticFile(SOUND)}/>
    </AbsoluteFill>
  );
}
