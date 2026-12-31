/**
 * Things as people think of them, between one part and a whole layer: a door, a seat, the exhaust. Kept by hand. The site's search, the paths on
 * its cards, and its links all come from here.
 *
 * - `id` is its address (`/?show=left-mirror`), and people share those. **Rename one, and its old id goes into `was`**, so that links live on.
 * - `of` says what's in it. Without a prefix it's a part's id in `parts/`. `on:` is a node, with all that hangs on it. `assembly:` is one of the
 *   parts list's, and `thing:` another thing. `*` stands for anything. What hangs on something comes along by itself.
 * - `but` takes parts out again, and `side` keeps one side of the car only.
 * - `also` has other words for it, for the search.
 * - Left and right are the driver's. `one('…')` with a `{side}` makes both.
 *
 * A name that nothing answers to makes the build warn and `pnpm test` fail. Which thing is inside which follows from their parts.
 */
export interface Rule {
	id: string;
	name: string;
	of: string[];
	but?: string[];
	side?: 'left' | 'right';
	also?: string;
	was?: string[];
	/** Only what's named, without all that hangs on it: a knuckle, and not the wheel on it. */
	bare?: true;
	/** The way it comes apart, when the one worked out from its parts' shapes looks odd: across, up, or along the car. */
	axis?: 'x' | 'y' | 'z';
	/** Its face is to the rear, so it's looked at from there. */
	back?: true;
}

/** The same thing on both sides. In all texts, `{side}` is left or right, and `{Side}` is Left or Right. */
function both(rule: Omit<Rule, 'side'>): Rule[] {
	return (['left', 'right'] as const).map((side) => {
		const say = (text: string) =>
			text
				.replaceAll('{side}', side)
				.replaceAll('{Side}', side === 'left' ? 'Left' : 'Right')
				// The right wheels and what carries them are mirrored copies: blender/right.mjs.
				.replaceAll('{copy}', side === 'left' ? '' : '@right')
				.replaceAll('{who}', side === 'left' ? 'driver' : 'passenger')
				.replaceAll('{Who}', side === 'left' ? 'Driver' : 'Passenger');
		return {
			...rule,
			id: say(rule.id),
			name: say(rule.name),
			of: rule.of.map(say),
			also: rule.also && say(rule.also),
			side
		};
	});
}

export const THINGS: Rule[] = [
	// ---------------------------------------------------------------- Outside
	...both({
		id: '{who}s-door',
		name: '{Who}’s door',
		of: ['on:front-door-{side}', 'front-door*'],
		also: 'front {side} door',
		axis: 'x'
	}),
	...both({
		id: 'rear-{side}-door',
		name: 'Rear {side} door',
		of: ['on:rear-door-{side}', 'rear-door*'],
		also: 'back door',
		axis: 'x'
	}),
	...both({
		id: '{side}-mirror',
		name: '{Side} mirror',
		of: ['on:door-mirrors-on-front-door-{side}'],
		also: 'side mirror door mirror wing mirror {who}',
		axis: 'z'
	}),
	...both({
		id: '{who}s-window',
		name: '{Who}’s window and its lifter',
		of: ['front-door-window*', 'front-door-lifter*', 'front-door-glass*'],
		also: 'front {side} window regulator motor',
		axis: 'x'
	}),
	{
		id: 'tailgate',
		name: 'Tailgate',
		of: ['on:tailgate', 'assembly:tailgate'],
		also: 'trunk lid boot hatch rear door',
		axis: 'z'
	},
	{
		id: 'hood',
		name: 'Hood',
		of: ['on:hood', 'hood', 'hood-*'],
		also: 'bonnet',
		axis: 'y'
	},
	{
		id: 'front-bumper',
		name: 'Front bumper',
		of: [
			'front-bumper*',
			'front-lower-panel',
			'front-side-slot',
			'radiator-grille',
			'front-air-*',
			'front-beam-*',
			'front-lip'
		],
		also: 'grille nose',
		axis: 'z'
	},
	{
		id: 'rear-bumper',
		name: 'Rear bumper',
		of: ['rear-bumper*', 'rear-lower-panel', 'rear-beam-*', 'rear-panel-strip'],
		also: 'back bumper',
		axis: 'z'
	},
	...both({
		id: 'front-{side}-fender',
		name: 'Front {side} fender',
		of: ['front-fender*', 'front-wheel-liner*'],
		also: 'wing wheel arch liner',
		axis: 'x'
	}),
	...both({
		id: '{side}-headlight',
		name: '{Side} headlight',
		of: ['headlamp*', 'front-turn-signal*', 'turn-signal-bulb'],
		but: ['headlamp-level-computer'],
		also: 'headlamp front light',
		axis: 'z'
	}),
	...both({
		id: '{side}-fog-light',
		name: '{Side} fog and daytime light',
		of: ['front-fog-lamp*', 'daytime-lamp*'],
		also: 'front fog lamp drl',
		axis: 'z'
	}),
	...both({
		id: '{side}-tail-light',
		name: '{Side} tail light',
		of: ['tail-lamp*', 'tail-bulb*', 'reversing-lamp', 'rear-fog-lamp'],
		also: 'rear light brake light back lamp',
		axis: 'z'
	}),
	{
		id: 'wipers',
		name: 'Windshield wipers',
		of: ['assembly:front-wipers'],
		but: ['rain-sensor*'],
		also: 'front wiper blades motor'
	},
	{ id: 'rear-wiper', name: 'Rear wiper', of: ['assembly:rear-wiper'], axis: 'z' },
	{
		id: 'washers',
		name: 'Windshield washers',
		of: ['assembly:washers'],
		also: 'washer fluid tank pump hoses nozzles'
	},
	{
		id: 'windshield',
		name: 'Windshield',
		of: ['windshield', 'windshield-molding', 'windshield-stop', 'rain-sensor*'],
		also: 'windscreen front window glass'
	},
	{
		id: 'cowl',
		name: 'Cowl below the windshield',
		of: ['cowl-*', 'hood-seal'],
		also: 'scuttle wiper tray',
		axis: 'y'
	},
	{ id: 'under-covers', name: 'Covers under the car', of: ['assembly:under-covers'], axis: 'y' },
	{
		id: 'license-plates',
		name: 'License plates',
		of: ['license-plate', 'license-plate-*', 'plate-lamp-*'],
		also: 'number plate registration'
	},

	{
		id: 'badges',
		name: 'Badges',
		of: ['front-emblem', 'rear-emblem', 'hybrid-badge', 'tailgate-badge'],
		also: 'logo emblem toyota'
	},
	{
		id: 'side-windows',
		name: 'Small side windows',
		of: ['assembly:quarter-windows'],
		also: 'quarter glass triangle pane'
	},
	{
		id: 'body-shell',
		name: 'Body shell',
		of: ['assembly:body-shell'],
		also: 'roof frame unibody side panel chassis'
	},
	{
		id: 'front-panel',
		name: 'Front panel around the radiator',
		of: ['assembly:front-end'],
		also: 'radiator support lock beam'
	},

	// ---------------------------------------------------------------- Inside
	...both({
		id: '{who}s-seat',
		name: '{Who}’s seat',
		of: ['on:front-seat-{side}-group', 'front-seat*', 'front-headrest*', 'seat-knob-*'],
		also: 'front {side} seat',
		axis: 'y'
	}),
	...['left', 'center', 'right'].map((at) => ({
		id: `middle-${at}-seat`,
		name: `Middle row, ${at} seat`,
		of: [`on:middle-seat-${at}-group`],
		also: `second row rear seat ${at}`,
		axis: 'y' as const
	})),
	{
		id: 'middle-row',
		name: 'Middle row of seats',
		of: ['on:middle-row'],
		but: ['middle-belt*'],
		also: 'second row rear bench'
	},
	...both({
		id: 'back-{side}-seat',
		name: 'Back row, {side} seat',
		of: ['on:third-seat-{side}-group'],
		also: 'third row seat rear',
		axis: 'y'
	}),
	{
		id: 'back-row',
		name: 'Back row of seats',
		of: ['on:rear-row'],
		but: ['third-belt*'],
		also: 'third row'
	},
	...both({
		id: '{who}s-seat-belt',
		name: '{Who}’s seat belt',
		of: ['front-belt*', 'front-buckle*'],
		also: 'front {side} seatbelt buckle'
	}),
	{
		id: 'seat-belts',
		name: 'All seat belts',
		of: ['assembly:seat-belts'],
		also: 'seatbelt buckle'
	},
	{
		id: 'steering-wheel',
		back: true,
		name: 'Steering wheel',
		of: [
			'on:steering-wheel-dress',
			'steering-wheel',
			'wheel-airbag*',
			'wheel-key*',
			'wheel-damper'
		],
		but: ['steering-column*'],
		also: 'airbag buttons horn'
	},
	{
		id: 'steering-column',
		name: 'Steering column with its stalks',
		of: ['assembly:steering-column', 'column-*', 'stalk-*'],
		but: ['steering-wheel'],
		bare: true,
		also: 'power steering motor shaft'
	},
	{
		id: 'dashboard',
		back: true,
		name: 'Dashboard',
		of: ['on:dashboard', 'assembly:meters', 'glove-*', 'shift-*'],
		but: ['microphone*'],
		also: 'dash instrument panel',
		axis: 'z'
	},
	{
		id: 'speedometer',
		back: true,
		name: 'Speedometer and its displays',
		of: ['assembly:meters', 'dash-meter*'],
		but: ['microphone*'],
		also: 'meter instruments screen',
		axis: 'z'
	},
	{
		id: 'radio',
		back: true,
		name: 'Radio',
		of: ['dash-radio*'],
		also: 'touch screen head unit touch 2 multimedia',
		axis: 'z'
	},
	{
		id: 'glove-box',
		back: true,
		name: 'Glove boxes',
		of: ['glove-*'],
		also: 'glovebox compartment'
	},
	{
		id: 'shift-lever',
		back: true,
		name: 'Shift lever',
		of: ['shift-*'],
		also: 'gear selector stick joystick knob'
	},
	{
		id: 'center-console',
		back: true,
		name: 'Center console',
		of: ['on:console'],
		also: 'armrest cup holder',
		axis: 'y'
	},
	{
		id: 'airbags',
		name: 'Airbags with their sensors',
		of: ['*airbag*', 'crash-sensor-*'],
		but: ['dash-wire-airbag'],
		also: 'srs curtain knee inflator'
	},
	{
		id: 'pedals',
		back: true,
		name: 'Pedals',
		of: [
			'accelerator-*',
			'brake-pedal*',
			'brake-stroke-*',
			'parking-brake-pedal*',
			'stop-lamp-switch'
		],
		also: 'gas brake foot'
	},
	{
		id: 'ceiling',
		name: 'Ceiling',
		of: [
			'headlining',
			'roof-pad-*',
			'grip',
			'grip-*',
			'coat-hook',
			'map-lamp*',
			'room-lamp*',
			'on:visor-left',
			'on:visor-right',
			'visor*',
			'vanity-lamp*',
			'inner-mirror*'
		],
		also: 'headliner roof lining',
		axis: 'y'
	},
	...both({
		id: '{who}s-sun-visor',
		name: '{Who}’s sun visor',
		of: ['visor*', 'vanity-lamp*'],
		also: '{side} sunshade'
	}),
	{
		id: 'inside-mirror',
		back: true,
		name: 'Inside mirror',
		of: ['inner-mirror*'],
		also: 'rear view'
	},
	{
		id: 'cabin-trim',
		name: 'Pillar and side trim',
		of: [
			'pillar-center-*',
			'pillar-front*',
			'quarter-rail',
			'quarter-trim',
			'sill-plate-*',
			'kick-panel'
		],
		also: 'interior panels plastic'
	},
	{
		id: 'cabin-lights',
		name: 'Lights in the cabin',
		of: ['assembly:cabin-lights', 'map-lamp*', 'room-lamp*', 'vanity-lamp*'],
		also: 'interior lamp bulb'
	},
	{
		id: 'carpet',
		name: 'Carpet and floor mats',
		of: ['cabin-carpet', 'floor-mat*', 'floor-pad*', 'floor-number-lid'],
		axis: 'y'
	},
	{
		id: 'trunk-floor',
		name: 'Trunk floor',
		of: ['deck-*', 'tool-holder', 'cargo-*', 'tailgate-sill-plate'],
		also: 'boot load floor luggage deck',
		axis: 'y'
	},
	{ id: 'luggage-cover', name: 'Luggage cover', of: ['luggage-cover*'], also: 'tonneau blind' },
	{
		id: 'tools',
		name: 'Tools and tire repair kit',
		of: ['assembly:tools'],
		also: 'jack towing hook sealant compressor'
	},

	// ---------------------------------------------------------------- Wheels, brakes, and what carries them
	...both({
		id: 'front-{side}-wheel',
		name: 'Front {side} wheel with its brake',
		of: ['on:front-left{copy}'],
		also: 'tire rim caliper disc',
		axis: 'x'
	}),
	...both({
		id: 'rear-{side}-wheel',
		name: 'Rear {side} wheel with its brake',
		of: ['on:rear-left{copy}'],
		also: 'back tire rim caliper disc',
		axis: 'x'
	}),
	...both({
		id: 'front-{side}-brake',
		name: 'Front {side} brake',
		of: ['assembly:front-brakes'],
		also: 'caliper disc pads rotor',
		axis: 'x'
	}),
	...both({
		id: 'rear-{side}-brake',
		name: 'Rear {side} brake',
		of: [
			'assembly:rear-brakes',
			'parking-brake-shoe-*',
			'parking-brake-plate',
			'parking-brake-strut',
			'parking-brake-adjuster',
			'parking-brake-lever',
			'parking-brake-hold-*',
			'parking-brake-return-*'
		],
		also: 'caliper disc pads rotor parking brake shoes',
		axis: 'x'
	}),
	{
		id: 'parking-brake',
		name: 'Parking brake',
		of: ['assembly:parking-brake', 'parking-brake-*'],
		also: 'handbrake foot brake cable'
	},
	{
		id: 'brake-pump',
		name: 'Brake booster and pump',
		of: ['assembly:brake-hydraulics', 'brake-pump*'],
		also: 'hydraulic brake fluid abs actuator master cylinder'
	},
	{
		id: 'brake-lines',
		name: 'Brake lines',
		of: ['assembly:brake-lines'],
		but: ['brake-pump*'],
		also: 'hoses tubes'
	},
	...both({
		id: 'front-{side}-suspension',
		name: 'Front {side} suspension',
		of: ['assembly:front-suspension'],
		also: 'strut spring shock absorber lower arm knuckle',
		bare: true,
		axis: 'y'
	}),
	{
		id: 'rear-axle',
		name: 'Rear axle with springs and dampers',
		of: ['assembly:rear-suspension'],
		also: 'rear suspension beam shock absorber',
		bare: true,
		axis: 'y'
	},
	{
		id: 'steering-rack',
		name: 'Steering rack and tie rods',
		of: ['assembly:steering-gear'],
		also: 'steering gear'
	},
	{
		id: 'left-drive-shaft',
		name: 'Left drive shaft',
		of: ['drive-shaft-left*'],
		also: 'cv joint half shaft axle',
		axis: 'x'
	},
	{
		id: 'right-drive-shaft',
		name: 'Right drive shaft',
		of: ['drive-shaft-right*'],
		also: 'cv joint half shaft axle',
		axis: 'x'
	},
	{
		id: 'subframe',
		name: 'Front subframe',
		of: ['front-subframe*', 'front-crossmember*', 'front-side-rail*', 'engine-lower-bar*'],
		axis: 'y'
	},

	// ---------------------------------------------------------------- Engine
	{
		id: 'engine',
		name: 'Engine',
		of: [
			'assembly:spark-plug-area',
			'assembly:oil-and-filter',
			'assembly:crank-train',
			'assembly:valve-train',
			'assembly:cylinder-head',
			'assembly:cylinder-block',
			'assembly:oil-pump',
			'assembly:engine-breathing',
			'assembly:intake',
			'assembly:fuel-injection',
			'assembly:exhaust-gas-recirculation',
			'exhaust-manifold*',
			'water-pump*',
			'water-inlet*',
			'thermostat-valve'
		],
		also: '2zr-fxe motor'
	},
	{
		id: 'spark-plugs',
		name: 'Spark plugs and coils',
		of: ['spark-plug', 'ignition-coil*'],
		also: 'ignition',
		axis: 'y'
	},
	{
		id: 'pistons',
		name: 'Pistons and crankshaft',
		of: [
			'piston*',
			'connecting-rod*',
			'rod-bearing',
			'crankshaft',
			'crank-*',
			'main-bearing*',
			'flywheel',
			'flywheel-*'
		],
		but: ['crank-front-seal', 'crank-rear-seal', 'flywheel-housing-*'],
		also: 'connecting rod crank'
	},
	{
		id: 'valves',
		name: 'Camshafts and valves',
		of: ['assembly:valve-train', 'valve-guide-*', 'valve-seat-*'],
		also: 'valve train rocker cam',
		axis: 'y'
	},
	{
		id: 'timing-chain',
		name: 'Timing chain',
		of: [
			'timing-chain',
			'chain-*',
			'crank-sprocket',
			'camshaft-timing-gear',
			'camshaft-exhaust-sprocket'
		],
		also: 'cam chain tensioner'
	},
	{
		id: 'cylinder-head',
		name: 'Cylinder head',
		of: ['assembly:cylinder-head', 'assembly:valve-train'],
		but: ['engine-hanger'],
		also: 'head gasket cover',
		axis: 'y'
	},
	{
		id: 'engine-block',
		name: 'Engine block',
		of: ['assembly:cylinder-block', 'oil-pan'],
		also: 'cylinder block crankcase',
		axis: 'y'
	},
	{
		id: 'engine-oil',
		name: 'Oil filter, pump, and dipstick',
		of: ['assembly:oil-and-filter', 'assembly:oil-pump', 'oil-pump-chain*', 'oil-pump-drive-gear'],
		also: 'oil change drain plug pan'
	},
	{
		id: 'intake',
		name: 'Air intake',
		of: ['assembly:intake'],
		also: 'intake manifold throttle air filter box'
	},
	{
		id: 'air-filter',
		name: 'Air filter and its box',
		of: ['air-box*', 'air-filter', 'air-flow-sensor*'],
		also: 'engine air cleaner',
		axis: 'y'
	},
	{
		id: 'egr',
		name: 'Exhaust gas recirculation (EGR)',
		of: ['assembly:exhaust-gas-recirculation'],
		also: 'egr valve cooler pipe'
	},
	{
		id: 'fuel-injectors',
		name: 'Fuel injectors and rail',
		of: ['fuel-injector*', 'fuel-rail*'],
		also: 'injection'
	},
	{
		id: 'engine-ventilation',
		name: 'Crankcase and fuel vapor hoses',
		of: ['assembly:engine-breathing'],
		also: 'pcv valve purge breathing'
	},
	{
		id: 'engine-mounts',
		name: 'Engine mounts',
		of: ['assembly:engine-mounts'],
		also: 'motor mount'
	},

	// ---------------------------------------------------------------- Cooling and exhaust
	{
		id: 'engine-cooling',
		name: 'Engine cooling',
		of: ['assembly:engine-coolant-system'],
		also: 'coolant antifreeze hoses'
	},
	{
		id: 'radiator',
		name: 'Radiator and its fans',
		of: [
			'radiator',
			'radiator-fan*',
			'radiator-top-bar',
			'radiator-cushion-*',
			'radiator-hanger',
			'radiator-drain-*',
			'radiator-foam'
		],
		axis: 'z'
	},
	{
		id: 'water-pump',
		name: 'Water pump and thermostat',
		of: ['water-pump*', 'water-inlet*', 'thermostat-valve'],
		also: 'coolant pump'
	},
	{
		id: 'inverter-cooling',
		name: 'Inverter cooling',
		of: ['assembly:inverter-cooling'],
		also: 'hybrid coolant pump'
	},
	{
		id: 'exhaust',
		name: 'Exhaust',
		of: ['assembly:exhaust'],
		also: 'exhaust pipe muffler silencer',
		axis: 'z'
	},
	{
		id: 'exhaust-manifold',
		name: 'Exhaust manifold with its catalyst',
		of: ['exhaust-manifold*'],
		also: 'catalytic converter cat',
		axis: 'z'
	},
	{
		id: 'heat-recovery',
		name: 'Exhaust heat recovery',
		of: ['heat-recovery-*'],
		also: 'heat exchanger ehr'
	},

	// ---------------------------------------------------------------- Hybrid drive
	{
		id: 'transaxle',
		name: 'Transaxle',
		of: ['assembly:hybrid-gears'],
		also: 'gearbox transmission ecvt p410',
		axis: 'x'
	},
	{
		id: 'power-split',
		name: 'Power split gears',
		of: ['power-split-*', 'ring-gear', 'sun-thrust-race'],
		also: 'planetary gear psd',
		axis: 'x'
	},
	{
		id: 'generator',
		name: 'Generator (MG1)',
		of: ['generator-rotor', 'generator-stator', 'generator-shaft-ring', 'bearing-generator-*'],
		also: 'starter electric motor',
		axis: 'x'
	},
	{
		id: 'electric-motor',
		name: 'Electric motor (MG2)',
		of: [
			'motor-rotor',
			'motor-stator',
			'motor-shaft-ring',
			'motor-sun',
			'motor-planet',
			'reduction-carrier',
			'bearing-motor-*'
		],
		also: 'traction motor reduction gear',
		axis: 'x'
	},
	{
		id: 'differential',
		name: 'Differential',
		of: ['differential*', 'side-gear', 'bearing-differential-*'],
		axis: 'x'
	},
	{
		id: 'parking-lock',
		name: 'Parking lock',
		of: [
			'parking-pawl*',
			'parking-lock-*',
			'parking-motor*',
			'parking-rod*',
			'parking-shaft-*',
			'parking-stopper',
			'parking-detent-*'
		],
		also: 'p gear pawl'
	},
	{
		id: 'inverter',
		name: 'Inverter',
		of: ['assembly:inverter', 'inverter-coolant-tank', 'inverter-coolant-cap'],
		also: 'power control unit pcu converter',
		axis: 'y'
	},
	{
		id: 'high-voltage-cables',
		name: 'High-voltage cables',
		of: ['high-voltage-cable*', 'generator-cable', 'motor-cable', 'compressor-cable'],
		also: 'orange cable'
	},
	{
		id: 'hybrid-battery',
		name: 'Hybrid battery',
		of: ['assembly:hybrid-battery-assembly'],
		bare: true,
		also: 'traction battery lithium high voltage pack',
		axis: 'y'
	},
	{
		id: 'hybrid-battery-fan',
		name: 'Hybrid battery’s fan and ducts',
		of: ['battery-blower*', 'battery-intake-duct-*', 'battery-exhaust-duct'],
		also: 'battery cooling blower filter'
	},
	{
		id: 'battery-12v',
		name: '12 V battery',
		of: ['assembly:battery-12v-area'],
		also: 'starter battery auxiliary small',
		axis: 'y'
	},

	// ---------------------------------------------------------------- Fuel, climate, and electrics
	{
		id: 'fuel-system',
		name: 'Fuel system',
		of: ['assembly:fuel-tank-and-lines', 'fuel-lid'],
		also: 'gas petrol'
	},
	{
		id: 'fuel-tank',
		name: 'Fuel tank',
		of: ['fuel-tank*'],
		also: 'gas petrol tank',
		axis: 'y'
	},
	{
		id: 'fuel-pump',
		name: 'Fuel pump and level sender',
		of: [
			'fuel-pump*',
			'fuel-filter',
			'fuel-level-*',
			'fuel-pressure-regulator',
			'fuel-suction-support'
		],
		but: ['fuel-pump-cover'],
		also: 'gauge float',
		axis: 'y'
	},
	{
		id: 'fuel-filler',
		name: 'Fuel filler',
		of: ['fuel-filler*', 'fuel-cap*', 'fuel-lid*'],
		also: 'gas cap petrol neck'
	},
	{
		id: 'air-conditioning',
		name: 'Air conditioning lines',
		of: ['assembly:climate-lines'],
		but: ['heater-*'],
		also: 'ac a/c refrigerant compressor condenser'
	},
	{
		id: 'heater-box',
		name: 'Heater and air conditioner box',
		of: ['on:climate-cabin'],
		also: 'hvac evaporator heater core blower fan cabin filter pollen'
	},
	{
		id: 'heater-hoses',
		name: 'Heater hoses',
		of: ['heater-hose*', 'heater-joint*', 'heater-pipes*']
	},
	{
		id: 'air-ducts',
		name: 'Air ducts',
		of: ['air-duct-*', 'rear-register*'],
		also: 'vents'
	},
	{
		id: 'wiring',
		name: 'Wiring',
		of: ['assembly:wiring'],
		but: ['high-voltage-cable*'],
		also: 'harness wires loom'
	},
	{
		id: 'fuse-box',
		name: 'Fuse box in the engine bay',
		of: ['fuse-*'],
		but: ['fuse-box-side-cover'],
		also: 'fuses relays',
		axis: 'y'
	},
	{
		id: 'computers',
		name: 'Computers',
		of: ['*-computer', 'computer-holder'],
		also: 'ecu control unit ecm'
	},
	{ id: 'horns', name: 'Horns', of: ['assembly:horn'] },
	{
		id: 'front-camera',
		name: 'Front camera',
		of: ['front-camera*', 'windshield-camera*'],
		also: 'safety sense'
	},
	{
		id: 'smart-key',
		name: 'Smart key antennas and computers',
		of: ['key-*', 'smart-key-*', 'immobilizer-*'],
		also: 'keyless entry'
	}
];

/** Below the empty search. */
export const KNOWN = [
	'left-mirror',
	'passengers-seat',
	'steering-wheel',
	'drivers-door',
	'front-left-wheel',
	'hybrid-battery',
	'exhaust',
	'spark-plugs',
	'power-split'
];
