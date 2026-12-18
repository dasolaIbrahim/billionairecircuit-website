import type React from 'react';
import type {ReactNode} from 'react';
import {Img, staticFile} from 'remotion';
import {bezier, LINEAR, ramp, whole} from '../../kit/motion';
import {resolve, stack, type VideoTheme} from '../../kit/theme';
import {Badge, C, data, GlyphPaths, type Paint, Placed, type Status} from '../../arena/parts';
import themeJson from './theme.json';

// Explainer 01's parts: the brand pieces drawn from the Live Pin build files (src/arena/marks.json, written from
// ARENA_Brand/04_Directions/R2/builds/D4_LivePin_4.2/build), photos framed on faces, the cinematic layer (grain,
// vignette, a warm leak at the frame's edge), and the type. Nothing here is shared with the other explainers' code.

export const THEME: VideoTheme = resolve(themeJson as Parameters<typeof resolve>[0]);
export const W = 1080, H = 1920, CX = 540;
export const M = 72;          // side margin, inside the 60 px safe edge
export const CAP_Y = 300;     // the safe zone starts at y 260
export const SAFE_BOTTOM = 1540;
export const settle = bezier(THEME.motion.ease.settle), glide = bezier(THEME.motion.ease.glide), exitE = bezier(THEME.motion.ease.exit);
export const TEXT = stack(THEME.font.text), DISPLAY = stack(THEME.font.display);
export const WIDE: React.CSSProperties = {fontFamily: DISPLAY, fontVariationSettings: "'wdth' 125, 'wght' 800", fontWeight: 800, letterSpacing: 0};
export {C};
/** Muted chalk for secondary text on Black and Night. */
export const MUTED = 'rgba(243,241,234,0.68)';
export const HAIR = 'rgba(243,241,234,0.12)';
/** Dark cards over photos: Black, nearly opaque, with a chalk hairline. No glass, no blur. */
export const CARD: React.CSSProperties = {background: 'rgba(10,11,10,0.9)', border: `2px solid ${HAIR}`, borderRadius: 48, boxSizing: 'border-box'};

export const rise = (frame: number, t: number, px = 24): React.CSSProperties => ({
  opacity: ramp(frame, [t, t + 6], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + 16], [0, 1], settle)) * px}px)`,
});
export const pop = (frame: number, t: number): React.CSSProperties => ({
  opacity: ramp(frame, [t, t + 5], [0, 1], LINEAR), transform: `scale(${0.9 + 0.1 * ramp(frame, [t, t + 14], [0, 1], settle)})`,
});
/** A button going down to 97% and back over 10 frames. */
export const press = (frame: number, t: number) => (frame >= t && frame < t + 10 ? Math.sin(((frame - t) / 10) * Math.PI) : 0);

// ---------- photos ----------

export type Photo = {file: string; w: number; h: number; /** Face centre x, y and face width, as fractions of the photo. */ face: [number, number, number]};
const person = (name: string, w: number, h: number, face: [number, number, number]): Photo => ({file: `arena/people/${name}.jpg`, w, h, face});
const scene = (name: string, w: number, h: number, focus: [number, number]): Photo => ({file: `explainers/01/${name}.jpg`, w, h, face: [focus[0], focus[1], 0]});
export const PHOTOS = {
  hoopNight: person('hoop_night', 1440, 2160, [0.55, 0.376, 0.06]),     // floodlit night court, crowd; she holds the ball
  hoopShot: person('hoop_shot', 1440, 2160, [0.531, 0.465, 0.07]),      // the same court, the shot going up
  hoopDribble: person('hoop_dribble', 1440, 1800, [0.47, 0.205, 0.1]),
  hoopHold: person('hoop_hold', 1440, 2160, [0.475, 0.268, 0.09]),
  ballBeach: person('ball_beach', 1440, 2160, [0.44, 0.23, 0.06]),
  ballHead: person('ball_head', 1440, 2017, [0.656, 0.36, 0.1]),
  phoneWall: person('phone_wall', 1440, 1800, [0.495, 0.262, 0.12]),
  phoneSmile: person('phone_smile', 1440, 2091, [0.445, 0.37, 0.17]),
  // Night court scenes (08_Mockups/Final/scenes, Unsplash License): no readable faces.
  floodlight: scene('court_floodlight', 3200, 2133, [0.35, 0.66]),      // two players under a floodlight, towers behind
  above: scene('courts_above', 3000, 2549, [0.62, 0.5]),               // courts at night from above
  fog: scene('court_fog', 3200, 2248, [0.42, 0.42]),                    // a court in fog under green lamps
  empty: scene('court_empty', 3200, 2133, [0.5, 0.45]),                // an empty court at night
  // The phone in hand that the story mockup was made from, with its blank screen.
  hand: scene('phone_hand', 1600, 2400, [0.58, 0.42]),
};

/** Faces that crop well into a round avatar. */
// (ball_head and ball_beach look down, away from the camera, so they are left out.)
export const FACES: Photo[] = [PHOTOS.hoopHold, PHOTOS.hoopDribble, PHOTOS.phoneSmile, PHOTOS.hoopNight];
/** You: the face that takes the free spot. */
export const YOU = PHOTOS.phoneWall;

// A light grade (a touch more contrast, a touch less saturation) and the deepest blacks lifted to a near-black green.
// The brand colour only reaches the picture through dark gradients and true blacks, never as a wash over skin.
const GRADE = 'contrast(1.07) saturate(0.92)';
const SHADOW_TINT = '#070F0B';

/** A photo cropped into a w x h frame, scaled to cover, zoomed by `zoom`, with `focus` placed at `at`, never
 * showing an edge; `push` is the slow camera push about the focus. `filter` adds to the grade. */
export function PhotoFrame({photo, w, h, focus, at = [0.5, 0.5], zoom = 1, push = 1, radius = 0, grade = true, filter = '', children, style}: {
  photo: Photo; w: number; h: number; focus?: [number, number]; at?: [number, number]; zoom?: number; push?: number; radius?: number; grade?: boolean;
  filter?: string; children?: ReactNode; style?: React.CSSProperties;
}) {
  const [fx, fy] = focus ?? [photo.face[0], photo.face[1]];
  const s = Math.max(w / photo.w, h / photo.h) * zoom;
  const rw = photo.w * s, rh = photo.h * s;
  const left = Math.min(0, Math.max(w - rw, at[0] * w - fx * rw));
  const top = Math.min(0, Math.max(h - rh, at[1] * h - fy * rh));
  const ox = left + fx * rw, oy = top + fy * rh;
  return (
    <div style={{position: 'relative', width: w, height: h, overflow: 'hidden', borderRadius: radius, background: C.black, ...style}}>
      <div style={{position: 'absolute', inset: 0, transform: `scale(${push})`, transformOrigin: `${ox}px ${oy}px`}}>
        <Img src={staticFile(photo.file)} style={{position: 'absolute', left, top, width: rw, height: rh, maxWidth: 'none', filter: `${grade ? GRADE : ''} ${filter}`.trim() || undefined}}/>
        {grade && <div style={{position: 'absolute', inset: 0, background: SHADOW_TINT, mixBlendMode: 'lighten'}}/>}
      </div>
      {children}
    </div>
  );
}

/** Where a point of the photo (fractions) lands in a PhotoFrame of w x h, before its push. */
export function photoPoint(photo: Photo, w: number, h: number, focus: [number, number], at: [number, number], zoom: number, p: [number, number]) {
  const s = Math.max(w / photo.w, h / photo.h) * zoom;
  const rw = photo.w * s, rh = photo.h * s;
  const left = Math.min(0, Math.max(w - rw, at[0] * w - focus[0] * rw));
  const top = Math.min(0, Math.max(h - rh, at[1] * h - focus[1] * rh));
  return [left + p[0] * rw, top + p[1] * rh] as const;
}

/** A round avatar cropped on a face: the face fills about half the circle. */
export function Face({photo, size, ring, ringW}: {photo: Photo; size: number; ring: string; ringW?: number}) {
  const [fx, fy, fw] = photo.face;
  const b = ringW ?? Math.max(3, size * 0.05);
  const inner = size - 2 * b;
  const zoom = (0.5 * inner) / (fw * photo.w * Math.max(inner / photo.w, inner / photo.h));
  return (
    <div style={{width: size, height: size, borderRadius: '50%', background: ring, padding: b, boxSizing: 'border-box', flex: 'none'}}>
      <PhotoFrame photo={photo} w={inner} h={inner} focus={[fx, fy]} at={[0.5, 0.52]} zoom={zoom} radius={inner / 2}/>
    </div>
  );
}

/** Legibility over a photo: neutral black top and bottom, clear across the middle where people are. */
export function Shade({top = 0.4, bottom = 0.36, strength = 1}: {top?: number; bottom?: number; strength?: number}) {
  const a = (v: number) => Math.round(Math.min(1, v * strength) * 255).toString(16).padStart(2, '0');
  return (
    <>
      {top > 0 && <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: `${top * 100}%`,
        background: `linear-gradient(${C.black}${a(0.88)}, ${C.black}${a(0.62)} 42%, ${C.black}${a(0.26)} 74%, ${C.black}00)`}}/>}
      {bottom > 0 && <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: `${bottom * 100}%`,
        background: `linear-gradient(${C.black}00, ${C.black}${a(0.4)} 38%, ${C.black}${a(0.92)})`}}/>}
    </>
  );
}

// ---------- the cinematic layer ----------

/** Film grain: six noise frames, one per frame (whole frames, so blur samples agree), at a low opacity. */
export function Grain({frame, opacity = 0.075}: {frame: number; opacity?: number}) {
  const i = whole(frame) % 6;
  return <Img src={staticFile(`explainers/01/grain_${i}.png`)} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, opacity, mixBlendMode: 'overlay', pointerEvents: 'none'}}/>;
}

/** The lens: a soft vignette, and a warm leak that drifts along the top edge and flares on a few cuts. It never
 * reaches the middle of the frame, where faces are. */
export function Lens({frame, flares, strength = 1}: {frame: number; flares: number[]; strength?: number}) {
  const drift = Math.sin(frame / 41) * 0.5 + 0.5;
  let flare = 0;
  for (const f of flares) flare = Math.max(flare, ramp(frame, [f - 6, f], [0, 1], LINEAR) * (1 - ramp(frame, [f, f + 22], [0, 1], LINEAR)));
  const x = 860 - 260 * drift + 120 * flare;
  const leak = (0.12 + 0.06 * drift + 0.22 * flare) * strength;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none',
        background: 'radial-gradient(ellipse 78% 62% at 50% 48%, rgba(10,11,10,0) 55%, rgba(10,11,10,0.55) 100%)'}}/>
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', mixBlendMode: 'screen', opacity: leak,
        background: `radial-gradient(ellipse 520px 300px at ${x}px -40px, rgba(255,170,96,1), rgba(255,120,60,0.35) 45%, rgba(255,120,60,0) 75%)`}}/>
    </>
  );
}

// ---------- brand pieces, from the build files ----------

const MARK = data('d4').mark;
const MARK_VB = MARK.viewBox as [number, number, number, number];
/** The live light in the mark's own units (mark-colour.svg: a circle at 40.5, 5.5, r 4.25). */
export const LIGHT = {x: 40.5, y: 5.5, r: 4.25};

/** The mark at a height, its ink in `ink` and the live light in Signal (or left out, `light={false}`). */
export function Mark({h, ink, light = true, lightScale = 1, style}: {h: number; ink: string; light?: boolean; lightScale?: number; style?: React.CSSProperties}) {
  const k = h / MARK_VB[3];
  const paint: Paint = {ground: 'none', ink, live: C.live};
  return (
    <div style={{position: 'relative', width: MARK_VB[2] * k, height: h, ...style}}>
      <Placed vb={MARK_VB} k={k} left={0} top={0}>
        <GlyphPaths g={{parts: MARK.parts} as never} paint={paint} only="ink"/>
        {light && <g transform={`translate(${LIGHT.x} ${LIGHT.y}) scale(${lightScale}) translate(${-LIGHT.x} ${-LIGHT.y})`}><GlyphPaths g={{parts: MARK.parts} as never} paint={paint} only="live"/></g>}
      </Placed>
    </div>
  );
}
export const markWidth = (h: number) => (MARK_VB[2] * h) / MARK_VB[3];
/** Where the live light's centre sits in a Mark of height h, from its top-left. */
export const lightAt = (h: number) => {
  const k = h / MARK_VB[3];
  return [(LIGHT.x - MARK_VB[0]) * k, (LIGHT.y - MARK_VB[1]) * k, LIGHT.r * k] as const;
};

/** Rings going out from the live light: the "it's on" pulse. `t` is frames since it switched on. */
export function Pulse({t, x, y, r, color = C.live, every = 32, count = 2}: {t: number; x: number; y: number; r: number; color?: string; every?: number; count?: number}) {
  if (t < 0) return null;
  return (
    <>
      {Array.from({length: count}, (_, i) => {
        const p = ((t + i * (every / count)) % every) / every;
        return <div key={i} style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: `${Math.max(2, r * 0.16)}px solid ${color}`,
          transform: `scale(${1 + 1.6 * p})`, opacity: 0.55 * (1 - p), boxSizing: 'border-box'}}/>;
      })}
    </>
  );
}

/** A map pin: the mark in chalk with the court's status where the live light sits. A live court's light is the live
 * light itself, pulsing; any other status is its badge, ringed in the ground behind it. */
export function PinMarker({status, h, frame, on, ring = C.black, ink = C.chalk}: {status: Status; h: number; frame: number; on: number; ring?: string; ink?: string}) {
  const [lx, ly, lr] = lightAt(h);
  const live = status === 'live';
  const d = Math.max(lr * 2 * 1.3, h * 0.3);
  return (
    <div style={{position: 'relative', width: markWidth(h), height: h}}>
      <Mark h={h} ink={ink} light={live} lightScale={live ? ramp(frame, [on, on + 8], [0, 1], settle) : 1}/>
      {live && <Pulse t={frame - on} x={lx} y={ly} r={lr}/>}
      {!live && (
        <div style={{position: 'absolute', left: lx - d / 2 - 3, top: ly - d / 2 - 3, width: d + 6, height: d + 6, borderRadius: '50%', background: ring, padding: 3, boxSizing: 'border-box'}}>
          <Badge status={status} size={d}/>
        </div>
      )}
    </div>
  );
}

/** The app icon: the mark, 54% of a Night tile, with its live light. */
export function AppTile({size, frame, on = -1e9}: {size: number; frame?: number; on?: number}) {
  const h = size * 0.54 * (MARK_VB[3] / Math.max(MARK_VB[2], MARK_VB[3]));
  return (
    <div style={{position: 'relative', width: size, height: size, borderRadius: size * 0.225, background: C.night, flex: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <Mark h={h} ink={C.chalk} lightScale={frame === undefined ? 1 : ramp(frame, [on, on + 8], [0, 1], settle)}/>
    </div>
  );
}

/** The full lockup (mark and ARENA), chalk with the Signal light, at a height, centred on x or left at x. */
export function Lockup({x, y, h, maxW = 900, center = false, ink = C.chalk, lightScale = 1}: {x: number; y: number; h: number; maxW?: number; center?: boolean; ink?: string; lightScale?: number}) {
  const L = data('d4').lockup, vb = L.viewBox;
  const k = Math.min(h / vb[3], maxW / vb[2]);
  const w = vb[2] * k;
  const p: Paint = {ground: 'none', ink, live: C.live, dot: C.live};
  const dot = L.glyphs[0].parts.find(q => q.fill.toUpperCase() === '#22E27A')!.box;
  const dx = (dot[0] + dot[2]) / 2, dy = (dot[1] + dot[3]) / 2;
  return (
    <Placed vb={vb} k={k} left={center ? x - w / 2 : x} top={y}>
      {L.glyphs.map((g, i) => i === 0
        ? <g key={i}><GlyphPaths g={g} paint={p} only="ink"/><g transform={`translate(${dx} ${dy}) scale(${lightScale}) translate(${-dx} ${-dy})`}><GlyphPaths g={g} paint={p} only="live"/></g></g>
        : <GlyphPaths key={i} g={g} paint={p}/>)}
    </Placed>
  );
}
/** The lockup's live light centre and radius, for a Lockup drawn with the same arguments. */
export function lockupLight({x, y, h, maxW = 900, center = false}: {x: number; y: number; h: number; maxW?: number; center?: boolean}) {
  const L = data('d4').lockup, vb = L.viewBox;
  const k = Math.min(h / vb[3], maxW / vb[2]);
  const left = center ? x - (vb[2] * k) / 2 : x;
  const dot = L.glyphs[0].parts.find(q => q.fill.toUpperCase() === '#22E27A')!.box;
  return [left + ((dot[0] + dot[2]) / 2 - vb[0]) * k, y + ((dot[1] + dot[3]) / 2 - vb[1]) * k, ((dot[2] - dot[0]) / 2) * k] as const;
}

// ---------- type ----------

/** Lines of all-caps display type. Each word rises into place, then the block leaves upward. */
export function Lines({lines, from, to, frame, x = M, y = CAP_Y, size = 112, color = C.chalk, align = 'left'}: {
  lines: string[]; from: number; to: number; frame: number; x?: number; y?: number; size?: number; color?: string; align?: 'left' | 'center';
}) {
  if (frame < from - 1 || frame > to + 16) return null;
  let n = 0;
  return (
    <div style={{position: 'absolute', left: align === 'left' ? x : 0, width: align === 'left' ? W - 2 * x : W, top: y, textAlign: align, color, fontSize: size, lineHeight: 1.02, ...WIDE}}>
      {lines.map((line, li) => (
        <div key={li} style={{whiteSpace: 'nowrap'}}>
          {line.split(' ').map((w, wi) => {
            const k = n++;
            const a = from + k * 2;
            const p = ramp(frame, [a, a + 12], [0, 1], settle);
            const out = ramp(frame, [to + k, to + k + 7], [0, 1], exitE);
            const o = Math.min(ramp(frame, [a, a + 4], [0, 1], LINEAR), 1 - ramp(frame, [to + k, to + k + 7], [0, 1], LINEAR));
            return <span key={wi} style={{display: 'inline-block', marginRight: '0.24em', textTransform: 'uppercase', opacity: o, transform: `translateY(${(1 - p) * size * 0.5 - out * size * 0.3}px)`}}>{w}</span>;
          })}
        </div>
      ))}
    </div>
  );
}

const LABEL: Record<Status, string> = {live: 'Live', available: 'Available', booked: 'Booked', full: 'Full', ask: 'Ask', closed: 'Closed'};

/** A status pill on a dark ground: the badge and its word, with a detail after it. */
export function Pill({status, detail, size = 28, label}: {status: Status; detail?: string; size?: number; label?: string}) {
  return (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.4, height: size * 1.9, padding: `0 ${size * 0.72}px 0 ${size * 0.36}px`, borderRadius: 999,
      background: 'rgba(10,11,10,0.72)', border: `2px solid ${HAIR}`, fontFamily: TEXT, fontSize: size, fontWeight: 600, color: C.chalk, whiteSpace: 'nowrap', flex: 'none', boxSizing: 'border-box'}}>
      <Badge status={status} size={size * 1.2}/>
      <span>{label ?? LABEL[status]}{detail && <span style={{fontWeight: 500, color: MUTED}}> · {detail}</span>}</span>
    </div>
  );
}

/** Overlapping round avatars, cropped on their faces, popping in one by one from `at`. */
export function Avatars({faces, size, ring, frame, at, more}: {faces: Photo[]; size: number; ring: string; frame: number; at: number; more?: string}) {
  return (
    <div style={{display: 'flex', alignItems: 'center'}}>
      {faces.map((f, i) => <div key={i} style={{marginLeft: i ? -size * 0.22 : 0, ...pop(frame, at + i * 3)}}><Face photo={f} size={size} ring={ring}/></div>)}
      {more && <div style={{marginLeft: 18, fontFamily: TEXT, fontSize: size * 0.4, fontWeight: 600, color: MUTED, ...pop(frame, at + faces.length * 3)}}>{more}</div>}
    </div>
  );
}

/** The finger: a chalk dot that glides in, presses (down to 85%) and leaves a ring. */
export function Finger({frame, x, y, at, opacity}: {frame: number; x: number; y: number; at: number; opacity: number}) {
  const p = press(frame, at);
  const ring = frame >= at && frame < at + 18;
  return (
    <div style={{position: 'absolute', left: x, top: y, opacity, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: -34, top: -34, width: 68, height: 68, borderRadius: '50%', background: 'rgba(243,241,234,0.88)', boxShadow: '0 6px 18px rgba(10,11,10,0.35)',
        transform: `scale(${1 - 0.15 * p})`}}/>
      {ring && <div style={{position: 'absolute', left: -42, top: -42, width: 84, height: 84, borderRadius: '50%', border: `4px solid ${C.chalk}`, boxSizing: 'border-box',
        opacity: 1 - (frame - at) / 18, transform: `scale(${1 + (frame - at) / 12})`}}/>}
    </div>
  );
}

// ---------- a screen drawn onto a photo ----------

/** The CSS matrix3d that maps a w x h box (origin top-left) onto a quad (TL, TR, BR, BL), by its homography. */
export function quadMatrix(w: number, h: number, q: [number, number][]) {
  const src = [[0, 0], [w, 0], [w, h], [0, h]];
  const A: number[][] = [];
  for (let i = 0; i < 4; i++) {
    const [x, y] = src[i], [u, v] = q[i];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y, u]);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y, v]);
  }
  for (let c = 0; c < 8; c++) {  // Gauss-Jordan with partial pivoting
    let p = c;
    for (let r = c + 1; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
    [A[c], A[p]] = [A[p], A[c]];
    for (let r = 0; r < 8; r++) {
      if (r === c) continue;
      const f = A[r][c] / A[c][c];
      for (let k = c; k < 9; k++) A[r][k] -= f * A[c][k];
    }
  }
  const s = A.map((row, i) => row[8] / row[i]);
  const [a, b, c, d, e, f, g, hh] = s;
  return `matrix3d(${a}, ${d}, 0, ${g}, ${b}, ${e}, 0, ${hh}, 0, 0, 1, 0, ${c}, ${f}, 0, 1)`;
}
