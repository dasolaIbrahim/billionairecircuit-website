// Every frame of the ARENA product reel as a beat (references/story.md, "Script"). One clock for all seven
// directions, for the picture, the voice-over and the music: the same product story, branded seven ways.
// 1080x1920 at 30 fps, 112.5 BPM: 16 frames a beat. Ranges are [from, to): from inclusive, to exclusive.
//
// The music's bars start two beats in (BAR0): the first two beats are a pickup under "Game tonight?", so the cuts into
// Find, Who, Book, Play and the end card, and the music's last hit, all land on a downbeat.

export const FPS = 30;
export const BPM = 112.5;
export const BEAT = (FPS * 60) / BPM; // 16 frames
export const b = (beats: number) => Math.round(beats * BEAT);
export const MASTER_SCALE = 1;

export const FRAMES = 780; // 26 s, 48.75 beats
/** The first downbeat of the music: beats 0 to 2 are its pickup. */
export const BAR0 = b(2);
/** The groove (kick and log drum) drops in with the map. */
export const DROP = b(6);
/** The end card lands on a downbeat. */
export const END = b(42);
/** The music's last hit, the button: the tonic, then the room rings out. */
export const BUTTON = b(46);
/** One chord a bar from BAR0, I vi ii V in F (V is the end bar, C9sus4 resolving to C13); the pickup is on V, the
 * button on I. */
export const HARMONY = ['F', 'F', 'Dm', 'Gm', 'C', 'F', 'Dm', 'Gm', 'C', 'F', 'V'];

export const SCENES = {
  hook: [0, b(6)],
  find: [b(6), b(14)],
  who: [b(14), b(22)],
  book: [b(22), b(30)],
  play: [b(30), b(36)],
  share: [b(36), END],
  end: [END, FRAMES],
} as const;

export const CUTS = [SCENES.find[0], SCENES.who[0], SCENES.book[0], SCENES.play[0], SCENES.share[0], SCENES.end[0]];

// Hook: the notification drops in once "Game tonight? There's one near you" is said.
export const NOTIFY_AT = b(3.5);
// Find: the phone rises, pins drop, the sheet opens on Yaba Court.
export const PHONE_AT = SCENES.find[0];
export const PINS_AT = SCENES.find[0] + 22;
export const SHEET_AT = b(10.5);
// Who's on: the cards land one by one.
export const CARDS_AT = SCENES.who[0] + 6;
// Book: the finger picks 7 pm as the voice says "seven PM", then taps Book as it finishes "naira".
export const PICK_AT = b(24);
export const TAP_AT = b(27.5);
export const TOAST_AT = TAP_AT + 12;
// Play: the score ticks over after "Now go and play"; "Winner stays on" follows the crowd.
export const GOAL_AT = b(32.5);
// Share: friends gather round the result.
export const FRIENDS_AT = SCENES.share[0] + 14;
export const INFO_AT = END + 12;

/** Where each voice-over line starts (audio/vo/vo.json has the lines and their lengths; audio/reel/check.py checks
 * that none overlaps the next or runs past its scene). */
export const VO: {id: string; at: number}[] = [
  {id: 'hook', at: 6},
  {id: 'find', at: SCENES.find[0] + 8},
  {id: 'who', at: SCENES.who[0] + 8},
  {id: 'book', at: SCENES.book[0] + 6},
  {id: 'booked', at: TOAST_AT},
  {id: 'play', at: SCENES.play[0] + 6},
  {id: 'win', at: GOAL_AT + 12},
  {id: 'share', at: SCENES.share[0] + 8},
  {id: 'end', at: END + 1},
];

/** The sound effects on picture events (audio/reel/score.py synthesises them in the music's key). */
export const SFX: {name: string; sound: string; at: number}[] = [
  ...CUTS.map((at, i) => ({name: `whoosh-${i + 1}`, sound: 'whoosh', at: at - 7})),
  {name: 'notify', sound: 'notify', at: NOTIFY_AT},
  ...[0, 1, 2, 3, 4].map(i => ({name: `pin-${i + 1}`, sound: 'pin', at: PINS_AT + i * 5})),
  {name: 'sheet', sound: 'swipe', at: SHEET_AT},
  ...[0, 8, 12, 18].map((d, i) => ({name: `card-${i + 1}`, sound: 'card', at: CARDS_AT + d})),
  {name: 'pick', sound: 'tap', at: PICK_AT},
  {name: 'press', sound: 'tap', at: TAP_AT},
  {name: 'booked', sound: 'chime', at: TAP_AT + 4},
  {name: 'goal', sound: 'crowd', at: GOAL_AT - 2},
  ...[0, 1, 2, 3].map(i => ({name: `friend-${i + 1}`, sound: 'pop', at: FRIENDS_AT + i * 5})),
];

/** Designed one-frame steps, planned for the jump check. */
export const STEPS: number[] = [];

export const STILLS = [b(3), b(4.5), b(9), b(12.5), b(18), b(25), b(28.5), b(31.5), b(34), b(39), b(44), b(48)];
export const THUMBNAIL = b(48);
