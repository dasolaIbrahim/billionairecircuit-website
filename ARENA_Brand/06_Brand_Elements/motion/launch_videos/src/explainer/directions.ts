import type {ComponentType} from 'react';
import {C, type Paint} from '../arena/parts';
import {BUILDS, type BuildProps, livePinBlur, matchDayBlur, pinBlur} from './builds';

// The seven logo directions for the explainer reels: the same story and clock, each with its own three-step
// explanation (captions here, pictures in builds.tsx). Words in {braces} keep their case in the all-caps captions.

export type Direction = {
  id: string;
  n: number;
  name: string;
  /** The end card's line: the idea in plain words (tools/r2_book.py, "say"). */
  line: string;
  /** Three captions for the three build steps, one or two short lines each. */
  steps: [string[], string[], string[]];
  hero: Paint;
  /** The app icon's tile. */
  icon: Paint;
  end: Paint & {mark?: Paint};
  pixel?: boolean;
  sportPins?: boolean;
  /** Other drawings of the mark to show on the end card. */
  variants?: boolean;
  Build: ComponentType<BuildProps>;
  blur?: (f: number) => number;
};

const chalkEnd: Paint = {ground: C.chalk, ink: C.black, live: C.live, dot: C.pitch};
const onNight: Paint = {ground: C.night, ink: C.chalk, live: C.live, dot: C.live};
const onBlack: Paint = {ground: C.black, ink: C.chalk, live: C.live, dot: C.live};

export const DIRECTIONS: Direction[] = [
  {id: 'd1', n: 1, name: 'Court Lines', hero: onNight, icon: onNight, end: chalkEnd, Build: BUILDS.CourtLines,
    steps: [['Court', 'markings'], ['The key', 'is the A'], ['The E has', 'a lane line']],
    line: 'ARENA, spelled out in the lines painted on a court.'},
  {id: 'd2', n: 2, name: 'Match Day', hero: onBlack, icon: onBlack, end: chalkEnd, Build: BUILDS.MatchDay, blur: matchDayBlur,
    steps: [['Set like a', 'match poster'], ['Two storeys', 'in the {a}'], ['A full stop', 'for game on']],
    line: 'ARENA set big and wide, like a poster for match day, with a two-storey a and a green full stop.'},
  {id: 'd3', n: 3, name: 'Pixel Scoreboard', hero: {ground: C.black, ink: C.pixel, live: C.pixel}, icon: {ground: C.black, ink: C.pixel, live: C.pixel}, pixel: true,
    Build: BUILDS.PixelScoreboard, end: {ground: C.black, ink: C.chalk, live: C.pixel, mark: {ground: C.black, ink: C.pixel, live: C.pixel}},
    steps: [['A map pin', 'in pixels'], ['Its face is', 'a tiny pin'], ['Six faces', 'six statuses']],
    line: 'A map pin made of scoreboard pixels, with a different face for each status in the app.'},
  {id: 'd4', n: 4, name: 'Live Pin', hero: onNight, icon: onNight, end: chalkEnd, Build: BUILDS.LivePin, blur: livePinBlur, sportPins: true,
    steps: [['A map pin'], ['A stadium', 'for a head'], ['A live light', "when it's on"]],
    line: "There's a game near you, and it's on right now."},
  {id: 'd5', n: 5, name: 'Convergence Crest', hero: onBlack, icon: onBlack, end: chalkEnd, Build: BUILDS.ConvergenceCrest,
    steps: [['Four teams'], ['Two', 'semi-finals'], ['One winner', 'lit green']],
    line: 'A tournament bracket, with four teams, two semi-finals and one winner.'},
  {id: 'd6', n: 6, name: 'Pin in the A', hero: onNight, icon: onNight, end: chalkEnd, Build: BUILDS.PinInTheA, blur: pinBlur,
    steps: [["Two A's", 'two jobs'], ['The first A', 'finds a game'], ['The last A', "says it's on"]],
    line: "The first A helps you find a game. The last A says it's on."},
  {id: 'd7', n: 7, name: 'Centre Light', hero: onBlack, icon: onBlack, end: chalkEnd, Build: BUILDS.CentreLight, variants: true,
    steps: [['The centre', 'circle'], ['Seen from the', 'floodlights'], ['The spot', 'lights up']],
    line: 'The centre of the pitch, seen from up in the floodlights. Every game kicks off here.'},
];
