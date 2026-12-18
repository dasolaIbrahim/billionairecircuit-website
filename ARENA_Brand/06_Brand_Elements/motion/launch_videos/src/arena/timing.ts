// Every frame of the ARENA launch videos as a beat (references/story.md, "Script"). One clock for all seven
// directions, so the team compares like with like. Ranges are [from, to): from inclusive, to exclusive.

export const FPS = 60;
export const BPM = 120;
export const BEAT = (FPS * 60) / BPM; // 30 frames
export const b = (beats: number) => Math.round(beats * BEAT);

export const FRAMES = b(24); // 12 s
/** The beat drops here: the live light lands in the mark. */
export const DROP = b(10);
/** The end card lands here, on the tonic. */
export const END = b(20);

export const SCENES = {
  hook: [0, b(6)],
  mark: [b(6), b(14)],
  app: [b(14), END],
  end: [END, FRAMES],
} as const;

/** Hard cuts on purpose, for the jump and energy checks. */
export const CUTS = [SCENES.mark[0], SCENES.app[0], SCENES.end[0]];

export const CAPTIONS = {
  hook: [
    {text: 'You want a game tonight', from: -10, to: b(2.6)},
    {text: "There's one on near you", from: b(3), to: b(5.5)},
  ],
  app: {text: "See who's playing and book a slot", from: b(14.3), to: b(19.3)},
};

// Hook: the live card rises, its player count ticks up on the beat, the live ring pulses every beat.
export const CARD_AT = b(1);
export const COUNT_AT = [b(2.5), b(3.5), b(4.5)];

// Mark: the signature move builds over BUILD, the light lands on DROP, then the mark shrinks into its app icon.
export const BUILD = [b(6), DROP] as const;
export const SHRINK = [b(12), b(13.4)] as const;

// App: rows arrive one by one, the pointer books the free slot.
export const ROWS_AT = b(14) + 6;
export const ROW_GAP = 6;
export const PRESS = b(17);

// End card: the lockup assembles, the direction's name and idea follow.
export const LOCKUP_AT = END;
export const INFO_AT = END + 20;

/** Designed one-frame steps (a digit landing). Filled per direction in its timing file if needed. */
export const STEPS: number[] = [...COUNT_AT.map(f => f + 6)];

export const STILLS = [b(1.5), b(4.5), b(7), b(8.5), b(10.5), b(12.6), b(13.6), b(16), b(18.5), b(21), b(23.5)];
export const THUMBNAIL = b(23.5);
