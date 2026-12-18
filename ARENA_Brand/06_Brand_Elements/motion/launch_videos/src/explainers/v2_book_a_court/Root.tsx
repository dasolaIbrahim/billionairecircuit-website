import {Composition} from 'remotion';
import {FPS, FRAMES} from './timing';
import {Explainer02} from './video';

export const Root = () => (
  <Composition id="arena-explainer-02" component={Explainer02} durationInFrames={FRAMES} fps={FPS} width={1080} height={1920}/>
);
