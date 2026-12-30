<script lang="ts">
	import type { LayerId } from '../../car/layers';
	import { loadPack } from '../../car/pack';
	import { lab, liters, nameOf } from '../../lab/data';
	import { LOOPS, type Loop } from '../../lab/loops';
	import type { LoopView } from '../../lab/loop-view';
	import type { At, Look, Stage } from '../../lab/stage';
	import type { LoopFound, LoopPack } from '../../lab/types';
	import { unpack } from '../../lab/unpack';
	import View from '../../lab/View.svelte';
	import Switch from '../../ui/Switch.svelte';

	const BAY: Look = { from: [2.1, 1.75, 4.3], at: [-0.05, 0.58, 1.6] };
	/** Where one sees it best, which layers stay around it, and what one should know. */
	const ABOUT: Record<string, { look: Look; layers: LayerId[]; say: string }> = {
		'engine-coolant': {
			look: BAY,
			layers: ['engine', 'cooling', 'exhaust'],
			say: 'It takes the engine’s heat to the radiator and to the heater, and brings heat back from the exhaust when the engine is cold.'
		},
		'hybrid-coolant': {
			look: BAY,
			layers: ['cooling', 'hybrid'],
			say: 'A loop of its own, with its own pump and radiator: the inverter and the motors want it cooler than the engine does.'
		},
		'engine-oil': {
			look: { from: [1.5, 1.1, 3.5], at: [-0.1, 0.45, 1.6] },
			layers: ['engine'],
			say: 'Only the ways that the pump keeps under pressure, from the strainer through the filter into block and head. The oil in the pan isn’t drawn.'
		},
		'brake-lines': {
			look: { from: [4.4, 2.6, 4.6], at: [0, 0.35, 0] },
			layers: ['brakes', 'chassis'],
			say: 'From the booster to all four wheels. The tubes are drawn thicker than they are, or they’d be too thin to follow.'
		},
		'washer-fluid': {
			look: { from: [-1.9, 1.5, 4], at: [-0.5, 0.55, 1.7] },
			layers: ['glass', 'cooling'],
			say: 'One tank for the front and the rear window, with a pump for each at its foot. Here it’s poured in and rises.'
		},
		'intake-air': {
			look: BAY,
			layers: ['engine'],
			say: 'From the mouth behind the grille through the filter and the throttle to the four cylinders. The engine sucks it in.'
		},
		exhaust: {
			look: { from: [4.2, 0.9, -3.2], at: [-0.1, 0.35, -0.1] },
			layers: ['exhaust', 'engine'],
			say: 'From the four exhaust ports through both catalysts and the silencers to the tailpipe. The engine pushes it.'
		},
		'battery-air': {
			look: { from: [1.9, 1.5, 1.5], at: [0, 0.4, 0.1] },
			layers: ['battery'],
			say: 'The hybrid battery sits between the front seats. A fan under the right one takes cabin air in and blows it between the cells.'
		}
	};
	/** The test's names for them, in docs/leaks.md. */
	const TITLES: Record<string, string> = {
		'brake-lines': 'Brake fluid, from the booster to the wheels',
		'intake-air': 'Air, from the inlet to the valves',
		exhaust: 'Exhaust, from the valves to the tailpipe',
		'battery-air': 'Air through the hybrid battery'
	};

	let loop = $state.raw<Loop>(LOOPS[0]);
	let stage = $state.raw<Stage>();
	let view = $state.raw<LoopView>();
	let failed = $state(false);
	let off = $state<number>();
	let around = $state(true);
	let run = $state(0);
	let leaked = $state(0);
	const found = $derived<LoopFound | undefined>(lab.loops[TITLES[loop.id] ?? loop.name]);
	const about = $derived(ABOUT[loop.id]);
	/** The test counts the walls' half cubes too, so its liters are a bit more than those of the cubes. */
	const cubes = $derived(view ? view.room.cells.length * view.room.liters : 0);
	const scale = $derived(found?.full && loop.id !== 'engine-oil' ? found.full / cubes : 1);
	const reached = $derived(view?.order.findLast(([, at]) => at <= run)?.[0]);
	const without = $derived(off === undefined ? [] : (view?.without ?? []));
	const offName = $derived(off === undefined || !view ? '' : nameOf(view.room.pack.parts[off]));

	function take(id?: number) {
		off = id;
		view?.take(id);
		run = view?.run ?? 0;
		leaked = 0;
		stage?.without(...(id === undefined || !view ? [] : [view.room.pack.parts[id]]));
		const at = view?.leak?.at[0] ?? view?.air?.at[0];
		if (at) stage?.goTo(at.map((v) => v / 1000) as At, 1.9);
		stage?.invalidate();
	}
	const begin = (made: Stage) => {
		stage = made;
		made.bright = 0.62;
		made.through(true);
		return () => (stage = undefined);
	};
	function pick({ node }: { node: string }) {
		const part = view?.parts.find((one) => one.node === node);
		if (part) take(part.id === off ? undefined : part.id);
	}

	$effect(() => {
		const one = loop;
		const at = stage;
		if (!at) return;
		const pack = lab.packs[`fluid-${one.id}`];
		view = undefined;
		off = undefined;
		failed = !pack;
		at.without();
		at.go(ABOUT[one.id].look);
		if (!pack) return;
		const stop = new AbortController();
		let made: LoopView | undefined;
		Promise.all([
			loadPack(pack.url, undefined, stop.signal).then((response) => response.arrayBuffer()),
			import('../../lab/loop-view')
		])
			.then(([data, { LoopView }]) => {
				if (stop.signal.aborted) return;
				const { head, arrays } = unpack<LoopPack>(data);
				made = new LoopView(one, head, arrays.runs as Uint32Array);
				at.inside.add(made.group);
				at.scene.add(made.puddle);
				let shown = 0;
				at.onframe = (ms, time) => {
					const more = made!.step(ms, time, scale);
					if (time - shown > 120 || !more) {
						shown = time;
						run = made!.run;
						leaked = made!.leaked * scale * 1000;
					}
					return more;
				};
				view = made;
			})
			.catch(() => {
				if (!stop.signal.aborted) failed = true;
			});
		return () => {
			stop.abort();
			at.onframe = undefined;
			if (made) {
				at.inside.remove(made.group);
				at.scene.remove(made.puddle);
			}
			made?.dispose();
		};
	});
	$effect(() => stage?.show(around ? ['body', 'glass', ...about.layers] : []));
</script>

<View
	title="Fluids"
	kind="Live, simplified"
	without="Computed in your browser, in the rooms that our own leak test found in the model. It leaves out the pump’s pressure, how narrow the ways are, and closed caps that hold fluid back."
	look={BAY}
	result={lab.packs[`fluid-${loop.id}`]}
	busy={view || failed ? undefined : 'Filling its rooms with cubes'}
	onstage={begin}
	onpick={pick}
>
	<div class="row">
		{#each LOOPS as one (one.id)}
			<button class="pill" aria-pressed={loop === one} onclick={() => (loop = one)}>
				<i style:background={one.color}></i>{one.name}
			</button>
		{/each}
	</div>
	<p class="quiet say">{about.say}</p>
	{#if failed}
		<p class="warn">This test has no result yet, so there’s nothing to fill here for now.</p>
	{/if}
	{#if view}
		{#if off === undefined}
			<h2>{run < 1 ? 'Filling' : loop.gas ? 'Flowing' : 'Full'}</h2>
			<p data-full={run >= 1}>
				{run < 1
					? `${Math.round(run * 100)}%, now at: ${reached ?? 'the start'}`
					: 'All of it is reached.'}
			</p>
			<button class="pill again" onclick={() => take()}>Fill it again</button>
		{:else if loop.gas}
			<h2>Off: {offName}</h2>
			<p>
				{view.air?.sucked
					? 'Air comes in by the hole now, drawn in orange. What lies before it gets none.'
					: 'It leaves by the hole, and what comes after gets none.'}
			</p>
			{#if without.length}<p class="quiet">
					Without any: {without.slice(0, 6).join(', ')}{without.length > 6
						? `, and ${without.length - 6} more`
						: ''}.
				</p>{/if}
			<button class="pill again" onclick={() => take()}>Put it back</button>
		{:else if view.leak}
			<h2>Off: {offName}</h2>
			<dl data-leaked={leaked}>
				<dt>Ran out</dt>
				<dd class="warn">{liters(leaked)}</dd>
				<dt>Will run out in all</dt>
				<dd>{liters(view.leak.leaked * scale * 1000)}</dd>
				<dt>Stays, since it stands lower than the hole</dt>
				<dd>{liters(view.leak.left * scale * 1000)}</dd>
			</dl>
			<p class="quiet">
				It falls straight to the ground here. What’s in its way on the real car isn’t counted.
			</p>
			<button class="pill again" onclick={() => take()}>Put it back and fill it</button>
		{/if}

		<h2>{loop.gas ? 'Take a piece off' : 'Take a part off'}</h2>
		<div class="list">
			{#each view.parts as { id, node } (id)}
				<button aria-pressed={off === id} onclick={() => take(id)}>{nameOf(node)}</button>
			{/each}
		</div>
	{/if}
	<Switch on={around} onchange={(on) => (around = on)}>Show the parts around it</Switch>

	{#if found}
		<h2>What the full test found</h2>
		<p class="quiet">
			Recorded.
			{#if found.full && loop.id !== 'engine-oil'}
				It holds {found.full.toFixed(1)} l in our model{found.published
					? `, and ${found.published} by Toyota`
					: ''}.
			{/if}
			{#if found.leaks.length}
				It leaks in our model at {found.leaks.length === 1
					? 'one place'
					: `${found.leaks.length} places`}, a fault that we still have to fix:
			{:else}
				No leaks.
			{/if}
		</p>
		<ul class="list">
			{#each found.leaks as { wide, at, between }, k (k)}
				<li>
					<button onclick={() => stage?.goTo(at.map((v) => v / 1000) as At, 0.7)}>
						A slit of {wide} mm
						<small>At {between.map(nameOf).join(' and ')}</small>
					</button>
				</li>
			{/each}
		</ul>
	{/if}
</View>

<style>
	i {
		width: 10px;
		height: 10px;
		border-radius: 50%;
	}
	.say {
		margin: 12px 0;
	}
	.again {
		margin-top: 10px;
	}
	.list button[aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
</style>
