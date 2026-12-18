// Every frame of the ARENA product reel as a beat (references/story.md, "Script"). One clock for all seven
// directions: the same product story, branded seven ways. 1080x1920 at 30 fps, 120 BPM: 15 frames a beat.
// Ranges are [from, to): from inclusive, to exclusive.

export const FPS = 30;
export const BPM = 120;
export const BEAT = (FPS * 60) / BPM; // 15 frames
export const b = (beats: number) => Math.round(beats * BEAT);
export const MASTER_SCALE = 1;

export const FRAMES = b(52); // 26 s
/** The beat drops as you book. */
export const DROP = b(24);
/** The end card lands on the tonic. */
export const END = b(46);

export const SCENES = {
  hook: [0, b(6)],
  find: [b(6), b(16)],
  who: [b(16), b(24)],
  book: [b(24), b(32)],
  play: [b(32), b(40)],
  share: [b(40), END],
  end: [END, FRAMES],
} as const;

export const CUTS = [SCENES.find[0], SCENES.who[0], SCENES.book[0], SCENES.play[0], SCENES.share[0], SCENES.end[0]];

// Hook: the notification drops in.
export const NOTIFY_AT = b(2);
// Find: the phone rises, pins drop, the sheet opens on Yaba Court.
export const PHONE_AT = SCENES.find[0];
export const PINS_AT = SCENES.find[0] + 22;
export const SHEET_AT = b(12);
// Who's on: the cards land one by one.
export const CARDS_AT = SCENES.who[0] + 6;
// Book: the finger picks 7 pm, then taps Book.
export const PICK_AT = b(26.4);
export const TAP_AT = b(28.6);
export const TOAST_AT = TAP_AT + 12;
// Play: the score ticks over.
export const GOAL_AT = b(37);
// Share: friends gather round the result.
export const FRIENDS_AT = SCENES.share[0] + 14;
export const INFO_AT = END + 12;

/** Designed one-frame steps, planned for the jump check. */
export const STEPS: number[] = [];

export const STILLS = [b(3), b(9), b(14), b(20), b(26.8), b(30), b(35), b(38.5), b(43), b(45), b(49), b(51.5)];
export const THUMBNAIL = b(51.5);
