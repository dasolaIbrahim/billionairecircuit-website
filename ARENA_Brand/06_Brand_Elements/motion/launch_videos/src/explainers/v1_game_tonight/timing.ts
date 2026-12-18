// Explainer 01, GAME TONIGHT?: every frame as a beat. One clock for the picture, the music cue and the voice-over
// (audio/explainers/01/vo_lines.json places its lines on these beats; audio/explainers/01/music.py reads this file).
// 1080x1920 at 30 fps, 112.5 BPM: 16 frames a beat, a bar every 64 frames. Ranges are [from, to).
//
// The music's bars start two beats in (BAR0): beats 0 to 2 are a pickup, a ball bouncing under "Game tonight?", so
// every cut and the music's last hit land on a downbeat.

export const FPS = 30;
export const BPM = 112.5;
export const BEAT = (FPS * 60) / BPM; // 16 frames
export const b = (beats: number) => Math.round(beats * BEAT);

export const FRAMES = 780; // 26 s
/** The first downbeat: the bounce pickup is beats 0 to 2. */
export const BAR0 = b(2);
/** The groove drops in with the courts from above. */
export const DROP = b(6);
/** The end card lands on a downbeat. */
export const END = b(42);
/** The music's last hit, on the tonic. */
export const BUTTON = b(46);
/** A minor at 112.5: i VI iv V (Am9 Fmaj9 Dm9 E7), one chord a bar from BAR0; the end bar is V, the button i. */
export const KEY = 'A minor';
export const HARMONY = ['Am', 'Am', 'F', 'Dm', 'E', 'Am', 'F', 'Dm', 'E', 'F', 'V'];

export const SCENES = {
  hook: [0, b(6)],          // 0–3.2 s   the floodlit court, the question, the notification
  find: [b(6), b(14)],      // 3.2–7.5   the courts from above, live pins, Yaba Court's card
  join: [b(14), b(22)],     // 7.5–11.7  who's on court, two spots left, Join
  play: [b(22), b(30)],     // 11.7–16   the shot going up, the score ticking
  final: [b(30), b(34)],    // 16–18.1   the fog court, the final score, saved, Share
  share: [b(34), END],      // 18.1–22.4 the story on a phone, friends tap in
  end: [END, FRAMES],       // 22.4–26   the lockup on the empty court
} as const;

export const CUTS = [SCENES.find[0], SCENES.join[0], SCENES.play[0], SCENES.final[0], SCENES.share[0], SCENES.end[0]];

// Hook: the notification drops in as "Want a game tonight? There's one on near you" ends.
export const NOTIFY_AT = b(3.5);
// Find: four pins land on the beat, the count climbs, Yaba Court's card rises and the camera leans in.
export const PINS_AT = [b(7), b(7.5), b(8), b(9)];
export const COUNT_AT = b(8);
export const SHEET_AT = b(11);
// Join: the card lands, faces pop in, the finger taps Join on "join", and your face takes a spot.
export const CARD_AT = SCENES.join[0] + 4;
export const TAP_AT = b(19.5);
export const IN_AT = TAP_AT + 6;
// Play: the score ticks twice; the crowd goes up on the second.
export const TICKS = [b(25), b(27.5)];
// Final: the score lands with the cut, "saved" a beat later, then the finger presses Share.
export const SAVED_AT = b(31);
export const SHARE_AT = b(32.5);
// Share: the story posts, then friends tap in one by one.
export const STORY_AT = SCENES.share[0];
export const FRIENDS_AT = [b(35.5), b(36.5), b(37.5)];
export const COUNT2_AT = b(39);
export const INFO_AT = END + 12;

/** The sound effects on picture events (audio/explainers/01/music.py synthesises them in A minor). `duck`: the effect
 * ducks with the music under the voice (ambience, whooshes, the crowd); the rest sit on top. */
export const SFX: {name: string; sound: string; at: number; duck?: boolean}[] = [
  ...[0, 1, 2, 3, 4, 5].map(i => ({name: `bounce-${i + 1}`, sound: 'bounce', at: b(i), duck: true})),
  {name: 'murmur-1', sound: 'murmur', at: 0, duck: true},
  ...CUTS.map((at, i) => ({name: `whoosh-${i + 1}`, sound: 'whoosh', at: at - 7, duck: true})),
  {name: 'notify', sound: 'notify', at: NOTIFY_AT},
  ...PINS_AT.map((at, i) => ({name: `pin-${i + 1}`, sound: 'pin', at})),
  {name: 'sheet', sound: 'swipe', at: SHEET_AT, duck: true},
  ...[0, 6, 10, 14].map((d, i) => ({name: `card-${i + 1}`, sound: 'card', at: CARD_AT + 4 + d})),
  {name: 'join', sound: 'tap', at: TAP_AT},
  {name: 'in', sound: 'chime', at: IN_AT},
  {name: 'murmur-2', sound: 'murmur', at: SCENES.play[0] - 4, duck: true},
  ...TICKS.map((at, i) => ({name: `tick-${i + 1}`, sound: 'tick', at})),
  {name: 'crowd', sound: 'crowd', at: TICKS[1] - 2, duck: true},
  {name: 'final', sound: 'thud', at: SCENES.final[0]},
  {name: 'saved', sound: 'card', at: SAVED_AT},
  {name: 'share', sound: 'tap', at: SHARE_AT},
  {name: 'post', sound: 'swipe', at: STORY_AT + 4, duck: true},
  ...FRIENDS_AT.map((at, i) => ({name: `friend-${i + 1}`, sound: 'pop', at})),
  {name: 'count', sound: 'card', at: COUNT2_AT},
];

/** Designed one-frame steps, planned for the jump check. */
export const STEPS: number[] = [];

export const STILLS = [b(2), b(5), b(8.5), b(12.5), b(17), b(20.5), b(26), b(29), b(32), b(36), b(40), b(44), b(48)];
export const THUMBNAIL = b(47);
