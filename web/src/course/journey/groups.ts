/**
 * What the lessons' journeys show, as groups that fade, light up, and move as one. `prepare/journeys.ts` bakes each into one small file: many
 * parts of many assemblies, thinned as much as their group allows. The build and the site both read this, so no three.js in here.
 */
export interface Group {
	id: string;
	/** Files of `assemblies/`. */
	from: string[];
	/** Nodes whose own name, or that of one they hang on, fits. The first group that fits gets a node. */
	of: RegExp;
	but?: RegExp;
	/** How far its shape may be off, in meters. What one never comes close to can be coarse. */
	error?: number;
	/** The file has only the left one, so the right one is its mirror image. */
	both?: true;
	/** A node of the parts list that it turns around, such as the hood. */
	pivot?: string;
	/** Its stickers and plates come along, with their pictures. */
	labels?: true;
	/** Another group that it goes with, wherever a stop doesn't name it. */
	like?: string;
	/** From inside to outside: what's see-through is drawn in this order. */
	order: number;
}
const FAR = 0.004;
const engine: Group[] = [
	{ id: 'egr-valve-plunger', from: ['intake'], of: /^egr-valve-plunger$/, order: 1 },
	{ id: 'egr-valve', from: ['intake'], of: /^egr-valve$|^egr-valve-bolt/, order: 2 },
	{ id: 'egr-cooler', from: ['intake'], of: /^egr-cooler/, order: 2 },
	{ id: 'egr-pipe', from: ['intake'], of: /^egr-(pipe|inlet|valve-gasket)/, order: 2 },
	{ id: 'intake-manifold', from: ['intake'], of: /^intake-manifold/, order: 3 },
	{ id: 'throttle', from: ['intake'], of: /^throttle/, order: 3 },
	{ id: 'air-box', from: ['intake'], of: /^(air-|crankcase-hose)/, error: 0.002, order: 6 },
	{
		id: 'exhaust-manifold',
		from: ['exhaust'],
		of: /^exhaust-manifold/,
		but: /shield|stay/,
		order: 3
	},
	{
		id: 'exhaust-pipe',
		from: ['exhaust'],
		of: /^(front-pipe|tail-pipe|heat-recovery)/,
		but: /shield|gasket|bolt/,
		error: FAR,
		order: 5
	},
	{
		id: 'pistons',
		from: ['engine-core'],
		of: /^piston-[1-4]$/,
		but: /connecting|bearing|rings/,
		error: 0.002,
		order: 1
	},
	{
		id: 'block',
		from: ['engine-core', 'spark-plug-area'],
		of: /^(cylinder-(block|head)$|crankcase-lower|oil-pan$|camshaft-housing$|timing-cover|chain-cover|head-cover$|crank-pulley$|oil-filler-cap)/,
		but: /bolt/,
		error: 0.002,
		order: 4
	}
];
const bay: Group[] = [
	{
		id: 'engine-cover',
		from: ['spark-plug-area'],
		of: /^engine-cover/,
		but: /stud/,
		labels: true,
		order: 7
	},
	// Two tanks with the same pink coolant, apart so that a stop can say which is which.
	{
		id: 'engine-tank',
		from: ['cooling'],
		of: /^coolant-(tank|tank-cap|in-tank)$/,
		error: 0.001,
		like: 'bay',
		order: 6
	},
	{
		id: 'inverter-tank',
		from: ['inverter'],
		of: /^inverter-coolant(-tank|-cap)?$/,
		error: 0.001,
		like: 'inverter',
		order: 6
	},
	{
		id: 'inverter',
		from: ['inverter'],
		of: /^(inverter-(lid|housing|cooler|pan|guard)|motor-cable|generator-cable|high-voltage-cable)/,
		error: 0.002,
		order: 6
	},
	{
		id: 'transaxle',
		from: ['transaxle'],
		of: /^transaxle-(case|coolant)/,
		but: /bolt|gasket/,
		error: FAR,
		order: 5
	},
	{
		id: 'bay',
		from: ['bay-electrics-and-fluids', 'cooling'],
		of: /^(brake-booster|brake-fluid-tank|fuse-box|washer|coolant-tank-hose|radiator|inverter-radiator)/,
		but: /bolt|nut|clamp|cushion|fuses|relays/,
		error: FAR,
		order: 6
	},
	{ id: 'wipers', from: ['spark-plug-area'], of: /^wiper-/, error: 0.002, order: 8 },
	{ id: 'cowl', from: ['spark-plug-area'], of: /^cowl-(louver|side|clip)/, error: 0.002, order: 8 },
	{ id: 'cowl-tray', from: ['spark-plug-area'], of: /^cowl-/, error: 0.002, order: 7 }
];
const skin: Group[] = [
	{
		id: 'hood',
		from: ['body', 'outside-fittings'],
		of: /^(hood$|hood-insulator$)/,
		order: 10,
		pivot: 'hood',
		error: 0.002
	},
	{ id: 'glass', from: ['glass'], of: /./, but: /glue/, order: 12, error: FAR },
	{
		id: 'wheels',
		from: ['brakes-and-wheels'],
		of: /^wheel-summer-/,
		but: /valve/,
		error: FAR,
		both: true,
		order: 9
	},
	{
		id: 'skin',
		from: ['body', 'lamps', 'door-mirrors', 'outside-fittings'],
		of: /^(body$|lamps$|lamps-right$|right$|mirror-(housing|cover|glass)-|front-top-cover$)/,
		but: /prop|fuel-lid|screw|housing-left$^/,
		error: FAR,
		order: 11
	}
];
/** What's inside the transaxle, from the engine's side outward. */
const gears: Group[] = [
	{
		id: 'gear-ring',
		from: ['transaxle'],
		of: /^ring-gear$/,
		but: /bearing/,
		error: 0.0004,
		order: 2
	},
	{
		id: 'gear-sun',
		from: ['transaxle'],
		of: /^generator-rotor$|^power-split-sun$/,
		error: 0.0004,
		order: 1
	},
	{
		id: 'gear-carrier',
		from: ['transaxle'],
		of: /^power-split-(carrier|planet)/,
		error: 0.0004,
		order: 1
	},
	{
		id: 'generator',
		from: ['transaxle'],
		of: /^generator-stator$/,
		but: /bolt/,
		error: 0.001,
		order: 3
	},
	{
		id: 'motor',
		from: ['transaxle'],
		of: /^motor-(stator|sun)$/,
		but: /bolt/,
		error: 0.001,
		order: 3
	}
];
const only = (from: Group[], ...ids: string[]) => from.filter(({ id }) => ids.includes(id));
export const JOURNEYS: Record<string, Group[]> = {
	egr: [...engine, ...bay, ...skin],
	transaxle: [
		...gears,
		...only(engine, 'block', 'air-box', 'intake-manifold'),
		...only(
			bay,
			'engine-cover',
			'engine-tank',
			'inverter-tank',
			'inverter',
			'transaxle',
			'bay',
			'cowl'
		),
		...skin
	]
};
