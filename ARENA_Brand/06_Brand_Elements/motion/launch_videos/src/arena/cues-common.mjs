// The ARENA sound map (references/sound.md): one track for all seven videos so they compare like with like, and each
// direction's own effects on the frames its signature move happens. Read by src/arena-dN/audio/cues.mjs.
import {b, BPM, CARD_AT, COUNT_AT, DROP, END, FPS, FRAMES, PRESS, ROW_GAP, ROWS_AT} from './timing.ts';

export const MUSIC = {fps: FPS, bpm: BPM, frames: FRAMES, drop: DROP, end: END, key: 'F major', preset: 'punchy'};

const SIG = {
  d1: [{name: 'draw', sound: 'letter', at: [0, 1, 2, 3, 4].map(i => b(6.4) + i * 9), level: -38}, {name: 'fill', sound: 'tick', at: [b(8.6)], level: -36}],
  d2: [{name: 'slam', sound: 'land', at: [0, 1, 2, 3, 4].map(i => b(6.5) + i * 15), level: -31}],
  d3: [{name: 'scan', sound: 'letter', at: Array.from({length: 9}, (_, j) => b(6.7) + j * 10), level: -39}],
  d4: [{name: 'pin', sound: 'land', at: [b(8.3) + 12], level: -32}],
  d5: [{name: 'bar', sound: 'tick', at: [b(6.2), b(6.2) + 9, b(6.2) + 18, b(6.2) + 27, b(7.3), b(7.8), b(8.5), b(9.2)], level: -38}],
  d6: [{name: 'pin', sound: 'land', at: [b(7.4) + 12], level: -32}, {name: 'rise', sound: 'letter', at: [0, 1, 2, 3, 4].map(i => b(6) + i * 5), level: -40}],
  d7: [{name: 'ring', sound: 'tick', at: [b(6.4), b(7.8)], level: -37}, {name: 'split', sound: 'step', at: [b(8.8)], level: -35}],
};

export const sfxFor = (id) => [
  {name: 'card', sound: 'ping', at: [CARD_AT], level: -36},
  {name: 'count', sound: 'tick', at: [...COUNT_AT], level: -38},
  ...SIG[id],
  {name: 'light', sound: 'chime', at: [DROP], level: -38},
  {name: 'rows', sound: 'flip', at: [0, 1, 2, 3, 4].map(i => ROWS_AT + i * ROW_GAP), level: -41},
  {name: 'press', at: [PRESS], level: -35},
  {name: 'booked', sound: 'ping', at: [PRESS + 15], level: -36},
  {name: 'thump', at: [END], level: -36},
];
