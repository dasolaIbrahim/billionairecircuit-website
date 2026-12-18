// Explainer 04, ARENA for venues: every moment as a beat. 1080x1920 at 30 fps, 108 BPM, so a beat is 16 2/3 frames
// and b() rounds to the nearest frame. Ranges are [from, to).
//
// The music's bars start two beats in (BAR0): the first two beats are a keys pickup under "Own a court?", so the
// groove drops with the listing and the end card's last hit lands on a downbeat. Scenes change with slow crossfades
// (XF frames either side of each boundary), not cuts, so a boundary only has to sit near the beat.

export const FPS = 30;
export const BPM = 108;
export const BEAT = (FPS * 60) / BPM; // 16.667 frames
export const b = (beats: number) => Math.round(beats * BEAT);

export const FRAMES = 810; // 27 s
export const BAR0 = b(2);
/** The groove (soft kick and log drum) comes in with the listing. */
export const DROP = b(6);
export const END = b(40);
/** The music's last hit: the tonic chord, then the room. */
export const BUTTON = b(46);
/** One chord a bar from BAR0 in D flat major. 'V' is the end bar: Ab sus resolving to Ab13 into the button. */
export const HARMONY = ['Db', 'Db', 'Bbm', 'Gb', 'Ab', 'Db', 'Bbm', 'Gb', 'Ebm', 'Gb', 'V'];

export const SCENES = {
  hook: [0, b(6)],
  list: [b(6), b(14)],
  map: [b(14), b(22)],
  book: [b(22), b(30)],
  verified: [b(30), b(35)],
  find: [b(35), END],
  end: [END, FRAMES],
} as const;
/** Half the length of a crossfade between scenes. */
export const XF = 9;

// Hook: the deck line lands as the voice asks "Still empty at eight PM?"; the empty slots tick in under the photo.
export const DECK_AT = 24;
export const SLOTS_AT = 36;

// List: the photos, the sports and the price land on the words "photos", "sports", "prices"; then the button.
const L2 = 110; // the line's start (vo_lines.json l2)
export const PHOTOS_AT = L2 + 52;
export const SPORTS_AT = L2 + 74;
export const PRICE_AT = L2 + 86;
export const LIST_TAP = b(12.75);
/** The court name types in while the card settles. */
export const NAME_AT = SCENES.list[0] + 24;

// Map: the other courts fade up, your pin drops, then its card with tonight's slots.
export const COURTS_AT = SCENES.map[0] + 4;
export const PIN_AT = SCENES.map[0] + 22;
export const CARD_AT = SCENES.map[0] + 48;

// Book: 6 pm books on "Bookings come in", then 7, 8 and 9 on the words.
const L4 = 377;
export const BOOK_AT = [L4 + 12, L4 + 28, L4 + 35, L4 + 42];
export const ALL_BOOKED = L4 + 64;

// Verified: the plaque, then the badge on the listing as the voice says "verified".
export const BADGE_AT = SCENES.verified[0] + 16;

// Find: the billboard, then the shelter and the phone.
export const TILES_AT = SCENES.find[0] + 4;

// End card.
export const LOCKUP_AT = END + 4;
export const INFO_AT = END + 40;

/** The voice lines' starts and the most frames each may run (audio/explainers/04/vo_lines.json holds the same). */
export const VO = [
  {id: 'l1', start: 8, max: 88},
  {id: 'l2', start: L2, max: 118},
  {id: 'l3', start: SCENES.map[0] + 10, max: 118},
  {id: 'l4', start: L4, max: 118},
  {id: 'l5', start: SCENES.verified[0] + 8, max: 72},
  {id: 'l6', start: SCENES.find[0] + 8, max: 72},
  {id: 'l7', start: END + 6, max: 90},
];

/** The effects, soft and few, on picture events (audio/explainers/04/score.py makes them in D flat). */
export const SFX: {name: string; sound: string; at: number}[] = [
  {name: 'tap-list', sound: 'tap', at: LIST_TAP},
  {name: 'pin', sound: 'pin', at: PIN_AT + 6},
  ...BOOK_AT.map((at, i) => ({name: `booked-${i + 1}`, sound: 'tick', at})),
  {name: 'verified', sound: 'chime', at: BADGE_AT},
];

export const STILLS = [20, 70, 140, 200, 300, 345, 420, 480, 560, 640, 700, 790];
export const THUMBNAIL = 790;
