import type React from 'react';
import type {ReactNode} from 'react';
import {AbsoluteFill, Audio, getStaticFiles, staticFile, useCurrentFrame} from 'remotion';
import {useThemeFonts} from '../../kit/fonts';
import {bezier, LINEAR, ramp, Sampled, scramble} from '../../kit/motion';
import {minJerk} from '../../kit/pointer';
import {Badge, springPos, type Status} from '../../arena/parts';
import {nr, THEME, TEXT, WIDE} from './type';
import {PhotoFrame, PHOTOS} from '../../product/photos';
import {AppIcon, K, Lockup} from './brand';
import {
  b, FIELD, FRAMES, HOOK_DOTS, HOOK_WORDS, INFO_AT, NOTIFY_AT, PAY_CAPTION, PHONE_PEEK, PLAYERS_AT, ROW_PUSH, ROWS_AT,
  SCENES, SCROLL_AT, SPLIT_AT, TAP1, TAP2, TAP3, TEAM_AT,
} from './timing';

// ARENA explainer 02, BOOK A COURT. A product demo on flat colour fields: one phone, large and centred, while the
// field behind it cuts between Signal and Black on the beat. Every tap flips the field. The story: pick football,
// see what's free in Yaba, take 7 pm at Yaba Five, split the court ten ways (₦3,000 each), pay, booked; an hour
// before kickoff the reminder comes in; the end card.
// 1080x1920, 30 fps. Safe zone for Reels and TikTok: everything that matters between y 260 and y 1540, 60 px in from
// the sides. Every value is a pure function of the frame (timing.ts holds the clock).

const W = 1080, H = 1920;
const M = 72;
const settle = bezier(THEME.motion.ease.settle), glide = bezier(THEME.motion.ease.glide), exitE = bezier(THEME.motion.ease.exit);
const resolveE = bezier(THEME.motion.ease.resolve);

type SceneKey = keyof typeof SCENES;
const ORDER: SceneKey[] = ['hook', 'sport', 'list', 'court', 'booked', 'remind', 'end'];
const sceneAt = (f: number): SceneKey => ORDER.find(k => f >= SCENES[k][0] && f < SCENES[k][1]) ?? 'end';
const onSignal = (f: number) => FIELD[sceneAt(f)] === K.signal;

const rise = (f: number, t: number, px = 28): React.CSSProperties => ({
  opacity: ramp(f, [t, t + 5], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(f, [t, t + 14], [0, 1], settle)) * px}px)`,
});
const pop = (f: number, t: number, from = 0.7): React.CSSProperties => ({
  opacity: ramp(f, [t, t + 4], [0, 1], LINEAR), transform: `scale(${from + (1 - from) * ramp(f, [t, t + 12], [0, 1], settle)})`,
});
/** A press: down to 96% and back over 8 frames. */
const pressAt = (f: number, at: number) => {
  const k = f - at;
  if (k <= 0 || k >= 8) return 0;
  return k < 3 ? k / 3 : 1 - (k - 3) / 5;
};

// ---------------------------------------------------------------- captions

/** Display captions in capitals, fixed to the frame above the phone. Each word rises into place, 2 frames apart; the
 * caption cuts out with the field. `mark` puts a numbered tap mark before the first line. */
function Cap({lines, from, f, size = 116, y = 280, mark}: {lines: string[]; from: number; f: number; size?: number; y?: number; mark?: number}) {
  if (f < from - 1) return null;
  const sig = onSignal(f);
  const ink = sig ? K.black : K.chalk;
  let n = mark ? 1 : 0;
  const d = size * 0.92;
  return (
    <div style={{position: 'absolute', left: M, top: y, color: ink, fontSize: size, lineHeight: 0.94, ...WIDE}}>
      {lines.map((line, li) => (
        <div key={li} style={{whiteSpace: 'nowrap', display: 'flex', alignItems: 'center'}}>
          {li === 0 && mark && (
            <span style={{display: 'inline-flex', width: d, height: d, marginRight: size * 0.24, borderRadius: '50%', alignItems: 'center', justifyContent: 'center',
              background: sig ? K.black : K.signal, color: sig ? K.signal : K.black, fontSize: size * 0.6, ...pop(f, from, 0.4)}}>
              <span style={{transform: `translateY(${size * 0.01}px)`}}>{mark}</span>
            </span>
          )}
          {line.split(' ').map((w, wi) => {
            const a = from + 2 * n++;
            const p = ramp(f, [a, a + 12], [0, 1], settle);
            return (
              <span key={wi} style={{display: 'inline-block', marginRight: '0.26em', opacity: ramp(f, [a, a + 4], [0, 1], LINEAR),
                transform: `translateY(${(1 - p) * size * 0.45}px)`}}>{nr(w, 800)}</span>
            );
          })}
        </div>
      ))}
    </div>
  );
}

/** The captions, one per beat of the story. */
function Captions({f}: {f: number}) {
  const S = SCENES;
  const within = (a: number, z: number) => f >= a - 1 && f < z;
  return (
    <>
      {within(S.sport[0], S.sport[1]) && <Cap f={f} from={S.sport[0]} mark={1} lines={['PICK A', 'SPORT']}/>}
      {within(S.list[0], b(13)) && <Cap f={f} from={S.list[0]} lines={["WHAT'S FREE", 'IN YABA']}/>}
      {within(b(13), S.list[1]) && <Cap f={f} from={b(13)} mark={2} lines={['PICK A', 'TIME']}/>}
      {within(S.court[0], SPLIT_AT) && <Cap f={f} from={S.court[0]} lines={['SPLIT IT', '10 WAYS']}/>}
      {within(SPLIT_AT, PAY_CAPTION) && <Cap f={f} from={SPLIT_AT} lines={['₦3,000', 'EACH']}/>}
      {within(PAY_CAPTION, S.court[1]) && <Cap f={f} from={PAY_CAPTION} mark={3} lines={['TAP TO', 'PAY']}/>}
      {within(S.booked[0], S.booked[1]) && <Cap f={f} from={S.booked[0] + 2} size={196} y={276} lines={['BOOKED']}/>}
      {within(S.remind[0], S.remind[1]) && <Cap f={f} from={S.remind[0]} lines={['AN HOUR', 'TO KICKOFF']}/>}
    </>
  );
}

// ---------------------------------------------------------------- the hook

const HOOK_LINES = [['3', 'TAPS'], ['TO', 'BOOK'], ['A', 'COURT']];
const HOOK_SIZE = 176;

function Hook({f}: {f: number}) {
  if (f >= SCENES.hook[1]) return null;
  const push = ramp(f, [0, SCENES.hook[1]], [1, 1.05], LINEAR);
  let n = 0;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: `${M}px 300px`, transform: `scale(${push})`}}>
        <div style={{position: 'absolute', left: M, top: 276, color: K.black, fontSize: HOOK_SIZE, lineHeight: 0.94, ...WIDE}}>
          {HOOK_LINES.map((line, li) => (
            <div key={li} style={{whiteSpace: 'nowrap'}}>
              {line.map((w, wi) => {
                const a = HOOK_WORDS[n++];
                const slam = w === '3';
                const p = ramp(f, [a, a + (slam ? 8 : 12)], [0, 1], settle);
                const o = ramp(f, [a, a + (slam ? 2 : 4)], [0, 1], LINEAR);
                const tr = slam ? `scale(${1.6 - 0.6 * p})` : `translateY(${(1 - p) * HOOK_SIZE * 0.45}px)`;
                return <span key={wi} style={{display: 'inline-block', marginRight: '0.24em', opacity: o, transform: tr, transformOrigin: '50% 60%'}}>{w}</span>;
              })}
            </div>
          ))}
        </div>
        {/* The three taps, one a beat. */}
        {HOOK_DOTS.map((t, i) => {
          const s = 116, x = M + i * (s + 32), y = 812;
          const ring = ramp(f, [t, t + 18], [0, 1], LINEAR);
          return (
            <div key={i} style={{position: 'absolute', left: x, top: y, width: s, height: s}}>
              {f >= t && ring < 1 && <div style={{position: 'absolute', inset: 0, borderRadius: '50%', border: `6px solid ${K.black}`, boxSizing: 'border-box',
                opacity: 0.7 * (1 - ring), transform: `scale(${1 + 0.7 * ramp(f, [t, t + 18], [0, 1], settle)})`}}/>}
              <div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: K.black, display: 'flex', alignItems: 'center', justifyContent: 'center',
                color: K.signal, fontSize: 68, ...WIDE, ...pop(f, t, 0.5)}}>
                <span style={{transform: 'translateY(2px)'}}>{i + 1}</span>
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
}

// ---------------------------------------------------------------- the phone

const PW = 760, PH = 1644, BZ = 18, SW = PW - 2 * BZ, SH = PH - 2 * BZ;
const PX = (W - PW) / 2, PY = 548;
/** A point on the screen in the camera's world. */
const SX = (x: number) => PX + BZ + x;
const SY = (y: number, py = PY) => py + BZ + y;

function phoneY(f: number) {
  if (f < PHONE_PEEK) return H + 40;
  const peek = 1236;
  const y1 = H + 40 + (peek - H - 40) * ramp(f, [PHONE_PEEK, SCENES.hook[1]], [0, 1], settle);
  if (f < SCENES.hook[1]) return y1;
  return peek + (PY - peek) * springPos(f - SCENES.hook[1], {freq: 2.2, damping: 0.86, fps: 30});
}

function Phone({y, children}: {y: number; children: ReactNode}) {
  return (
    <div style={{position: 'absolute', left: PX, top: y, width: PW, height: PH, borderRadius: 116, background: K.body,
      boxShadow: `inset 0 0 0 2px rgba(243,241,234,0.16)`}}>
      <div style={{position: 'absolute', left: BZ, top: BZ, width: SW, height: SH, borderRadius: 98, overflow: 'hidden', background: K.night}}>
        {children}
        <div style={{position: 'absolute', left: SW / 2 - 100, top: 20, width: 200, height: 58, borderRadius: 29, background: '#000'}}/>
      </div>
    </div>
  );
}

const ui = (size: number, weight = 400, color: string = K.chalk): React.CSSProperties => ({fontFamily: TEXT, fontSize: Math.round(size * 0.92), fontWeight: weight, color, lineHeight: 1.2, letterSpacing: '-0.01em'});

function StatusBar({time = '5:48', ink = K.chalk}: {time?: string; ink?: string}) {
  return <div style={{position: 'absolute', left: 64, top: 32, ...ui(28, 600, ink)}}>{time}</div>;
}

function Chevron({x, y, color = K.chalk}: {x: number; y: number; color?: string}) {
  return (
    <svg width={28} height={40} viewBox="0 0 28 40" style={{position: 'absolute', left: x, top: y}}>
      <path d="M20 6 L8 20 L20 34" fill="none" stroke={color} strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  );
}

const LABEL: Record<Status, string> = {live: 'Live', available: 'Available', booked: 'Booked', full: 'Full', ask: 'Ask', closed: 'Closed'};

/** A status pill on a dark surface: the badge, its word, and a detail. */
function Pill({status, detail, size = 24, dark = false}: {status: Status; detail?: string; size?: number; dark?: boolean}) {
  return (
    <div style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.4, height: size * 1.8, padding: `0 ${size * 0.66}px 0 ${size * 0.32}px`, borderRadius: 999,
      background: dark ? 'rgba(10,11,10,0.62)' : 'rgba(243,241,234,0.08)', whiteSpace: 'nowrap', flex: 'none', ...ui(size, 600)}}>
      <Badge status={status} size={size * 1.2}/>
      <span>{LABEL[status]}{detail && <span style={{fontWeight: 400, color: K.muted}}>, {detail}</span>}</span>
    </div>
  );
}

// ---------------------------------------------------------------- screen 1: book a court (the sport)

const SPORTS = [
  {name: 'Football', sub: '5-a-side, 6 courts'}, {name: 'Basketball', sub: '4 courts'},
  {name: 'Padel', sub: '2 courts'}, {name: 'Tennis', sub: '3 courts'},
];
const TILE = {x: 40, y: 344, w: 312, h: 150, gap: 20};
const FOOTBALL_AT: [number, number] = [TILE.x + TILE.w / 2, TILE.y + TILE.h / 2];

function HomeScreen({f}: {f: number}) {
  const pick = ramp(f, [TAP1, TAP1 + 5], [0, 1], LINEAR);
  const press = pressAt(f, TAP1);
  return (
    <AbsoluteFill style={{background: K.night}}>
      <StatusBar/>
      <div style={{position: 'absolute', left: 40, top: 112}}><Lockup on="dark" x={0} y={0} h={42}/></div>
      <div style={{position: 'absolute', right: 40, top: 104, height: 58, padding: '0 22px', borderRadius: 999, background: 'rgba(243,241,234,0.1)',
        display: 'flex', alignItems: 'center', ...ui(26, 600)}}>Yaba, Lagos</div>
      <div style={{position: 'absolute', left: 40, top: 208, ...ui(56, 600)}}>Book a court</div>
      <div style={{position: 'absolute', left: 40, top: 280, ...ui(28, 400, K.muted)}}>Courts near you in Yaba</div>
      {SPORTS.map((s, i) => {
        const x = TILE.x + (i % 2) * (TILE.w + TILE.gap), y = TILE.y + Math.floor(i / 2) * (TILE.h + TILE.gap);
        const on = i === 0 ? pick : 0;
        return (
          <div key={s.name} style={{position: 'absolute', left: x, top: y, width: TILE.w, height: TILE.h, borderRadius: 32, overflow: 'hidden', background: K.card,
            boxShadow: `inset 0 0 0 2px ${K.hair}`, transform: `scale(${1 - 0.04 * (i === 0 ? press : 0)})`}}>
            <div style={{position: 'absolute', inset: 0, background: K.signal, opacity: on}}/>
            <div style={{position: 'absolute', left: 28, top: 30, ...ui(36, 600, on > 0.5 ? K.black : K.chalk)}}>{s.name}</div>
            <div style={{position: 'absolute', left: 28, top: 84, ...ui(24, 400, on > 0.5 ? 'rgba(10,11,10,0.72)' : K.muted)}}>{nr(s.sub, 400)}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 40, top: 712, ...ui(30, 600)}}>When</div>
      <div style={{position: 'absolute', left: 40, top: 764, display: 'flex', gap: 14}}>
        {['Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map(d => (
          <div key={d} style={{width: 96, height: 104, borderRadius: 24, background: d === 'Thu' ? K.chalk : K.card, display: 'flex', flexDirection: 'column',
            alignItems: 'center', justifyContent: 'center', gap: 4}}>
            <div style={ui(26, 600, d === 'Thu' ? K.black : K.chalk)}>{d}</div>
            <div style={ui(20, 400, d === 'Thu' ? 'rgba(10,11,10,0.64)' : K.muted)}>{d === 'Thu' ? 'evening' : ''}</div>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 40, top: 920, ...ui(30, 600)}}>Near you</div>
      {['Yaba Five', 'Akoka Turf', 'Onike Cage'].map((n, i) => (
        <div key={n} style={{position: 'absolute', left: 40, right: 40, top: 976 + i * 112, height: 96, borderRadius: 28, background: K.card, display: 'flex',
          alignItems: 'center', padding: '0 28px', ...ui(30, 600)}}>{n}</div>
      ))}
    </AbsoluteFill>
  );
}

// ---------------------------------------------------------------- screen 2: what's free in Yaba

type Row = {name: string; sub: string; st: Status; detail: string; slots?: string[]};
const ROWS: Row[] = [
  {name: 'Yaba Five', sub: '5-a-side, 0.8 km, ₦30,000 an hour', st: 'available', detail: '2 slots', slots: ['6 pm', '7 pm', '8 pm']},
  {name: 'Akoka Turf', sub: '5-a-side, 2.1 km', st: 'live', detail: 'on now'},
  {name: 'Onike Cage', sub: '5-a-side, 1.4 km', st: 'full', detail: 'Thursday'},
  {name: 'Sabo Pitch', sub: '7-a-side, 1.9 km', st: 'ask', detail: 'the venue'},
  {name: 'Jibowu Pitch', sub: '5-a-side, 2.6 km', st: 'available', detail: '9 pm'},
  {name: 'Tejuosho Turf', sub: '5-a-side, 3.0 km', st: 'closed', detail: 'till Sat'},
];
const CARD = {x: 28, w: SW - 56, top: 220, big: 244, small: 132, gap: 16};
const rowTop = (i: number) => CARD.top + (i === 0 ? 0 : CARD.big + CARD.gap + (i - 1) * (CARD.small + CARD.gap));
const CHIP = {x: 28, y: 140, w: 150, h: 76, gap: 16};
const SEVEN_AT: [number, number] = [CARD.x + CHIP.x + CHIP.w + CHIP.gap + CHIP.w / 2, CARD.top + CHIP.y + CHIP.h / 2];

function ListScreen({f}: {f: number}) {
  const pick = ramp(f, [TAP2, TAP2 + 5], [0, 1], LINEAR);
  const press = pressAt(f, TAP2);
  return (
    <AbsoluteFill style={{background: K.night}}>
      <StatusBar/>
      <Chevron x={36} y={106}/>
      <div style={{position: 'absolute', left: 84, top: 102, ...ui(40, 600)}}>Football in Yaba</div>
      <div style={{position: 'absolute', left: 84, top: 158, ...ui(26, 400, K.muted)}}>Thursday evening, 6 courts</div>
      {ROWS.map((r, i) => {
        const t = ROWS_AT + b(Math.min(i, 3) * 0.5);
        const h = i === 0 ? CARD.big : CARD.small;
        return (
          <div key={r.name} style={{position: 'absolute', left: CARD.x, top: rowTop(i), width: CARD.w, height: h, borderRadius: 32, background: K.card, ...rise(f, t, 48)}}>
            <div style={{position: 'absolute', left: 28, top: 26, ...ui(36, 600)}}>{r.name}</div>
            <div style={{position: 'absolute', left: 28, top: 74, ...ui(24, 400, K.muted)}}>{nr(r.sub, 400)}</div>
            <div style={{position: 'absolute', right: 24, top: 26}}><Pill status={r.st} detail={i === 0 ? undefined : r.detail} size={24}/></div>
            {r.slots && r.slots.map((s, j) => {
              const taken = j === 0;
              const on = j === 1 ? pick : 0;
              return (
                <div key={s} style={{position: 'absolute', left: CHIP.x + j * (CHIP.w + CHIP.gap), top: CHIP.y, width: CHIP.w, height: CHIP.h, borderRadius: 22,
                  background: taken ? 'rgba(243,241,234,0.05)' : K.raised, overflow: 'hidden', transform: `scale(${1 - 0.05 * (j === 1 ? press : 0)})`,
                  display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10}}>
                  <div style={{position: 'absolute', inset: 0, background: K.signal, opacity: on}}/>
                  <span style={{position: 'relative', ...ui(30, 600, taken ? K.faint : on > 0.5 ? K.black : K.chalk), textDecoration: taken ? 'line-through' : 'none'}}>{s}</span>
                </div>
              );
            })}
          </div>
        );
      })}
    </AbsoluteFill>
  );
}

// ---------------------------------------------------------------- screen 3: Yaba Five, 7 pm, the split

const SCROLL = 392;
const SLOT = {y: 632, h: 108};
const SPLIT = {y: 772, h: 340};
const PAY = {y: 1140, h: 112};
const PAY_AT = (): [number, number] => [SW / 2, PAY.y - SCROLL + PAY.h / 2];
const PLAYERS = ['You', 'TA', 'KO', 'BD', 'IF', 'SE', 'UO', 'CJ', 'AM', 'DN'];

function CourtScreen({f}: {f: number}) {
  const scroll = SCROLL * ramp(f, [SCROLL_AT, SCROLL_AT + 16], [0, 1], settle);
  const share = ramp(f, [SPLIT_AT - 10, SPLIT_AT - 4], [0, 1], LINEAR);
  const press = pressAt(f, TAP3);
  return (
    <AbsoluteFill style={{background: K.night}}>
      <div style={{position: 'absolute', left: 0, top: -scroll, width: SW, height: SH + SCROLL}}>
        {/* The court card: the one photo in the film. */}
        <div style={{position: 'absolute', left: 28, top: 104, width: SW - 56, height: 330, borderRadius: 36, overflow: 'hidden'}}>
          <PhotoFrame photo={PHOTOS.ballTeam} w={SW - 56} h={330} focus={[0.34, 0.36]} at={[0.42, 0.5]} zoom={1.0} push={ramp(f, [TAP2, TAP3], [1.0, 1.06], LINEAR)}>
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(rgba(10,11,10,0.5), rgba(10,11,10,0) 34%, rgba(10,11,10,0) 62%, rgba(10,11,10,0.6))'}}/>
          </PhotoFrame>
          <div style={{position: 'absolute', left: 20, top: 20, width: 64, height: 64, borderRadius: '50%', background: 'rgba(10,11,10,0.55)'}}><Chevron x={16} y={12}/></div>
          <div style={{position: 'absolute', left: 22, bottom: 22}}><Pill status="available" detail="7 pm, 8 pm" size={24} dark/></div>
        </div>
        <div style={{position: 'absolute', left: 40, top: 462, ...ui(52, 600)}}>Yaba Five</div>
        <div style={{position: 'absolute', left: 40, top: 530, ...ui(26, 400, K.muted)}}>5-a-side, floodlit, 0.8 km</div>
        <div style={{position: 'absolute', left: 40, top: 588, ...ui(28, 600)}}>Thursday</div>
        <div style={{position: 'absolute', right: 40, top: 590, ...ui(26, 400, K.muted)}}>1 hour</div>
        <div style={{position: 'absolute', left: 28, top: SLOT.y, width: SW - 56, height: SLOT.h, display: 'flex', gap: 16}}>
          {[{t: '6 pm', st: 'full' as Status}, {t: '7 pm', st: 'booked' as Status}, {t: '8 pm', st: 'available' as Status}].map((s, j) => {
            const on = j === 1;
            return (
              <div key={s.t} style={{flex: 1, borderRadius: 26, background: on ? K.signal : j === 0 ? 'rgba(243,241,234,0.05)' : K.card, display: 'flex', flexDirection: 'column',
                alignItems: 'center', justifyContent: 'center', gap: 10}}>
                <div style={ui(32, 600, on ? K.black : j === 0 ? K.faint : K.chalk)}>{s.t}</div>
                {on ? <div style={ui(22, 600, 'rgba(10,11,10,0.72)')}>Your pick</div> : <Badge status={s.st} size={28}/>}
              </div>
            );
          })}
        </div>
        {/* The split. */}
        <div style={{position: 'absolute', left: 28, top: SPLIT.y, width: SW - 56, height: SPLIT.h, borderRadius: 36, background: K.card, padding: '30px 32px', boxSizing: 'border-box'}}>
          <div style={{display: 'flex', justifyContent: 'space-between', ...ui(28, 400, K.muted)}}><span>Court, 1 hour</span><span style={{color: K.chalk, fontWeight: 600}}>{nr('₦30,000')}</span></div>
          <div style={{...ui(28, 400, K.muted), marginTop: 22}}>Split 10 ways</div>
          <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 16}}>
            {PLAYERS.map((p, i) => (
              <div key={p} style={{width: 52, height: 52, borderRadius: '50%', background: i === 0 ? K.chalk : K.raised, display: 'flex', alignItems: 'center', justifyContent: 'center',
                ...ui(p === 'You' ? 17 : 19, 600, i === 0 ? K.black : K.chalk), ...pop(f, PLAYERS_AT + b(i * 0.125), 0.3)}}>{p}</div>
            ))}
          </div>
          <div style={{height: 2, background: K.hair, margin: '26px 0 18px'}}/>
          <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
            <span style={ui(34, 600)}>You pay</span>
            <span style={{...ui(64, 600, K.signal), fontVariantNumeric: 'tabular-nums', opacity: share, letterSpacing: '-0.01em'}}>{nr('₦' + scramble(f, SPLIT_AT - 10, '3,000', 10))}</span>
          </div>
        </div>
        {/* Pay. */}
        <div style={{position: 'absolute', left: 40, width: SW - 80, top: PAY.y, height: PAY.h, borderRadius: PAY.h / 2, background: K.signal, display: 'flex', alignItems: 'center',
          justifyContent: 'center', transform: `scale(${1 - 0.04 * press})`, ...ui(36, 600, K.black)}}>{nr('Pay ₦3,000')}</div>
        <div style={{position: 'absolute', left: 0, width: SW, top: PAY.y + PAY.h + 24, textAlign: 'center', ...ui(24, 400, K.muted)}}>The other 9 pay their share by link</div>
      </div>
      {/* The bar under the status bar: the page scrolls under it. */}
      {/* Scrolled: the large title collapses into the bar under the status bar. */}
      <div style={{position: 'absolute', left: -4, top: -6, width: SW + 8, height: 142, background: K.night, borderBottom: `2px solid ${K.hair}`, opacity: ramp(scroll, [60, 120], [0, 1], LINEAR)}}>
        <div style={{position: 'absolute', left: 4, width: SW, top: 94, textAlign: 'center', ...ui(30, 600), opacity: ramp(scroll, [100, 160], [0, 1], LINEAR)}}>Yaba Five</div>
      </div>
      <StatusBar/>
    </AbsoluteFill>
  );
}

// ---------------------------------------------------------------- screen 4: booked

function Tick({f, at, size}: {f: number; at: number; size: number}) {
  const len = 60;
  const p = ramp(f, [at, at + 9], [0, 1], resolveE);
  return (
    <svg width={size} height={size} viewBox="0 0 100 100">
      <circle cx={50} cy={50} r={50} fill={K.black}/>
      <path d="M29 51 L44 65 L72 37" fill="none" stroke={K.signal} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"
        strokeDasharray={len} strokeDashoffset={len * (1 - p)}/>
    </svg>
  );
}

function BookedScreen({f}: {f: number}) {
  const t = TAP3 + 6;
  const ink = K.black, soft = 'rgba(10,11,10,0.7)';
  const team = ramp(f, [TEAM_AT, TEAM_AT + 12], [0, 1], settle);
  return (
    <AbsoluteFill style={{background: K.signal}}>
      <StatusBar ink={K.black}/>
      <div style={{position: 'absolute', left: SW / 2 - 80, top: 118, ...pop(f, t, 0.5)}}><Tick f={f} at={t + 4} size={160}/></div>
      <div style={{position: 'absolute', left: 0, width: SW, top: 306, textAlign: 'center', ...ui(56, 600, ink), ...rise(f, t + 4)}}>You're booked</div>
      <div style={{position: 'absolute', left: 0, width: SW, top: 382, textAlign: 'center', ...ui(32, 400, soft), ...rise(f, t + 7)}}>Yaba Five, Thursday, 7 pm</div>
      <div style={{position: 'absolute', left: 40, width: SW - 80, top: 456, height: 340, borderRadius: 36, background: K.black, padding: '24px 36px', boxSizing: 'border-box', ...rise(f, t + 10, 48)}}>
        {[['Court', 'Yaba Five, 5-a-side'], ['When', 'Thursday, 7 to 8 pm'], ['You paid', '₦3,000'], ['Players', '10']].map(([k, v], i) => (
          <div key={k} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: 73, borderTop: i ? `2px solid ${K.hair}` : 'none'}}>
            <span style={ui(28, 400, K.muted)}>{k}</span>
            <span style={ui(30, 600, i === 2 ? K.signal : K.chalk)}>{nr(v)}</span>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 40, width: SW - 80, top: 820, height: 96, borderRadius: 48, background: 'rgba(10,11,10,0.1)', display: 'flex', alignItems: 'center',
        gap: 18, padding: '0 28px', boxSizing: 'border-box', opacity: ramp(f, [TEAM_AT, TEAM_AT + 5], [0, 1], LINEAR), transform: `translateY(${(1 - team) * 30}px)`}}>
        <div style={{display: 'flex'}}>
          {PLAYERS.slice(1, 6).map((p, i) => (
            <div key={p} style={{width: 46, height: 46, borderRadius: '50%', background: K.black, marginLeft: i ? -10 : 0, border: `3px solid ${K.signal}`, boxSizing: 'border-box',
              display: 'flex', alignItems: 'center', justifyContent: 'center', ...ui(15, 600, K.chalk)}}>{p}</div>
          ))}
        </div>
        <span style={ui(28, 600, ink)}>Pay links sent to 9 players</span>
      </div>
    </AbsoluteFill>
  );
}

// ---------------------------------------------------------------- screen 5: the lock screen, an hour before

function LockScreen({f}: {f: number}) {
  const n = ramp(f, [NOTIFY_AT, NOTIFY_AT + 14], [0, 1], settle);
  return (
    <AbsoluteFill style={{background: K.night}}>
      <StatusBar time="" />
      <div style={{position: 'absolute', left: 0, width: SW, top: 120, textAlign: 'center', ...ui(32, 600)}}>Thursday</div>
      <div style={{position: 'absolute', left: 0, width: SW, top: 156, textAlign: 'center', ...ui(196, 600), letterSpacing: '-0.02em'}}>6:00</div>
      <div style={{position: 'absolute', left: 28, width: SW - 56, top: 470, borderRadius: 40, background: 'rgba(243,241,234,0.95)', padding: 30, boxSizing: 'border-box',
        display: 'flex', gap: 24, alignItems: 'center', opacity: ramp(f, [NOTIFY_AT, NOTIFY_AT + 5], [0, 1], LINEAR), transform: `translateY(${(1 - n) * -120}px)`}}>
        <AppIcon size={96}/>
        <div style={{flex: 1}}>
          <div style={{display: 'flex', justifyContent: 'space-between', ...ui(24, 400, '#4E5652')}}><span style={{fontWeight: 600, color: K.black}}>ARENA</span><span>now</span></div>
          <div style={{...ui(34, 600, K.black), marginTop: 6}}>Kickoff in 1 hour</div>
          <div style={{...ui(28, 400, '#4E5652'), marginTop: 4}}>Yaba Five, 7 pm. All 10 players paid.</div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------------------------------------------------------------- the screens, in order

/** An in-app push: the new screen slides in from the right on settle, the old one moves a little left and darkens. */
function Push2({f, at, from, to}: {f: number; at: number; from: ReactNode; to: ReactNode}) {
  const p = ramp(f, [at, at + 14], [0, 1], settle);
  if (p <= 0) return <>{from}</>;
  if (p >= 1) return <>{to}</>;
  return (
    <>
      <AbsoluteFill style={{transform: `translateX(${-p * SW * 0.3}px)`}}>{from}<AbsoluteFill style={{background: K.black, opacity: 0.5 * p}}/></AbsoluteFill>
      <AbsoluteFill style={{transform: `translateX(${(1 - p) * SW}px)`, boxShadow: '-12px 0 32px rgba(10,11,10,0.3)'}}>{to}</AbsoluteFill>
    </>
  );
}

function Screen({f}: {f: number}) {
  const scene = sceneAt(f);
  if (scene === 'hook' || scene === 'sport' || (scene === 'list' && f < TAP1 + 22)) return <Push2 f={f} at={TAP1 + 4} from={<HomeScreen f={f}/>} to={<ListScreen f={f}/>}/>;
  if (scene === 'list' || (scene === 'court' && f < TAP2 + 20)) return <Push2 f={f} at={TAP2 + 3} from={<ListScreen f={f}/>} to={<CourtScreen f={f}/>}/>;
  if (scene === 'court') return <CourtScreen f={f}/>;
  if (scene === 'booked') {
    // The Pay button's green opens into the confirmation.
    const r = ramp(f, [TAP3 + 2, TAP3 + 14], [0, 1], settle) * 1800;
    const [cx, cy] = PAY_AT();
    return (
      <>
        <CourtScreen f={f}/>
        {r > 0 && <AbsoluteFill style={{clipPath: `circle(${r}px at ${cx}px ${cy}px)`}}><BookedScreen f={f}/></AbsoluteFill>}
      </>
    );
  }
  return <LockScreen f={f}/>;
}

// ---------------------------------------------------------------- the finger

type Tap = {at: number; to: [number, number]; from: [number, number]};
const TAPS: Tap[] = [
  {at: TAP1, to: [SX(FOOTBALL_AT[0]), SY(FOOTBALL_AT[1])], from: [SX(620), SY(1000)]},
  {at: TAP2, to: [SX(SEVEN_AT[0]), SY(SEVEN_AT[1])], from: [SX(640), SY(760)]},
  {at: TAP3, to: [SX(PAY_AT()[0]), SY(PAY_AT()[1])], from: [SX(660), SY(1000)]},
];

function Finger({f}: {f: number}) {
  return (
    <>
      {TAPS.map(({at, to, from}, i) => {
        const a = at - 20, z = at + 16;
        if (f < a - 1 || f > z) return null;
        const g = minJerk((f - a) / 16);
        const away = ramp(f, [at + 6, z], [0, 1], exitE);
        const x = from[0] + (to[0] - from[0]) * g + 120 * away, y = from[1] + (to[1] - from[1]) * g + 160 * away;
        const o = Math.min(ramp(f, [a, a + 5], [0, 1], LINEAR), 1 - ramp(f, [at + 8, z], [0, 1], LINEAR));
        const k = pressAt(f, at);
        const ring = ramp(f, [at, at + 16], [0, 1], LINEAR);
        return (
          <div key={i} style={{position: 'absolute', left: x, top: y}}>
            {f >= at && ring < 1 && <div style={{position: 'absolute', left: -44, top: -44, width: 88, height: 88, borderRadius: '50%', border: `4px solid ${K.chalk}`, boxSizing: 'border-box',
              opacity: 0.9 * (1 - ring), transform: `scale(${1 + 0.9 * ramp(f, [at, at + 16], [0, 1], settle)})`}}/>}
            <div style={{position: 'absolute', left: -32, top: -32, width: 64, height: 64, borderRadius: '50%', background: 'rgba(243,241,234,0.62)', opacity: o,
              boxShadow: '0 6px 18px rgba(10,11,10,0.35)', transform: `scale(${1 - 0.16 * k})`}}/>
          </div>
        );
      })}
    </>
  );
}

// ---------------------------------------------------------------- the camera

/** A camera state: the world point F shown at frame point A, at scale s. */
type Cam = {s: number; F: [number, number]; A: [number, number]};
const REST: Cam = {s: 1, F: [540, 1100], A: [540, 1100]};
const at = (sx: number, sy: number, s: number, ay: number): Cam => ({s, F: [SX(sx), SY(sy)], A: [540, ay]});
/** Moves: from the state before, to `cam`, over [t0, t1] on an ease. */
const MOVES: {t: [number, number]; cam: Cam; ease?: (t: number) => number}[] = [
  {t: [ROW_PUSH, ROW_PUSH + 16], cam: at(SW / 2, CARD.top + 140, 1.26, 1000)},
  {t: [TAP2 + 2, TAP2 + 18], cam: REST},
  {t: [b(19), b(19) + 14], cam: at(SW / 2, SPLIT.y - SCROLL + SPLIT.h / 2, 1.2, 1180)},
  {t: [PAY_CAPTION, PAY_CAPTION + 14], cam: at(SW / 2, PAY.y - SCROLL - 40, 1.08, 1262)},
  {t: [TAP3 + 3, TAP3 + 17], cam: REST},
  {t: [TAP3 + 20, SCENES.booked[1]], cam: at(SW / 2, 500, 1.05, 1080), ease: LINEAR},
  {t: [SCENES.remind[0], SCENES.remind[0] + 1], cam: REST},
  {t: [NOTIFY_AT + 6, NOTIFY_AT + 22], cam: at(SW / 2, 560, 1.16, 1220)},
  {t: [NOTIFY_AT + 22, SCENES.remind[1]], cam: at(SW / 2, 560, 1.19, 1240), ease: LINEAR},
];
const lerp = (a: number, b2: number, k: number) => a + (b2 - a) * k;
function camAt(f: number): Cam {
  let c = REST;
  for (const m of MOVES) {
    if (f < m.t[0]) break;
    const k = ramp(f, m.t, [0, 1], m.ease ?? settle);
    c = {s: lerp(c.s, m.cam.s, k), F: [lerp(c.F[0], m.cam.F[0], k), lerp(c.F[1], m.cam.F[1], k)], A: [lerp(c.A[0], m.cam.A[0], k), lerp(c.A[1], m.cam.A[1], k)]};
  }
  // A slow drift on top, so a hold never sits dead still: 0.8% a second.
  const s0 = SCENES[sceneAt(f)][0];
  const s = c.s * (1 + 0.008 * (f - s0) / 30);
  // The phone's top edge never rides up under the captions (they end at y 492).
  const ay = Math.max(c.A[1], CAP_FLOOR + s * (c.F[1] - PY));
  return {s, F: c.F, A: [c.A[0], ay]};
}
const CAM_MAX = 1.34;
const CAP_FLOOR = 512;

function Camera({f, children}: {f: number; children: ReactNode}) {
  const {s, F, A} = camAt(f);
  const tx = A[0] - s * F[0], ty = A[1] - s * F[1];
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 0, height: 0, transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) rotate(0.02deg) scale(${s / CAM_MAX})`}}>
      <div style={{position: 'absolute', left: 0, top: 0, zoom: CAM_MAX}}>{children}</div>
    </div>
  );
}

// ---------------------------------------------------------------- end card

function EndCard({f}: {f: number}) {
  const E = SCENES.end[0];
  const h = 150;
  const push = ramp(f, [E, FRAMES], [1, 1.05], LINEAR);
  const drop = springPos(f - E, {freq: 2.0, damping: 0.7, fps: 30});
  return (
    <AbsoluteFill style={{transformOrigin: '540px 860px', transform: `scale(${push})`}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H}}>
        <Lockup on="signal" x={W / 2} y={620} h={h} center dot={ramp(f, [E + 10, E + 20], [0, 1], settle)}
          glyphStyle={i => i === 0
            ? {transform: `translateY(${(1 - drop) * -260}px)`, opacity: ramp(f, [E, E + 3], [0, 1], LINEAR)}
            : {transform: `translateY(${(1 - ramp(f, [E + 2 + i * 2, E + 16 + i * 2], [0, 1], settle)) * 300}px)`, opacity: ramp(f, [E + 2 + i * 2, E + 7 + i * 2], [0, 1], LINEAR)}}/>
        <div style={{position: 'absolute', left: 0, width: W, top: 880, textAlign: 'center', ...ui(48, 600, K.black), ...rise(f, INFO_AT)}}>Book a court in 3 taps</div>
        <div style={{position: 'absolute', left: 0, width: W, top: 990, display: 'flex', justifyContent: 'center', gap: 20, ...rise(f, INFO_AT + 5)}}>
          <div style={{height: 104, padding: '0 48px', borderRadius: 52, background: K.black, display: 'flex', alignItems: 'center', ...ui(36, 600, K.chalk)}}>Get the app</div>
          <div style={{height: 104, padding: '0 48px', borderRadius: 52, boxShadow: `inset 0 0 0 3px ${K.black}`, display: 'flex', alignItems: 'center', ...ui(36, 600, K.black)}}>Launching in Lagos</div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------------------------------------------------------------- the frame

/** Fast moves get motion blur: the phone rising, the in-app pushes, the camera snaps and the scroll. */
const FAST: [number, number][] = [
  [SCENES.hook[1], SCENES.hook[1] + 14], [TAP1 + 4, TAP1 + 14], [ROW_PUSH, ROW_PUSH + 10], [TAP2 + 2, TAP2 + 14], [SCROLL_AT, SCROLL_AT + 10],
  [b(19), b(19) + 8], [TAP3 + 2, TAP3 + 12], [NOTIFY_AT, NOTIFY_AT + 10], [SCENES.end[0], SCENES.end[0] + 14],
];
const wants = (f: number) => FAST.some(([a, z]) => f >= a && f < z);
const FADE = 6;
function blurMix(f: number) {
  const f0 = Math.floor(f);
  for (let d = 0; d <= FADE; d++) if (wants(f0 - d) || wants(f0 + d)) return 1 - d / (FADE + 1);
  return 0;
}

function Frame({f}: {f: number}) {
  const scene = sceneAt(f);
  const field = FIELD[scene];
  const py = phoneY(f);
  return (
    <AbsoluteFill style={{background: field}}>
      {scene !== 'end' && (
        <Camera f={f}>
          <Phone y={py}><Screen f={f}/></Phone>
          <Finger f={f}/>
        </Camera>
      )}
      <Captions f={f}/>
      <Hook f={f}/>
      {scene === 'end' && <EndCard f={f}/>}
    </AbsoluteFill>
  );
}

export function Explainer02() {
  useThemeFonts(THEME);
  const files = new Set(getStaticFiles().map(x => x.name));
  return (
    <AbsoluteFill style={{background: K.black}}>
      <style>{'*{transition:none!important;animation:none!important}'}</style>
      <FrameAt/>
      {files.has('explainers/02/mix.wav') && <Audio name="Mix" src={staticFile('explainers/02/mix.wav')}/>}
    </AbsoluteFill>
  );
}

function FrameAt() {
  const frame = useCurrentFrame();
  return <Sampled frame={frame} n={6} mix={blurMix(frame)} render={t => <AbsoluteFill><Frame f={t}/></AbsoluteFill>}/>;
}
