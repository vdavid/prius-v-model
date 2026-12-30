/** The right corners, made from the left ones: see blender/right.mjs. */
import { addRight as add } from '../../blender/right.mjs';

export const addRight = (pack, corners = ['front-left', 'rear-left']) => add(pack, corners);
