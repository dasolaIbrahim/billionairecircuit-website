// The ARENA explainer sound map (references/sound.md): one track for all seven reels so they compare like with like,
// and each direction's own effects on the frames its explain steps happen. Read by src/arena-dN/audio/cues.mjs.
import {CARD_AT, COUNT_AT, DROP, END, FRAMES, FPS, BPM, NOTIFY_AT, PINS_AT, STATUS_AT, STATUS_LEN} from './timing.ts';

export const MUSIC = {fps: FPS, bpm: BPM, frames: FRAMES, drop: DROP, end: END, key: 'F major', preset: 'punchy'};

const SIG = {
  d1: [{name: 'draw', sound: 'letter', at: [94, 116, 138, 160], level: -38}, {name: 'fill', sound: 'tick', at: [198], level: -36}, {name: 'move', sound: 'step', at: [290], level: -37}],
  d2: [{name: 'slam', sound: 'land', at: [0, 1, 2, 3, 4].map(i => 100 + i * 8), level: -34}, {name: 'zoom', sound: 'step', at: [194], level: -37}],
  d3: [{name: 'scan', sound: 'letter', at: Array.from({length: 8}, (_, j) => 100 + j * 12), level: -40}, {name: 'face', sound: 'tick', at: [300, 312, 324, 336, 348], level: -38}],
  d4: [{name: 'pin', sound: 'land', at: [152], level: -34}, {name: 'zoom', sound: 'step', at: [196], level: -37}],
  d5: [{name: 'team', sound: 'tick', at: [100, 110, 120, 130], level: -38}, {name: 'semi', sound: 'tick', at: [198, 214], level: -37}, {name: 'final', sound: 'step', at: [300], level: -36}],
  d6: [{name: 'rise', sound: 'letter', at: [0, 1, 2, 3, 4].map(i => 96 + i * 5), level: -40}, {name: 'pin', sound: 'land', at: [230], level: -34}, {name: 'pan', sound: 'step', at: [290], level: -37}],
  d7: [{name: 'ring', sound: 'tick', at: [108, 196], level: -37}, {name: 'split', sound: 'step', at: [240], level: -35}],
};

export const sfxFor = (id) => [
  {name: 'card', sound: 'ping', at: [CARD_AT], level: -36},
  {name: 'count', sound: 'tick', at: [...COUNT_AT], level: -38},
  ...SIG[id],
  {name: 'light', sound: 'chime', at: [DROP], level: -42},
  {name: 'notify', sound: 'ping', at: [NOTIFY_AT], level: -38},
  {name: 'pins', sound: 'flip', at: [0, 1, 2, 3, 4, 5].map(i => PINS_AT + i * 5), level: -41},
  {name: 'status', sound: 'tick', at: [1, 2, 3, 4, 5].map(i => STATUS_AT + i * STATUS_LEN), level: -40},
  {name: 'thump', at: [END], level: -41},
];
