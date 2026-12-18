// Explainer 02, BOOK A COURT: every moment as a beat. One clock for the picture, the voice-over and the music
// (audio/explainers/02/score.py reads this file through Node).
// 1080x1920 at 30 fps, 116 BPM: 15.52 frames a beat, so a beat lands on the nearest whole frame (b()). The music
// runs on the exact grid; nothing on screen is more than half a frame (17 ms) off it.
// The music's bars start two beats in (BAR0): beats 0 to 2 are a pickup under the hook, so the drop (the phone
// rising), the third tap (Booked) and the button land on downbeats.

export const FPS = 30;
export const BPM = 116;
export const BEAT = (FPS * 60) / BPM; // 15.517 frames
export const b = (beats: number) => Math.round(beats * BEAT);

/** The first downbeat of the music: beats 0 to 2 are its pickup. */
export const BAR0_BEATS = 2;
/** The groove (kick and log drum) drops in with the phone. */
export const DROP_BEATS = 6;
/** The music's last hit, the button, on the tonic. */
export const BUTTON_BEATS = 46;
export const BAR0 = b(BAR0_BEATS);
export const DROP = b(DROP_BEATS);
export const BUTTON = b(BUTTON_BEATS);
export const FRAMES = 765; // 25.5 s: the button at 23.8 s, then the room rings out

/** One chord a bar from BAR0 in E flat major (IV V iii vi IV I vi IV ii V, then I on the button). The pickup is on
 * vi. 'V' is the end bar: B flat 9sus4 resolving to B flat 13. */
export const KEY = 'Eb major';
export const HARMONY = ['Cm', 'Ab', 'Bb', 'Gm', 'Cm', 'Ab', 'Eb', 'Cm', 'Ab', 'Fm', 'V'];

// The fields: Signal and Black, cut on the beat. Every tap flips the field.
export const SIGNAL = '#22E27A';
export const BLACK = '#0A0B0A';

export const TAP1 = b(8); // Football
export const TAP2 = b(16); // 7 pm at Yaba Five
export const TAP3 = b(26); // Pay: Booked

export const SCENES = {
  hook: [0, b(6)],
  sport: [b(6), TAP1],
  list: [TAP1, TAP2],
  court: [TAP2, TAP3],
  booked: [TAP3, b(34)],
  remind: [b(34), b(40)],
  end: [b(40), FRAMES],
} as const;

/** The field colour of each scene. */
export const FIELD: Record<keyof typeof SCENES, string> = {
  hook: SIGNAL, sport: BLACK, list: SIGNAL, court: BLACK, booked: SIGNAL, remind: BLACK, end: SIGNAL,
};

/** Planned hard cuts: the field flips. */
export const CUTS = [SCENES.sport[0], SCENES.list[0], SCENES.court[0], SCENES.booked[0], SCENES.remind[0], SCENES.end[0]];

// Hook: the words land with the voice ("Three taps to book a court"): the 3 slams in on "three", COURT on the first
// downbeat; three tap marks pop on beats 3, 4 and 5.
export const HOOK_WORDS = [0, 11, 19, 24, 28, b(2)]; // 3, TAPS, TO, BOOK, A, COURT
export const HOOK_DOTS = [b(3), b(4), b(5)];
export const PHONE_PEEK = b(4); // the phone starts to rise under the hook
// Sport: the finger comes in for Football.
// List: rows land on eighths after the tap; the camera pushes onto Yaba Five as the voice names it.
export const ROWS_AT = TAP1 + b(0.5);
export const ROW_PUSH = b(11);
// Court: the page slides in on the tap and holds on the court; it scrolls to the price as the split is said; the 10
// players fill in on thirty-seconds; the share lands on "three thousand naira".
export const SCROLL_AT = b(18);
export const PLAYERS_AT = b(18.5);
export const SPLIT_AT = b(20);
export const PAY_CAPTION = b(23);
// Booked: the confirm chime on the tap; the team is told.
export const TEAM_AT = b(30);
// Reminder: Thursday, 6 pm, the notification drops.
export const NOTIFY_AT = b(35);
// End card: the lockup builds, then the line and the buttons.
export const INFO_AT = b(41);

/** The voice-over (audio/explainers/02/vo_lines.json holds the text, start frame and budget of each line). */
export const VO_STARTS = {l1: 6, l2: 97, l3: 183, l4: 275, l5: 382, l6: 418, l7: 540, l8: 627};

/** The sound effects on picture events (score.py synthesises them in E flat major). `duck: true` effects duck with
 * the music under the voice; the rest stay on top. */
export const SFX: {name: string; sound: string; at: number; duck?: boolean}[] = [
  {name: 'three', sound: 'slam', at: HOOK_WORDS[0]},
  {name: 'court', sound: 'thump', at: HOOK_WORDS[5]},
  ...HOOK_DOTS.map((at, i) => ({name: `dot-${i + 1}`, sound: 'dot', at})),
  {name: 'rise', sound: 'whoosh', at: DROP - 8, duck: true},
  {name: 'tap-1', sound: 'tap', at: TAP1},
  {name: 'flip-1', sound: 'flip', at: TAP1, duck: true},
  ...[0, 1, 2, 3].map(i => ({name: `row-${i + 1}`, sound: 'row', at: ROWS_AT + b(i * 0.5)})),
  {name: 'tap-2', sound: 'tap', at: TAP2},
  {name: 'flip-2', sound: 'flip', at: TAP2, duck: true},
  ...Array.from({length: 10}, (_, i) => ({name: `player-${i + 1}`, sound: 'player', at: PLAYERS_AT + b(i * 0.125)})),
  {name: 'split', sound: 'ping', at: SPLIT_AT},
  {name: 'tap-3', sound: 'tap', at: TAP3},
  {name: 'booked', sound: 'chime', at: TAP3},
  {name: 'team', sound: 'pop', at: TEAM_AT},
  {name: 'flip-3', sound: 'flip', at: SCENES.remind[0], duck: true},
  {name: 'notify', sound: 'notify', at: NOTIFY_AT},
  {name: 'lockup', sound: 'land', at: SCENES.end[0]},
];

/** Designed one-frame steps (a digit landing), planned for the jump check. */
export const STEPS: number[] = [];

export const STILLS = [20, b(5), b(7.5), b(9.5), b(14), b(15.6), b(18), b(21), b(25), b(28), b(32), b(36.5), b(39), b(43), FRAMES - 5];
export const THUMBNAIL = b(28);
