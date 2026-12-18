// Every frame of the ARENA explainer reels as a beat (references/story.md, "Script"). One clock for all seven
// directions, so the team compares like with like. 1080x1920 at 30 fps, 120 BPM: 15 frames a beat.
// Ranges are [from, to): from inclusive, to exclusive.

export const FPS = 30;
export const BPM = 120;
export const BEAT = (FPS * 60) / BPM; // 15 frames
export const b = (beats: number) => Math.round(beats * BEAT);
/** The final render is already 1080x1920: no supersampling. */
export const MASTER_SCALE = 1;

export const FRAMES = b(52); // 26 s
/** The beat drops as the mark completes (its last explain step lands). */
export const DROP = b(24);
/** The end card lands on the tonic. */
export const END = b(46);

export const SCENES = {
  hook: [0, b(6)],
  build: [b(6), b(26)],
  phone: [b(26), b(32.67)],
  map: [b(32.67), b(38)],
  status: [b(38), END],
  end: [END, FRAMES],
} as const;

/** The three explain steps inside the build scene. */
export const STEPS3 = [[b(6), b(12.67)], [b(12.67), b(19.33)], [b(19.33), b(26)]] as const;

export const CUTS = [SCENES.build[0], SCENES.phone[0], SCENES.map[0], SCENES.status[0], SCENES.end[0]];

// Hook: the live card rises, its count rolls up on the beat.
export const CARD_AT = b(1.5);
export const COUNT_AT = [b(3), b(4)];
// Phone: the icon settles, then a notification drops in.
export const NOTIFY_AT = b(29.3);
// Map: markers drop one by one.
export const PINS_AT = SCENES.map[0] + 8;
// Status: six statuses, 20 frames each.
export const STATUS_AT = SCENES.status[0] + 12;
export const STATUS_LEN = 18;
// End card.
export const INFO_AT = END + 14;

/** Designed one-frame steps, planned for the jump check. */
export const STEPS: number[] = [];

export const STILLS = [b(2), b(10), b(16), b(23), b(25.5), b(28), b(31), b(36), b(39.5), b(43), b(48), b(51.5)];
export const THUMBNAIL = b(51.5);
