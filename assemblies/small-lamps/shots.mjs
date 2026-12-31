/** What blender/stills.mjs draws. */
const near = (name, at, from, fov = 26) => ({ name, at, from, fov, ground: false });
export const SHOTS = [
	near('footwell lamp', [0.419, 0.637, 0.861], [0.48, 0.53, 0.75], 24)
];
