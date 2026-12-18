// Explainer 02, BOOK A COURT: its own entry point, so it renders without touching src/Root.tsx.
//   npx remotion render src/explainers/v2_book_a_court/index.ts arena-explainer-02 out/arena-final/explainers/ARENA_explainer_02_book_a_court.mp4 --concurrency=2
import {registerRoot} from 'remotion';
import {Root} from './Root';

registerRoot(Root);
