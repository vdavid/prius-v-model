/** The rear axle beam (42101-64010), fitted to photos of used ones. X to the rear, Y to the car's right, Z up, from the middle between its two front bushes. */
const k = (f, points) => Object.fromEntries(Object.entries(points).map(([name, [x, y, where]]) => [name, [x / f, y / f, where]]));
const bush = (side) => (s) => [0, side * s.bushY, 0];
const seat = (side) => (s) => [s.seatX, side * s.seatY, s.seatZ];
const shock = (side) => (s) => [s.shockX, side * s.shockY, s.shockZ];
const hub = (side) => (s) => [s.hubX, side * s.plateY, s.hubZ];
/** A place on the EUR pallet, 1,200 by 800 mm, from the middle of its near edge: `back` and `right`. */
const pallet = (back, right) => (s) => [s.palX + back + s.palTurn * right, s.palY + right - s.palTurn * back, s.palZ];
export const SIZES = { bushY: 560, seatX: 250, seatY: 440, seatZ: [0, 60], hubX: 420, hubZ: [30, 80], plateY: [745, 12], shockX: 480, shockY: 640, shockZ: 60, palX: -30, palY: 0, palZ: [-45, 12], palTurn: [0, 0.05] };
export const PHOTOS = {
	'beam-4.jpg': { size: [640, 480], eye: [-1100, 0, 1150], at: [300, 0, 0], points: k(2.5, {
		palFL: [125, 940, pallet(0, 600)], palFR: [1412, 935, pallet(0, -600)], pal1: [790, 828, pallet(145, 0)], pal2: [790, 793, pallet(186, 0)], pal3: [790, 712, pallet(286, 0)], pal4: [790, 494, pallet(655, 0)], palBL: [310, 494, pallet(655, 600)], palBR: [1248, 490, pallet(655, -600)],
		bushR: [207, 797, bush(1)], bushL: [1370, 800, bush(-1)], seatR: [362, 543, seat(1)], seatL: [1237, 543, seat(-1)]
	}) },
	'beam-1.jpg': { size: [1440, 1080], eye: [-900, 100, 1500], at: [200, 0, 0], points: { bushR: [117, 625, bush(1)], bushL: [1099, 811, bush(-1)], seatR: [301, 418, seat(1)], seatL: [1066, 522, seat(-1)] } },
	'beam-6.jpg': { size: [533, 800], eye: [200, 1700, 1400], at: [200, 100, 0], points: k(2, { bushR: [880, 1240, bush(1)], bushL: [740, 477, bush(-1)], seatR: [430, 1115, seat(1)], seatL: [447, 452, seat(-1)], hubR: [445, 1262, hub(1)], hubL: [460, 268, hub(-1)], shockR: [312, 1185, shock(1)], shockL: [374, 375, shock(-1)] }) }
};
