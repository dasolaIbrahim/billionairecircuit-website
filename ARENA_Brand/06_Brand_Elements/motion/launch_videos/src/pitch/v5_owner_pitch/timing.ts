// Pitch 05, ARENA for court owners (the cold-outreach film): every moment as a beat. 1080x1920 at 30 fps, 108 BPM
// like explainer 04, so a beat is 16 2/3 frames and b() rounds to the nearest frame. Ranges are [from, to).
//
// Nine voice lines, one picture each. The music's bars start two beats in (BAR0). The first five bars (the problem:
// the empty court, the calls and the cash) are keys, pad and shaker only; the groove drops on the map, as ARENA comes
// in; the end card sits on V and the last hit lands after the last line. Scenes change with 04's slow slides.

export const FPS = 30;
export const BPM = 108;
export const BEAT = (FPS * 60) / BPM; // 16.667 frames
export const b = (beats: number) => Math.round(beats * BEAT);

export const FRAMES = 1440; // 48 s
export const BAR0 = b(2);
/** The groove (soft kick and log drum) comes in with the map: bar 5 from BAR0. */
export const DROP = b(22);
export const END = b(71);
/** The music's last hit: the tonic chord, then the room. Bar 20 from BAR0. */
export const BUTTON = b(82);
/** One chord a bar from BAR0 in D flat major: minor and unresolved for the problem, home from the drop. 'V' is the end
 * bar: Ab sus resolving to Ab13 into the button. */
export const HARMONY = ['Bbm', 'Gb', 'Bbm', 'Gb', 'Ebm', 'Db', 'Bbm', 'Gb', 'Ab', 'Db', 'Bbm', 'Gb', 'Ebm', 'Db', 'Bbm', 'Gb', 'Ab', 'Db', 'Gb', 'V'];

export const SCENES = {
  hook: [0, b(6)],
  empty: [b(6), b(12)],
  calls: [b(12), DROP],
  map: [DROP, b(31)],
  list: [b(31), b(41)],
  book: [b(41), b(52)],
  today: [b(52), b(63)],
  verified: [b(63), END],
  end: [END, FRAMES],
} as const;

// The voice lines' starts (audio/pitch/05/vo_lines.json holds the same). Each starts 10 to 12 frames into its scene.
const L = {l1: 10, l2: SCENES.empty[0] + 10, l3: SCENES.calls[0] + 12, l4: SCENES.map[0] + 12, l5: SCENES.list[0] + 12,
  l6: SCENES.book[0] + 12, l7: SCENES.today[0] + 12, l8: SCENES.verified[0] + 10, l9: END + 12};

// Picture events on the words (offsets are the words' starts in each take, from Whisper's word timestamps).
// 1 hook: "in Lagos?" lands on its words.
export const LAGOS_AT = L.l1 + 32;
// 2 empty: the clock runs to eight on "eight", the slots read Empty on "empty".
export const CLOCK_AT = SCENES.empty[0] + 6;
export const EMPTY_AT = L.l2 + 27;
export const EIGHT_AT = L.l2 + 49;
// 3 calls: missed calls, then the messages, then the cash.
export const CALLS_AT = L.l3 + 44;
export const MESSAGES_AT = L.l3 + 68;
export const CASH_AT = L.l3 + 88;
// 4 map: the other arenas fade up, your pin drops on "puts your arena", lights on "map"; then the players nearby.
export const COURTS_AT = SCENES.map[0] + 4;
export const PIN_AT = L.l4 + 6;
export const LIGHT_AT = L.l4 + 38;
export const PLAYERS_AT = L.l4 + 54;
export const CARD_AT = L.l4 + 80;
// 5 list: the owner splash, Start tapped on "minutes", then the new-arena form: pitches, sports, price, hours.
export const START_TAP = L.l5 + 20;
export const FORM_AT = START_TAP + 5;
export const PITCHES_AT = L.l5 + 43;
export const SPORTS_AT = L.l5 + 62;
export const PRICE_AT = L.l5 + 76;
export const HOURS_AT = L.l5 + 93;
// 6 book: 8 pm picked on "book", the pay sheet; card, transfer, USSD on the words; paid and booked; then Earnings.
export const PICK_AT = L.l6 + 6;
export const SHEET_AT = L.l6 + 20;
export const METHOD_AT = [L.l6 + 32, L.l6 + 50, L.l6 + 72];
export const PAY_TAP = L.l6 + 88;
export const PAID_AT = L.l6 + 95;
export const EARN_AT = L.l6 + 104;
export const PAIDOUT_AT = L.l6 + 120;
// 7 today: a phone booking added (Save on "calendar"), then Today: who's playing, then who's late.
export const NAME_AT = SCENES.today[0] + 8;
export const HOUR_AT = L.l7 + 18;
export const SAVE_TAP = L.l7 + 40;
export const TODAY_AT = L.l7 + 50;
export const LIVE_AT = L.l7 + 82;
export const LATE_AT = L.l7 + 110;
// 8 verified: the tick on the pin as the voice says "verified", then the arena card with its Verified label.
export const BADGE_AT = L.l8 + 4;
export const LABEL_AT = L.l8 + 28;
// 9 end card: the lockup, "Fill your arenas" on its words, the reply pill on "Reply", then "Launching in Lagos".
export const LOCKUP_AT = END + 4;
export const FILL_AT = L.l9 - 4;
export const REPLY_AT = L.l9 + 70;
export const LAUNCH_AT = L.l9 + 94;

/** The voice lines' starts and the most frames each may run. */
export const VO = [
  {id: 'l1', start: L.l1, max: 80},
  {id: 'l2', start: L.l2, max: 80},
  {id: 'l3', start: L.l3, max: 132},
  {id: 'l4', start: L.l4, max: 128},
  {id: 'l5', start: L.l5, max: 136},
  {id: 'l6', start: L.l6, max: 160},
  {id: 'l7', start: L.l7, max: 150},
  {id: 'l8', start: L.l8, max: 110},
  {id: 'l9', start: L.l9, max: 150},
];

/** The effects, soft and few, on picture events (audio/pitch/05/score.py makes them in D flat). */
export const SFX: {name: string; sound: string; at: number}[] = [
  {name: 'pin', sound: 'pin', at: PIN_AT + 10},
  {name: 'tap-start', sound: 'tap', at: START_TAP},
  {name: 'tap-pay', sound: 'tap', at: PAY_TAP},
  {name: 'booked-1', sound: 'tick', at: PAID_AT},
  {name: 'tap-save', sound: 'tap', at: SAVE_TAP},
  {name: 'booked-2', sound: 'tick', at: SAVE_TAP + 6},
  {name: 'verified', sound: 'chime', at: BADGE_AT + 4},
];

/** The review strip: twelve frames on the voice beats, each a little after its key word. */
export const STILLS = [62, 165, 318, 468, 545, 640, 760, 830, 915, 1005, 1120, 1335];
export const THUMBNAIL = 1400;
