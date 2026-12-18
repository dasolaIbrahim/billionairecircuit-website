import {Composition} from 'remotion';
import {COMP_ID, Video} from './video';
import {FPS, FRAMES, H, W} from './timing';

// Video 3 has its own entry point (index.ts) and root, so it renders without touching src/Root.tsx:
//   npx remotion render src/explainers/v3_tournament/index.ts arena-explainer-03 out/arena-final/explainers/ARENA_explainer_03_tournament.mp4
export const Root = () => <Composition id={COMP_ID} component={Video} durationInFrames={FRAMES} fps={FPS} width={W} height={H}/>;
