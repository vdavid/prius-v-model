<script lang="ts">
	import type { Vector3 } from 'three';
	import { lab, liters, nameOf } from '../../lab/data';
	import type { Answer, Ask } from '../../lab/rain.worker';
	import type { At, Cut, Look, Stage } from '../../lab/stage';
	import type { Spot } from '../../lab/types';
	import View from '../../lab/View.svelte';
	import Switch from '../../ui/Switch.svelte';

	interface Scene {
		id: string;
		name: string;
		look: Look;
		/** The cut that shows it best, and how far it can be moved. */
		cut: Cut & { from: number; to: number };
		most: number;
		full: number;
		/** A drop's size in the picture, in meters. */
		size: number;
		say: string;
	}
	const SCENES: Scene[] = [
		{
			id: 'car',
			name: 'Whole car',
			look: { from: [4.4, 2.5, 5.6], at: [0, 0.72, 0] },
			cut: { axis: 'x', side: 1, at: 0.45, from: -0.9, to: 0.95 },
			most: 90000,
			full: 8,
			size: 0.009,
			say: 'Water follows cubes of 8 mm. Real seals and joints are finer, so more gets in here than in a real car.'
		},
		{
			id: 'front-door-slot',
			name: 'Inside the door',
			look: { from: [1.05, 0.8, 1.95], at: [0.76, 0.66, 0.4] },
			cut: { axis: 'z', side: 1, at: 0.42, from: -0.15, to: 0.95 },
			most: 60000,
			full: 2,
			size: 0.004,
			say: 'Rain that runs down a window goes past its seal into the door. That’s normal: the door’s inside is meant to get wet. A film behind the lining keeps the cabin dry, and slots in the lowest edge let the water out.'
		},
		{
			id: 'cowl',
			name: 'Under the wipers',
			look: { from: [1.1, 2.15, 3.1], at: [0, 0.95, 1.25] },
			cut: { axis: 'x', side: 1, at: 0.05, from: -0.7, to: 0.72 },
			most: 160000,
			full: 1,
			size: 0.005,
			say: 'The windshield’s water lands in a tray below the wipers. In the real car it runs off at both ends. Ours has no drains yet, so the tray fills up.'
		},
		{
			id: 'tailgate',
			name: 'Tailgate',
			look: { from: [1.5, 1.7, -4.4], at: [0, 1.05, -2.1] },
			cut: { axis: 'x', side: 1, at: 0.05, from: -0.7, to: 0.72 },
			most: 90000,
			full: 1,
			size: 0.006,
			say: 'Water that gets into the tailgate leaves by holes in its lowest edge.'
		}
	];
	const LIDS = [
		{ id: 'fl', name: 'Driver’s door', joint: 'front-door-turn', node: 'front-door-left' },
		{ id: 'fr', name: 'Passenger’s door', joint: 'front-door-turn', node: 'front-door-right' },
		{ id: 'rl', name: 'Rear left', joint: 'rear-door-turn', node: 'rear-door-left' },
		{ id: 'rr', name: 'Rear right', joint: 'rear-door-turn', node: 'rear-door-right' },
		{ id: 'hood', name: 'Hood', joint: 'hood-turn', node: '' },
		{ id: 'tailgate', name: 'Tailgate', joint: 'tailgate-turn', node: '' }
	];
	const WINDS = [
		{ name: 'From ahead', way: [0, -1] },
		{ name: 'From behind', way: [0, 1] },
		{ name: 'From the left', way: [-1, 0] },
		{ name: 'From the right', way: [1, 0] }
	];

	let scene = $state.raw(SCENES[0]);
	let raining = $state(true);
	let mm = $state(60);
	let blows = $state(0);
	let way = $state.raw(WINDS[0]);
	let open = $state<string[]>([]);
	let hose = $state.raw<Spot>();
	let hosing = $state(false);
	let through = $state(false);
	let cutting = $state(false);
	let cutAt = $state(0.45);
	let faster = $state(1);
	let faults = $state(false);
	let ready = $state(false);
	let missing = $state(false);
	let now = $state.raw<Extract<Answer, { type: 'frame' }>>();
	let pace = $state(1);
	let stage = $state.raw<Stage>();
	let worker: Worker | undefined;
	let pins = $state<{ x: number; y: number; into: boolean }[]>([]);

	const door = $derived(scene.id === 'front-door-slot');
	const found = $derived(lab.rain[scene.id]);
	const wet = $derived(now?.inside.reduce((sum, one) => sum + one, 0) ?? 0);
	const words = $derived(
		mm < 3
			? 'drizzle'
			: mm < 15
				? 'rain'
				: mm < 60
					? 'heavy rain'
					: mm < 150
						? 'downpour'
						: 'cloudburst'
	);
	const spots = $derived(
		found && faults
			? [
					...found.into.map(({ at }) => ({ at, into: true })),
					...found.stands.map(({ at }) => ({ at, into: false }))
				]
			: []
	);
	const tell = (ask: Ask, give: Transferable[] = []) => worker?.postMessage(ask, give);
	const meters = (at: Spot) => at.map((v) => v / 1000) as At;

	/** A view starts with its best cut, and dry. */
	function choose(to: Scene) {
		scene = to;
		cutAt = to.cut.at;
		cutting = to.id !== 'car';
		open = [];
		hosing = false;
		hose = undefined;
		faults = false;
		raining = true;
		stage?.go(to.look);
	}
	function begin(made: Stage) {
		stage = made;
		return () => (stage = undefined);
	}
	function pick({ at }: { at: Vector3 }) {
		if (!hosing) return;
		// From a hand's width above, so that it falls onto what was tapped.
		hose = [at.x * 1000, at.y * 1000 + 45, at.z * 1000];
	}

	// The worker, the drops, and the frames of one view.
	$effect(() => {
		const { id, most, full, size } = scene;
		const at = stage;
		if (!at) return;
		const pack = lab.packs[`rain-${id}`];
		ready = false;
		now = undefined;
		missing = !pack;
		if (!pack) return;
		let gone = false;
		let clean = () => {};
		void import('../../lab/drops').then(({ Drops }) => {
			if (gone) return;
			const drops = new Drops(most);
			drops.set({ size });
			at.scene.add(drops.points);
			const mine = new Worker(new URL('../../lab/rain.worker.ts', import.meta.url), {
				type: 'module'
			});
			worker = mine;
			let places: Float32Array | undefined = new Float32Array(most * 4);
			let asked = 0;
			let went = 0;
			let since = 0;
			let shown = 0;
			let latest: typeof now;
			mine.onmessage = ({ data }: MessageEvent<Answer>) => {
				if (data.type === 'ready') return void (ready = true);
				if (data.type === 'failed') return void (missing = true);
				places = data.places;
				drops.take(data.places, data.high, performance.now());
				latest = data;
				went += data.went;
				at.invalidate();
			};
			mine.onerror = () => (missing = true);
			tell({ type: 'load', url: pack.url, most, full });
			at.onframe = (_ms, time) => {
				if (ready && places && time - asked > 30) {
					const seconds = (Math.min(time - asked, 100) / 1000) * faster;
					asked = time;
					const give = places;
					places = undefined;
					mine.postMessage({ type: 'frame', seconds, places: give } satisfies Ask, [give.buffer]);
				}
				drops.draw(time, at.plane, innerHeight * Math.min(devicePixelRatio, 2));
				// The numbers change a few times a second, so that one can read them.
				if (time - shown > 250) {
					if (since) pace = went / ((time - since) / 1000);
					since = shown = time;
					went = 0;
					now = latest;
				}
				if (spots.length)
					pins = spots.flatMap(({ at: spot, into }) => {
						const p = at.project(meters(spot));
						return p ? [{ x: p[0], y: p[1], into }] : [];
					});
				return true;
			};
			clean = () => {
				at.onframe = undefined;
				at.scene.remove(drops.points);
				drops.dispose();
				mine.terminate();
				if (worker === mine) worker = undefined;
			};
			wind = (by) => drops.set({ wind: by });
		});
		return () => {
			gone = true;
			clean();
		};
	});
	let wind: (by: [number, number]) => void = () => {};
	$effect(() => {
		if (!ready) return;
		const blow = way.way.map((v) => v * blows) as [number, number];
		wind(blow);
		tell({
			type: 'rain',
			rain: hosing
				? {
						hose:
							raining && hose
								? {
										at: $state.snapshot(hose) as Spot,
										liters: scene.full === 8 ? 0.2 : 0.02,
										wide: 25
									}
								: undefined
					}
				: door
					? {}
					: { mm: raining ? mm : 0, wind: blow },
			pour: door && !hosing && raining ? mm / 4000 : undefined
		});
	});
	$effect(() => {
		if (ready && scene.id === 'car') tell({ type: 'open', lids: $state.snapshot(open) });
	});
	$effect(() => {
		const { motion } = stage ?? {};
		const joints: Record<string, number> = {};
		for (const { id, joint, node } of LIDS)
			if (open.includes(id))
				joints[node ? `${joint}/${node}` : joint] = motion?.joints.get(joint)?.limits?.max ?? 0;
		stage?.pose(joints);
	});
	$effect(() => stage?.cut(cutting ? { ...scene.cut, at: cutAt } : undefined));
	$effect(() => stage?.through(through));
	const flip = (id: string) =>
		(open = open.includes(id) ? open.filter((one) => one !== id) : [...open, id]);
</script>

<View
	title="Rain"
	kind="Live, simplified"
	without="Computed in your browser, by the rules of our own rain test. It leaves out wind on water that has landed, water that clings to an overhang, and gaps finer than a cube."
	look={scene.look}
	result={lab.packs[`rain-${scene.id}`]}
	busy={missing || ready ? undefined : 'Finding the ways that water takes'}
	onstage={begin}
	onpick={pick}
>
	{#snippet over()}
		{#if spots.length}
			{#each pins as { x, y, into }, k (k)}
				<i class={['pin', { into }]} style:transform={`translate(${x}px, ${y}px)`}></i>
			{/each}
		{/if}
	{/snippet}

	<div class="row">
		{#each SCENES as one (one.id)}
			<button class="pill" aria-pressed={scene === one} onclick={() => choose(one)}>
				{one.name}
			</button>
		{/each}
	</div>
	<p class="quiet say">{scene.say}</p>
	{#if missing}
		<p class="warn">This test has no result yet, so there’s no water here for now.</p>
	{/if}

	<Switch on={raining} onchange={(on) => (raining = on)}>
		{door || hosing ? 'Water' : 'Rain'}
	</Switch>
	{#if !hosing}
		<label for="mm">
			{door ? 'Water down the glass' : 'How much'}
			<output>{door ? `${Math.round(mm / 4)} ml a second` : `${mm} mm an hour, ${words}`}</output>
		</label>
		<input id="mm" type="range" min="2" max="300" step="2" bind:value={mm} />
	{/if}
	{#if !door && !hosing}
		<label for="wind">Wind <output>{blows} m/s</output></label>
		<input id="wind" type="range" min="0" max="15" step="1" bind:value={blows} />
		{#if blows}
			<div class="row">
				{#each WINDS as one (one.name)}
					<button class="pill" aria-pressed={way === one} onclick={() => (way = one)}>
						{one.name}
					</button>
				{/each}
			</div>
		{/if}
	{/if}
	<Switch on={hosing} onchange={(on) => (hosing = on)}>Use a hose</Switch>
	{#if hosing}
		<p class="quiet">
			{hose ? 'Tap another place to move it.' : 'Tap the car where the water should go.'}
		</p>
	{/if}

	{#if scene.id === 'car'}
		<h2>Open</h2>
		<div class="row">
			{#each LIDS as { id, name } (id)}
				<button class="pill" aria-pressed={open.includes(id)} onclick={() => flip(id)}>
					{name}
				</button>
			{/each}
		</div>
		{#if open.length}<p class="quiet">
				Rain that lands on the outer half of an open door isn’t followed.
			</p>{/if}
	{/if}

	<h2>Look inside</h2>
	<Switch on={cutting} onchange={(on) => (cutting = on)}>Cut it open</Switch>
	{#if cutting}
		<input
			type="range"
			aria-label="Where the cut is"
			min={scene.cut.from}
			max={scene.cut.to}
			step="0.01"
			bind:value={cutAt}
		/>
	{/if}
	<Switch on={through} onchange={(on) => (through = on)}>See-through body</Switch>
	<label for="faster">
		Time <output>
			{faster}× as fast{faster > 1 && pace < faster * 0.8
				? `, this computer manages ${pace.toFixed(1)}×`
				: ''}
		</output>
	</label>
	<input id="faster" type="range" min="1" max="10" step="1" bind:value={faster} />

	<h2>Where it is now</h2>
	<dl data-water={now?.poured ?? 0}>
		<dt>Landed or landing on it</dt>
		<dd>{liters(now?.poured ?? 0)}</dd>
		<dt>Still there</dt>
		<dd>{liters(now?.on ?? 0)}</dd>
		<dt>Ran off</dt>
		<dd>{liters(now?.gone ?? 0)}</dd>
		{#if lab.packs[`rain-${scene.id}`]}
			<dt class={{ warn: wet > 0.5 }}>Got where it should be dry</dt>
			<dd class={{ warn: wet > 0.5 }}>{liters(wet)}</dd>
		{/if}
	</dl>
	{#if now?.crowded}<p class="quiet">
			That’s as much water as this view can follow, so no more falls.
		</p>{/if}
	{#if scene.id === 'car' && wet > 0.5 && !open.length}
		<p class="quiet">
			A known fault of our model: with all closed, water still reaches the rear of the cabin, by
			gaps at the roof’s edge.
		</p>
	{/if}
	<button class="pill dry" onclick={() => tell({ type: 'clear' })}>Dry it off</button>

	{#if found && (found.into.length || found.stands.length)}
		<h2>What the full test found</h2>
		<p class="quiet">
			Recorded from the project’s own test of the closed car. These are faults of our model, or
			drains that we haven’t drawn.
		</p>
		<Switch on={faults} onchange={(on) => (faults = on)}>Show them on the car</Switch>
		<ul class="list">
			{#each found.into as { where, between, wide, at }, k (k)}
				<li>
					<button onclick={() => ((faults = true), stage?.goTo(meters(at)))}>
						Gets into {where}
						<small>{wide} mm gap between {between.map(nameOf).join(' and ')}</small>
					</button>
				</li>
			{/each}
			{#each found.stands.slice(0, 6) as { ml, deep, on, at }, k (k)}
				<li>
					<button onclick={() => ((faults = true), stage?.goTo(meters(at)))}>
						{liters(ml)} stand here, {deep} mm deep
						<small>On {on.map(nameOf).join(' and ')}</small>
					</button>
				</li>
			{/each}
		</ul>
	{/if}
</View>

<style>
	.say {
		margin: 12px 0;
	}
	.dry {
		margin-top: 14px;
	}
	.pin {
		position: absolute;
		top: -8px;
		left: -8px;
		width: 16px;
		height: 16px;
		border: 3px solid #8cc4ff;
		border-radius: 50%;
		pointer-events: none;
	}
	.pin.into {
		border-color: #ff9a4d;
	}
</style>
