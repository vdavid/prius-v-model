/** The right side, made from the left one: see blender/right.mjs. */
import { addRight as add } from '../../blender/right.mjs';

export const addRight = (pack, sides = ['front-left-side', 'rear-left-side']) => add(pack, sides);
