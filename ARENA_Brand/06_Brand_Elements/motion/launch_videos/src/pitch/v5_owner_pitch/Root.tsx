import {Composition} from 'remotion';
import {FPS, FRAMES} from './timing';
import {Video} from './video';

// Pitch 05, ARENA for court owners (the cold-outreach film): its own root, so it renders without touching src/Root.tsx.
//   npx remotion render src/pitch/v5_owner_pitch/index.ts arena-owner-pitch out/arena-final/pitch/ARENA_owner_pitch.mp4
export const COMP_ID = 'arena-owner-pitch';

export const Root = () => <Composition id={COMP_ID} component={Video} durationInFrames={FRAMES} fps={FPS} width={1080} height={1920}/>;
