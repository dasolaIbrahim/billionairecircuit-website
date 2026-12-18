import type React from 'react';
import type {ReactNode} from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {useThemeFonts} from '../kit/fonts';
import {LINEAR, Push, ramp} from '../kit/motion';
import {type Scene, Scenes} from '../kit/shot';
import {type Cue, Soundtrack} from '../kit/soundtrack';
import {Badge, C, data, type Paint, Placed, GlyphPaths, springPos, type Status} from '../arena/parts';
import {MapLayer} from '../explainer/builds';
import type {Direction} from '../explainer/directions';
import {CAP_Y, CornerBadge, glide, Lines, M, settle, SportPin, sportLight, TEXT, THEME, Tile, WIDE} from '../explainer/video';
import {CARDS_AT, END, FRAMES, FRIENDS_AT, GOAL_AT, INFO_AT, NOTIFY_AT, PHONE_AT, PICK_AT, PINS_AT, SCENES, SHEET_AT, TAP_AT, TOAST_AT} from './timing';

// The ARENA product reel, 1080x1920: you want a game tonight (hook), find a court on the map (find), see who's
// playing (who), book a slot (book), play (play), share the result (share), and the end card. One story; each
// direction brands it as if it were already ARENA's logo: app icon, in-app header, notification, map pins, badges.
// Safe zone for Reels and TikTok: titles from y 304, nothing that matters below y 1540 or within 60 px of the sides.

const T = THEME;
const W = 1080, H = 1920, CX = 540;
const HEAD = 84; // headline size
const UI = {white: '#FFFFFF', gray: '#5C625E', hair: 'rgba(10,11,10,0.08)', shadow: '0 12px 32px rgba(10,11,10,0.12)', shadowSm: '0 4px 12px rgba(10,11,10,0.08)'};
const rise = (frame: number, t: number, px = 24): React.CSSProperties => ({
  opacity: ramp(frame, [t, t + 6], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [t, t + 16], [0, 1], settle)) * px}px)`,
});
const pop = (frame: number, t: number): React.CSSProperties => {
  const s = springPos(frame - t, {freq: 2.4, damping: 0.62, fps: 30});
  return {opacity: ramp(frame, [t, t + 5], [0, 1], LINEAR), transform: `scale(${frame < t ? 0.92 : 0.92 + 0.08 * s})`};
};

// ---------- brand pieces ----------

/** The direction's colours for its lockup on a dark ground and on a light one. */
function brand(dir: Direction, dark: boolean): {word: Paint; mark: Paint} {
  if (dir.pixel) return dark
    ? {word: {ground: C.black, ink: C.chalk, live: C.pixel}, mark: {ground: C.black, ink: C.pixel, live: C.pixel}}
    : {word: {ground: C.chalk, ink: C.black, live: C.black}, mark: {ground: C.chalk, ink: C.black, live: C.black}};
  const p: Paint = dark ? {ground: C.night, ink: C.chalk, live: C.live, dot: C.live} : {ground: C.chalk, ink: C.black, live: C.live, dot: C.pitch};
  return {word: p, mark: p};
}

/** The full lockup at a height, left-aligned at (x, y), or centred on x when `center` is set. */
function Lockup({dir, dark, x, y, h, maxW = 900, center = false}: {dir: Direction; dark: boolean; x: number; y: number; h: number; maxW?: number; center?: boolean}) {
  const L = data(dir.id).lockup, vb = L.viewBox;
  const k = Math.min(h / vb[3], maxW / vb[2]);
  const w = vb[2] * k;
  const p = brand(dir, dark);
  return (
    <Placed vb={vb} k={k} left={center ? x - w / 2 : x} top={y}>
      {L.glyphs.map((g, i) => <GlyphPaths key={i} g={g} paint={i === 0 ? p.mark : p.word}/>)}
    </Placed>
  );
}

/** The app icon: the direction's own tile. */
const Icon = ({dir, size, pose}: {dir: Direction; size: number; pose?: Status}) => <Tile id={dir.id} size={size} paint={dir.icon} pose={dir.pixel ? pose ?? 'available' : undefined}/>;

/** A map marker: the mark on a chalk tile with its status badge on the top-right corner. The pixel direction shows
 * status with the pin's face; Live Pin uses its sport pins, with the badge where the live light sits. */
function Marker({dir, status, size, ring, sport = 'football', onLight = false}: {dir: Direction; status: Status; size: number; ring: string; sport?: string; onLight?: boolean}) {
  const b = size * 0.4, d = b * 1.28;
  if (dir.sportPins && onLight) return (
    // On a light card the chalk pin sits on the direction's own tile, like its app icon.
    <div style={{position: 'relative', width: size, height: size, borderRadius: size * 0.225, background: dir.icon.ground}}>
      <div style={{position: 'absolute', left: size * 0.18, top: size * 0.14}}><SportPin sport={sport} size={size * 0.64}/></div>
      <CornerBadge status={status} size={b} ring={ring} style={{right: -d / 2 + size * 0.06, top: -d / 2 + size * 0.06}}/>
    </div>
  );
  if (dir.sportPins) {
    const [lx, ly] = sportLight(size);
    return <div style={{position: 'relative', width: size}}><SportPin sport={sport} size={size}/><CornerBadge status={status} size={b} ring={ring} style={{left: lx - d / 2, top: ly - d / 2}}/></div>;
  }
  if (dir.pixel) return <Tile id={dir.id} size={size} paint={dir.icon} pose={status}/>;
  return (
    <div style={{position: 'relative', width: size, height: size, borderRadius: size * 0.225, boxShadow: UI.shadowSm}}>
      <Tile id={dir.id} size={size} paint={{ground: C.chalk, ink: C.black, live: C.live, dot: C.pitch}}/>
      <CornerBadge status={status} size={b} ring={ring} style={{right: -d / 2 + size * 0.06, top: -d / 2 + size * 0.06}}/>
    </div>
  );
}

const LABEL: Record<Status, string> = {live: 'Live', available: 'Available', booked: 'Booked', full: 'Full', ask: 'Ask', closed: 'Closed'};

/** A status pill: the badge and its word, with an optional detail after it. */
function Pill({status, detail, dark = false, size = 28}: {status: Status; detail?: string; dark?: boolean; size?: number}) {
  return (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.4, height: size * 1.9, padding: `0 ${size * 0.7}px 0 ${size * 0.35}px`, borderRadius: 999,
      background: dark ? 'rgba(243,241,234,0.12)' : UI.white, boxShadow: dark ? 'none' : UI.shadowSm, fontFamily: TEXT, fontSize: size, fontWeight: 600,
      color: dark ? C.chalk : C.black, whiteSpace: 'nowrap', flex: 'none'}}>
      <Badge status={status} size={size * 1.25}/>
      <span>{LABEL[status]}{detail && <span style={{fontWeight: 500, opacity: 0.6}}> · {detail}</span>}</span>
    </div>
  );
}

const PEOPLE = [['TO', C.mint, C.black], ['CH', C.pitch, C.chalk], ['AD', C.night, C.chalk], ['KE', C.live, C.black], ['FE', C.black, C.chalk], ['BA', C.mint, C.black]] as const;
function Avatar({i, size, ring}: {i: number; size: number; ring: string}) {
  const [t, bg, fg] = PEOPLE[i % PEOPLE.length];
  return (
    <div style={{width: size, height: size, borderRadius: '50%', background: bg, color: fg, border: `${Math.max(3, size * 0.06)}px solid ${ring}`, boxSizing: 'border-box',
      display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: TEXT, fontWeight: 600, fontSize: size * 0.34, flex: 'none'}}>{t}</div>
  );
}
function Avatars({n, size, ring, more}: {n: number; size: number; ring: string; more?: string}) {
  return (
    <div style={{display: 'flex', alignItems: 'center'}}>
      {Array.from({length: n}, (_, i) => <div key={i} style={{marginLeft: i ? -size * 0.28 : 0}}><Avatar i={i} size={size} ring={ring}/></div>)}
      {more && <div style={{marginLeft: 16, fontFamily: TEXT, fontSize: size * 0.4, fontWeight: 600, color: UI.gray}}>{more}</div>}
    </div>
  );
}

// ---------- the phone ----------

const PW = 760, PH = 1644, BZ = 18, SW = PW - 2 * BZ;
/** A phone, its screen drawn by `children` at 724 wide. It sits at (x, y) and runs off the bottom of the frame. */
function Phone({x, y, children, screen = C.chalk}: {x: number; y: number; children: ReactNode; screen?: string}) {
  return (
    <div style={{position: 'absolute', left: x, top: y, width: PW, height: PH, borderRadius: 116, background: '#111312', boxShadow: '0 24px 64px rgba(10,11,10,0.28)'}}>
      <div style={{position: 'absolute', left: BZ, top: BZ, width: SW, height: PH - 2 * BZ, borderRadius: 98, overflow: 'hidden', background: screen}}>
        {children}
        <div style={{position: 'absolute', left: SW / 2 - 100, top: 20, width: 200, height: 58, borderRadius: 29, background: '#000'}}/>
      </div>
    </div>
  );
}
function StatusBar({dark}: {dark: boolean}) {
  return <div style={{position: 'absolute', left: 64, top: 30, fontFamily: TEXT, fontWeight: 600, fontSize: 30, color: dark ? C.chalk : C.black}}>7:02</div>;
}
/** The app's header bar: the lockup on the direction's ground, and where you are. */
function AppHeader({dir}: {dir: Direction}) {
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: SW, height: 212, background: dir.icon.ground}}>
      <StatusBar dark/>
      <Lockup dir={dir} dark x={48} y={118} h={56} maxW={330}/>
      <div style={{position: 'absolute', right: 40, top: 118, height: 56, padding: '0 24px', borderRadius: 999, background: 'rgba(243,241,234,0.12)', color: C.chalk,
        fontFamily: TEXT, fontWeight: 600, fontSize: 26, display: 'flex', alignItems: 'center'}}>Yaba, Lagos</div>
    </div>
  );
}

// ---------- 1 · hook ----------

function Hook({frame, dir}: {frame: number; dir: Direction}) {
  const n = ramp(frame, [NOTIFY_AT, NOTIFY_AT + 18], [0, 1], settle);
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Push scale={ramp(frame, [-10, SCENES.hook[1] + 6], [1.0, 1.12], LINEAR)} max={1.12} origin={[W * 0.4, H * 0.6]} style={{left: 0, top: 0}}>
        <div style={{position: 'relative', width: W, height: H}}>
          <Img src={staticFile('arena/court-dusk.jpg')} style={{position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover', objectPosition: '24% 50%', filter: 'grayscale(1) contrast(1.1)'}}/>
          <div style={{position: 'absolute', inset: 0, background: C.pitch, mixBlendMode: 'multiply'}}/>
          <div style={{position: 'absolute', inset: 0, background: C.night, opacity: 0.35}}/>
        </div>
      </Push>
      <Lines lines={['Game', 'tonight?']} from={2} to={SCENES.hook[1] - 6} frame={frame} color={C.chalk} size={128}/>
      <div style={{position: 'absolute', left: M, top: CAP_Y + 300, fontFamily: TEXT, fontSize: 40, color: C.chalk, ...rise(frame, 14)}}>There's one near you in Lagos</div>
      <div style={{position: 'absolute', left: M, width: W - 2 * M, top: 1180, opacity: ramp(frame, [NOTIFY_AT, NOTIFY_AT + 6], [0, 1], LINEAR), transform: `translateY(${(1 - n) * 80}px)`,
        background: 'rgba(243,241,234,0.94)', borderRadius: 48, padding: 32, boxSizing: 'border-box', display: 'flex', gap: 28, alignItems: 'center', boxShadow: UI.shadow}}>
        <Icon dir={dir} size={112} pose="live"/>
        <div style={{flex: 1, fontFamily: TEXT}}>
          <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 28, color: UI.gray}}><span style={{fontWeight: 600, color: C.black}}>ARENA</span><span>now</span></div>
          <div style={{fontWeight: 600, fontSize: 38, color: C.black, marginTop: 4}}>Yaba Court is live</div>
          <div style={{fontSize: 32, color: UI.gray, marginTop: 4}}>8 playing. 2 slots left at 7 pm</div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- 2 · find a court ----------

const PINS: {x: number; y: number; st: Status; sport: string}[] = [
  {x: 200, y: 420, st: 'live', sport: 'football'}, {x: 520, y: 340, st: 'available', sport: 'basketball'}, {x: 420, y: 600, st: 'full', sport: 'tennis'},
  {x: 600, y: 780, st: 'ask', sport: 'padel'}, {x: 160, y: 760, st: 'closed', sport: 'volleyball'},
];

function Find({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.find;
  const up = springPos(frame - PHONE_AT, {freq: 1.6, damping: 0.8, fps: 30});
  const py = 520 + (1 - up) * 900;
  const sheet = ramp(frame, [SHEET_AT, SHEET_AT + 18], [0, 1], settle);
  const focus = ramp(frame, [SHEET_AT - 6, SHEET_AT + 14], [0, 1], settle);
  return (
    <AbsoluteFill style={{background: C.mint}}>
      <Lines lines={['Find a court', 'near you']} from={a + 3} to={z - 6} frame={frame} color={C.black} size={HEAD}/>
      <Push scale={ramp(frame, [a - 6, z], [1.0, 1.06], LINEAR)} max={1.06} origin={[CX, 1100]} style={{left: 0, top: 0}}>
      <div style={{position: 'relative', width: W, height: H}}>
      <Phone x={CX - PW / 2} y={py} screen={C.night}>
        <MapLayer frame={frame} zoom={ramp(frame, [a, z], [0.62, 0.74], LINEAR)} ox={SW / 2} oy={560} opacity={1} live={C.live}/>
        {PINS.map((p, i) => {
          const t = PINS_AT + i * 5;
          const y = (1 - ramp(frame, [t, t + 14], [0, 1], settle)) * -60;
          const sel = i === 0 ? focus : 0;
          return (
            <div key={i} style={{position: 'absolute', left: p.x - 60, top: p.y - 60 + y, opacity: ramp(frame, [t, t + 5], [0, 1], LINEAR) * (1 - 0.5 * focus * (i === 0 ? 0 : 1)),
              transform: `scale(${1 + 0.2 * sel})`, transformOrigin: '50% 50%'}}>
              <Marker dir={dir} status={p.st} size={120} ring={C.night} sport={p.sport}/>
            </div>
          );
        })}
        <AppHeader dir={dir}/>
        <div style={{position: 'absolute', left: 24, width: SW - 48, top: 760 + (1 - sheet) * 400, background: UI.white, borderRadius: 48, padding: 32, boxSizing: 'border-box', boxShadow: UI.shadow}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 24}}>
            <div style={{width: 96, height: 96, borderRadius: 24, overflow: 'hidden', flex: 'none'}}><Img src={staticFile('arena/photos/court-day.jpg')} style={{width: 96, height: 96, objectFit: 'cover'}}/></div>
            <div style={{flex: 1, fontFamily: TEXT}}>
              <div style={{fontWeight: 600, fontSize: 36, color: C.black}}>Yaba Court</div>
              <div style={{fontSize: 26, color: UI.gray, marginTop: 4}}>1.2 km · 5-a-side · till 11 pm</div>
            </div>
          </div>
          <div style={{display: 'flex', gap: 16, marginTop: 24}}><Pill status="live" detail="8 playing" size={26}/><Pill status="available" detail="7 pm" size={26}/></div>
        </div>
      </Phone>
      </div>
      </Push>
    </AbsoluteFill>
  );
}

// ---------- 3 · see who's playing ----------

const COURTS: {name: string; where: string; st: Status; detail: string}[] = [
  {name: 'Surulere Arena', where: '3.4 km', st: 'available', detail: '8 pm'},
  {name: 'Lekki Five', where: '9.1 km', st: 'full', detail: 'tonight'},
  {name: 'Ikoyi Club', where: '6.0 km', st: 'ask', detail: 'members'},
  {name: 'Ajah Turf', where: '14 km', st: 'closed', detail: 'till Fri'},
];

function Who({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.who;
  const card: React.CSSProperties = {position: 'absolute', borderRadius: 48, boxSizing: 'border-box', overflow: 'hidden'};
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Lines lines={["See who's", 'playing']} from={a + 3} to={z - 6} frame={frame} color={C.chalk} size={HEAD}/>
      <Push scale={ramp(frame, [a - 6, z], [1.0, 1.06], LINEAR)} max={1.06} origin={[CX, 1020]} style={{left: 0, top: 0}}>
      <div style={{position: 'relative', width: W, height: H}}>
        {/* Yaba Court, live: who's there. */}
        <div style={{...card, left: M, top: 520, width: W - 2 * M, height: 300, background: C.chalk, padding: 40, ...pop(frame, CARDS_AT)}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 24}}>
            <Marker dir={dir} status="live" size={88} ring={C.chalk} onLight/>
            <div style={{flex: 1, fontFamily: TEXT}}>
              <div style={{fontWeight: 600, fontSize: 38, color: C.black}}>Yaba Court</div>
              <div style={{fontSize: 28, color: UI.gray, marginTop: 4}}>5-a-side · 1.2 km</div>
            </div>
            <Pill status="live" size={28}/>
          </div>
          <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 40}}>
            <Avatars n={5} size={80} ring={C.chalk} more="+3"/>
            <div style={{fontFamily: TEXT, fontSize: 28, color: C.black, fontWeight: 600}}>2 slots left</div>
          </div>
        </div>
        {/* Two small cards: how many games are on, and the floodlights. */}
        <div style={{...card, left: M, top: 844, width: 456, height: 288, background: C.live, padding: 40, ...pop(frame, CARDS_AT + 8)}}>
          <div style={{...WIDE, fontSize: 120, lineHeight: 1, color: C.black, fontVariantNumeric: 'tabular-nums'}}>{Math.round(ramp(frame, [CARDS_AT + 8, CARDS_AT + 40], [3, 14], glide))}</div>
          <div style={{fontFamily: TEXT, fontSize: 30, color: C.black, marginTop: 20, lineHeight: 1.3}}>games on near you right now</div>
        </div>
        <div style={{...card, left: M + 480, top: 844, width: W - 2 * M - 480, height: 288, ...pop(frame, CARDS_AT + 12)}}>
          <Img src={staticFile('arena/court-dusk.jpg')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: '30% 60%'}}/>
          <div style={{position: 'absolute', left: 24, bottom: 24}}><Pill status="available" detail="Yaba" size={24}/></div>
        </div>
        {/* The rest of Lagos tonight. */}
        <div style={{...card, left: M, top: 1156, width: W - 2 * M, height: 372, background: C.chalk, padding: '16px 40px', ...pop(frame, CARDS_AT + 18)}}>
          {COURTS.map((c, i) => (
            <div key={i} style={{display: 'flex', alignItems: 'center', height: 85, borderTop: i ? `1px solid ${UI.hair}` : 'none', ...rise(frame, CARDS_AT + 22 + i * 4, 12)}}>
              <div style={{flex: 1, fontFamily: TEXT}}>
                <span style={{fontWeight: 600, fontSize: 32, color: C.black}}>{c.name}</span>
                <span style={{fontSize: 28, color: UI.gray}}>  {c.where}</span>
              </div>
              <Pill status={c.st} detail={c.detail} size={24}/>
            </div>
          ))}
        </div>
      </div>
      </Push>
    </AbsoluteFill>
  );
}

// ---------- 4 · book a slot ----------

const SLOTS: {t: string; st: Status}[] = [{t: '6 pm', st: 'full'}, {t: '7 pm', st: 'available'}, {t: '8 pm', st: 'available'}, {t: '9 pm', st: 'ask'}];

function Book({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.book;
  const up = springPos(frame - a, {freq: 1.8, damping: 0.8, fps: 30});
  const py = 520 + (1 - up) * 500;
  const picked = ramp(frame, [PICK_AT, PICK_AT + 8], [0, 1], settle);
  const done = ramp(frame, [TAP_AT + 2, TAP_AT + 10], [0, 1], LINEAR);
  const press = frame >= TAP_AT && frame < TAP_AT + 10 ? Math.sin(((frame - TAP_AT) / 10) * Math.PI) : 0;
  const toast = ramp(frame, [TOAST_AT, TOAST_AT + 16], [0, 1], settle);
  // The finger: in to 7 pm, then down to the button.
  const fp = ramp(frame, [PICK_AT - 16, PICK_AT], [0, 1], glide), fq = ramp(frame, [PICK_AT + 12, TAP_AT], [0, 1], glide);
  const fx = 900 + (460 - 900) * fp + (CX - 460) * fq, fy = 1500 + (1180 - 1500) * fp + (1400 - 1180) * fq;
  const camB = ramp(frame, [a - 6, z], [1.0, 1.06], LINEAR);
  const fingerO = ramp(frame, [PICK_AT - 16, PICK_AT - 10], [0, 1], LINEAR) * (1 - ramp(frame, [TAP_AT + 14, TAP_AT + 22], [0, 1], LINEAR));
  const tap = (t: number) => frame >= t && frame < t + 18 ? <div style={{position: 'absolute', left: -40, top: -40, width: 80, height: 80, borderRadius: '50%', border: `4px solid ${C.chalk}`,
    opacity: 1 - (frame - t) / 18, transform: `scale(${1 + (frame - t) / 12})`}}/> : null;
  return (
    <AbsoluteFill style={{background: C.mint}}>
      <Lines lines={['Book your', 'slot']} from={a + 3} to={z - 6} frame={frame} color={C.black} size={HEAD}/>
      <Push scale={ramp(frame, [a - 6, z], [1.0, 1.06], LINEAR)} max={1.06} origin={[CX, 1100]} style={{left: 0, top: 0}}>
      <div style={{position: 'relative', width: W, height: H}}>
      <Phone x={CX - PW / 2} y={py}>
        <Img src={staticFile('arena/photos/court-day.jpg')} style={{position: 'absolute', left: 0, top: 0, width: SW, height: 420, objectFit: 'cover', objectPosition: '50% 70%'}}/>
        <StatusBar dark/>
        <div style={{position: 'absolute', left: 0, top: 360, width: SW, height: 1300, background: C.chalk, borderRadius: '48px 48px 0 0', padding: 48, boxSizing: 'border-box', fontFamily: TEXT}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 20}}>
            <Icon dir={dir} size={72} pose="live"/>
            <div style={{flex: 1}}>
              <div style={{fontWeight: 600, fontSize: 40, color: C.black}}>Yaba Court</div>
              <div style={{fontSize: 26, color: UI.gray, marginTop: 2}}>5-a-side · floodlit · 1.2 km</div>
            </div>
          </div>
          <div style={{fontWeight: 600, fontSize: 28, color: C.black, marginTop: 40}}>Tonight</div>
          <div style={{display: 'flex', gap: 16, marginTop: 20}}>
            {SLOTS.map((s, i) => {
              const on = i === 1 ? picked : 0;
              return (
                <div key={i} style={{flex: 1, height: 120, borderRadius: 28, background: on > 0 ? `color-mix(in srgb, ${C.black} ${on * 100}%, ${UI.white})` : UI.white, boxShadow: UI.shadowSm, position: 'relative',
                  display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 10, transform: `scale(${1 - 0.04 * Math.sin(on * Math.PI)})`}}>
                  <div style={{fontWeight: 600, fontSize: 30, color: on > 0 ? `color-mix(in srgb, ${C.chalk} ${on * 100}%, ${C.black})` : s.st === 'full' ? UI.gray : C.black}}>{s.t}</div>
                  <div style={{position: 'relative', width: 30, height: 30}}>
                    <Badge status={s.st} size={30} style={{position: 'absolute', opacity: i === 1 ? 1 - done : 1}}/>
                    {i === 1 && <Badge status="booked" size={30} style={{position: 'absolute', opacity: done}}/>}
                  </div>
                </div>
              );
            })}
          </div>
          <div style={{display: 'flex', alignItems: 'center', gap: 16, marginTop: 32}}>
            <Avatars n={4} size={56} ring={C.chalk}/>
            <div style={{fontSize: 26, color: UI.gray}}>8 going · 2 slots left at 7 pm</div>
          </div>
        </div>
        {/* The button: Book, then Booked. */}
        <div style={{position: 'absolute', left: 48, width: SW - 96, top: 808, height: 112, borderRadius: 999, background: C.live, overflow: 'hidden',
          transform: `scale(${1 - 0.03 * press})`, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, fontFamily: TEXT, fontWeight: 600, fontSize: 34}}>
          <div style={{position: 'absolute', inset: 0, background: C.black, opacity: done}}/>
          <span style={{position: 'absolute', color: C.black, opacity: 1 - done}}>Book 7 pm · ₦3,000</span>
          <span style={{position: 'absolute', color: C.chalk, opacity: done, display: 'flex', alignItems: 'center', gap: 16}}><Badge status="booked" size={44}/>Booked for 7 pm</span>
        </div>
        {/* The toast. */}
        <div style={{position: 'absolute', left: 32, width: SW - 64, top: 100 + (1 - toast) * -220, background: 'rgba(255,255,255,0.96)', borderRadius: 40, padding: '24px 28px',
          boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: 20, boxShadow: UI.shadow, fontFamily: TEXT}}>
          <Badge status="booked" size={56}/>
          <div><div style={{fontWeight: 600, fontSize: 30, color: C.black}}>You're in</div><div style={{fontSize: 26, color: UI.gray}}>Yaba Court, tonight at 7 pm</div></div>
        </div>
      </Phone>
      </div>
      </Push>
      <div style={{position: 'absolute', left: CX + (fx - CX) * camB, top: 1100 + (fy - 1100) * camB, opacity: fingerO}}>
        <div style={{position: 'absolute', left: -32, top: -32, width: 64, height: 64, borderRadius: '50%', background: 'rgba(243,241,234,0.85)', boxShadow: UI.shadowSm,
          transform: `scale(${1 - 0.15 * (frame >= PICK_AT && frame < PICK_AT + 8 ? Math.sin(((frame - PICK_AT) / 8) * Math.PI) : press)})`}}/>
        {tap(PICK_AT)}{tap(TAP_AT)}
      </div>
    </AbsoluteFill>
  );
}

// ---------- 5 · play ----------

function Play({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.play;
  const kb = ramp(frame, [a - 6, z], [1.0, 1.12], LINEAR);
  const goal = ramp(frame, [GOAL_AT, GOAL_AT + 10], [0, 1], settle);
  return (
    <AbsoluteFill style={{background: C.night}}>
      <Lines lines={['Then go', 'play']} from={a + 3} to={z - 6} frame={frame} color={C.chalk} size={HEAD}/>
      <Push scale={ramp(frame, [a - 6, z], [1.0, 1.05], LINEAR)} max={1.05} origin={[CX, 1030]} style={{left: 0, top: 0}}>
      <div style={{position: 'relative', width: W, height: H}}>
      <div style={{position: 'absolute', left: M + 24, top: 520 + 24, width: W - 2 * M - 48, height: 972, borderRadius: 64, overflow: 'hidden', ...pop(frame, a)}}>
        <Img src={staticFile('arena/photos/court-day.jpg')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: '62% 50%',
          transform: `scale(${kb})`, transformOrigin: '62% 60%'}}/>
        <div style={{position: 'absolute', left: 32, top: 32, ...rise(frame, a + 10, 16)}}><Pill status="live" detail="10 playing" size={30}/></div>
        <div style={{position: 'absolute', left: 32, right: 32, bottom: 32, height: 220, borderRadius: 40, background: 'rgba(243,241,234,0.96)', padding: '0 40px', boxSizing: 'border-box',
          display: 'flex', alignItems: 'center', gap: 32, boxShadow: UI.shadow, ...rise(frame, a + 18, 32)}}>
          <Icon dir={dir} size={104} pose="live"/>
          <div style={{flex: 1, fontFamily: TEXT}}>
            <div style={{fontWeight: 600, fontSize: 32, color: C.black}}>Bibs v Skins</div>
            <div style={{fontSize: 26, color: UI.gray, marginTop: 4}}>Yaba Court · 38 min</div>
          </div>
          <div style={{...WIDE, fontSize: 88, color: C.black, display: 'flex', fontVariantNumeric: 'tabular-nums'}}>
            <span style={{display: 'inline-block', position: 'relative', width: '0.9em', height: '1.1em', overflow: 'hidden'}}>
              <span style={{position: 'absolute', right: 0, transform: `translateY(${-goal * 100}%)`, opacity: 1 - goal}}>3</span>
              <span style={{position: 'absolute', right: 0, transform: `translateY(${(1 - goal) * 100}%)`, opacity: goal}}>4</span>
            </span>
            <span style={{margin: '0 0.2em'}}>–</span><span>3</span>
          </div>
        </div>
      </div>
      </div>
      </Push>
    </AbsoluteFill>
  );
}

// ---------- 6 · share ----------

const AROUND: [number, number, number][] = [[176, 640, 112], [904, 720, 96], [160, 1180, 88], [912, 1250, 112]];

function Share({frame, dir}: {frame: number; dir: Direction}) {
  const [a, z] = SCENES.share;
  const dark = dir.icon.ground;
  return (
    <AbsoluteFill style={{background: C.mint}}>
      <Lines lines={['Share the', 'game']} from={a + 3} to={z - 6} frame={frame} color={C.black} size={HEAD}/>
      <Push scale={ramp(frame, [a - 6, z], [1.0, 1.08], LINEAR)} max={1.08} origin={[CX, 970]} style={{left: 0, top: 0}}>
      <div style={{position: 'relative', width: W, height: H}}>
      <div style={{position: 'absolute', left: CX - 330, top: 560, width: 660, height: 820, borderRadius: 56, background: dark, overflow: 'hidden', boxShadow: '0 24px 64px rgba(10,11,10,0.24)',
        ...pop(frame, a + 2)}}>
        <Lockup dir={dir} dark x={56} y={56} h={52} maxW={300}/>
        <div style={{position: 'absolute', left: 56, top: 200, fontFamily: TEXT, fontSize: 32, color: C.chalk, opacity: 0.7}}>Full time</div>
        <div style={{position: 'absolute', left: 56, top: 244, ...WIDE, fontSize: 200, lineHeight: 1, color: C.chalk}}>4–3</div>
        <div style={{position: 'absolute', left: 56, top: 480, fontFamily: TEXT, fontWeight: 600, fontSize: 40, color: C.chalk}}>Bibs win at Yaba Court</div>
        <div style={{position: 'absolute', left: 56, top: 536, fontFamily: TEXT, fontSize: 30, color: C.chalk, opacity: 0.7}}>Tuesday, 7 pm · 10 played</div>
        <div style={{position: 'absolute', left: 56, bottom: 56}}><Avatars n={6} size={72} ring={dark}/></div>
      </div>
      {AROUND.map(([x, y, s], i) => (
        <div key={i} style={{position: 'absolute', left: x - s / 2, top: y - s / 2 + (1 - ramp(frame, [FRIENDS_AT + i * 5, FRIENDS_AT + i * 5 + 16], [0, 1], settle)) * 40,
          opacity: ramp(frame, [FRIENDS_AT + i * 5, FRIENDS_AT + i * 5 + 6], [0, 1], LINEAR)}}>
          <Avatar i={i + 1} size={s} ring={C.mint}/>
        </div>
      ))}
      </div>
      </Push>
      <div style={{position: 'absolute', left: 0, width: W, top: 1408, display: 'flex', justifyContent: 'center', gap: 16, ...rise(frame, FRIENDS_AT + 10)}}>
        <div style={{height: 96, padding: '0 48px', borderRadius: 999, background: C.black, color: C.chalk, fontFamily: TEXT, fontWeight: 600, fontSize: 32, display: 'flex', alignItems: 'center'}}>Invite friends</div>
        <div style={{height: 96, padding: '0 48px', borderRadius: 999, background: UI.white, color: C.black, fontFamily: TEXT, fontWeight: 600, fontSize: 32, display: 'flex', alignItems: 'center', boxShadow: UI.shadowSm}}>Share</div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- 7 · end card ----------

function EndCard({frame, dir}: {frame: number; dir: Direction}) {
  const dark = dir.end.ground === C.black;
  const ground = dark ? C.black : C.chalk, ink = dark ? C.chalk : C.black, muted = dark ? T.color.dark.muted : T.color.muted;
  const L = data(dir.id).lockup;
  const cam = ramp(frame, [END - 6, FRAMES], [1.0, 1.08], LINEAR);
  return (
    <AbsoluteFill style={{background: ground}}>
      <Push scale={cam} max={1.08} origin={[CX, 760]} style={{left: 0, top: 0}}>
        <div style={{position: 'relative', width: W, height: H}}>
          <div style={{position: 'absolute', left: 0, top: 0, ...rise(frame, END, 30)}}>
            <Lockup dir={dir} dark={dark} x={CX} y={640} h={Math.min(240, 760 * L.viewBox[3] / L.viewBox[2])} maxW={760} center/>
          </div>
          <div style={{position: 'absolute', left: 0, width: W, top: 980, textAlign: 'center', fontFamily: TEXT, fontSize: 44, color: ink, ...rise(frame, INFO_AT)}}>Find a game near you</div>
          <div style={{position: 'absolute', left: 0, width: W, top: 1080, display: 'flex', justifyContent: 'center', gap: 16, ...rise(frame, INFO_AT + 6)}}>
            <div style={{height: 96, padding: '0 44px', borderRadius: 999, background: ink, color: ground, fontFamily: TEXT, fontWeight: 600, fontSize: 32, display: 'flex', alignItems: 'center'}}>Get the app</div>
            <div style={{height: 96, padding: '0 44px', borderRadius: 999, border: `2px solid ${dark ? 'rgba(243,241,234,0.3)' : 'rgba(10,11,10,0.2)'}`, color: ink, fontFamily: TEXT, fontWeight: 600, fontSize: 32,
              display: 'flex', alignItems: 'center', boxSizing: 'border-box'}}>Launching in Lagos</div>
          </div>
          <div style={{position: 'absolute', left: 0, width: W, top: 1400, textAlign: 'center', fontFamily: TEXT, fontSize: 28, color: muted, ...rise(frame, INFO_AT + 14)}}>
            Direction {dir.n}: {dir.name} · Designed by Prodoktiv
          </div>
        </div>
      </Push>
    </AbsoluteFill>
  );
}

// ---------- the composition ----------

export function makeProduct(dir: Direction, sfx: Cue[]) {
  const scenes: Scene[] = [
    {name: 'Hook', from: SCENES.hook[0], to: SCENES.hook[1], dark: true, draw: f => <Hook frame={f} dir={dir}/>, whipIn: false},
    {name: 'Find', from: SCENES.find[0], to: SCENES.find[1], draw: f => <Find frame={f} dir={dir}/>},
    {name: 'Who', from: SCENES.who[0], to: SCENES.who[1], dark: true, draw: f => <Who frame={f} dir={dir}/>},
    {name: 'Book', from: SCENES.book[0], to: SCENES.book[1], draw: f => <Book frame={f} dir={dir}/>},
    {name: 'Play', from: SCENES.play[0], to: SCENES.play[1], dark: true, draw: f => <Play frame={f} dir={dir}/>},
    {name: 'Share', from: SCENES.share[0], to: SCENES.share[1], draw: f => <Share frame={f} dir={dir}/>},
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
