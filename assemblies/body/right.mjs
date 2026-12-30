/** The brakes and wheels beside the body have only their left corners in the file: see blender/right.mjs. The body itself has both sides. */
import { addRight as add } from '../../blender/right.mjs';

export const addRight = (pack, corners = ['front-left', 'rear-left']) => add(pack, corners);
