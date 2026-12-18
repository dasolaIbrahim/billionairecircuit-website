import type {ComponentType} from 'react';
import {C, type Paint} from './parts';
import {HEROES, livePinBlur, matchDayBlur, pinBlur, type SigProps} from './signatures';

// The seven logo directions, each its lead option. The same story and clock for all; only the mark, its colours and
// its signature move change.

export type Direction = {
  id: string;
  n: number;
  name: string;
  /** One plain line for the end card: the idea, so the team can weigh it. */
  line: string;
  /** The mark scene shows the whole wordmark (true) or the symbol. */
  word: boolean;
  hero: Paint;
  /** The end card's ground and colours; `mark` paints the symbol when it differs from the word. */
  end: Paint & {mark?: Paint};
  /** The app screen on an ink ground, with the pixel poses as status icons. */
  pixel?: boolean;
  Hero: ComponentType<SigProps>;
  blur?: (f: number) => number;
};

const chalkEnd: Paint = {ground: C.chalk, ink: C.black, live: C.live, dot: C.pitch};
const onNight: Paint = {ground: C.night, ink: C.chalk, live: C.live};
const onBlack: Paint = {ground: C.black, ink: C.chalk, live: C.live};

export const DIRECTIONS: Direction[] = [
  {id: 'd1', n: 1, name: 'Court Lines', word: true, hero: onNight, end: chalkEnd, Hero: HEROES.CourtLines,
    line: 'ARENA drawn in court lines. The A is the painted key, the E’s middle arm a lane line.'},
  {id: 'd2', n: 2, name: 'Match Day', word: true, hero: {ground: C.black, ink: C.chalk, live: C.live, dot: C.live}, end: chalkEnd, Hero: HEROES.MatchDay, blur: matchDayBlur,
    line: 'Set big and heavy like a match-day poster: a two-storey a and a green full stop. Game on.'},
  {id: 'd3', n: 3, name: 'Pixel Scoreboard', word: false, hero: {ground: C.black, ink: C.pixel, live: C.pixel}, pixel: true, Hero: HEROES.PixelScoreboard,
    end: {ground: C.black, ink: C.chalk, live: C.pixel, mark: {ground: C.black, ink: C.pixel, live: C.pixel}},
    line: 'A map pin made of scoreboard pixels. It changes face for each status in the app.'},
  {id: 'd4', n: 4, name: 'Live Pin', word: false, hero: onNight, end: chalkEnd, Hero: HEROES.LivePin, blur: livePinBlur,
    line: 'A pin whose head is a stadium with the pitch inside. The live light sits at its shoulder.'},
  {id: 'd5', n: 5, name: 'Convergence Crest', word: false, hero: onBlack, end: chalkEnd, Hero: HEROES.ConvergenceCrest,
    line: 'A tournament bracket read left to right. Four teams, two semi-finals, one winner lit green.'},
  {id: 'd6', n: 6, name: 'Pin in the A', word: true, hero: onNight, end: chalkEnd, Hero: HEROES.PinInTheA, blur: pinBlur,
    line: 'The first A holds a map pin to find a game. The last A holds the live light.'},
  {id: 'd7', n: 7, name: 'Centre Light', word: false, hero: onBlack, end: chalkEnd, Hero: HEROES.CentreLight,
    line: 'The centre circle seen from the floodlights, split by the halfway line, its spot lit.'},
];
