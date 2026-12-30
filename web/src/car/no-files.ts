/** Stands in for `node:fs` and `node:path` in blender/couplings.mjs and motions.mjs, which only read files when nobody gives them their lists. */
const none = (): never => {
	throw new Error('The browser has no files');
};
export { none as existsSync, none as readFileSync, none as readdirSync };
export const join = (...parts: unknown[]) => parts.join('/');
