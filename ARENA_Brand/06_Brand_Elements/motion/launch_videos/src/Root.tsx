import {Composition} from 'remotion';
import {DIRECTIONS} from './explainer/directions';
import {makeProduct, type Manifest} from './product/video';
import * as HERO from './product/timing';
import * as CUT15 from './product/timing15';
import sound from './product/sound.json';
import sound15 from './product/sound-15.json';

// The final brand is Live Pin (D4). Its deliverables:
//   arena-final      the 26 s product reel, with people, voice-over, music and effects
//   arena-final-15   the 15 s cut-down, with its own voice-over and music edit
// arena-d1 … arena-d7 are the earlier per-direction reels, archived: kept so their sources still build, not rendered.
const LIVE_PIN = DIRECTIONS.find(d => d.id === 'd4')!;
const FINAL = [
  makeProduct(LIVE_PIN, {id: 'arena-final', tm: HERO, sound: sound as Manifest}),
  makeProduct(LIVE_PIN, {id: 'arena-final-15', tm: CUT15, sound: sound15 as Manifest}),
];
const ARCHIVED = DIRECTIONS.map(d => makeProduct(d, {id: `arena-${d.id}`, tm: HERO, sound: sound as Manifest}));

export const Root = () => (
  <>
    {FINAL.map(v => <Composition key={v.id} {...v}/>)}
    {ARCHIVED.map(v => <Composition key={v.id} {...v}/>)}
  </>
);
