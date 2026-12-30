/** What blender/stills.mjs draws. */
const near = (name, at, from, fov = 26) => ({ name, at, from, fov, ground: false });
export const SHOTS = [
	near('radar', [0, 0.7, 2.13], [0.22, 0.82, 2.5]),
	near('reversing camera', [0.098, 0.975, -2.21], [0.25, 0.94, -2.45], 24),
	near('oxygen sensor', [-0.1, 0.32, 0.75], [-0.35, 0.5, 1.05]),
	near('front camera, from below', [0, 1.37, 0.66], [0.12, 1.2, 0.5], 32),
	near('instruments', [0, 1.06, 1.02], [0.45, 1.22, 0.55], 34),
	near('height sensor', [-0.43, 0.37, -1.26], [-0.75, 0.42, -1.1], 24),
	near('key antenna and switches', [0.72, 0.6, 0.2], [1.6, 1.0, 0.9], 40),
	near('crash sensor', [0.482, 0.559, 1.99], [0.62, 0.65, 2.2], 26)
];
