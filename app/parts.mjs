/** What of the detailed car the app takes along (`car.mjs`), by the names of the site's files and nodes. */

/** Which files, by where they're needed: `src/car/detailed/files.ts` loads them. */
export const files = [
	'hardware',
	'body',
	'glass',
	'steering-and-suspension',
	'brakes-and-wheels',
	'lamps',
	'door-mirrors',
	'outside-fittings',
	'license-plates',
	'rear-wiper',
	'spark-plug-area',
	'body-shell',
	'doors',
	'door-labels',
	'tailgate',
	'dashboard',
	'steering-wheel',
	'front-seats',
	'middle-row',
	'rear-row',
	'console',
	'cabin-trim',
	'load-floor',
	'pedals',
	'engine-core',
	'engine-outside',
	'transaxle',
	'inverter',
	'hybrid-battery',
	'battery-cooling',
	'floor-cable',
	'fuel',
	'exhaust',
	'intake',
	'oil',
	'cooling',
	'bay-electrics-and-fluids',
	'battery-12v',
	'under-covers',
	'climate-cabin'
];

const doors = (what) => new RegExp(`^(front|rear)-door-(${what})`);
/**
 * Shapes that no picture in the app ever shows, since they're inside of something that nobody opens here. Their nodes stay, so whatever
 * hangs on them or moves with them still does.
 */
export const drops = {
	doors: doors(
		'film|lock-(?!knob)|lock$|lock-(left|right)|lifter|glass-guide|impact-beam|cable|speaker-(left|right)|handle-(frame|lever|pad)|trim-bracket|check-strap-b'
	),
	tailgate: /^tailgate-lock-|spring/,
	'door-mirrors':
		/^mirror-(adjuster|rod|fold|harness|plug|wires|lamp-(body|foam)|post|gasket|ball)/,
	lamps:
		/^(headlamp-(housing|cord|level)|front-fog-lamp-(housing|bulb)|tail-lamp-(housing|stud-seal)|tail-bulb-seal|high-stop-lamp-housing)/,
	'outside-fittings':
		/^(front-(air-(duct|frame)|beam|bumper-(absorber|beam|bracket|grommet|side-support|stay)|fender-(bracket|foam|pad|plug)|wall)|rear-bumper-(beam|absorber|side-support|stay|bracket)|dash-frame|cabin-vent|cowl-side|wheel-house-pad|pillar-foot|hood-lock-cable|radiator-support-cushion)/,
	'cabin-trim': /^(curtain-airbag|roof-pad|pillar-.*-spacer)/,
	'front-seats':
		/-(foam|frame|springs|rails|recliner(-\d)?|height-arms|airbag.*|pad)$|^seat-wire|slide-screw|lift-pinion|slide-lock/,
	'middle-row': /-(foam|recliner(-\d)?|slide-lock-\d)$|back-frame/,
	'rear-row': /-foam$|reel/,
	dashboard: /^(dash-(beam|leg|stay|brace|speaker-(left|right)|pad-retainer)|dash-airbag)/,
	'steering-wheel': /^wheel-(airbag|damper|rear)/,
	'load-floor': /^(floor-pad|front-wall-pad|console-silencer|floor-mat-hook|floor-number)/,
	'engine-core':
		/-dowels?$|-pins$|^camshaft-(cap|bearing)|^main-bearing|^oil-jet|^crank-(thrust|front-seal|rear-seal)/
};

/** Files that come in pieces, since one is needed without the other: only one set of wheels is on, and the wipers show from outside. */
export const splits = {
	'brakes-and-wheels': { 'wheels-summer': /^wheel-summer-/, 'wheels-winter': /^wheel-winter-/ },
	'spark-plug-area': { 'front-wipers': /^(cowl-|mount-wiper-link|wiper-)/ }
};

/**
 * Paint that the site keeps exact, since it mirrors, but nobody sees it mirror inside of a door or under the carpet. `[level, meters off]`.
 */
export function thinned(file, material) {
	if (['body-shell', 'doors', 'tailgate'].includes(file) && material === 'paint-car')
		return [
			[0, 0.0012],
			[2, 0.004]
		];
	// What one sees mirror stays exact up close. From where the whole car fits, this is less than half a pixel off.
	if (/^(paint-car|glass-(clear|tinted))$/.test(material)) return [[2, 0.001]];
	if (/^wheels-/.test(file) && material === 'rubber-tire')
		return [
			[0, 0.0012],
			[2, 0.005]
		];
}

/**
 * What's one shape there, and has to open here: these nodes above the window line, in meters, come off for a look inside, as `…-top`.
 */
export const tops = {
	'body-shell': { line: 1.03, which: /^body-shell$/ },
	body: { line: 1.03, which: /^(side-panel|look-(front|rear)-door)-(left|right)$/ },
	doors: { line: 1.03, which: /^(front|rear)-door-(inner-frame|glass-run|seal)-(left|right)$/ }
};
