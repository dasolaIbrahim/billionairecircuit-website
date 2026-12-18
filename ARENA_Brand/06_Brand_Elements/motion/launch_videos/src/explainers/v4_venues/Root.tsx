import {Composition} from 'remotion';
import {FPS, FRAMES} from './timing';
import {Video} from './video';

// Explainer 04, ARENA for venues: its own root, so it renders without touching src/Root.tsx.
//   npx remotion render src/explainers/v4_venues/index.ts explainer-04-venues out/arena-final/explainers/ARENA_explainer_04_venues.mp4
export const COMP_ID = 'explainer-04-venues';

export const Root = () => <Composition id={COMP_ID} component={Video} durationInFrames={FRAMES} fps={FPS} width={1080} height={1920}/>;
