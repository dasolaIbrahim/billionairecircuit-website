import type React from "react";
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {useThemeFonts} from '../kit/fonts';
import {bezier, Caption, LINEAR, Push, ramp, whole} from '../kit/motion';
import {pointerAt, pressAt} from '../kit/pointer';
import {type Scene, Scenes} from '../kit/shot';
import {type Cue, Soundtrack} from '../kit/soundtrack';
import {mix, resolve, stack, type Hex, type VideoTheme} from '../kit/theme';
import type {Direction} from './directions';
import {Badge, C, data, fit, glyphVB, GlyphPaths, IconTile, type Paint, Placed, PoseIcon, type Status} from './parts';
import {H, HERO, heroWord, W} from './signatures';
import themeJson from './theme.json';
import {PHOTOS, PhotoFrame} from '../product/photos';
import {b, BUILD, CAPTIONS, CARD_AT, COUNT_AT, END, FRAMES, INFO_AT, LOCKUP_AT, PRESS, ROW_GAP, ROWS_AT, SCENES, SHRINK} from './timing';

// One story, seven marks: a game near you (hook), the mark builds with its direction's signature move (mark), the
// mark in the app with the status system (app), the lockup and the direction's name (end).

export const THEME: VideoTheme = resolve(themeJson as Parameters<typeof resolve>[0]);
const T = THEME;
const settle = bezier(T.motion.ease.settle), glide = bezier(T.motion.ease.glide), resolveE = bezier(T.motion.ease.resolve);
const DISPLAY = stack(T.font.display), TEXT = stack(T.font.text);
/** The display face: Archivo Expanded, 125 wide at 800, tracking left at 0, always in capitals. */
const WIDE: React.CSSProperties = {fontVariationSettings: "'wdth' 125, 'wght' 800", fontWeight: 800, letterSpacing: 0, textTransform: 'uppercase'};
const TILE = 360;

// ---------- hook: a game is on near you ----------

function LiveRing({frame, from, size, color}: {frame: number; from: number; size: number; color: string}) {
  const starts = Array.from({length: 12}, (_, i) => from + i * 30);
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      {starts.map(s => {
        if (frame < s) return null;
        const p = ramp(frame, [s, s + 44], [0, 1], settle);
        return <circle key={s} cx={12} cy={12} r={12 + 6 * p} fill="none" stroke={color} strokeWidth={1.4} opacity={0.6 * (1 - ramp(frame, [s, s + 44], [0, 1], LINEAR))}/>;
      })}
    </svg>
  );
}

/** A number that rolls up a digit at each tick: the old one leaves upward as the new one rises. */
function Roll({frame, ticks, first, style}: {frame: number; ticks: readonly number[]; first: number; style: React.CSSProperties}) {
  const f = whole(frame);
  const n = ticks.filter(t => f >= t).length;
  const last = n ? ticks[n - 1] : -1e9;
  const p = ramp(frame, [last, last + 12], [0, 1], settle);
  const size = Number(style.fontSize);
  return (
    <span style={{position: 'relative', display: 'inline-block', width: '0.84em', height: '1.1em', overflow: 'hidden', verticalAlign: 'bottom', ...style}}>
      {n > 0 && <span style={{position: 'absolute', left: 0, top: 0, transform: `translateY(${-p * size}px)`, opacity: 1 - p}}>{first + n - 1}</span>}
      <span style={{position: 'absolute', left: 0, top: 0, transform: `translateY(${n > 0 ? (1 - p) * size : 0}px)`, opacity: n > 0 ? p : 1}}>{first + n}</span>
    </span>
  );
}

function Hook({frame, final}: {frame: number; final?: boolean}) {
  const d = T.color.dark;
  const push = ramp(frame, [-20, SCENES.hook[1] + 10], [1.0, 1.14], LINEAR);
  const cardP = ramp(frame, [CARD_AT, CARD_AT + 28], [0, 1], settle);
  return (
    <AbsoluteFill>
      {final ? (
        // The final film opens on people: the floodlit court from the product reel, graded the same way.
        <PhotoFrame photo={PHOTOS.hoopNight} w={W} h={H} zoom={1.3} at={[0.72, 0.4]} push={push}>
          <div style={{position: 'absolute', inset: 0, background: `linear-gradient(90deg, ${C.black}b3, ${C.black}00 60%)`}}/>
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 420, background: `linear-gradient(${C.black}00, ${C.black}99)`}}/>
        </PhotoFrame>
      ) : (
        <Push scale={push} max={1.14} origin={[W * 0.42, H * 0.5]} style={{left: 0, top: 0}}>
          <div style={{position: 'relative', width: W, height: H, background: C.black}}>
            {/* The photo graded into the brand: greyscale, then shadows to black and lights to pitch green. */}
            <Img src={staticFile('arena/court-dusk.jpg')} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, objectFit: 'cover', objectPosition: "30% 50%",
              filter: 'grayscale(1) contrast(1.15) brightness(1.05)'}}/>
            <div style={{position: 'absolute', inset: 0, background: C.pitch, mixBlendMode: 'multiply'}}/>
            <div style={{position: 'absolute', inset: 0, background: C.night, mixBlendMode: 'screen', opacity: 0.55}}/>
          </div>
        </Push>
      )}
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 360, background: `linear-gradient(${C.black}cc, ${C.black}00)`}}/>
      {CAPTIONS.hook.map(c => <Caption key={c.text} theme={T} {...c} frame={frame} x={96} y={96} color={d.ink} style={WIDE}/>)}
      {/* The live card: someone near you is playing, the count ticks up on the beat. */}
      <div style={{position: 'absolute', left: 96, top: H - 96 - 176, width: 760, height: 176, borderRadius: 32, background: C.chalk, display: 'flex', alignItems: 'center',
        padding: '0 44px', gap: 32, opacity: ramp(frame, [CARD_AT, CARD_AT + 8], [0, 1]), transform: `translateY(${(1 - cardP) * 80}px)`}}>
        <div style={{position: 'relative', width: 72, height: 72, flex: 'none'}}>
          <LiveRing frame={frame} from={CARD_AT + 10} size={72} color={C.pitch}/>
          <Badge status="live" size={72}/>
        </div>
        <div style={{flex: 1}}>
          <div style={{fontFamily: DISPLAY, ...WIDE, fontSize: 36, color: C.black, lineHeight: 1.15}}>Yaba Court</div>
          <div style={{fontFamily: TEXT, fontSize: 28, color: T.color.muted, marginTop: 6}}>Live now · 1.2 km away</div>
        </div>
        <div style={{textAlign: 'right'}}>
          <Roll frame={frame} ticks={COUNT_AT} first={5} style={{fontFamily: DISPLAY, ...WIDE, fontSize: 56, color: C.black, fontVariantNumeric: 'tabular-nums', lineHeight: 1.1}}/>
          <div style={{fontFamily: TEXT, fontSize: 26, color: T.color.muted}}>playing</div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

// ---------- mark: the signature move, then the mark shrinks into its app icon ----------

function MarkScene({frame, dir}: {frame: number; dir: Direction}) {
  const k = ramp(frame, SHRINK, [0, 1], glide);
  const p = dir.hero;
  // The ground fills the frame (and the whip's travel), then becomes the icon tile.
  const from = {x: -520, y: -40, w: W + 1040, h: H + 80, r: 0};
  const to = {x: W / 2 - TILE / 2, y: H / 2 - TILE / 2, w: TILE, h: TILE, r: TILE * 0.225};
  const g = (a: number, z: number) => a + (z - a) * k;
  // The camera pushes in steadily through the build and the hold, so the scene never stands still.
  const cam = ramp(frame, [BUILD[0] - 10, SHRINK[0]], [1.0, 1.14], LINEAR);
  const iconScale = (TILE * 0.54) / HERO;
  const scale = dir.word ? cam : cam + (iconScale - cam) * k;
  const fade = 1 - ramp(frame, [SHRINK[0], SHRINK[0] + 16], [0, 1], LINEAR);
  const lifting = dir.word && frame >= SHRINK[0];
  const Hero = dir.Hero;
  let lifted = null;
  if (lifting) {
    const L = data(dir.id).lockup, g0 = L.glyphs[0], hw = heroWord(dir.id), vb = glyphVB(g0);
    // Where glyph 0 sits on screen as the shrink starts, under the camera's push about the centre.
    const c0 = ramp(SHRINK[0], [BUILD[0] - 10, SHRINK[0]], [1.0, 1.14], LINEAR);
    const gl = hw.left + (g0.box[0] - L.viewBox[0]) * hw.k, gt = hw.top + (g0.box[1] - L.viewBox[1]) * hw.k;
    const a = {k: hw.k * c0, left: W / 2 + (gl - W / 2) * c0, top: H / 2 + (gt - H / 2) * c0};
    const z = fit(vb, W / 2, H / 2, TILE * 0.54, TILE * 0.54);
    lifted = <Placed vb={vb} k={a.k + (z.k - a.k) * k} left={a.left + (z.left - a.left) * k} top={a.top + (z.top - a.top) * k}><GlyphPaths g={g0} paint={p}/></Placed>;
  }
  return (
    <AbsoluteFill style={{background: T.color.paper}}>
      <div style={{position: 'absolute', left: g(from.x, to.x), top: g(from.y, to.y), width: g(from.w, to.w), height: g(from.h, to.h), borderRadius: g(from.r, to.r), background: p.ground}}/>
      <Push scale={scale} max={1.14} origin={[W / 2, H / 2]} style={{left: 0, top: 0}}>
        <div style={{position: 'relative', width: W, height: H}}><Hero frame={frame} paint={p} fade={fade} hideFirst={lifting}/></div>
      </Push>
      {lifted}
    </AbsoluteFill>
  );
}

// ---------- app: the mark in use, with the status system ----------

type Row = {status: Status; name: string; sub: string; right: string};
const ROWS: Row[] = [
  {status: 'live', name: 'Yaba Court', sub: 'Basketball · 1.2 km', right: '8 playing'},
  {status: 'available', name: 'Surulere Five-a-side', sub: 'Football · 2.4 km', right: ''},
  {status: 'full', name: 'Lekki Padel Club', sub: 'Padel · 5.1 km', right: 'Full today'},
  {status: 'ask', name: 'Ikeja Tennis Courts', sub: 'Tennis · 6.8 km', right: 'Ask the owner'},
  {status: 'closed', name: 'Onikan Pool', sub: 'Swimming · 3.0 km', right: 'Closed today'},
];
const PANEL = {x: 96, y: 196, w: W - 192, h: 828};
const HEAD = 168, ROW_H = 128;
const BTN = {w: 216, h: 76};

function AppScene({frame, dir}: {frame: number; dir: Direction}) {
  const dark = !!dir.pixel;
  const g = dark ? T.color.dark : T.color;
  const surface = dark ? '#121513' : '#FBFAF6';
  const iconPaint: Paint = dir.word || !dir.end.mark ? dir.hero : dir.end.mark;
  const push = ramp(frame, [SCENES.app[0], PRESS + 40], [1.0, 1.07], resolveE);
  // The touch: it travels to Book, presses, lifts.
  const btnX = PANEL.x + PANEL.w - 40 - BTN.w / 2, btnY = PANEL.y + HEAD + ROW_H * 1 + ROW_H / 2;
  const t = pointerAt(frame, [{x: W + 80, y: H - 60, at: PRESS - 46}, {x: btnX, y: btnY, at: PRESS - 6}, {x: btnX, y: btnY, at: PRESS + 18}, {x: W + 60, y: btnY + 260, at: PRESS + 58}]);
  const press = pressAt(frame, PRESS);
  const touchO = ramp(frame, [PRESS - 46, PRESS - 30], [0, 1], LINEAR) * (1 - ramp(frame, [PRESS + 30, PRESS + 50], [0, 1], LINEAR));
  const on = ramp(frame, [PRESS, PRESS + 6], [0, 1], LINEAR);
  const booked = ramp(frame, [PRESS + 15, PRESS + 25], [0, 1], LINEAR);
  const icon = (s: Status, size: number) => (dir.pixel ? <PoseIcon status={s} size={size}/> : <Badge status={s} size={size}/>);
  return (
    <AbsoluteFill>
      <Caption theme={T} {...CAPTIONS.app} frame={frame} x={96} y={90} color={g.ink} style={WIDE}/>
      <Push scale={push} max={1.07} origin={[btnX - PANEL.x, btnY - PANEL.y]} style={{left: PANEL.x, top: PANEL.y}}>
        <div style={{position: 'relative', width: PANEL.w, height: PANEL.h, background: surface, borderRadius: T.shape.radius.panel, border: `2px solid ${g.hair}`, overflow: 'hidden'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 28, height: HEAD, padding: '0 40px', borderBottom: `2px solid ${g.hair}`}}>
            <IconTile id={dir.id} size={104} paint={iconPaint}/>
            <div style={{flex: 1}}>
              <div style={{fontFamily: DISPLAY, ...WIDE, fontSize: 36, color: g.ink, lineHeight: 1.15}}>Games near you</div>
              <div style={{fontFamily: TEXT, fontSize: 26, color: g.muted, marginTop: 6}}>Yaba, Lagos · Tonight</div>
            </div>
          </div>
          {ROWS.map((r, i) => {
            const at = ROWS_AT + i * ROW_GAP;
            const p = ramp(frame, [at, at + 24], [0, 1], settle);
            const isBook = r.status === 'available';
            return (
              <div key={r.name} style={{display: 'flex', alignItems: 'center', gap: 28, height: ROW_H, padding: '0 40px', borderBottom: i < ROWS.length - 1 ? `2px solid ${g.hair}` : undefined,
                opacity: ramp(frame, [at, at + 8], [0, 1]), transform: `translateY(${(1 - p) * 48}px)`}}>
                <div style={{position: 'relative', width: 56, height: 56, flex: 'none'}}>
                  {r.status === 'live' && !dir.pixel && <LiveRing frame={frame} from={at + 12} size={56} color={C.pitch}/>}
                  {isBook ? <>
                    <div style={{position: 'absolute', inset: 0, opacity: 1 - booked}}>{icon('available', 56)}</div>
                    <div style={{position: 'absolute', inset: 0, opacity: booked}}>{icon('booked', 56)}</div>
                  </> : icon(r.status, 56)}
                </div>
                <div style={{flex: 1}}>
                  <div style={{fontFamily: TEXT, fontWeight: 600, fontSize: 34, color: g.ink, letterSpacing: '-0.01em'}}>{r.name}</div>
                  <div style={{position: 'relative', fontFamily: TEXT, fontSize: 26, color: g.muted, marginTop: 4, height: 34}}>
                    <span style={{position: 'absolute', left: 0, top: 0, opacity: isBook ? 1 - booked : 1}}>{r.sub}</span>
                    {isBook && <span style={{position: 'absolute', left: 0, top: 0, opacity: booked, color: g.ink}}>You’re in at 7 pm</span>}
                  </div>
                </div>
                {isBook ? (
                  <div style={{width: BTN.w, height: BTN.h, borderRadius: BTN.h / 2, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: TEXT, fontWeight: 600, fontSize: 28,
                    background: mix(C.pitch, (dark ? C.chalk : C.black) as Hex, on * 0.85), color: mix(C.black, (dark ? C.black : C.chalk) as Hex, on), transform: `scale(${1 - 0.03 * press})`}}>
                    {booked < 1 ? 'Book 7 pm' : ''}<span style={{position: 'absolute', opacity: booked}}>{booked > 0 ? 'Booked' : ''}</span>
                  </div>
                ) : <div style={{fontFamily: TEXT, fontWeight: r.status === 'live' ? 600 : 400, fontSize: 28, color: r.status === 'live' ? g.ink : g.muted}}>{r.right}</div>}
              </div>
            );
          })}
        </div>
        <div style={{position: 'absolute', left: t.x - PANEL.x - 34, top: t.y - PANEL.y - 34, width: 68, height: 68, borderRadius: 34, opacity: touchO,
          background: dark ? 'rgba(243,241,234,0.28)' : 'rgba(10,11,10,0.18)', border: `3px solid ${dark ? 'rgba(243,241,234,0.7)' : 'rgba(10,11,10,0.45)'}`,
          transform: `scale(${1 - 0.18 * press})`}}/>
      </Push>
    </AbsoluteFill>
  );
}

// ---------- end: the lockup and the direction ----------

function EndCard({frame, dir, final}: {frame: number; dir: Direction; final?: boolean}) {
  const p = dir.end;
  const ink = p.ink, muted = p.ground === C.black ? T.color.dark.muted : T.color.muted;
  const L = data(dir.id).lockup;
  const f = fit(L.viewBox, 0, 0, 980, 230);
  const left = 120, top = 340 - f.h / 2;
  const cam = ramp(frame, [END - 10, FRAMES], [1.0, 1.1], LINEAR);
  const rise = (at: number) => ({opacity: ramp(frame, [at, at + 10], [0, 1], LINEAR), transform: `translateY(${(1 - ramp(frame, [at, at + 26], [0, 1], settle)) * 34}px)`});
  const rule = ramp(frame, [INFO_AT - 10, INFO_AT + 26], [0, 1], resolveE);
  // The live light pulses on the end card too, wherever the lockup has a round one.
  const lights = L.glyphs.flatMap(g => g.parts.filter(q => q.fill.toUpperCase() === '#22E27A' && Math.abs((q.box[2] - q.box[0]) - (q.box[3] - q.box[1])) < 0.2 * (q.box[2] - q.box[0])));
  return (
    <AbsoluteFill style={{background: p.ground}}>
      <Push scale={cam} max={1.1} origin={[W * 0.36, H * 0.42]} style={{left: 0, top: 0}}>
        <div style={{position: 'relative', width: W, height: H}}>
          <Placed vb={L.viewBox} k={f.k} left={left} top={top}>
            {L.glyphs.map((g, i) => {
              const at = LOCKUP_AT + (i === 0 ? 0 : 6 + i * 4);
              const o = ramp(frame, [at, at + 10], [0, 1], LINEAR);
              const y = (1 - ramp(frame, [at, at + 28], [0, 1], settle)) * (30 / f.k);
              const paint = i === 0 && p.mark ? p.mark : p;
              return <g key={i} opacity={o} transform={`translate(0 ${y})`}><GlyphPaths g={g} paint={paint}/></g>;
            })}
          </Placed>
          <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
            {lights.flatMap((q, n) => [0, 1, 2, 3].map(i => {
              const s = END + 16 + i * 30;
              const pr = ramp(frame, [s, s + 50], [0, 1], settle);
              const cx = left + ((q.box[0] + q.box[2]) / 2 - L.viewBox[0]) * f.k, cy = top + ((q.box[1] + q.box[3]) / 2 - L.viewBox[1]) * f.k, r = ((q.box[2] - q.box[0]) / 2) * f.k;
              return frame < s ? null : <circle key={`${n}.${i}`} cx={cx} cy={cy} r={r * (1 + 2.2 * pr)} fill="none" stroke={C.pitch} strokeWidth={2.5} opacity={0.6 * (1 - ramp(frame, [s, s + 50], [0, 1], LINEAR))}/>;
            }))}
          </svg>
          <div style={{position: 'absolute', left, top: 600, width: (W - 2 * left) * rule, height: 2, background: p.ground === C.black ? T.color.dark.hair : T.color.hair}}/>
          {final ? (
            <>
              <div style={{position: 'absolute', left, top: 640, ...rise(INFO_AT)}}>
                <div style={{fontFamily: TEXT, fontSize: 44, color: ink}}>Find a game near you</div>
              </div>
              <div style={{position: 'absolute', left, top: 732, display: 'flex', gap: 16, ...rise(INFO_AT + 8)}}>
                <div style={{height: 80, padding: '0 36px', borderRadius: 40, background: C.black, color: C.chalk, fontFamily: TEXT, fontWeight: 600, fontSize: 30, display: 'flex', alignItems: 'center'}}>Get the app</div>
                <div style={{height: 80, padding: '0 36px', borderRadius: 40, boxSizing: 'border-box', border: `2px solid ${T.color.hair}`, color: ink, fontFamily: TEXT, fontWeight: 500, fontSize: 30, display: 'flex', alignItems: 'center'}}>Launching in Lagos</div>
              </div>
            </>
          ) : (
            <>
            <div style={{position: 'absolute', left, top: 636, ...rise(INFO_AT)}}>
              <div style={{fontFamily: TEXT, fontSize: 30, color: muted}}>Direction {dir.n}</div>
            </div>
            <div style={{position: 'absolute', left, top: 680, ...rise(INFO_AT + 5)}}>
              <div style={{fontFamily: DISPLAY, ...WIDE, fontSize: 64, color: ink, lineHeight: 1.1}}>{dir.name}</div>
            </div>
            <div style={{position: 'absolute', left, top: 790, width: 1000, ...rise(INFO_AT + 10)}}>
              <div style={{fontFamily: TEXT, fontSize: 30, lineHeight: 1.4, color: muted}}>{dir.line}</div>
            </div>
            <div style={{position: 'absolute', right: left, bottom: 84, ...rise(INFO_AT + 18)}}>
              <div style={{fontFamily: TEXT, fontSize: 24, color: muted}}>Designed by Prodoktiv</div>
            </div>
            </>
          )}
        </div>
      </Push>
    </AbsoluteFill>
  );
}

// ---------- the composition ----------

/** `final` makes the brand's own film: the end card shows the product, not the direction's name and credit. */
export function makeVideo(dir: Direction, sfx: Cue[], {id = `arena-${dir.id}`, final = false}: {id?: string; final?: boolean} = {}) {
  const scenes: Scene[] = [
    {name: 'Hook', from: SCENES.hook[0], to: SCENES.hook[1], dark: true, draw: f => <Hook frame={f} final={final}/>, whipIn: false},
    {name: 'Mark', from: SCENES.mark[0], to: SCENES.mark[1], draw: f => <MarkScene frame={f} dir={dir}/>, blur: dir.blur},
    {name: 'App', from: SCENES.app[0], to: SCENES.app[1], dark: !!dir.pixel, draw: f => <AppScene frame={f} dir={dir}/>},
    {name: 'End', from: SCENES.end[0], to: SCENES.end[1], dark: dir.end.ground === C.black, draw: f => <EndCard frame={f} dir={dir} final={final}/>, whipOut: false},
  ];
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
export {b};
