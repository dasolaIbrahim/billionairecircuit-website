// The ARENA product reel's sound map (references/sound.md): one track for all seven directions, so they compare like
// with like. Read by src/arena-dN/audio/cues.mjs.
import {BPM, CARDS_AT, DROP, END, FPS, FRAMES, FRIENDS_AT, GOAL_AT, NOTIFY_AT, PICK_AT, PINS_AT, SCENES, SHEET_AT, TAP_AT, TOAST_AT} from './timing.ts';

export const MUSIC = {fps: FPS, bpm: BPM, frames: FRAMES, drop: DROP, end: END, key: 'F major', preset: 'punchy'};

export const sfxFor = () => [
  {name: 'notify', sound: 'ping', at: [NOTIFY_AT], level: -33},
  {name: 'phone', sound: 'step', at: [SCENES.find[0] + 4], level: -35},
  {name: 'pins', sound: 'flip', at: [0, 1, 2, 3, 4].map(i => PINS_AT + i * 5), level: -37},
  {name: 'sheet', sound: 'step', at: [SHEET_AT], level: -35},
  {name: 'cards', sound: 'tick', at: [0, 8, 12, 18].map(i => CARDS_AT + i), level: -36},
  {name: 'pick', sound: 'tick', at: [PICK_AT], level: -34},
  {name: 'press', at: [TAP_AT], level: -33},
  {name: 'booked', sound: 'ping', at: [TOAST_AT], level: -34},
  {name: 'goal', sound: 'chime', at: [GOAL_AT], level: -42},
  {name: 'friends', sound: 'letter', at: [0, 1, 2, 3].map(i => FRIENDS_AT + i * 5), level: -37},
  {name: 'thump', at: [END], level: -46},
];
