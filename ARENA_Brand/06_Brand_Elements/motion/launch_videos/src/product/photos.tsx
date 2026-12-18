import type React from 'react';
import type {ReactNode} from 'react';
import {Img, staticFile} from 'remotion';
import {C} from '../arena/parts';

// The people photos (public/arena/people/, credits in credits.json and README.md) and how they are framed: a focus
// point and a zoom, so faces are cropped on purpose rather than by the centre of the frame. Every crop was checked on
// the stills.

export type Photo = {file: string; w: number; h: number; /** Face centre x, y and face width, as fractions of the photo. */ face: [number, number, number]};

const p = (name: string, w: number, h: number, face: [number, number, number]): Photo => ({file: `arena/people/${name}.jpg`, w, h, face});
export const PHOTOS = {
  hoopNight: p('hoop_night', 1440, 2160, [0.55, 0.376, 0.06]),     // floodlit night court, crowd; she holds the ball
  hoopShot: p('hoop_shot', 1440, 2160, [0.531, 0.465, 0.07]),      // the same court, the shot going up
  hoopDribble: p('hoop_dribble', 1440, 1800, [0.47, 0.205, 0.1]),  // studio, grey
  hoopHold: p('hoop_hold', 1440, 2160, [0.475, 0.268, 0.09]),      // studio, sunglasses, ball under his foot
  ballTeam: p('ball_team', 1440, 1980, [0.19, 0.51, 0.08]),        // three in blue kit on a floodlit pitch
  ballBeach: p('ball_beach', 1440, 2160, [0.44, 0.23, 0.06]),
  ballHead: p('ball_head', 1440, 2017, [0.656, 0.36, 0.1]),
  phoneWall: p('phone_wall', 1440, 1800, [0.495, 0.262, 0.12]),    // smiling at his phone
  phoneSmile: p('phone_smile', 1440, 2091, [0.445, 0.37, 0.17]),   // laughing, phone in hand
};

/** Faces that crop well into a round avatar, in the order the reel uses them. */
export const FACES: Photo[] = [PHOTOS.hoopHold, PHOTOS.hoopNight, PHOTOS.phoneSmile, PHOTOS.hoopDribble, PHOTOS.ballTeam, PHOTOS.phoneWall];

// The grade: a touch more contrast, a touch less saturation, and the deepest blacks lifted to a near-black green.
// The palette comes in through the dark gradients behind the type, never as a wash over skin.
const GRADE = 'contrast(1.06) saturate(0.9)';
const SHADOW_TINT = '#070F0B'; // under every skin tone in the set, so `lighten` only touches true blacks

/**
 * A photo cropped into a w x h frame: scaled to cover, zoomed by `zoom` and placed so `focus` (fractions of the
 * photo) sits at `at` (fractions of the frame), without ever showing an edge. `push` is the slow camera push, scaled
 * about the focus.
 */
export function PhotoFrame({photo, w, h, focus, at = [0.5, 0.5], zoom = 1, push = 1, radius = 0, grade = true, children, style}: {
  photo: Photo; w: number; h: number; focus?: [number, number]; at?: [number, number]; zoom?: number; push?: number; radius?: number; grade?: boolean;
  children?: ReactNode; style?: React.CSSProperties;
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
        <Img src={staticFile(photo.file)} style={{position: 'absolute', left, top, width: rw, height: rh, maxWidth: 'none', filter: grade ? GRADE : undefined}}/>
        {grade && <div style={{position: 'absolute', inset: 0, background: SHADOW_TINT, mixBlendMode: 'lighten'}}/>}
      </div>
      {children}
    </div>
  );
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

/** Legibility over a photo: neutral black top and bottom, clear across the middle where people are. Night green only
 * tints the top edge (floodlight glare, sky), never where a face or arm can be, so skin is darkened, never greened. */
export function Shade({top = 0.42, bottom = 0.34, strength = 1}: {top?: number; bottom?: number; strength?: number}) {
  const a = (v: number) => Math.round(Math.min(1, v * strength) * 255).toString(16).padStart(2, '0');
  return (
    <>
      {top > 0 && <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: `${top * 100}%`,
        background: `linear-gradient(${C.black}${a(0.9)}, ${C.black}${a(0.68)} 40%, ${C.black}${a(0.3)} 72%, ${C.black}00)`}}/>}
      {top > 0 && <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: `${top * 45}%`,
        background: `linear-gradient(${C.night}${a(0.5)}, ${C.night}00)`, mixBlendMode: 'screen'}}/>}
      {bottom > 0 && <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: `${bottom * 100}%`,
        background: `linear-gradient(${C.black}00, ${C.black}${a(0.35)} 40%, ${C.black}${a(0.88)})`}}/>}
    </>
  );
}
