import type React from 'react';
import type {ReactNode} from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {useThemeFonts} from '../../kit/fonts';
import {bezier, LINEAR, ramp, scramble, whole} from '../../kit/motion';
import {resolve, stack} from '../../kit/theme';
import {Badge, C, data, GlyphPaths, Placed, springPos, type Status} from '../../arena/parts';
import {Face, type Photo, PhotoFrame, PHOTOS} from '../../product/photos';
import * as TM from './timing';

// Pitch 05, ARENA for court owners: the cold-outreach film. Explainer 04's pages, slides, photo frames and map, on the
// dark base (Black ground, Chalk type, Signal the one accent in each scene), and the owner app rebuilt from the latest
// build's screens inside a phone: Night header band, Black body, dark rounded cards, Signal pill buttons, Sora
// throughout. Nine lines, one picture each: the question (a court at dusk), the empty weeknight (the clock at eight),
// the calls, messages and cash, the arena going live on the map, listing it (the owner splash, then the new-arena
// form), a player booking and paying then Earnings paid out, a phone booking then Today, Verification, the end card.
// Status colours only on badges and pills. No third-party names or logos anywhere.
// Safe zone: everything that matters between y 260 and y 1540, and at least 72 px in from the sides. The phone bleeds
// off the bottom of the frame on purpose: below y 1540 it shows only the app's tab bar.

export const THEME = resolve({
  name: 'ARENA for court owners',
  preset: 'calm',
  color: {
    paper: '#0A0B0A', ink: '#F3F1EA', muted: '#8A918D', faint: '#4E6B5E', hair: '#22503E', well: '#134733', accent: '#22E27A', onAccent: '#0A0B0A',
    dark: {paper: '#0A0B0A', ink: '#F3F1EA', muted: '#8A918D', faint: '#4E6B5E', hair: '#22503E', well: '#134733', accent: '#22E27A', onAccent: '#0A0B0A'},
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

const W = 1080, M = 72, CW = W - 2 * M;
const HEAD_Y = 276, MEDIA_Y = 548;
// The dark base: Black ground, Night cards, Chalk type. Muted text is Stone on Black and Mint at 66% on Night.
const GROUND = C.black, CARD = C.night, INK = C.chalk, STONE = '#8A918D', MUTED = 'rgba(221,239,228,0.66)';
const WELL = 'rgba(10,11,10,0.34)', HAIR = 'rgba(221,239,228,0.13)', SOFT = 'rgba(221,239,228,0.08)';
const SHADOW = 'inset 0 0 0 1.5px rgba(221,239,228,0.06), 0 24px 56px rgba(0,0,0,0.5)';
const R = 36; // the frame radius for photos and cards

const rise = (frame: number, t: number, px = 28, len = 20): React.CSSProperties => ({
  opacity: ramp(frame, [t, t + 8], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + len], [0, 1], settle)) * px}px)`,
});
const pop = (frame: number, t: number, from = 0.6): number => (frame < t ? from : from + (1 - from) * springPos(frame - t, {freq: 2.2, damping: 0.7, fps: 30}));
const press = (frame: number, t: number, len = 10) => (frame >= t && frame < t + len ? Math.sin(((frame - t) / len) * Math.PI) : 0);
/** Sora has no ₦, so each ₦ is Sora's own N with two bars across it, in the same colour and weight. */
const NAIRA_BAR = (y: number): React.CSSProperties => ({position: 'absolute', left: '-0.07em', right: '-0.07em', top: `${y}em`, height: '0.075em', background: 'currentColor'});
function Nr({s}: {s: string}) {
  return <>{s.split('₦').map((part, i) => (
    <span key={i}>{i > 0 && <span style={{position: 'relative', display: 'inline-block', lineHeight: 1, margin: '0 0.04em 0 0.07em'}}>N
      <span style={NAIRA_BAR(0.84 - 0.73 * 0.64 - 0.0375)}/><span style={NAIRA_BAR(0.84 - 0.73 * 0.36 - 0.0375)}/></span>}{part}</span>
  ))}</>;
}
/** Text typed in, a character every `per` frames from `at`, whole frames only. */
const typed = (frame: number, at: number, s: string, per = 1.5) => s.slice(0, Math.max(0, Math.min(s.length, Math.floor((whole(frame) - at) / per))));

// ---------- images (explainer 04's and 01's, credited in public/pitch/05/credits.json) ----------

const img = (file: string, w: number, h: number, focus: [number, number]): Photo => ({file, w, h, face: [focus[0], focus[1], 0.1]});
const IMG = {
  dusk: img('explainers/04/court_dusk.jpg', 960, 640, [0.36, 0.5]),
  day: img('explainers/04/court_day.jpg', 960, 640, [0.5, 0.55]),
  empty: img('explainers/01/court_empty.jpg', 3200, 2133, [0.5, 0.45]),
  floodlight: img('explainers/01/court_floodlight.jpg', 3200, 2133, [0.35, 0.66]),
};
/** Faces for the avatars. Never ball_team. */
const FACES: Photo[] = [PHOTOS.hoopHold, PHOTOS.phoneSmile, PHOTOS.hoopDribble, PHOTOS.phoneWall, PHOTOS.ballHead, PHOTOS.hoopNight];

// ---------- brand pieces ----------

const MARK = data('d4').mark;
const MVB = MARK.viewBox as [number, number, number, number];
const TIP: [number, number] = [24, 46.5]; // the pin's tip, in the mark's own units
const LIGHT: [number, number, number] = [40.5, 5.5, 4.25]; // the live light's centre and radius

/** The Live Pin mark exactly as built (D4 build), its tip at (x, y), `size` px tall. With a status, the live light
 * gives way to that status's badge (the map's convention). `lit` (0 to 1) fades the mark's own light up from `off`. */
function Pin({x, y, size, ink = INK, status, ring, lit = 1, off = STONE, live = C.live}: {x: number; y: number; size: number; ink?: string; status?: Status; ring?: string; lit?: number; off?: string; live?: string}) {
  const k = size / MVB[3];
  const left = x - (TIP[0] - MVB[0]) * k, top = y - (TIP[1] - MVB[1]) * k;
  const d = Math.max(LIGHT[2] * 2 * k * 1.5, 24);
  return (
    <>
      <Placed vb={MVB} k={k} left={left} top={top}>
        <GlyphPaths g={{parts: MARK.parts} as never} paint={{ground: 'none', ink, live: off}} only={status ? 'ink' : undefined}/>
        {!status && lit > 0 && <GlyphPaths g={{parts: MARK.parts} as never} paint={{ground: 'none', ink, live}} only="live" style={{opacity: lit}}/>}
      </Placed>
      {status && (
        <div style={{position: 'absolute', left: left + (LIGHT[0] - MVB[0]) * k - d / 2 - 4, top: top + (LIGHT[1] - MVB[1]) * k - d / 2 - 4, padding: 4, borderRadius: '50%', background: ring}}>
          <Badge status={status} size={d}/>
        </div>
      )}
    </>
  );
}

/** The ARENA horizontal lockup, centred on x, `w` wide, its top at y. With a frame and a start, each glyph rises in turn. */
function Lockup({x, y, w, ink, live = C.live, frame, at}: {x: number; y: number; w: number; ink: string; live?: string; frame?: number; at?: number}) {
  const L = data('d4').lockup, vb = L.viewBox;
  const k = w / vb[2];
  const st = (i: number): React.CSSProperties => frame === undefined || at === undefined ? {} : {
    opacity: ramp(frame, [at + i * 4, at + i * 4 + 8], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [at + i * 4, at + i * 4 + 22], [0, 1], settle)) * 400}px)`};
  return (
    <Placed vb={vb} k={k} left={x - w / 2} top={y}>
      {L.glyphs.map((g, i) => <GlyphPaths key={i} g={g} paint={{ground: 'none', ink, live}} style={st(i)}/>)}
    </Placed>
  );
}

const LABEL: Record<Status, string> = {live: 'Live', available: 'Open', booked: 'Booked', full: 'Full', ask: 'Ask', closed: 'Closed'};

/** A status pill: the badge and its word, on a dark well. */
function Pill({status, text, size = 26, ground = WELL, border = true}: {status: Status; text?: string; size?: number; ground?: string; border?: boolean}) {
  return (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.4, height: size * 1.9, padding: `0 ${size * 0.72}px 0 ${size * 0.4}px`, borderRadius: size * 0.95,
      background: ground, boxShadow: border ? `inset 0 0 0 ${Math.max(1, size * 0.058)}px ${HAIR}` : 'none', fontFamily: TEXT, fontSize: size, fontWeight: 600, color: INK, whiteSpace: 'nowrap', flex: 'none'}}>
      <Badge status={status} size={size * 1.15}/>
      <span>{text ?? LABEL[status]}</span>
    </div>
  );
}

/** A tick, Black for text on Signal. */
const Tick = ({size, color = C.black}: {size: number; color?: string}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{display: 'block', flex: 'none'}}>
    <path d="M5 12.4 L10 17.2 L19.4 7.4" fill="none" stroke={color} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

// ---------- the page: headline, and the slow slide between pages ----------

type HeadLine = string | {t: string; at?: number; color?: string};

/** A headline in Sora 800 capitals. Each word rises into place, a few frames apart; a line can carry its own start
 * (to land on a word in the voice) and its own colour. */
function Head({lines, at, frame, size = 116, x = M, y = HEAD_Y, w = CW, align = 'left', color = INK}: {
  lines: HeadLine[]; at: number; frame: number; size?: number; x?: number; y?: number; w?: number; align?: 'left' | 'center'; color?: string;
}) {
  let n = 0;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, ...WIDE, fontSize: size, lineHeight: 0.96, color, textTransform: 'uppercase', textAlign: align}}>
      {lines.map((line, li) => {
        const l = typeof line === 'string' ? {t: line} : line;
        if (l.at !== undefined) n = 0;
        const base = l.at ?? at;
        const ws = l.t.split(' ');
        return (
          <div key={li} style={{whiteSpace: 'nowrap', color: l.color}}>
            {ws.map((wd, wi) => {
              const a = base + n++ * 3;
              const p = ramp(frame, [a, a + 22], [0, 1], settle);
              return <span key={wi} style={{display: 'inline-block', marginRight: wi < ws.length - 1 ? '0.24em' : 0, opacity: ramp(frame, [a, a + 9], [0, 1], LINEAR), transform: `translateY(${(1 - p) * size * 0.32}px)`}}>{wd}</span>;
            })}
          </div>
        );
      })}
    </div>
  );
}

/** A page: in from the right as the last one leaves to the left, with a short dip through the ground between them. */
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

// ---------- the phone and the app, rebuilt from the latest build (CSS px of a 390-wide screen) ----------

const AW = 390, VH = 748; // the app's width, and the height of screen the phone shows before it leaves the frame (the tab bar sits on the frame's bottom edge)
const PH_W = 740, BEZ = 14, PH_X = (W - PH_W) / 2, PH_Y = MEDIA_Y - 8;
const K = (PH_W - 2 * BEZ) / AW; // 1.83: app px to frame px
const A = {card: '#191B19', field: '#1F211F', chipOn: '#343634', line: 'rgba(243,241,234,0.08)', sub: STONE};
const ui = (size: number, weight = 400, color: string = INK): React.CSSProperties => ({fontFamily: TEXT, fontSize: size, fontWeight: weight, color, lineHeight: 1.3});

/** The phone: a plain dark handset, the app screen inside at scale K. It runs off the bottom of the frame. */
function Phone({frame, at, children}: {frame: number; at: number; children: ReactNode}) {
  return (
    <div style={{position: 'absolute', left: PH_X, top: PH_Y, width: PH_W, height: VH * K + 2 * BEZ + 40, borderRadius: 88, background: '#151715',
      boxShadow: `inset 0 0 0 3px ${HAIR}, 0 40px 90px rgba(0,0,0,0.65)`, ...rise(frame, at, 90, 30)}}>
      <div style={{position: 'absolute', left: BEZ, top: BEZ, width: AW * K, height: VH * K + 40, borderRadius: 74, overflow: 'hidden', background: GROUND}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: AW, height: VH, transform: `scale(${K})`, transformOrigin: '0 0'}}>{children}</div>
      </div>
    </div>
  );
}

/** One app screen: it slides in from the right over the last, which drifts left. */
function Screen({frame, at, out, children, first = false}: {frame: number; at: number; out?: number; children: ReactNode; first?: boolean}) {
  if (!first && frame < at) return null;
  if (out !== undefined && frame >= out + 16) return null;
  const pin = first ? 1 : ramp(frame, [at, at + 14], [0, 1], settle);
  const pout = out === undefined ? 0 : ramp(frame, [out, out + 14], [0, 1], settle);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: AW, height: VH, background: GROUND, overflow: 'hidden',
      transform: `translateX(${(1 - pin) * AW - pout * AW * 0.3}px)`, boxShadow: pin < 1 ? '-16px 0 32px rgba(0,0,0,0.55)' : 'none'}}>
      {children}
    </div>
  );
}

const Icon = ({d, size = 22, color = INK, sw = 1.8, fill = false}: {d: string; size?: number; color?: string; sw?: number; fill?: boolean}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{display: 'block', flex: 'none'}}>
    <path d={d} fill={fill ? color : 'none'} stroke={fill ? 'none' : color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);
const IC = {
  back: 'M15 5 L8 12 L15 19',
  down: 'M6 9 L12 15 L18 9',
  plus: 'M12 5 V19 M5 12 H19',
  cal: 'M4.5 6.5 H19.5 V19.5 H4.5 Z M4.5 10.5 H19.5 M8.5 4 V8 M15.5 4 V8',
  bars: 'M6 19 V13 M10 19 V8 M14 19 V11 M18 19 V5 M4 19.5 H20',
  bell: 'M6.5 16.5 V11 a5.5 5.5 0 0 1 11 0 V16.5 L19 18 H5 Z M10 20.5 H14',
  list: 'M9 7 H20 M9 12 H20 M9 17 H20 M4.5 7 H5 M4.5 12 H5 M4.5 17 H5',
  card: 'M3.5 6.5 H20.5 V17.5 H3.5 Z M3.5 10 H20.5 M7 14.5 H10',
};

/** The status bar and the Night header band: a back arrow and a title, or the merchant switcher (and a title). */
function AppBar({title, merchant = false, back = true}: {title?: string; merchant?: boolean; back?: boolean}) {
  const h = merchant ? (title ? 138 : 96) : 96;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: AW, height: h, background: C.night}}>
      <div style={{position: 'absolute', left: 28, top: 14, ...ui(13, 600)}}>5:20</div>
      <div style={{position: 'absolute', right: 26, top: 17, display: 'flex', gap: 5, alignItems: 'flex-end'}}>
        {[5, 7, 9, 11].map(v => <div key={v} style={{width: 3, height: v, borderRadius: 1, background: INK}}/>)}
        <div style={{width: 22, height: 11, borderRadius: 3, boxShadow: `inset 0 0 0 1.5px ${INK}`, marginLeft: 4, position: 'relative'}}>
          <div style={{position: 'absolute', left: 2.5, top: 2.5, width: 13, height: 6, borderRadius: 1, background: INK}}/>
        </div>
      </div>
      {merchant ? (
        <>
          <div style={{position: 'absolute', left: 16, top: 46, height: 36, padding: '0 12px 0 16px', borderRadius: 18, background: 'rgba(243,241,234,0.09)', display: 'flex', alignItems: 'center', gap: 6, ...ui(14, 600)}}>
            Merchant · Legends Court<Icon d={IC.down} size={16}/>
          </div>
          {!title && <div style={{position: 'absolute', right: 20, top: 52}}><Icon d={IC.plus} size={22} color={STONE}/></div>}
          {title && <div style={{position: 'absolute', left: 18, top: 96, ...ui(21, 600)}}>{title}</div>}
        </>
      ) : (
        <div style={{position: 'absolute', left: 14, top: 50, display: 'flex', alignItems: 'center', gap: 14}}>
          {back && <Icon d={IC.back} size={22}/>}
          <div style={ui(19, 600)}>{title}</div>
        </div>
      )}
    </div>
  );
}

/** The owner tab bar: Today, Earnings, Alerts, More. */
function TabBar({on}: {on: number}) {
  const tabs: [string, string][] = [['Today', IC.cal], ['Earnings', IC.bars], ['Alerts', IC.bell], ['More', '']];
  return (
    <div style={{position: 'absolute', left: 0, top: VH - 84, width: AW, height: 84, background: C.night, display: 'flex'}}>
      {tabs.map(([t, d], i) => (
        <div key={t} style={{flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: 10}}>
          <div style={{width: 52, height: 30, borderRadius: 15, background: i === on ? 'rgba(243,241,234,0.10)' : 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative'}}>
            {d ? <Icon d={d} size={20} color={i === on ? INK : 'rgba(221,239,228,0.7)'}/> : (
              <div style={{display: 'grid', gridTemplateColumns: '6px 6px', gap: 4}}>{[0, 1, 2, 3].map(k => <div key={k} style={{width: 5, height: 5, borderRadius: 3, background: 'rgba(221,239,228,0.7)'}}/>)}</div>
            )}
            {i === 2 && <div style={{position: 'absolute', right: 10, top: 2, width: 7, height: 7, borderRadius: 4, background: C.live}}/>}
          </div>
          <div style={{...ui(12, i === on ? 600 : 400, i === on ? INK : 'rgba(221,239,228,0.7)'), marginTop: 3}}>{t}</div>
        </div>
      ))}
    </div>
  );
}

const Lbl = ({children, style}: {children: ReactNode; style?: React.CSSProperties}) => <div style={{...ui(13, 600, A.sub), ...style}}>{children}</div>;
const Field = ({children, h = 46, style}: {children?: ReactNode; h?: number; style?: React.CSSProperties}) => (
  <div style={{height: h, borderRadius: 14, background: A.field, display: 'flex', alignItems: 'center', padding: '0 14px', boxSizing: 'border-box', ...ui(16), whiteSpace: 'nowrap', ...style}}>{children}</div>
);
const Caret = ({on}: {on: boolean}) => (on ? <span style={{display: 'inline-block', width: 2, height: 20, marginLeft: 1, background: C.live}}/> : null);
function Chip({children, on = 0, scale = 1, style}: {children: ReactNode; on?: number; scale?: number; style?: React.CSSProperties}) {
  return (
    <div style={{position: 'relative', height: 36, padding: '0 14px', borderRadius: 18, background: A.field, display: 'flex', alignItems: 'center', gap: 6, overflow: 'hidden', flex: 'none',
      transform: `scale(${scale})`, ...ui(14, 600, on > 0.5 ? INK : A.sub), ...style}}>
      <div style={{position: 'absolute', inset: 0, background: A.chipOn, opacity: on}}/>
      <div style={{position: 'relative', display: 'flex', alignItems: 'center', gap: 6}}>{children}</div>
    </div>
  );
}
/** A Signal pill button with Black text; `ready` 0 shows it disabled (grey), 1 enabled. */
function Btn({children, ready = 1, pressed = 0, h = 52, style}: {children: ReactNode; ready?: number; pressed?: number; h?: number; style?: React.CSSProperties}) {
  return (
    <div style={{position: 'relative', height: h, borderRadius: h / 2, background: A.field, overflow: 'hidden', transform: `scale(${1 - 0.04 * pressed})`, ...style}}>
      <div style={{position: 'absolute', inset: 0, background: C.live, opacity: ready}}/>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8, ...ui(17, 600, ready > 0.5 ? C.black : A.sub)}}>{children}</div>
    </div>
  );
}
/** A tap: a soft ring opening where the finger lands. */
function Tap({frame, at, x, y}: {frame: number; at: number; x: number; y: number}) {
  if (frame < at || frame > at + 16) return null;
  const p = (frame - at) / 16;
  return <div style={{position: 'absolute', left: x - 22, top: y - 22, width: 44, height: 44, borderRadius: 22, background: 'rgba(243,241,234,0.35)', opacity: 1 - p, transform: `scale(${0.6 + p * 1.4})`}}/>;
}
/** The day strip: Today 22 to Sat 26, Today picked. */
function Days({top}: {top: number}) {
  return (
    <div style={{position: 'absolute', left: 16, right: 16, top, display: 'flex', justifyContent: 'space-between'}}>
      {[['Today', '22'], ['Wed', '23'], ['Thu', '24'], ['Fri', '25'], ['Sat', '26']].map(([d, n], i) => (
        <div key={d} style={{width: 62, height: 70, borderRadius: 14, background: i === 0 ? A.chipOn : 'none', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
          <div style={ui(13, 400, i === 0 ? INK : A.sub)}>{d}</div>
          <div style={{...ui(20, 600), lineHeight: 1.15}}>{n}</div>
        </div>
      ))}
    </div>
  );
}

// ---------- 1 · the question: a court at dusk ----------

function Hook({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.hook;
  return (
    <Page frame={frame} span={TM.SCENES.hook} first>
      <Head lines={['Do you own', 'a pitch or', 'a court', {t: 'in Lagos?', at: TM.LAGOS_AT, color: C.live}]} at={a + 2} frame={frame} size={112}/>
      <PhotoFrame photo={IMG.dusk} w={CW} h={760} focus={[0.36, 0.52]} at={[0.42, 0.5]} radius={R} grade={false} push={ramp(frame, [a, z + 10], [1.0, 1.06], LINEAR)}
        style={{position: 'absolute', left: M, top: 740}}/>
    </Page>
  );
}

// ---------- 2 · empty after eight ----------

const AFTER = ['8 pm', '9 pm', '10 pm'];

function Clock({frame, size}: {frame: number; size: number}) {
  // The minute hand runs from 7:44 to 8:00, landing on "eight".
  const mins = 44 + 16 * ramp(frame, [TM.CLOCK_AT, TM.EIGHT_AT], [0, 1], glide);
  const mA = (mins / 60) * 360, hA = ((7 + mins / 60) / 12) * 360;
  const c = size / 2;
  const hand = (ang: number, len: number, w: number, col: string) => (
    <line x1={c} y1={c} x2={c + Math.sin((ang * Math.PI) / 180) * len} y2={c - Math.cos((ang * Math.PI) / 180) * len} stroke={col} strokeWidth={w} strokeLinecap="round"/>
  );
  return (
    <svg width={size} height={size} style={{display: 'block', flex: 'none'}}>
      <circle cx={c} cy={c} r={c - 3} fill={WELL} stroke={HAIR} strokeWidth={3}/>
      {Array.from({length: 12}, (_, i) => {
        const r0 = c - 18, r1 = c - (i % 3 === 0 ? 34 : 26), t = (i * 30 * Math.PI) / 180;
        return <line key={i} x1={c + Math.sin(t) * r0} y1={c - Math.cos(t) * r0} x2={c + Math.sin(t) * r1} y2={c - Math.cos(t) * r1} stroke={i % 3 === 0 ? INK : STONE} strokeWidth={i % 3 === 0 ? 5 : 3} strokeLinecap="round"/>;
      })}
      {hand(hA, c * 0.48, 9, INK)}
      {hand(mA, c * 0.7, 6, C.live)}
      <circle cx={c} cy={c} r={9} fill={C.live}/>
    </svg>
  );
}

function Empty({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.empty;
  const mins = Math.round(44 + 16 * ramp(whole(frame), [TM.CLOCK_AT, TM.EIGHT_AT], [0, 1], glide));
  const time = mins >= 60 ? '8:00 pm' : `7:${String(mins).padStart(2, '0')} pm`;
  return (
    <Page frame={frame} span={TM.SCENES.empty}>
      <Head lines={['Empty', {t: 'after 8 pm', at: TM.EIGHT_AT - 8}]} at={a + 4} frame={frame}/>
      <div style={{position: 'absolute', left: M, top: MEDIA_Y, ...rise(frame, a + 6, 40, 26)}}>
        <PhotoFrame photo={IMG.empty} w={CW} h={560} focus={[0.5, 0.5]} at={[0.5, 0.52]} zoom={1.05} radius={R} grade={false} push={ramp(frame, [a, z + 10], [1.0, 1.07], LINEAR)}/>
      </div>
      <Card x={M} y={1140} w={CW} h={320} style={rise(frame, a + 12, 40, 26)}>
        <div style={{position: 'absolute', left: 40, top: 40}}><Clock frame={frame} size={240}/></div>
        <div style={{position: 'absolute', left: 316, top: 40, fontFamily: TEXT}}>
          <div style={{fontSize: 26, color: MUTED}}>Tuesday night</div>
          <div style={{...WIDE, fontSize: 64, color: INK, lineHeight: 1.1, fontVariantNumeric: 'tabular-nums', textTransform: 'uppercase'}}>{time}</div>
        </div>
        <div style={{position: 'absolute', left: 316, right: 40, top: 168, display: 'flex', gap: 12}}>
          {AFTER.map((t, i) => (
            <div key={t} style={{flex: 1, height: 112, borderRadius: 24, background: WELL, boxShadow: `inset 0 0 0 1.5px ${HAIR}`, display: 'flex', alignItems: 'center', gap: 12, padding: '0 18px',
              boxSizing: 'border-box', ...rise(frame, TM.EMPTY_AT + i * 4, 20)}}>
              <Badge status="available" size={28}/>
              <div style={{fontFamily: TEXT}}>
                <div style={{fontSize: 30, fontWeight: 600, color: INK, lineHeight: 1.1, whiteSpace: 'nowrap'}}>{t}</div>
                <div style={{fontSize: 24, color: MUTED, lineHeight: 1.25}}>Empty</div>
              </div>
            </div>
          ))}
        </div>
      </Card>
    </Page>
  );
}

// ---------- 3 · calls, messages and cash at the gate ----------

/** A handset with a missed-call arrow (the handset path is Material Symbols "call", Apache 2.0). */
const Handset = ({size, color}: {size: number; color: string}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{display: 'block', flex: 'none'}}>
    <path d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z" fill={color}/>
    <path d="M21 3 L15.2 8.8 M15.2 4.8 V8.8 H19.2" fill="none" stroke={color} strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

const MISSED = [{who: '0803 ··· 4417', t: '7:38 pm'}, {who: '0812 ··· 2290', t: '7:41 pm'}];
const BUBBLES = ['Is the court free tonight?', 'How much for 8 pm?', 'Can we pay cash at the gate?'];
const NOTES: {x: number; y: number; r: number}[] = [{x: 0, y: 40, r: -9}, {x: 26, y: 14, r: 3}, {x: 50, y: 0, r: 13}];

function Note({w, h}: {w: number; h: number}) {
  return (
    <div style={{width: w, height: h, borderRadius: 18, background: C.mint, boxShadow: '0 18px 40px rgba(0,0,0,0.5)', position: 'relative', overflow: 'hidden'}}>
      <div style={{position: 'absolute', inset: 12, borderRadius: 10, boxShadow: `inset 0 0 0 2.5px ${C.night}40`}}/>
      <div style={{position: 'absolute', right: 26, top: 22, ...WIDE, fontSize: 46, color: C.night}}><Nr s="₦1,000"/></div>
      <div style={{position: 'absolute', left: 28, bottom: 26, width: 64, height: 64, borderRadius: 32, boxShadow: `inset 0 0 0 2.5px ${C.night}55`}}/>
      <div style={{position: 'absolute', left: 112, right: 28, bottom: 40, height: 8, borderRadius: 4, background: `${C.night}30`}}/>
      <div style={{position: 'absolute', left: 112, right: 90, bottom: 62, height: 8, borderRadius: 4, background: `${C.night}30`}}/>
    </div>
  );
}

function Calls({frame}: {frame: number}) {
  const [a] = TM.SCENES.calls;
  const PW = 600, PH = 840, PX = M, PY = 652; // a plain phone, no app on it
  const sx = 30, sw = PW - 2 * sx - 24; // the screen's padding and inner width
  const ring = frame < TM.CALLS_AT ? Math.max(0, Math.sin(((frame - a) / 12) * Math.PI)) : 0;
  return (
    <Page frame={frame} span={TM.SCENES.calls}>
      <Head lines={[{t: 'Calls,', at: TM.CALLS_AT - 4}, {t: 'messages,', at: TM.MESSAGES_AT - 4}, {t: 'cash.', at: TM.CASH_AT - 4}]} at={a} frame={frame} size={112}/>
      <div style={{position: 'absolute', left: PX, top: PY, width: PW, height: PH, borderRadius: 72, background: '#151715', boxShadow: `inset 0 0 0 3px ${HAIR}, 0 30px 70px rgba(0,0,0,0.6)`,
        ...rise(frame, a + 6, 50, 28)}}>
        <div style={{position: 'absolute', inset: 12, borderRadius: 60, background: GROUND, overflow: 'hidden'}}>
          <div style={{position: 'absolute', left: PW / 2 - 12 - 60, top: 18, width: 120, height: 32, borderRadius: 16, background: '#151715'}}/>
          <div style={{position: 'absolute', left: sx + 12, top: 66, fontFamily: TEXT, fontSize: 24, fontWeight: 600, color: STONE}}>Tuesday</div>
          <div style={{position: 'absolute', left: sx + 12, top: 96, ...WIDE, fontSize: 64, color: INK}}>7:44</div>
          {MISSED.map((m, i) => (
            <div key={i} style={{position: 'absolute', left: sx, width: sw, top: 196 + i * 100, height: 88, borderRadius: 24, background: SOFT, display: 'flex', alignItems: 'center', gap: 18, padding: '0 22px',
              boxSizing: 'border-box', fontFamily: TEXT, ...rise(frame, TM.CALLS_AT + i * 6, 24)}}>
              <div style={{width: 48, height: 48, borderRadius: 24, background: WELL, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `inset 0 0 0 1.5px ${HAIR}`}}>
                <Handset size={26} color={INK}/>
              </div>
              <div style={{flex: 1}}>
                <div style={{fontSize: 26, fontWeight: 600, color: INK, lineHeight: 1.15}}>Missed call</div>
                <div style={{fontSize: 22, color: STONE, lineHeight: 1.3}}>{m.who}</div>
              </div>
              <div style={{fontSize: 22, color: STONE}}>{m.t}</div>
            </div>
          ))}
          {BUBBLES.map((t, i) => (
            <div key={i} style={{position: 'absolute', left: sx, top: 418 + i * 96, padding: '18px 26px', borderRadius: '28px 28px 28px 8px', background: 'rgba(221,239,228,0.12)',
              fontFamily: TEXT, fontSize: 26, color: INK, whiteSpace: 'nowrap', ...rise(frame, TM.MESSAGES_AT + i * 7, 20)}}>{t}</div>
          ))}
          <div style={{position: 'absolute', left: sx, top: 418 + 3 * 96, height: 56, padding: '0 22px', borderRadius: '28px 28px 28px 8px', background: 'rgba(221,239,228,0.12)', display: 'flex', alignItems: 'center',
            gap: 8, ...rise(frame, TM.MESSAGES_AT + 24, 16)}}>
            {[0, 1, 2].map(k => <div key={k} style={{width: 10, height: 10, borderRadius: 5, background: INK, opacity: 0.35 + 0.65 * Math.max(0, Math.sin(((frame - k * 4) / 18) * Math.PI))}}/>)}
          </div>
        </div>
        <div style={{position: 'absolute', left: PW - 80, top: 110, opacity: ramp(frame, [a + 10, a + 16], [0, 1], LINEAR) * (1 - ramp(frame, [TM.CALLS_AT, TM.CALLS_AT + 6], [0, 1], LINEAR)),
          transform: `rotate(${ring * 12}deg)`}}>
          <Handset size={40} color={STONE}/>
        </div>
      </div>
      <div style={{position: 'absolute', left: 560, top: 1160, width: 440, height: 320}}>
        {NOTES.map((n, i) => {
          const t = TM.CASH_AT + i * 4;
          const p = ramp(frame, [t, t + 18], [0, 1], settle);
          return (
            <div key={i} style={{position: 'absolute', left: n.x, top: n.y, opacity: ramp(frame, [t, t + 6], [0, 1], LINEAR), transform: `translateY(${(1 - p) * -90}px) rotate(${n.r + (1 - p) * 10}deg)`}}>
              <Note w={380} h={190}/>
            </div>
          );
        })}
      </div>
    </Page>
  );
}

// ---------- 4 · ARENA puts your arena on the map ----------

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
const YOU: [number, number] = [470, 470]; // your arena, in map units (the panel's pixels at zoom 1)
/** Players nearby looking for a game: where their avatars sit, in map units. */
const LOOKING: {x: number; y: number; face: number}[] = [{x: 330, y: 300, face: 0}, {x: 650, y: 420, face: 1}, {x: 370, y: 610, face: 3}];
const MAP_GROUND = '#0D2A1F';

function MapPanel({frame}: {frame: number}) {
  const [a, z] = TM.SCENES.map;
  const zoom = ramp(frame, [a, z + 8], [1.0, 1.14], glide);
  const ox = MW / 2 - YOU[0], oy = 380 - YOU[1]; // keep your pin a little above the panel's middle
  const drop = springPos(frame - TM.PIN_AT, {freq: 1.8, damping: 0.62, fps: 30});
  const dropY = frame < TM.PIN_AT ? -400 : (1 - drop) * -320;
  const pinO = ramp(frame, [TM.PIN_AT, TM.PIN_AT + 5], [0, 1], LINEAR);
  const lit = ramp(frame, [TM.LIGHT_AT, TM.LIGHT_AT + 6], [0, 1], LINEAR);
  const rings = [TM.LIGHT_AT, TM.LIGHT_AT + 30, TM.LIGHT_AT + 60, TM.LIGHT_AT + 90].map(t => (frame >= t && frame < t + 40 ? (frame - t) / 40 : -1));
  const PS = 150;
  return (
    <div style={{position: 'absolute', left: M, top: MEDIA_Y, width: MW, height: MH, borderRadius: R, overflow: 'hidden', background: MAP_GROUND, boxShadow: SHADOW, ...rise(frame, a + 6, 40, 26)}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: MW, height: MH, transformOrigin: `${MW / 2}px 380px`, transform: `scale(${zoom})`}}>
        <svg width={MW} height={MH} style={{position: 'absolute', left: 0, top: 0}}>
          <g transform={`translate(${ox} ${oy})`}>
            <path d="M 980 -60 C 900 200 960 420 880 620 C 830 760 900 900 860 1100 L 1200 1100 L 1200 -60 Z" fill="#0A1F17"/>
            {PARKS.map((p, i) => <rect key={i} x={p.x} y={p.y} width={p.w} height={p.h} rx={14} fill={C.night}/>)}
            {ROADS.map((r, i) => <path key={i} d={r.d} stroke="rgba(221,239,228,0.10)" strokeWidth={r.w} fill="none" strokeLinecap="round"/>)}
            {/* your arena's block, a pitch drawn in the brand's greens */}
            <g transform={`translate(${YOU[0]} ${YOU[1] + 52})`}>
              <rect x={-80} y={-46} width={160} height={92} rx={8} fill={C.night}/>
              <rect x={-64} y={-34} width={128} height={68} rx={4} fill="none" stroke={C.pitch} strokeWidth={3} opacity={0.8}/>
              <line x1={0} y1={-34} x2={0} y2={34} stroke={C.pitch} strokeWidth={3} opacity={0.8}/>
            </g>
          </g>
        </svg>
        {[['Yaba', 640, 96], ['Surulere', 300, 360], ['Ebute Metta', 610, 620]].map(([t, x, y]) => (
          <div key={t as string} style={{position: 'absolute', left: (x as number) + ox, top: (y as number) + oy, fontFamily: TEXT, fontSize: 24, fontWeight: 400, color: 'rgba(221,239,228,0.42)'}}>{t}</div>
        ))}
        {OTHERS.map((p, i) => {
          const t = TM.COURTS_AT + i * 4;
          return (
            <div key={i} style={{position: 'absolute', left: 0, top: 0, opacity: ramp(frame, [t, t + 8], [0, 0.9], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + 16], [0, 1], settle)) * -16}px)`}}>
              <Pin x={p.x + ox} y={p.y + oy} size={64} ink={STONE} status={p.st} ring={MAP_GROUND}/>
            </div>
          );
        })}
        {LOOKING.map((p, i) => {
          const t = TM.PLAYERS_AT + i * 5;
          return (
            <div key={i} style={{position: 'absolute', left: p.x + ox - 36, top: p.y + oy - 36, opacity: ramp(frame, [t, t + 6], [0, 1], LINEAR), transform: `scale(${pop(frame, t, 0.4)})`}}>
              <Face photo={FACES[p.face]} size={72} ring={C.chalk}/>
            </div>
          );
        })}
        <div style={{position: 'absolute', left: LOOKING[0].x + ox - 40, top: LOOKING[0].y + oy - 92, height: 48, padding: '0 20px', borderRadius: 24, background: C.black,
          boxShadow: `inset 0 0 0 1.5px ${HAIR}`, display: 'flex', alignItems: 'center', gap: 10, fontFamily: TEXT, fontSize: 22, fontWeight: 600, color: INK, whiteSpace: 'nowrap',
          ...rise(frame, TM.PLAYERS_AT + 14, 12)}}>
          <svg width={22} height={22} viewBox="0 0 24 24"><circle cx={10} cy={10} r={6.5} fill="none" stroke={INK} strokeWidth={2.6}/><path d="M15 15 L20.5 20.5" stroke={INK} strokeWidth={2.6} strokeLinecap="round"/></svg>
          Looking for a game
        </div>
        <div style={{position: 'absolute', left: YOU[0] + ox - 34, top: YOU[1] + oy - 8, width: 68, height: 16, borderRadius: '50%', background: 'rgba(0,0,0,0.5)', opacity: pinO * drop, filter: 'blur(3px)'}}/>
        {rings.map((r, i) => r >= 0 && (
          <div key={i} style={{position: 'absolute', left: YOU[0] + ox + (LIGHT[0] - TIP[0]) * (PS / MVB[3]) - 20, top: YOU[1] + oy + (LIGHT[1] - TIP[1]) * (PS / MVB[3]) - 20,
            width: 40, height: 40, borderRadius: '50%', border: `4px solid ${C.live}`, boxSizing: 'border-box', opacity: (1 - r) * 0.9, transform: `scale(${1 + r * 2.6})`}}/>
        ))}
        <div style={{position: 'absolute', left: 0, top: 0, opacity: pinO, transform: `translateY(${dropY}px)`}}>
          <Pin x={YOU[0] + ox} y={YOU[1] + oy} size={PS} ink={INK} lit={lit}/>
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
      <Head lines={['Your arena', {t: 'on the map', color: C.live}]} at={a + 4} frame={frame}/>
      <MapPanel frame={frame}/>
      <Card x={M + 28} y={1196} w={CW - 56} h={232} style={{...rise(frame, c, 60, 24), padding: 28, background: A.card}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 24}}>
          <PhotoFrame photo={IMG.floodlight} w={96} h={96} focus={[0.36, 0.66]} zoom={1.8} radius={20} grade={false} style={{flex: 'none'}}/>
          <div style={{flex: 1, fontFamily: TEXT}}>
            <div style={{fontWeight: 600, fontSize: 38, color: INK}}>Legends Court</div>
            <div style={{fontSize: 26, color: STONE, marginTop: 4}}>Pitch A · Surulere · 0.8 km</div>
          </div>
          <Pill status="live" size={26}/>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, marginTop: 24}}>
          {['7 pm', '8 pm', '9 pm'].map((t, i) => <div key={t} style={rise(frame, c + 8 + i * 3, 12)}><Pill status="available" text={t} size={26}/></div>)}
          <div style={{fontFamily: TEXT, fontSize: 26, color: STONE, marginLeft: 8, ...rise(frame, c + 18, 12)}}>free tonight</div>
        </div>
      </Card>
    </Page>
  );
}

// ---------- 5 · list it: the owner splash, then the new-arena form ----------

const BENEFITS: [string, string, string][] = [
  [IC.cal, 'Get booked online', 'Players near you find and book your slots.'],
  [IC.list, 'Track every booking', 'Phone bookings too, in one calendar.'],
  [IC.card, 'Get paid weekly', 'Card, transfer or USSD. Paid out weekly.'],
];

function Splash({frame}: {frame: number}) {
  const k = 50 / MVB[3];
  return (
    <>
      <div style={{position: 'absolute', left: 0, top: 0, width: AW, height: 268, background: C.live, overflow: 'hidden'}}>
        <svg width={250} height={150} viewBox="0 0 250 150" style={{position: 'absolute', right: -40, top: 30}}>
          <g fill="none" stroke="rgba(10,11,10,0.16)" strokeWidth={2}>
            <rect x={1} y={1} width={248} height={148} rx={6}/><line x1={125} y1={1} x2={125} y2={149}/><circle cx={125} cy={75} r={26}/><rect x={1} y={45} width={26} height={60}/>
          </g>
        </svg>
        <div style={{position: 'absolute', left: 14, top: 46}}><Icon d={IC.back} size={22} color={C.black}/></div>
        <Placed vb={MVB} k={k} left={20} top={86}><GlyphPaths g={{parts: MARK.parts} as never} paint={{ground: 'none', ink: C.black, live: C.black}}/></Placed>
        <div style={{position: 'absolute', left: 22, top: 150, ...WIDE, fontSize: 25, color: C.black, textTransform: 'uppercase'}}>Fill your arenas</div>
        <div style={{position: 'absolute', left: 22, right: 24, top: 186, ...ui(15, 400, C.black)}}>List your pitch or court and take bookings while you sleep.</div>
      </div>
      {BENEFITS.map(([d, t, s], i) => (
        <div key={t} style={{position: 'absolute', left: 22, right: 20, top: 292 + i * 64, display: 'flex', gap: 14, ...rise(frame, TM.SCENES.list[0] + 10 + i * 4, 10)}}>
          <div style={{paddingTop: 1}}><Icon d={d} size={20} color={STONE}/></div>
          <div>
            <div style={ui(16, 600)}>{t}</div>
            <div style={ui(13, 400, A.sub)}>{s}</div>
          </div>
        </div>
      ))}
      <div style={{position: 'absolute', left: 20, right: 20, top: 494}}><Btn pressed={press(frame, TM.START_TAP)}>Start</Btn></div>
      <Tap frame={frame} at={TM.START_TAP} x={AW / 2} y={520}/>
    </>
  );
}

const PITCHES = ['Pitch A', 'Pitch B', 'Pitch C'];
const SPORTS_A = ['5-a-side', 'Basketball', 'Tennis'];

function NewArena({frame}: {frame: number}) {
  const venue = typed(frame, TM.FORM_AT + 8, 'Legends Court', 1.2);
  const price = scramble(frame, TM.PRICE_AT, '12,500', 10, 5);
  const done = ramp(frame, [TM.HOURS_AT + 10, TM.HOURS_AT + 16], [0, 1], LINEAR);
  return (
    <>
      <AppBar title="New arena"/>
      <div style={{position: 'absolute', left: 18, right: 18, top: 110, display: 'flex', gap: 5}}>
        {[0, 1, 2, 3, 4, 5].map(i => <div key={i} style={{flex: 1, height: 3, borderRadius: 2, background: i === 0 ? INK : A.field}}/>)}
      </div>
      <div style={{position: 'absolute', left: 18, top: 124, ...ui(13, 400, A.sub)}}>Step 1 of 6</div>
      <div style={{position: 'absolute', left: 18, top: 148, ...ui(19, 600)}}>The basics</div>
      <Lbl style={{position: 'absolute', left: 18, top: 186}}>Venue</Lbl>
      <Field style={{position: 'absolute', left: 18, right: 18, top: 206}}>{venue}<Caret on={venue.length < 13 && frame >= TM.FORM_AT + 8}/></Field>
      <Lbl style={{position: 'absolute', left: 18, top: 266}}>Pitches</Lbl>
      <div style={{position: 'absolute', left: 18, top: 286, display: 'flex', gap: 8}}>
        {PITCHES.map((p, i) => (
          <div key={p} style={rise(frame, TM.PITCHES_AT + i * 5, 10, 14)}><Chip on={1}>{p}</Chip></div>
        ))}
        <div style={rise(frame, TM.PITCHES_AT + 15, 10, 14)}><Chip><Icon d={IC.plus} size={14} color={A.sub} sw={2.4}/>Add</Chip></div>
      </div>
      <Lbl style={{position: 'absolute', left: 18, top: 338}}>Sport</Lbl>
      <div style={{position: 'absolute', left: 18, top: 358, display: 'flex', gap: 8}}>
        {SPORTS_A.map((s, i) => {
          const t = TM.SPORTS_AT + i * 5;
          const on = i < 2 ? ramp(frame, [t, t + 5], [0, 1], LINEAR) : 0;
          return <Chip key={s} on={on} scale={i < 2 ? 1 + 0.06 * press(frame, t) : 1}>{on > 0.5 && <Tick size={14} color={C.live}/>}{s}</Chip>;
        })}
      </div>
      <Lbl style={{position: 'absolute', left: 18, top: 410}}>Price per hour</Lbl>
      <Field style={{position: 'absolute', left: 18, width: 168, top: 430, ...WIDE, fontSize: 20, opacity: ramp(frame, [TM.PRICE_AT - 2, TM.PRICE_AT + 4], [0.3, 1], LINEAR)}}>
        <span style={{fontVariantNumeric: 'tabular-nums'}}><Nr s={'₦' + price}/></span>
      </Field>
      <Lbl style={{position: 'absolute', left: 202, top: 410}}>Opening hours</Lbl>
      <Field style={{position: 'absolute', left: 202, right: 18, top: 430}}>
        <span style={{opacity: ramp(frame, [TM.HOURS_AT, TM.HOURS_AT + 6], [0, 1], LINEAR)}}>6 am – 11 pm</span>
      </Field>
      <div style={{position: 'absolute', left: 18, right: 18, top: 498}}><Btn ready={done}>Continue</Btn></div>
    </>
  );
}

function List({frame}: {frame: number}) {
  const [a] = TM.SCENES.list;
  return (
    <Page frame={frame} span={TM.SCENES.list}>
      <Head lines={['List it in', {t: 'minutes', color: C.live}]} at={a + 4} frame={frame}/>
      <Phone frame={frame} at={a + 4}>
        <Screen frame={frame} at={a} out={TM.FORM_AT} first><Splash frame={frame}/></Screen>
        <Screen frame={frame} at={TM.FORM_AT}><NewArena frame={frame}/></Screen>
      </Phone>
    </Page>
  );
}

// ---------- 6 · players book and pay; you're paid out weekly ----------

const HOUR_SLOTS: {t: string; st: Status}[] = [{t: '6 pm', st: 'booked'}, {t: '7 pm', st: 'available'}, {t: '8 pm', st: 'available'}, {t: '9 pm', st: 'available'}];
const PICK = 2; // 8 pm
const METHODS = ['Card', 'Transfer', 'USSD'];

function PlayerBook({frame}: {frame: number}) {
  const picked = ramp(frame, [TM.PICK_AT, TM.PICK_AT + 5], [0, 1], LINEAR);
  const paid = ramp(frame, [TM.PAID_AT, TM.PAID_AT + 6], [0, 1], LINEAR);
  const tw = (AW - 36 - 10) / 2;
  return (
    <>
      <AppBar title="Legends Court"/>
      <PhotoFrame photo={IMG.floodlight} w={AW} h={92} focus={[0.36, 0.62]} at={[0.45, 0.5]} zoom={1.1} grade={false} style={{position: 'absolute', left: 0, top: 96}}/>
      <div style={{position: 'absolute', left: 18, top: 200, ...ui(14, 400, A.sub)}}>Pitch A · 5-a-side · Today, Tue 22 Dec</div>
      {HOUR_SLOTS.map((s, i) => {
        const me = i === PICK;
        return (
          <div key={s.t} style={{position: 'absolute', left: 18 + (i % 2) * (tw + 10), top: 230 + Math.floor(i / 2) * 58, width: tw, height: 50, borderRadius: 14, background: A.card, boxSizing: 'border-box',
            boxShadow: `inset 0 0 0 ${me ? 1 + 1.2 * picked : 1}px ${me && picked > 0 ? C.live : A.line}`, display: 'flex', alignItems: 'center', padding: '0 10px 0 14px'}}>
            <div style={{flex: 1, ...ui(16, 600)}}>{s.t}</div>
            <div style={{position: 'relative', width: 96, height: 26}}>
              <div style={{position: 'absolute', right: 0, opacity: me ? 1 - paid : 1}}><Pill status={s.st} size={12.5}/></div>
              {me && <div style={{position: 'absolute', right: 0, opacity: paid, transform: `scale(${pop(frame, TM.PAID_AT, 0.85)})`, transformOrigin: '100% 50%'}}><Pill status="booked" size={12.5}/></div>}
            </div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 18, right: 18, top: 362, height: 196, borderRadius: 20, background: A.card, ...rise(frame, TM.SHEET_AT, 24)}}>
        <div style={{position: 'absolute', left: 16, top: 14, ...ui(13, 400, A.sub)}}>8 pm · 1 hour · Pitch A</div>
        <div style={{position: 'absolute', left: 16, top: 32, ...WIDE, fontSize: 28, color: INK}}><Nr s="₦12,500"/></div>
        <Lbl style={{position: 'absolute', left: 16, top: 78}}>Pay by</Lbl>
        <div style={{position: 'absolute', left: 16, top: 98, display: 'flex', gap: 8}}>
          {METHODS.map((m, i) => {
            const t = TM.METHOD_AT[i];
            const on = ramp(frame, [t, t + 5], [0, 1], LINEAR) * (i === 0 ? 1 : 1);
            return <div key={m} style={{opacity: 0.35 + 0.65 * ramp(frame, [t - 2, t + 4], [0, 1], LINEAR)}}><Chip on={on} scale={1 + 0.06 * press(frame, t)}>{m}</Chip></div>;
          })}
        </div>
        <div style={{position: 'absolute', left: 16, right: 16, top: 144}}>
          <Btn h={42} pressed={press(frame, TM.PAY_TAP)}>
            <span style={{position: 'absolute', opacity: 1 - paid}}><Nr s="Pay ₦12,500"/></span>
            <span style={{position: 'absolute', opacity: paid, display: 'flex', alignItems: 'center', gap: 6}}><Tick size={18}/>Booked and paid</span>
          </Btn>
        </div>
        <Tap frame={frame} at={TM.PAY_TAP} x={AW / 2 - 18} y={165}/>
      </div>
    </>
  );
}

const WEEK = [{d: 'Wed', v: 0.48}, {d: 'Thu', v: 0.72}, {d: 'Fri', v: 0.6}, {d: 'Sat', v: 0.95}, {d: 'Sun', v: 0.4}, {d: 'Mon', v: 0.68}, {d: 'Today', v: 0.56}];

function Earnings({frame}: {frame: number}) {
  const at = TM.EARN_AT;
  const total = scramble(frame, at + 4, '724,000', 14, 7);
  const out = ramp(frame, [TM.PAIDOUT_AT, TM.PAIDOUT_AT + 6], [0, 1], LINEAR);
  return (
    <>
      <AppBar merchant title="Earnings"/>
      <div style={{position: 'absolute', left: 18, top: 158, ...ui(13, 600, A.sub)}}>This week</div>
      <div style={{position: 'absolute', left: 18, top: 174, ...WIDE, fontSize: 38, color: INK, fontVariantNumeric: 'tabular-nums'}}><Nr s={'₦' + total}/></div>
      <div style={{position: 'absolute', left: 18, top: 228, ...ui(14, 400, A.sub)}}><Nr s="₦95,500 today · ₦126,350 on its way"/></div>
      <div style={{position: 'absolute', left: 18, top: 254, height: 32, padding: '0 12px', borderRadius: 16, display: 'flex', alignItems: 'center', gap: 6, overflow: 'hidden',
        background: `rgba(34,226,122,${out})`, ...ui(14, 600, out > 0.5 ? C.black : A.sub), transform: `scale(${1 + 0.05 * press(frame, TM.PAIDOUT_AT, 12)})`, transformOrigin: '0 50%'}}>
        {out > 0.5 && <Tick size={15}/>}<Nr s="₦584,250 paid out"/>
      </div>
      <div style={{position: 'absolute', left: 18, top: 306, ...ui(13, 600, A.sub)}}>Takings, last 7 days</div>
      <div style={{position: 'absolute', right: 18, top: 330, ...ui(13, 600), opacity: ramp(frame, [at + 30, at + 36], [0, 1], LINEAR)}}><Nr s="₦95,500"/></div>
      {WEEK.map((w, i) => {
        const bw = (AW - 36 - 6 * 7) / 7, h = 120 * w.v * ramp(frame, [at + 8 + i * 2, at + 26 + i * 2], [0, 1], settle);
        const today = i === WEEK.length - 1;
        return (
          <div key={w.d}>
            <div style={{position: 'absolute', left: 18 + i * (bw + 7), top: 474 - h, width: bw, height: h, borderRadius: 4, background: today ? INK : '#2A2C2A'}}/>
            <div style={{position: 'absolute', left: 18 + i * (bw + 7) - 6, width: bw + 12, top: 482, textAlign: 'center', ...ui(12, today ? 600 : 400, today ? INK : A.sub)}}>{w.d}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 18, top: 520, ...ui(19, 600)}}>Transactions</div>
      <div style={{position: 'absolute', left: 18, right: 18, top: 556, display: 'flex', ...ui(16, 600)}}><div style={{flex: 1}}>Funke Ade</div><Nr s="₦11,000"/></div>
      <div style={{position: 'absolute', left: 18, top: 580, ...ui(13, 400, A.sub)}}>Pitch C · Tue 22 Dec · 3:30 pm</div>
      <TabBar on={1}/>
    </>
  );
}

function Book({frame}: {frame: number}) {
  const [a] = TM.SCENES.book;
  return (
    <Page frame={frame} span={TM.SCENES.book}>
      <Head lines={['They book,', {t: "you're paid", at: TM.EARN_AT, color: C.live}]} at={a + 4} frame={frame}/>
      <Phone frame={frame} at={a + 4}>
        <Screen frame={frame} at={a} out={TM.EARN_AT} first><PlayerBook frame={frame}/></Screen>
        <Screen frame={frame} at={TM.EARN_AT}><Earnings frame={frame}/></Screen>
      </Phone>
    </Page>
  );
}

// ---------- 7 · phone bookings in the same calendar; Today: who's playing, who's late ----------

const HOUR_ROW = ['5 pm', '6 pm', '7 pm', '8 pm', '9 pm', '10 pm'];

function AddBooking({frame}: {frame: number}) {
  const name = typed(frame, TM.NAME_AT, 'Dayo Ola', 1.6);
  const hour = ramp(frame, [TM.HOUR_AT, TM.HOUR_AT + 5], [0, 1], LINEAR);
  return (
    <>
      <AppBar title="Add a booking"/>
      <div style={{position: 'absolute', left: 18, top: 112, ...ui(15, 400, A.sub)}}>For phone bookings and regulars</div>
      <Lbl style={{position: 'absolute', left: 18, top: 150}}>Pitch</Lbl>
      <div style={{position: 'absolute', left: 18, top: 170, display: 'flex', gap: 8}}>
        {PITCHES.map((p, i) => <Chip key={p} on={i === 2 ? 1 : 0}>{p}</Chip>)}
      </div>
      <Days top={222}/>
      <div style={{position: 'absolute', left: 18, right: 18, top: 304, height: 40, borderRadius: 20, background: A.card, display: 'flex', alignItems: 'center', padding: 4, boxSizing: 'border-box'}}>
        {['1 hour', '90 min', '2 hours'].map((d, i) => (
          <div key={d} style={{flex: 1, height: 32, borderRadius: 16, background: i === 0 ? A.chipOn : 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', ...ui(14, 600, i === 0 ? INK : A.sub)}}>{d}</div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 12, top: 356, display: 'flex', gap: 6}}>
        {HOUR_ROW.map(h => {
          const me = h === '8 pm';
          return (
            <div key={h} style={{position: 'relative', height: 40, width: 56, borderRadius: 20, background: A.card, display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden',
              transform: `scale(${me ? 1 + 0.08 * press(frame, TM.HOUR_AT) : 1})`, ...ui(13, 600, me && hour > 0.5 ? C.black : INK)}}>
              {me && <div style={{position: 'absolute', inset: 0, background: C.live, opacity: hour}}/>}
              <span style={{position: 'relative'}}>{h}</span>
            </div>
          );
        })}
      </div>
      <Lbl style={{position: 'absolute', left: 18, top: 414}}>Customer name</Lbl>
      <Field style={{position: 'absolute', left: 18, right: 18, top: 434}}>{name}<Caret on={name.length < 8 && frame >= TM.NAME_AT}/></Field>
      <div style={{position: 'absolute', left: 18, right: 18, top: 498}}><Btn ready={ramp(frame, [TM.HOUR_AT + 4, TM.HOUR_AT + 10], [0, 1], LINEAR)} pressed={press(frame, TM.SAVE_TAP)}>Save booking</Btn></div>
      <Tap frame={frame} at={TM.SAVE_TAP} x={AW / 2} y={524}/>
    </>
  );
}

function Today({frame}: {frame: number}) {
  const at = TM.TODAY_AT;
  const dots = Array.from({length: 17}, (_, i) => i);
  return (
    <>
      <AppBar merchant/>
      <div style={{position: 'absolute', left: 16, right: 16, top: 108, height: 150, borderRadius: 22, background: A.card}}>
        <div style={{position: 'absolute', left: 18, top: 14, ...ui(13, 400, A.sub)}}>Taken today</div>
        <div style={{position: 'absolute', right: 18, top: 14, ...ui(13, 400, A.sub)}}>Tue 22 Dec</div>
        <div style={{position: 'absolute', left: 18, top: 32, ...WIDE, fontSize: 38, color: INK}}><Nr s="₦95,500"/></div>
        <div style={{position: 'absolute', left: 18, right: 18, top: 90, display: 'flex', gap: 3, alignItems: 'center'}}>
          {dots.map(i => <div key={i} style={{flex: 1, height: i === 11 ? 10 : 7, borderRadius: 4, background: i === 11 ? C.live : i >= 8 && i <= 15 ? C.pitch : '#2A2C2A'}}/>)}
        </div>
        <div style={{position: 'absolute', left: 18, top: 112, display: 'flex', alignItems: 'center', gap: 14, ...ui(15, 600)}}>
          <span>12 bookings</span>
          <span style={{display: 'flex', alignItems: 'center', gap: 6}}><Badge status="live" size={15}/>2 live now</span>
        </div>
      </div>
      <Lbl style={{position: 'absolute', left: 18, top: 274}}>Playing now</Lbl>
      <div style={{position: 'absolute', left: 16, right: 16, top: 294, height: 60, borderRadius: 18, background: A.card, display: 'flex', alignItems: 'center', gap: 10, padding: '0 12px', boxSizing: 'border-box',
        ...rise(frame, TM.LIVE_AT, 14)}}>
        <Face photo={FACES[1]} size={38} ring={A.card} ringW={2}/>
        <div style={{flex: 1}}>
          <div style={ui(15, 600)}>Funke Ade + 9</div>
          <div style={ui(12, 400, A.sub)}>Pitch A · until 6 pm</div>
        </div>
        <Pill status="live" text="Playing" size={12.5}/>
      </div>
      <Lbl style={{position: 'absolute', left: 18, top: 370, ...rise(frame, TM.LATE_AT, 10)}}>Needs you</Lbl>
      <div style={{position: 'absolute', left: 16, right: 16, top: 390, height: 112, borderRadius: 18, background: A.card, boxShadow: `inset 0 0 0 1.5px rgba(34,226,122,0.45)`, ...rise(frame, TM.LATE_AT, 18)}}>
        <div style={{position: 'absolute', left: 14, top: 12, ...ui(16, 600)}}>Tunde is 20 min late</div>
        <div style={{position: 'absolute', left: 14, top: 34, ...ui(13, 400, A.sub)}}>Pitch B · 5 pm</div>
        <div style={{position: 'absolute', left: 14, top: 64, display: 'flex', gap: 8}}>
          <div style={{height: 34, padding: '0 16px', borderRadius: 17, background: A.chipOn, display: 'flex', alignItems: 'center', ...ui(14, 600)}}>Release</div>
          <div style={{height: 34, padding: '0 16px', borderRadius: 17, background: C.live, display: 'flex', alignItems: 'center', ...ui(14, 600, C.black)}}>They’re here</div>
        </div>
      </div>
      <div style={{position: 'absolute', left: 16, right: 16, top: 516, height: 50, borderRadius: 16, background: A.card, display: 'flex', alignItems: 'center', gap: 10, padding: '0 14px', boxSizing: 'border-box',
        ...rise(frame, at + 10, 12)}}>
        <Icon d={IC.cal} size={18} color={STONE}/>
        <div style={{flex: 1, ...ui(14, 600)}}>Dayo Ola · Pitch C · 8 pm</div>
        <div style={ui(12, 400, A.sub)}>Phone booking</div>
      </div>
      <TabBar on={0}/>
    </>
  );
}

function TodayScene({frame}: {frame: number}) {
  const [a] = TM.SCENES.today;
  return (
    <Page frame={frame} span={TM.SCENES.today}>
      <Head lines={['All in', {t: 'one place', color: C.live}]} at={a + 4} frame={frame}/>
      <Phone frame={frame} at={a + 4}>
        <Screen frame={frame} at={a} out={TM.TODAY_AT} first><AddBooking frame={frame}/></Screen>
        <Screen frame={frame} at={TM.TODAY_AT}><Today frame={frame}/></Screen>
      </Phone>
    </Page>
  );
}

// ---------- 8 · get verified ----------

function Verification({frame}: {frame: number}) {
  const t = TM.BADGE_AT;
  const size = 74, k = size / MVB[3];
  const left = AW / 2 - (MVB[2] * k) / 2, top = 120;
  const d = 24;
  return (
    <>
      <AppBar title="Verification"/>
      <Placed vb={MVB} k={k} left={left} top={top}><GlyphPaths g={{parts: MARK.parts} as never} paint={{ground: 'none', ink: INK, live: C.live}} only="ink"/></Placed>
      <div style={{position: 'absolute', left: left + (LIGHT[0] - MVB[0]) * k - d / 2, top: top + (LIGHT[1] - MVB[1]) * k - d / 2, width: d, height: d, borderRadius: d / 2, background: C.live,
        display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pop(frame, t, 0)})`, boxShadow: `0 0 0 3px ${GROUND}`}}>
        <Tick size={17}/>
      </div>
      <div style={{position: 'absolute', left: 0, width: AW, top: 214, textAlign: 'center', ...WIDE, fontSize: 25, color: INK, textTransform: 'uppercase', ...rise(frame, t + 2, 12)}}>You’re verified</div>
      <div style={{position: 'absolute', left: 0, width: AW, top: 250, textAlign: 'center', ...ui(15, 400, A.sub), ...rise(frame, t + 6, 10)}}>Your NIN and ID photo checked out</div>
      <div style={{position: 'absolute', left: 0, width: AW, top: 274, textAlign: 'center', ...ui(13, 400, A.sub), ...rise(frame, t + 8, 10)}}>Checked Wed 2 Dec · 9 am</div>
      <div style={{position: 'absolute', left: 16, right: 16, top: 318, height: 84, borderRadius: 20, background: A.card}}>
        <div style={{position: 'absolute', left: 18, top: 16, ...ui(17, 600)}}>The verification badge</div>
        <div style={{position: 'absolute', left: 18, right: 18, top: 42, ...ui(14, 400, A.sub)}}>A Verified label on every arena you list</div>
      </div>
      <Lbl style={{position: 'absolute', left: 18, top: 434}}>Your arenas</Lbl>
      <div style={{position: 'absolute', left: 16, right: 16, top: 454, height: 92, borderRadius: 20, background: A.card, display: 'flex', alignItems: 'center', gap: 12, padding: '0 14px', boxSizing: 'border-box',
        boxShadow: `inset 0 0 0 1.5px rgba(34,226,122,${0.5 * ramp(frame, [TM.LABEL_AT, TM.LABEL_AT + 8], [0, 1], LINEAR)})`}}>
        <PhotoFrame photo={IMG.floodlight} w={60} h={60} focus={[0.36, 0.66]} zoom={1.8} radius={12} grade={false} style={{flex: 'none'}}/>
        <div style={{flex: 1}}>
          <div style={ui(16, 600)}>Legends Court</div>
          <div style={ui(13, 400, A.sub)}>Pitch A · Surulere</div>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 6, height: 30, padding: '0 10px 0 6px', borderRadius: 15, background: 'rgba(243,241,234,0.08)', ...ui(13, 600),
          opacity: ramp(frame, [TM.LABEL_AT, TM.LABEL_AT + 6], [0, 1], LINEAR), transform: `scale(${pop(frame, TM.LABEL_AT, 0.6)})`}}>
          <div style={{width: 20, height: 20, borderRadius: 10, background: C.live, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Tick size={14}/></div>Verified
        </div>
      </div>
    </>
  );
}

function Verified({frame}: {frame: number}) {
  const [a] = TM.SCENES.verified;
  return (
    <Page frame={frame} span={TM.SCENES.verified}>
      <Head lines={['Get', {t: 'verified', color: C.live}]} at={a + 4} frame={frame}/>
      <Phone frame={frame} at={a + 4}>
        <Screen frame={frame} at={a} first><Verification frame={frame}/></Screen>
      </Phone>
    </Page>
  );
}

// ---------- 9 · end card ----------

function EndCard({frame}: {frame: number}) {
  const {END, FRAMES, BUTTON, LOCKUP_AT, FILL_AT, REPLY_AT, LAUNCH_AT} = TM;
  const panelY = 400, panelH = 1080;
  const beat = press(frame, BUTTON, 14);
  const cam = ramp(frame, [END, FRAMES], [1.0, 1.035], LINEAR);
  return (
    <Page frame={frame} span={TM.SCENES.end} last>
      <div style={{position: 'absolute', left: M, top: panelY, width: CW, height: panelH, borderRadius: 48, background: C.night, overflow: 'hidden', ...rise(frame, END, 60, 30)}}>
        <div style={{position: 'absolute', inset: 0, transform: `scale(${cam})`, transformOrigin: '50% 40%'}}>
          <div style={{position: 'absolute', left: 0, top: 0}}>
            <Lockup x={CW / 2} y={160} w={560} ink={C.chalk} frame={frame} at={LOCKUP_AT}/>
          </div>
          <Head lines={['Fill your', 'arenas']} at={FILL_AT} frame={frame} size={120} x={0} y={410} w={CW} align="center"/>
          <div style={{position: 'absolute', left: 0, width: CW, top: 712, display: 'flex', justifyContent: 'center', ...rise(frame, REPLY_AT, 24)}}>
            <div style={{height: 112, padding: '0 52px', borderRadius: 56, background: C.live, display: 'flex', alignItems: 'center', ...WIDE, fontSize: 42, color: C.black, textTransform: 'uppercase',
              transform: `scale(${1 - 0.03 * beat})`}}>Reply to get listed</div>
          </div>
          <div style={{position: 'absolute', left: 0, width: CW, top: 892, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 16, fontFamily: TEXT, fontSize: 36, fontWeight: 400, color: C.chalk,
            ...rise(frame, LAUNCH_AT, 20)}}>
            <Badge status="live" size={34}/>Launching in Lagos
          </div>
        </div>
      </div>
    </Page>
  );
}

// ---------- the composition ----------

export const SOUND = 'pitch/05/mix.wav';

export function Video() {
  useThemeFonts(T);
  return <Frame/>;
}

function Frame() {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: GROUND}}>
      <style>{'*{transition:none!important;animation:none!important}'}</style>
      <Hook frame={frame}/>
      <Empty frame={frame}/>
      <Calls frame={frame}/>
      <MapScene frame={frame}/>
      <List frame={frame}/>
      <Book frame={frame}/>
      <TodayScene frame={frame}/>
      <Verified frame={frame}/>
      <EndCard frame={frame}/>
      <Audio src={staticFile(SOUND)}/>
    </AbsoluteFill>
  );
}
