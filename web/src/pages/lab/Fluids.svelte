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
	import { list, num, short, T } from '../../texts';
	import Switch from '../../ui/Switch.svelte';

	const t = T.lab.fluids;
	const placeOf = (place: string) => t.places[place] ?? place;

	const BAY: Look = { from: [2.1, 1.75, 4.3], at: [-0.05, 0.58, 1.6] };
	/** Where one sees it best, and which layers stay around it. */
	const ABOUT: Record<string, { look: Look; layers: LayerId[] }> = {
		'engine-coolant': {
			look: BAY,
			layers: ['engine', 'cooling', 'exhaust']
		},
		'hybrid-coolant': {
			look: BAY,
			layers: ['cooling', 'hybrid']
		},
		'engine-oil': {
			look: { from: [1.5, 1.1, 3.5], at: [-0.1, 0.45, 1.6] },
			layers: ['engine']
		},
		'brake-lines': {
			look: { from: [4.4, 2.6, 4.6], at: [0, 0.35, 0] },
			layers: ['brakes', 'chassis']
		},
		'washer-fluid': {
			look: { from: [-1.9, 1.5, 4], at: [-0.5, 0.55, 1.7] },
			layers: ['glass', 'cooling']
		},
		'intake-air': {
			look: BAY,
			layers: ['engine']
		},
		exhaust: {
			look: { from: [4.2, 0.9, -3.2], at: [-0.1, 0.35, -0.1] },
			layers: ['exhaust', 'engine']
		},
		'battery-air': {
			look: { from: [1.9, 1.5, 1.5], at: [0, 0.4, 0.1] },
			layers: ['battery']
		}
	};

	let loop = $state.raw<Loop>(LOOPS[0]);
	let stage = $state.raw<Stage>();
	let view = $state.raw<LoopView>();
	let failed = $state(false);
	let off = $state<number>();
	let around = $state(true);
	let run = $state(0);
	let leaked = $state(0);
	const found = $derived<LoopFound | undefined>(lab.loops[loop.title]);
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
	title={T.site.names['/lab/fluids']}
	kind="live"
	without={t.without}
	look={BAY}
	result={lab.packs[`fluid-${loop.id}`]}
	busy={view || failed ? undefined : t.busy}
	onstage={begin}
	onpick={pick}
>
	<div class="row">
		{#each LOOPS as one (one.id)}
			<button class="pill" aria-pressed={loop === one} onclick={() => (loop = one)}>
				<i style:background={one.color}></i>{t.loops[one.id].name}
			</button>
		{/each}
	</div>
	<p class="quiet say">{t.loops[loop.id].say}</p>
	{#if failed}
		<p class="warn">{t.missing}</p>
	{/if}
	{#if view}
		{#if off === undefined}
			<h2>{run < 1 ? t.filling : loop.gas ? t.flowing : t.full}</h2>
			<p data-full={run >= 1}>
				{run < 1
					? t.reached(Math.round(run * 100), reached === undefined ? t.start : placeOf(reached))
					: t.all}
			</p>
			<button class="pill again" onclick={() => take()}>{t.fillAgain}</button>
		{:else if loop.gas}
			<h2>{t.off(offName)}</h2>
			<p>
				{view.air?.sucked ? t.sucked : t.blown}
			</p>
			{#if without.length}<p class="quiet">
					{t.without2(
						list([
							...without.slice(0, 6).map(placeOf),
							...(without.length > 6 ? [t.andMore(without.length - 6)] : [])
						])
					)}
				</p>{/if}
			<button class="pill again" onclick={() => take()}>{t.back}</button>
		{:else if view.leak}
			<h2>{t.off(offName)}</h2>
			<dl data-leaked={leaked}>
				<dt>{t.out}</dt>
				<dd class="warn">{liters(leaked)}</dd>
				<dt>{t.outAll}</dt>
				<dd>{liters(view.leak.leaked * scale * 1000)}</dd>
				<dt>{t.stays}</dt>
				<dd>{liters(view.leak.left * scale * 1000)}</dd>
			</dl>
			<p class="quiet">
				{t.falls}
			</p>
			<button class="pill again" onclick={() => take()}>{t.backFill}</button>
		{/if}

		<h2>{loop.gas ? t.takeGas : t.take}</h2>
		<div class="list">
			{#each view.parts as { id, node } (id)}
				<button aria-pressed={off === id} onclick={() => take(id)}>{nameOf(node)}</button>
			{/each}
		</div>
	{/if}
	<Switch on={around} onchange={(on) => (around = on)}>{t.around}</Switch>

	{#if found}
		<h2>{T.lab.fullTest}</h2>
		<p class="quiet">
			{t.recorded}
			{#if found.full && loop.id !== 'engine-oil'}
				{t.holds(
					num(found.full, 1),
					found.published === undefined ? '' : short(parseFloat(found.published)) + ' l'
				)}
			{/if}
			{t.leaks(found.leaks.length)}
		</p>
		<ul class="list">
			{#each found.leaks as { wide, at, between }, k (k)}
				<li>
					<button onclick={() => stage?.goTo(at.map((v) => v / 1000) as At, 0.7)}>
						{t.slit(short(wide))}
						<small>{t.at(list(between.map(nameOf)))}</small>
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
