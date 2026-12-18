// The 15 s cut-down of the ARENA product reel: hook, find, book, play and the end card, with its own voice-over and
// its own edit of the music. Same 112.5 BPM grid as timing.ts (16 frames a beat at 30 fps), same picture. The music's
// bars start two beats in (BAR0); the cuts into Book, Play and the end card and the music's last hit land on downbeats.

export const FPS = 30;
export const BPM = 112.5;
export const BEAT = (FPS * 60) / BPM; // 16 frames
export const b = (beats: number) => Math.round(beats * BEAT);
export const MASTER_SCALE = 1;

export const FRAMES = 450; // 15 s
export const BAR0 = b(2);
/** The groove drops in as the pins land. */
export const DROP = b(6);
export const END = b(22);
export const BUTTON = b(26);
/** One chord a bar from BAR0 (V is the end bar, C9sus4 resolving to C13); the pickup is on V, the button on I. */
export const HARMONY = ['F', 'F', 'Dm', 'Gm', 'Gm', 'V'];

export const SCENES = {
  hook: [0, b(4)],
  find: [b(4), b(10)],
  book: [b(10), b(18)],
  play: [b(18), END],
  end: [END, FRAMES],
} as const;

export const CUTS = [SCENES.find[0], SCENES.book[0], SCENES.play[0], SCENES.end[0]];

export const NOTIFY_AT = b(1.5);
export const PHONE_AT = SCENES.find[0];
export const PINS_AT = SCENES.find[0] + 18;
export const SHEET_AT = SCENES.find[0] + 56;
export const PICK_AT = SCENES.book[0] + 22;
export const TAP_AT = SCENES.book[0] + 80; // Book is tapped as the voice says "naira", the toast lands on "you're in"
export const TOAST_AT = TAP_AT + 12;
export const GOAL_AT = SCENES.play[0] + 36;
export const INFO_AT = END + 12;
// Not in this cut.
export const CARDS_AT = -1;
export const FRIENDS_AT = -1;

/** Four whole sentences, at least 20 frames apart: the hero's hook, book and end lines and a shorter find. The play
 * beat has no voice; the crowd and "Then go play" on screen carry it. */
export const VO: {id: string; at: number}[] = [
  {id: 'hook', at: 4},
  {id: 'find15', at: SCENES.find[0] + 18},
  {id: 'book', at: SCENES.book[0] + 10},
  {id: 'end', at: END + 1},
];

export const SFX: {name: string; sound: string; at: number}[] = [
  ...CUTS.map((at, i) => ({name: `whoosh-${i + 1}`, sound: 'whoosh', at: at - 7})),
  {name: 'notify', sound: 'notify', at: NOTIFY_AT},
  ...[0, 1, 2, 3, 4].map(i => ({name: `pin-${i + 1}`, sound: 'pin', at: PINS_AT + i * 5})),
  {name: 'sheet', sound: 'swipe', at: SHEET_AT},
  {name: 'pick', sound: 'tap', at: PICK_AT},
  {name: 'press', sound: 'tap', at: TAP_AT},
  {name: 'booked', sound: 'chime', at: TAP_AT + 4},
  {name: 'goal', sound: 'crowd', at: GOAL_AT - 2},
];

export const STEPS: number[] = [];
export const STILLS = [b(2.5), b(7), b(9), b(12), b(15.5), b(20.5), b(24), b(28)];
export const THUMBNAIL = b(28);
