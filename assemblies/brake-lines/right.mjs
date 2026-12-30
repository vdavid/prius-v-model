/** The right side, made from the left one: see blender/right.mjs. When the lines hang on the axles, the suspension's own right.mjs takes them along. */
import { addRight as add } from '../../blender/right.mjs';

export const addRight = (pack, sides = ['front-left-lines', 'rear-left-lines']) => add(pack, sides);
