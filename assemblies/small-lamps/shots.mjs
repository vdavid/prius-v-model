/** What blender/stills.mjs draws. */
const near = (name, at, from, fov = 26) => ({ name, at, from, fov, ground: false });
export const SHOTS = [
	near('headlight, from behind', [0.58, 0.77, 1.82], [0.25, 1.0, 1.25], 36),
	near('tail lamp’s board, from the lamp’s side', [0.57, 0.94, -2.0], [0.95, 1.02, -2.2], 26),
	near('front fog lamp’s bulb', [0.527, 0.361, 2.16], [0.65, 0.42, 2.32], 22),
	near('footwell lamp', [0.419, 0.637, 0.861], [0.48, 0.53, 0.75], 24)
];
