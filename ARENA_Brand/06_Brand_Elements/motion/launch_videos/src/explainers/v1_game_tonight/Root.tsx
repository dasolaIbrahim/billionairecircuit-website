import {Composition} from 'remotion';
import {COMPOSITION} from './video';

// Explainer 01 of 4, GAME TONIGHT? (cinematic night). Its own entry point, so the shared src/Root.tsx stays untouched:
//   npx remotion render src/explainers/v1_game_tonight/index.ts explainer-01-game-tonight out/arena-final/explainers/ARENA_explainer_01_game_tonight.mp4
export const Root = () => <Composition {...COMPOSITION}/>;
