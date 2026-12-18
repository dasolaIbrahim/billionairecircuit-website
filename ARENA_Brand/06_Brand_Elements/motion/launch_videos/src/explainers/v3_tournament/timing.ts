// ARENA explainer 03, "Run your own tournament": every moment as a beat. One clock for the picture, the music and the
// effects (audio/explainers/03/score.py reads this file through Node). The voice lines are placed by
// audio/explainers/03/vo_lines.json, written against the same beats.
// 1080x1920 at 30 fps, 112.5 BPM: 16 frames a beat. Ranges are [from, to): from inclusive, to exclusive.
//
// The music's bars start two beats in (BAR0): the hook's first two words ride the pickup, the groove drops as the
// map draws (DROP), the end card lands on a downbeat (END) and the last hit (BUTTON) is the tonic.

export const FPS = 30;
export const BPM = 112.5;
export const BEAT = (FPS * 60) / BPM; // 16 frames
export const b = (beats: number) => Math.round(beats * BEAT);
export const W = 1080, H = 1920;

export const FRAMES = 780; // 26 s
export const BAR0 = b(2);
export const DROP = b(6);
export const END = b(42);
export const BUTTON = b(46);
/** One chord a bar from BAR0, in A minor: Am9 Fmaj9 Dm9 E7sus4 (V, resolving on the end card). The pickup is on V. */
export const HARMONY = ['Am', 'F', 'Dm', 'E', 'Am', 'F', 'Dm', 'E', 'Am', 'F', 'V'];

export const SCENES = {
  open: [0, b(16)],        // the hook, then the map: one continuous shot, the pin carries across
  invite: [b(16), b(22)],  // four teams, twenty players pinged
  sat: [b(22), b(25)],     // Saturday, 4 PM
  bracket: [b(25), b(38)], // the bracket draws itself, the pin lands on the winner
  share: [b(38), END],     // the share card
  end: [END, FRAMES],
} as const;

export const CUTS = [SCENES.invite[0], SCENES.sat[0], SCENES.bracket[0], SCENES.share[0], SCENES.end[0]];

// ---- 1 · hook: RUN / YOUR / OWN / TOURNAMENT, a word an eighth note, then the pin drops under them
export const WORDS_AT = [0, b(0.5), b(1), b(1.5)];
export const RULE_AT = b(2);          // a chalk line draws under the stack, on the first downbeat
export const PIN_DROP = b(2.75);
export const PIN_LAND = b(3.5);
export const DOT_AT = b(4);           // the live light comes on
export const STACK_OUT = b(4.5);      // the words leave, upward
// ---- 2 · map: the pin travels across Lagos; each area lights as the voice names it
export const MAP_AT = b(5);           // the map's lines start drawing
export const LIGHT_AT = [b(7.75), b(9.25), b(10.75), b(12.5)]; // Ikeja, Surulere, Yaba, Lekki, a moment after the voice names each
export const TEAMS_AT = b(13.5);        // "4 TEAMS"
// ---- 3 · invite: twenty players, pinged one after another
export const PING_AT = SCENES.invite[0] + 14;
export const PING_GAP = 2.5;          // frames between players
export const ALL_IN = PING_AT + Math.round(19 * PING_GAP) + 10;
// ---- 4 · Saturday
export const SAT_AT = SCENES.sat[0];
export const SLAB_AT = SAT_AT + 6;
export const RING_AT = SAT_AT + 14;
// ---- 5 · bracket: semis, final, the pin lands on the winner
export const DRAW_AT = SCENES.bracket[0];
export const MATCH_AT = [b(27), b(29), b(31)]; // semi 1, semi 2, final: the score slams in
export const FLY = 14;                // frames after the slam the digits leave for their slots
export const ADVANCE = 24;            // frames after the slam the winner's line starts drawing
export const CHAMP_PIN = b(34);       // the pin lands on the champion
export const CHAMPIONS_AT = CHAMP_PIN + 4;
// ---- 6 · share
export const CARD_AT = SCENES.share[0];
export const SHARE_TAP = SCENES.share[0] + 40;
// ---- 7 · end card
export const LOCKUP_AT = END;
export const INFO_AT = END + 14;

/** The effects, each on its picture event (score.py synthesises them in A minor). `duck` ones dip with the music
 * under the voice; the rest stay on top. */
export const SFX: {name: string; sound: string; at: number; duck?: boolean}[] = [
  ...WORDS_AT.map((at, i) => ({name: `type-${i + 1}`, sound: 'swish', at: at - 2, duck: true})),
  {name: 'rule', sound: 'draw', at: RULE_AT},
  {name: 'pin-land', sound: 'land', at: PIN_LAND},
  {name: 'dot', sound: 'dot', at: DOT_AT},
  {name: 'stack-out', sound: 'swish', at: STACK_OUT - 2, duck: true},
  ...LIGHT_AT.map((at, i) => ({name: `light-${i + 1}`, sound: 'plop', at})),
  ...LIGHT_AT.map((at, i) => ({name: `name-${i + 1}`, sound: 'swish', at: at - 3, duck: true})),
  {name: 'teams', sound: 'hit', at: TEAMS_AT},
  ...Array.from({length: 20}, (_, i) => ({name: `ping-${i + 1}`, sound: 'ping', at: PING_AT + Math.round(i * PING_GAP)})),
  {name: 'all-in', sound: 'chime', at: ALL_IN},
  {name: 'sat', sound: 'swish', at: SAT_AT - 3, duck: true},
  {name: 'slab', sound: 'stamp', at: SLAB_AT + 4},
  {name: 'ring', sound: 'draw', at: RING_AT},
  ...[0, 3, 6, 9, 12, 15, 18, 21].map((d, i) => ({name: `draw-${i + 1}`, sound: 'tick', at: DRAW_AT + 4 + d})),
  ...MATCH_AT.map((at, i) => ({name: `score-${i + 1}`, sound: 'hit', at})),
  ...MATCH_AT.flatMap((at, i) => [0, 3, 6, 9, 12].map((d, j) => ({name: `adv-${i + 1}-${j + 1}`, sound: 'tick', at: at + ADVANCE + d}))),
  {name: 'champ-land', sound: 'land', at: CHAMP_PIN},
  {name: 'crowd', sound: 'crowd', at: CHAMP_PIN - 2, duck: true},
  {name: 'champions', sound: 'swish', at: CHAMPIONS_AT - 3, duck: true},
  {name: 'card', sound: 'swish', at: CARD_AT - 3, duck: true},
  {name: 'share-tap', sound: 'tap', at: SHARE_TAP},
  {name: 'end', sound: 'swish', at: END - 3, duck: true},
  {name: 'end-dot', sound: 'dot', at: END + 12},
];

/** Designed one-frame steps, for the jump check: the score slams and the lights. */
export const STEPS: number[] = [...MATCH_AT, ...LIGHT_AT, CHAMP_PIN];

export const STILLS = [6, 30, 62, 92, 128, 170, 236, 290, 340, 380, 420, 450, 500, 540, 570, 600, 640, 700, 760];
export const THUMBNAIL = 760;
