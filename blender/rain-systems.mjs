/**
 * Where rain.mjs pours, and what it looks at. All in the car's millimeters: left, up, front.
 *
 * - `box`: the piece of the car that's looked at, two corners. `voxel`: the cubes' edge. A gap narrower than that is closed.
 * - `pour`: `'sky'` rains on everything from above. `{ outside, behind, y, z: [from, to] }`: onto the outer face of the part `outside`, at height `y`, on the
 *   side of the skin `behind` that the glass is on. `{ line: [a, b] }`: along a line.
 * - `dry`: places where no water may get, as boxes. The way in is traced, closed, and the next one looked for.
 *   `most`: how many times that is done, 6 when left out.
 * - `drains`: where the real one lets water out, with the reason we think so. `fold`: it does so between these two sheets, for `drips` in flow.mjs.
 * - `narrow`: tests with finer cubes whose holes in a fold are narrower than this one's cubes. They're opened here, on both sides of the car.
 *   `out`: the height below which water is gone.
 */
const DOOR = ['body', 'doors', 'glass', 'body-shell', 'cabin-trim'];
const slot = (door, [z0, z1], what) => ({ outside: `${door}-window-left`, behind: `${door}-left`, y: 1000, z: [z0, z1], what });

export const RAIN = {
	'front-door-slot': {
		name: 'Front left door: rain that runs down the glass into the door', assemblies: DOOR, voxel: 2, box: [[560, 240, -200], [890, 1100, 980]],
		pour: slot('front-door', [-40, 760]), out: 262,
		dry: [{ name: 'the room between film and lining', box: [[731, 450, 200], [741, 540, 540]] }, { name: 'the cabin', box: [[560, 380, 0], [680, 900, 800]] }],
		drains: [{ name: "Slots in the door's lowest edge", y: 290, fold: { skin: 'front-door-left', frame: 'front-door-inner-frame-left', axis: 0, y: 345 }, why: 'US 7,115,322 and photos of doors: drain holes in the lower fold' }]
	},
	'rear-door-slot': {
		name: 'Rear left door: rain that runs down the glass into the door', assemblies: DOOR, voxel: 2, box: [[540, 270, -1330], [880, 1130, -90]],
		pour: { ...slot('rear-door', [-860, -200]), y: 1040 }, out: 285,
		dry: [{ name: 'the cabin', box: [[540, 480, -850], [650, 950, -200]] }],
		drains: [{ name: "Slots in the door's lowest edge", y: 318, fold: { skin: 'rear-door-left', frame: 'rear-door-inner-frame-left', axis: 0, y: 360 }, why: 'as in the front door' }]
	},
	'closed-doors': {
		name: 'Rain on the closed left side, from the roof down', assemblies: [...DOOR], voxel: 4, box: [[480, 230, -1320], [900, 1600, 990]],
		pour: 'sky', out: 250,
		dry: [{ name: 'the cabin at the front door', box: [[490, 420, 0], [620, 1250, 700]] }, { name: 'the cabin at the rear door', box: [[490, 520, -850], [600, 1250, -250]] }],
		drains: []
	},
	// The box has to reach above the glass: below it, rain would start in the cabin.
	cowl: {
		name: 'Rain on the windshield and the cowl', assemblies: ['body', 'glass', 'body-shell', 'spark-plug-area', 'climate-cabin', 'dashboard'], voxel: 2.5, box: [[-720, 780, 1060], [720, 1210, 1560]],
		pour: 'sky', out: 800,
		dry: [{ name: 'the cabin, behind the front wall', box: [[-600, 800, 1062], [600, 860, 1090]] }, { name: "the cabin air's inlet", box: [[-140, 850, 1062], [150, 880, 1090]] }, { name: 'above the engine', box: [[-300, 800, 1300], [300, 850, 1500]] }],
		drains: [{ name: "The tray's two ends", y: 880, why: 'it has to run off sideways, since the engine is in front and the cabin behind' }]
	},
	tailgate: {
		name: 'Rain on the closed tailgate', assemblies: ['body', 'glass', 'body-shell', 'tailgate', 'cabin-trim'], voxel: 3, box: [[-720, 560, -2330], [720, 1600, -1740]],
		pour: 'sky', out: 600,
		dry: [{ name: 'the luggage room', box: [[-500, 700, -2030], [500, 1250, -1800]] }],
		drains: [{ name: "Holes in the tailgate's lowest edge", y: 665, fold: { skin: 'tailgate', frame: 'tailgate-inner-frame', axis: 2, y: 682 }, why: 'as in the doors' }]
	},
	condensate: {
		name: "Water that the evaporator takes out of the air", assemblies: ['climate-cabin', 'cabin-trim', 'body-shell'], voxel: 2, box: [[-330, 235, 820], [230, 840, 1150]],
		pour: { line: [[-140, 640, 1040], [130, 640, 1040]] }, out: 262,
		dry: [{ name: 'the carpet', box: [[-250, 300, 830], [200, 420, 960]] }],
		drains: [{ name: 'The drain hose through the floor', y: 500, at: [-245, 268, 1003], why: 'it has a part number and a photo' }]
	},
	car: {
		name: 'Rain on the whole closed car', assemblies: null, voxel: 8, most: 4, narrow: ['front-door-slot', 'rear-door-slot', 'tailgate'], box: [[-960, 150, -2340], [960, 1640, 2330]],
		pour: 'sky', out: 180,
		dry: [{ name: 'the front of the cabin', box: [[-450, 500, 0], [450, 1150, 600]] }, { name: 'the rear of the cabin', box: [[-450, 600, -1700], [450, 1150, -900]] }],
		drains: []
	}
};
