import {AbsoluteFill, Audio, getStaticFiles, Img, staticFile, useCurrentFrame} from 'remotion';
import {useThemeFonts} from '../../kit/fonts';
import {LINEAR, ramp, scramble, whole} from '../../kit/motion';
import {type Scene, Scenes} from '../../kit/shot';
import {Badge, springPos, type Status} from '../../arena/parts';
import {
  AppTile, Avatars, C, CAP_Y, CARD, CX, Face, FACES, Finger, glide, Grain, H, Lens, Lines, Lockup, lockupLight, M, MUTED, PHOTOS,
  type Photo, PhotoFrame, PinMarker, Pill, pop, press, Pulse, quadMatrix, rise, settle, Shade, TEXT, THEME, W, WIDE, YOU,
} from './parts';
import * as T from './timing';

// Explainer 01 of 4, GAME TONIGHT?: find a game near you, see who's on court, join, play, post the result, and your
// friends tap in. Art direction: cinematic night. Full-bleed photos of floodlit courts with slow push-ins, film grain
// and a warm leak at the frame's edge kept low, and the app's UI as dark cards floating over the pictures. Black and
// Night carry the frame; Signal green only lights what is live and the buttons that matter.
// Safe zone: everything that matters between y 260 and y 1540, and 60 px in from the sides.

const S = T.SCENES;

// ---------- 1 · hook: the floodlit court ----------

function Hook({frame}: {frame: number}) {
  const [a, z] = S.hook;
  const n = ramp(frame, [T.NOTIFY_AT, T.NOTIFY_AT + 18], [0, 1], settle);
  return (
    <AbsoluteFill style={{background: C.black}}>
      <PhotoFrame photo={PHOTOS.floodlight} w={W} h={H} focus={[0.36, 0.62]} at={[0.5, 0.56]} push={ramp(frame, [a - 10, z + 6], [1.0, 1.12], LINEAR)}>
        <Shade top={0.42} bottom={0.4}/>
      </PhotoFrame>
      <Lines lines={['Game', 'tonight?']} from={a + 2} to={z - 6} frame={frame} size={152}/>
      <div style={{position: 'absolute', left: M, top: CAP_Y + 336, fontFamily: TEXT, fontSize: 36, fontWeight: 400, color: MUTED, ...rise(frame, a + 12)}}>Yaba, Lagos · 7:02 pm</div>
      <div style={{position: 'absolute', left: M, width: W - 2 * M, top: CAP_Y + 424, ...CARD, padding: 32, display: 'flex', gap: 28, alignItems: 'center',
        opacity: ramp(frame, [T.NOTIFY_AT, T.NOTIFY_AT + 6], [0, 1], LINEAR), transform: `translateY(${(1 - n) * -60}px)`}}>
        <AppTile size={112} frame={frame} on={T.NOTIFY_AT + 6}/>
        <div style={{flex: 1, fontFamily: TEXT}}>
          <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 28, color: MUTED}}><span style={{fontWeight: 600, color: C.chalk}}>ARENA</span><span>now</span></div>
          <div style={{fontWeight: 600, fontSize: 40, color: C.chalk, marginTop: 6}}>Yaba Court is live</div>
          <div style={{fontSize: 32, color: MUTED, marginTop: 4}}>8 playing · 2 spots left at 7 pm</div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- 2 · find: the courts from above, every live pin a game ----------

// courts_above, turned a quarter counter-clockwise (top-down, so any way up is true): the basketball court runs across
// the top half and the four small courts fill the bottom half. Pins are placed in frame pixels on that layout
// (measured on a grid render of it).
const AER = {w: 3000, h: 2549, s: 0.72, cx: 586, cy: 1190};
const PINS: {x: number; y: number; st: Status}[] = [
  {x: 300, y: 1482, st: 'available'},
  {x: 792, y: 1482, st: 'full'},
  {x: 926, y: 774, st: 'live'},
  {x: 536, y: 774, st: 'live'},          // Yaba Court: the basketball court's centre circle
];
const YABA = 3;

function Find({frame}: {frame: number}) {
  const [a, z] = S.find;
  const pin = [PINS[YABA].x, PINS[YABA].y];
  const lean = ramp(frame, [T.SHEET_AT - 20, z + 4], [0, 1], glide);
  const scale = ramp(frame, [a - 6, z], [1.02, 1.08], LINEAR) + 0.1 * lean;
  const rot = ramp(frame, [a - 6, z], [-1.0, 0.5], LINEAR);
  const sheet = ramp(frame, [T.SHEET_AT, T.SHEET_AT + 18], [0, 1], settle);
  const count = Math.round(ramp(frame, [T.COUNT_AT, T.COUNT_AT + 30], [9, 14], LINEAR));
  const img = {w: AER.w * AER.s, h: AER.h * AER.s};
  return (
    <AbsoluteFill style={{background: C.black, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `rotate(${rot}deg) scale(${scale})`, transformOrigin: `${pin[0]}px ${pin[1] - 60}px`}}>
        <Img src={staticFile(PHOTOS.above.file)} style={{position: 'absolute', left: AER.cx - img.w / 2, top: AER.cy - img.h / 2, width: img.w, height: img.h, maxWidth: 'none',
          transform: 'rotate(-90deg)', filter: 'contrast(1.1) saturate(0.6) brightness(0.82)'}}/>
        <AbsoluteFill style={{background: C.black, opacity: 0.18 + 0.3 * sheet}}/>
        {PINS.map((p, i) => {
          const t = T.PINS_AT[i];
          const drop = springPos(frame - t, {freq: 2.2, damping: 0.62, fps: 30});
          const sel = i === YABA ? sheet : 0;
          const h = i === YABA ? 132 : 112;
          return (
            <div key={i} style={{position: 'absolute', left: p.x - h * 0.43, top: p.y - h + (1 - drop) * -90, opacity: ramp(frame, [t, t + 4], [0, 1], LINEAR) * (1 - 0.5 * sheet * (i === YABA ? 0 : 1)),
              transform: `scale(${1 + 0.2 * sel})`, transformOrigin: '50% 100%'}}>
              <PinMarker status={p.st} h={h} frame={frame} on={t + 6}/>
            </div>
          );
        })}
      </AbsoluteFill>
      <Shade top={0.36} bottom={0.3}/>
      <Lines lines={['On right', 'now']} from={a + 3} to={z - 6} frame={frame}/>
      <div style={{position: 'absolute', left: M, top: CAP_Y + 300, ...rise(frame, T.COUNT_AT - 4)}}>
        <Pill status="live" label={`${count} games on`} detail="near you" size={30}/>
      </div>
      <div style={{position: 'absolute', left: M, width: W - 2 * M, top: 1196 + (1 - sheet) * 760, ...CARD, background: 'rgba(15,59,43,0.96)', padding: 32}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 24}}>
          <PhotoFrame photo={PHOTOS.hoopNight} w={120} h={120} focus={[0.5, 0.4]} zoom={1.5} radius={28} style={{flex: 'none'}}/>
          <div style={{flex: 1, fontFamily: TEXT}}>
            <div style={{fontWeight: 600, fontSize: 42, color: C.chalk}}>Yaba Court</div>
            <div style={{fontSize: 30, color: MUTED, marginTop: 4}}>Basketball · 1.2 km · floodlit</div>
          </div>
        </div>
        <div style={{display: 'flex', gap: 16, marginTop: 26}}><Pill status="live" detail="8 playing" size={28}/><Pill status="available" label="2 spots" detail="7 pm" size={28}/></div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- 3 · join: who's on court, two spots left ----------

function Join({frame}: {frame: number}) {
  const [a, z] = S.join;
  const at = T.CARD_AT;
  const done = ramp(frame, [T.TAP_AT + 2, T.TAP_AT + 10], [0, 1], LINEAR);
  const p = press(frame, T.TAP_AT);
  const youIn = ramp(frame, [T.IN_AT, T.IN_AT + 12], [0, 1], settle);
  // The finger glides up to the button, presses on "join", rests, and leaves.
  const fp = ramp(frame, [T.TAP_AT - 22, T.TAP_AT], [0, 1], glide);
  const fx = 900 + (CX + 150 - 900) * fp, fy = 1660 + (1368 - 1660) * fp;
  const fo = ramp(frame, [T.TAP_AT - 22, T.TAP_AT - 16], [0, 1], LINEAR) * (1 - ramp(frame, [T.TAP_AT + 14, T.TAP_AT + 22], [0, 1], LINEAR));
  const spots = 10, filled = 8;
  return (
    <AbsoluteFill style={{background: C.black}}>
      <PhotoFrame photo={PHOTOS.hoopNight} w={W} h={H} focus={[0.55, 0.4]} at={[0.52, 0.34]} push={ramp(frame, [a - 6, z], [1.03, 1.12], LINEAR)}>
        <Shade top={0.36} bottom={0.62}/>
      </PhotoFrame>
      <Lines lines={["See who's", 'on court']} from={a + 3} to={z - 6} frame={frame}/>
      <div style={{position: 'absolute', left: M, width: W - 2 * M, top: 948, ...CARD, padding: 40, ...pop(frame, at)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 20, fontFamily: TEXT}}>
          <div style={{flex: 1}}>
            <div style={{fontWeight: 600, fontSize: 42, color: C.chalk}}>Yaba Court</div>
            <div style={{fontSize: 30, color: MUTED, marginTop: 4}}>Tonight · 7 pm · first to 11</div>
          </div>
          <Pill status="live" size={28}/>
        </div>
        <div style={{display: 'flex', alignItems: 'center', marginTop: 32}}>
          <Avatars faces={FACES.slice(0, 4)} size={96} ring={C.black} frame={frame} at={at + 4}/>
          {/* You, taking a spot: the row opens and your face drops in, ringed in Signal. */}
          <div style={{width: youIn * 75, height: 96, position: 'relative', flex: 'none'}}>
            <div style={{position: 'absolute', left: -21, top: -4, opacity: youIn, transform: `scale(${0.6 + 0.4 * youIn})`}}><Face photo={YOU} size={104} ring={C.live} ringW={6}/></div>
          </div>
          <div style={{marginLeft: 18, fontFamily: TEXT, fontSize: 38, fontWeight: 600, color: MUTED, ...pop(frame, at + 19)}}>+4</div>
        </div>
        {/* Ten spots: eight taken, two open; yours fills on join. */}
        <div style={{display: 'flex', alignItems: 'center', gap: 12, marginTop: 32}}>
          {Array.from({length: spots}, (_, i) => {
            const mine = i === filled;
            const on = i < filled ? ramp(frame, [at + 10 + i * 2, at + 16 + i * 2], [0, 1], LINEAR) : mine ? youIn : 0;
            return (
              <div key={i} style={{position: 'relative', flex: 1, height: 22, borderRadius: 11, border: `2px solid ${i < filled ? 'transparent' : 'rgba(243,241,234,0.35)'}`, boxSizing: 'border-box', overflow: 'hidden'}}>
                <div style={{position: 'absolute', inset: -2, borderRadius: 11, background: mine ? C.live : C.chalk, transformOrigin: '0 50%', transform: `scaleX(${on})`}}/>
              </div>
            );
          })}
        </div>
        <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 16, fontFamily: TEXT, fontSize: 30, color: MUTED}}>
          <span>{frame < T.IN_AT + 6 ? '8 playing' : '9 playing'}</span><span style={{color: C.chalk, fontWeight: 600}}>{frame < T.IN_AT + 6 ? '2 spots left' : '1 spot left'}</span>
        </div>
        <div style={{position: 'relative', height: 112, marginTop: 32, borderRadius: 999, overflow: 'hidden', transform: `scale(${1 - 0.03 * p})`, fontFamily: TEXT, fontWeight: 600, fontSize: 36}}>
          <div style={{position: 'absolute', inset: 0, background: C.live}}/>
          <div style={{position: 'absolute', inset: 0, background: C.chalk, opacity: done}}/>
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', color: C.black, opacity: 1 - done}}>Join · 7 pm</div>
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, color: C.black, opacity: done}}>
            <Badge status="booked" size={44}/>You're in
          </div>
        </div>
      </div>
      <Finger frame={frame} x={fx} y={fy} at={T.TAP_AT} opacity={fo}/>
    </AbsoluteFill>
  );
}

// ---------- 4 · play: the shot going up, the score ticking ----------

/** A score digit group that rolls up to its next value at each tick. Whole frames, so blur samples agree. */
function Roll({frame, values, ticks, size, color}: {frame: number; values: number[]; ticks: number[]; size: number; color: string}) {
  const f = whole(frame);
  const n = ticks.filter(t => f >= t).length;
  const last = n ? ticks[n - 1] : -1e9;
  const p = ramp(frame, [last, last + 9], [0, 1], settle);
  const cur = values[n], prev = values[Math.max(0, n - 1)];
  const changed = n > 0 && cur !== prev;
  return (
    <span style={{position: 'relative', display: 'inline-block', width: `${String(cur).length * 0.82}em`, height: '1.08em', overflow: 'hidden', verticalAlign: 'bottom', fontSize: size, color}}>
      {changed && <span style={{position: 'absolute', right: 0, top: 0, transform: `translateY(${-p * size}px)`, opacity: 1 - p}}>{prev}</span>}
      <span style={{position: 'absolute', right: 0, top: 0, transform: `translateY(${changed ? (1 - p) * size : 0}px)`, opacity: changed ? p : 1}}>{cur}</span>
    </span>
  );
}

function Play({frame}: {frame: number}) {
  const [a, z] = S.play;
  const flash = (t: number) => ramp(frame, [t, t + 3], [0, 1], LINEAR) * (1 - ramp(frame, [t + 3, t + 18], [0, 1], LINEAR));
  return (
    <AbsoluteFill style={{background: C.black}}>
      <PhotoFrame photo={PHOTOS.hoopShot} w={W} h={H} focus={[0.52, 0.44]} at={[0.5, 0.46]} push={ramp(frame, [a - 6, z], [1.02, 1.15], LINEAR)}>
        <Shade top={0.38} bottom={0.46}/>
      </PhotoFrame>
      <Lines lines={['Then go', 'play']} from={a + 3} to={z - 6} frame={frame}/>
      <div style={{position: 'absolute', left: M, top: 1156, ...rise(frame, a + 8, 16)}}><Pill status="live" detail="10 on court" size={30}/></div>
      <div style={{position: 'absolute', left: M, right: M, top: 1270, height: 236, ...CARD, padding: '0 40px', display: 'flex', alignItems: 'center', gap: 30, ...rise(frame, a + 14, 32)}}>
        <AppTile size={104}/>
        <div style={{flex: 1, fontFamily: TEXT}}>
          <div style={{fontWeight: 600, fontSize: 36, color: C.chalk}}>Bibs v Skins</div>
          <div style={{fontSize: 28, color: MUTED, marginTop: 6}}>Yaba Court · first to 11</div>
        </div>
        <div style={{...WIDE, fontSize: 100, display: 'flex', alignItems: 'flex-end', fontVariantNumeric: 'tabular-nums', color: C.chalk}}>
          <Roll frame={frame} values={[9, 9, 10]} ticks={T.TICKS} size={100} color={flash(T.TICKS[1]) > 0 ? `color-mix(in oklab, ${C.live} ${flash(T.TICKS[1]) * 100}%, ${C.chalk})` : C.chalk}/>
          <span style={{margin: '0 0.16em', lineHeight: '1.08em'}}>–</span>
          <Roll frame={frame} values={[8, 9, 9]} ticks={T.TICKS} size={100} color={flash(T.TICKS[0]) > 0 ? `color-mix(in oklab, ${C.live} ${flash(T.TICKS[0]) * 100}%, ${C.chalk})` : C.chalk}/>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- 5 · final: the score on the fog court, saved, shared ----------

function Final({frame}: {frame: number}) {
  const [a, z] = S.final;
  const p = press(frame, T.SHARE_AT);
  const fp = ramp(frame, [T.SHARE_AT - 20, T.SHARE_AT], [0, 1], glide);
  const fx = 990 + (CX + 250 - 990) * fp, fy = 1680 + (1404 - 1680) * fp;
  const fo = ramp(frame, [T.SHARE_AT - 20, T.SHARE_AT - 14], [0, 1], LINEAR) * (1 - ramp(frame, [T.SHARE_AT + 12, T.SHARE_AT + 20], [0, 1], LINEAR));
  const score = scramble(frame, a + 2, '11', 16, 1);
  const them = scramble(frame, a + 4, '9', 16, 2);
  return (
    <AbsoluteFill style={{background: C.black}}>
      <PhotoFrame photo={PHOTOS.fog} w={W} h={H} focus={[0.4, 0.42]} at={[0.46, 0.5]} push={ramp(frame, [a - 6, z + 6], [1.04, 1.1], LINEAR)} filter="brightness(0.78)">
        <Shade top={0.3} bottom={0.5}/>
      </PhotoFrame>
      <div style={{position: 'absolute', left: M, top: CAP_Y + 40, fontFamily: TEXT, fontSize: 40, fontWeight: 600, color: MUTED, ...rise(frame, a)}}>Final · Bibs v Skins</div>
      <div style={{position: 'absolute', left: M - 8, top: CAP_Y + 96, ...WIDE, fontSize: 320, lineHeight: 1, color: C.chalk, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap', ...rise(frame, a + 1, 40)}}>
        {score}–{them}
      </div>
      <div style={{position: 'absolute', left: M, top: CAP_Y + 460, fontFamily: TEXT, fontSize: 48, fontWeight: 600, color: C.chalk, ...rise(frame, a + 8)}}>Bibs win at Yaba Court</div>
      <div style={{position: 'absolute', left: M, top: CAP_Y + 540, ...rise(frame, T.SAVED_AT)}}><Pill status="booked" label="Saved to your games" size={30}/></div>
      <div style={{position: 'absolute', left: M, right: M, top: 1348, height: 112, borderRadius: 999, background: C.live, display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontFamily: TEXT, fontWeight: 600, fontSize: 36, color: C.black, transform: `scale(${1 - 0.03 * p})`, ...rise(frame, a + 14, 24)}}>Share the result</div>
      <Finger frame={frame} x={fx} y={fy} at={T.SHARE_AT} opacity={fo}/>
    </AbsoluteFill>
  );
}

// ---------- 6 · share: the story on a phone, friends tap in ----------

// The phone-in-hand photo (1600 x 2400) and its screen, measured on the photo (tools/final_mockups.py, m_story):
// corners TL, TR, BR, BL, and the thumb that crosses the screen, which is drawn back over the story.
const HAND = {w: 1600, h: 2400};
const SCREEN: [number, number][] = [[656, 367.5], [1241, 345], [1231, 1646], [626, 1646]];
const THUMB: [number, number][] = [[600, 905], [650, 898], [700, 897], [725, 905], [760, 930], [800, 963], [840, 995], [880, 1028], [915, 1055],
  [932, 1072], [926, 1094], [890, 1110], [850, 1112], [800, 1104], [750, 1094], [700, 1090], [650, 1088], [600, 1090]];
const SW = 1080, SH = 2340; // the story, drawn at phone size, then mapped onto the screen

function Story({frame}: {frame: number}) {
  const t0 = T.STORY_AT;
  const prog = ramp(frame, [t0, S.share[1] + 30], [0, 1], LINEAR);
  const tapped = T.FRIENDS_AT.filter(f => whole(frame) >= f).length;
  return (
    <div style={{position: 'relative', width: SW, height: SH, borderRadius: 120, overflow: 'hidden', background: C.black}}>
      <PhotoFrame photo={PHOTOS.hoopShot} w={SW} h={SH} focus={[0.52, 0.4]} at={[0.5, 0.36]} zoom={1.05} push={ramp(frame, [t0, S.share[1]], [1.0, 1.06], LINEAR)}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 420, background: `linear-gradient(${C.black}b3, ${C.black}00)`}}/>
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 1300, background: `linear-gradient(${C.black}00, ${C.black}cc 45%, ${C.black}f2)`}}/>
      </PhotoFrame>
      <div style={{position: 'absolute', left: 48, right: 48, top: 130, height: 8, borderRadius: 4, background: 'rgba(243,241,234,0.3)', overflow: 'hidden'}}>
        <div style={{width: `${prog * 100}%`, height: '100%', background: C.chalk}}/>
      </div>
      <div style={{position: 'absolute', left: 48, top: 172, display: 'flex', alignItems: 'center', gap: 22, fontFamily: TEXT, fontSize: 40, color: C.chalk}}>
        <AppTile size={84}/><span style={{fontWeight: 600}}>Yaba Court</span><span style={{color: MUTED}}>now</span>
      </div>
      <div style={{position: 'absolute', left: 72, top: 1330, fontFamily: TEXT, fontSize: 52, fontWeight: 600, color: MUTED}}>Final</div>
      <div style={{position: 'absolute', left: 64, top: 1380, ...WIDE, fontSize: 320, lineHeight: 1, color: C.chalk}}>11–9</div>
      <div style={{position: 'absolute', left: 72, top: 1730, fontFamily: TEXT, fontSize: 60, fontWeight: 600, color: C.chalk}}>Bibs win at Yaba Court</div>
      <div style={{position: 'absolute', left: 72, right: 72, top: 1900, height: 150, borderRadius: 999, background: C.live, display: 'flex', alignItems: 'center', justifyContent: 'center',
        gap: 24, fontFamily: TEXT, fontWeight: 600, fontSize: 52, color: C.black}}>
        Tap in · Thursday 7 pm
        <span style={{minWidth: 96, height: 84, padding: '0 22px', borderRadius: 42, background: C.black, color: C.chalk, fontSize: 44, display: 'flex', alignItems: 'center', justifyContent: 'center', boxSizing: 'border-box'}}>{3 + tapped}</span>
      </div>
      {/* the notch */}
      <div style={{position: 'absolute', left: SW * 0.235, width: SW * 0.53, top: 0, height: 78, borderRadius: '0 0 44px 44px', background: '#050505'}}/>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(115deg, rgba(255,255,255,0.08), rgba(255,255,255,0) 38%)'}}/>
    </div>
  );
}

const FRIENDS: {photo: Photo; name: string; x: number; y: number}[] = [
  {photo: PHOTOS.phoneSmile, name: 'Tobi', x: 836, y: 520},
  {photo: PHOTOS.hoopHold, name: 'Seun', x: 836, y: 724},
  {photo: PHOTOS.hoopDribble, name: 'Kemi', x: 836, y: 928},
];

function Share({frame}: {frame: number}) {
  const [a, z] = S.share;
  const s = Math.max(W / HAND.w, H / HAND.h);
  const left = -140, top = 0;
  const P = ([x, y]: [number, number]): [number, number] => [left + x * s, top + y * s];
  const push = ramp(frame, [a - 6, z + 6], [1.0, 1.09], LINEAR);
  const origin = P([940, 1000]);
  const img = {position: 'absolute' as const, left, top, width: HAND.w * s, height: HAND.h * s, maxWidth: 'none', filter: 'contrast(1.05) saturate(0.85) brightness(0.72)'};
  const thumb = THUMB.map(P).map(([x, y]) => `${x}px ${y}px`).join(', ');
  const n = T.FRIENDS_AT.filter(f => whole(frame) >= f).length;
  return (
    <AbsoluteFill style={{background: C.black, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${push})`, transformOrigin: `${origin[0]}px ${origin[1]}px`}}>
        <Img src={staticFile(PHOTOS.hand.file)} style={img}/>
        <div style={{position: 'absolute', left: 0, top: 0, width: SW, height: SH, transformOrigin: '0 0', transform: quadMatrix(SW, SH, SCREEN.map(P))}}>
          <Story frame={frame}/>
        </div>
        <Img src={staticFile(PHOTOS.hand.file)} style={{...img, clipPath: `polygon(${thumb})`}}/>
      </AbsoluteFill>
      <Shade top={0} bottom={0.3}/>
      {FRIENDS.map((f, i) => {
        const t = T.FRIENDS_AT[i];
        const up = springPos(frame - t, {freq: 2.0, damping: 0.6, fps: 30});
        return (
          <div key={i} style={{position: 'absolute', left: f.x, top: f.y + (1 - up) * 50, opacity: ramp(frame, [t, t + 5], [0, 1], LINEAR), display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
            <Face photo={f.photo} size={150} ring={C.live} ringW={6}/>
            <div style={{fontFamily: TEXT, fontSize: 28, fontWeight: 600, color: C.chalk, background: 'rgba(10,11,10,0.78)', padding: '6px 16px', borderRadius: 999}}>{f.name}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: M, right: M, top: 1404, display: 'flex', justifyContent: 'center', ...rise(frame, T.COUNT2_AT, 20)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 18, height: 96, padding: '0 36px 0 24px', ...CARD, borderRadius: 999, fontFamily: TEXT, fontSize: 34, fontWeight: 600, color: C.chalk}}>
          <Badge status="live" size={40}/>{3 + n} in for Thursday<span style={{color: MUTED, fontWeight: 500}}>· 7 pm</span>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- 7 · end card: the lockup on the empty court ----------

const LOCK = {x: CX, y: 700, h: 150, maxW: 760, center: true};

function EndCard({frame}: {frame: number}) {
  const {END, FRAMES, INFO_AT} = T;
  const light = ramp(frame, [END + 8, END + 16], [0, 1], settle);
  const [lx, ly, lr] = lockupLight(LOCK);
  const cam = ramp(frame, [END - 6, FRAMES], [1.0, 1.06], LINEAR);
  return (
    <AbsoluteFill style={{background: C.black}}>
      <PhotoFrame photo={PHOTOS.empty} w={W} h={H} focus={[0.5, 0.42]} at={[0.5, 0.6]} push={cam} filter="brightness(0.42)">
        <div style={{position: 'absolute', inset: 0, background: `linear-gradient(${C.black}f2 0%, ${C.black}c0 40%, ${C.black}66 72%, ${C.black}cc 100%)`}}/>
      </PhotoFrame>
      <div style={{position: 'absolute', left: 0, top: 0, ...rise(frame, END, 30)}}>
        <Lockup {...LOCK} lightScale={light}/>
        <Pulse t={frame - END - 8} x={lx} y={ly} r={lr} every={36}/>
      </div>
      <div style={{position: 'absolute', left: 0, width: W, top: 930, textAlign: 'center', fontFamily: TEXT, fontSize: 50, fontWeight: 500, color: C.chalk, ...rise(frame, INFO_AT)}}>Find a game tonight</div>
      <div style={{position: 'absolute', left: 0, width: W, top: 1040, display: 'flex', justifyContent: 'center', gap: 18, ...rise(frame, INFO_AT + 6)}}>
        <div style={{height: 100, padding: '0 48px', borderRadius: 999, background: C.live, color: C.black, fontFamily: TEXT, fontWeight: 600, fontSize: 34, display: 'flex', alignItems: 'center'}}>Get the app</div>
        <div style={{height: 100, padding: '0 44px', borderRadius: 999, border: '2px solid rgba(243,241,234,0.35)', color: C.chalk, fontFamily: TEXT, fontWeight: 600, fontSize: 34,
          display: 'flex', alignItems: 'center', boxSizing: 'border-box'}}>Launching in Lagos</div>
      </div>
      {/* The series: four explainers, this is the first. */}
      <div style={{position: 'absolute', left: 0, width: W, top: 1420, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12, ...rise(frame, INFO_AT + 14)}}>
        {[0, 1, 2, 3].map(i => <div key={i} style={{width: 56, height: 8, borderRadius: 4, background: i === 0 ? C.live : 'rgba(243,241,234,0.25)'}}/>)}
        <div style={{marginLeft: 14, fontFamily: TEXT, fontSize: 28, fontWeight: 500, color: MUTED}}>1 of 4</div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- the composition ----------

const SCENE_LIST: Scene[] = [
  {name: 'Hook', from: S.hook[0], to: S.hook[1], dark: true, draw: f => <Hook frame={f}/>, whipIn: false},
  {name: 'Find', from: S.find[0], to: S.find[1], dark: true, draw: f => <Find frame={f}/>,
    blur: f => (T.PINS_AT.some(t => f >= t && f < t + 8) ? 4 : 1)},
  {name: 'Join', from: S.join[0], to: S.join[1], dark: true, draw: f => <Join frame={f}/>},
  {name: 'Play', from: S.play[0], to: S.play[1], dark: true, draw: f => <Play frame={f}/>},
  {name: 'Final', from: S.final[0], to: S.final[1], dark: true, draw: f => <Final frame={f}/>},
  {name: 'Share', from: S.share[0], to: S.share[1], dark: true, draw: f => <Share frame={f}/>},
  {name: 'End', from: S.end[0], to: S.end[1], dark: true, draw: f => <EndCard frame={f}/>, whipOut: false},
];

export const MIX = 'explainers/01/mix.wav';

function Overlay({frame}: {frame: number}) {
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <Lens frame={frame} flares={[S.final[0], S.end[0]]} strength={frame >= S.end[0] ? 0.6 : 1}/>
      <Grain frame={frame}/>
    </AbsoluteFill>
  );
}

export function Video({grain = true}: {grain?: boolean}) {
  useThemeFonts(THEME);
  const files = new Set(getStaticFiles().map(f => f.name));
  return (
    <AbsoluteFill style={{background: C.black}}>
      <style>{'*{transition:none!important;animation:none!important}'}</style>
      <Scenes theme={THEME} scenes={SCENE_LIST}/>
      {grain && <OverlayAtFrame/>}
      {files.has(MIX) && <Audio name="Mix" src={staticFile(MIX)}/>}
    </AbsoluteFill>
  );
}

function OverlayAtFrame() {
  return <Overlay frame={useCurrentFrame()}/>;
}

export const COMPOSITION = {id: 'explainer-01-game-tonight', component: Video, durationInFrames: T.FRAMES, fps: T.FPS, width: W, height: H, defaultProps: {grain: true}};
