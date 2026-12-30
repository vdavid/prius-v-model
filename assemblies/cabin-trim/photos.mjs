/** The whole cabin over Toyota UK's photos, by the cameras of assemblies/dashboard/fit: `node blender/photos.mjs cabin-trim --draw`. */
import { cabin } from '../dashboard/photos.mjs';

export { ORIGIN, PHOTOS, SIZES } from '../dashboard/photos.mjs';
export const FIXED = cabin({ hide: ['front-seat-left-back', 'front-seat-right-back'], with: ['dashboard', 'console', 'steering-and-suspension', 'steering-wheel', 'front-seats', 'doors', 'body-shell', 'load-floor', 'pedals'] });
