import {Composition} from 'remotion';
import {DIRECTIONS} from './explainer/directions';
import {makeProduct} from './product/video';
import {SFX as S1} from './arena-d1/audio/cues.mjs';
import {SFX as S2} from './arena-d2/audio/cues.mjs';
import {SFX as S3} from './arena-d3/audio/cues.mjs';
import {SFX as S4} from './arena-d4/audio/cues.mjs';
import {SFX as S5} from './arena-d5/audio/cues.mjs';
import {SFX as S6} from './arena-d6/audio/cues.mjs';
import {SFX as S7} from './arena-d7/audio/cues.mjs';

// The seven ARENA product reels (9:16), the same story branded with each logo direction: arena-d1 … arena-d7.
const SFX = [S1, S2, S3, S4, S5, S6, S7];
const VIDEOS = DIRECTIONS.map((d, i) => makeProduct(d, SFX[i]));

export const Root = () => (
  <>
    {VIDEOS.map(v => <Composition key={v.id} {...v}/>)}
  </>
);
