<script lang="ts">
	/** The washers' buttons, what the water does now, and all parts of both ways that one can take off. */
	import { lab, liters, nameOf } from '../../lab/data';
	import type { At, Look, Stage } from '../../lab/stage';
	import type { Side, Told, WasherView } from '../../lab/washer-view';
	import { T } from '../../texts';

	const t = T.lab.fluids.washers;
	const f = T.lab.fluids;

	interface Props {
		stage: Stage;
		washers: WasherView;
		told: Told;
		/** A part of the tank that's off, so nothing can be pumped. */
		dry: boolean;
		/** What's off on the hoses' ways. */
		off: string[];
		blocked?: number;
		ontake: (nodes: string[]) => void;
	}
	let { stage, washers, told, dry, off, blocked, ontake }: Props = $props();

	const LOOKS: Record<'front' | 'whole' | 'rear', Look> = {
		front: { from: [-1.75, 2.3, 4.1], at: [-0.08, 0.92, 1.1] },
		whole: { from: [-6.6, 3.1, 0.9], at: [0, 0.72, -0.1] },
		rear: { from: [-0.9, 1.95, -3.9], at: [0, 1.18, -2] }
	};
	const SIDES: Side[] = ['front', 'rear'];
	/** What was washed last, for what one reads once the pump is off. */
	let last = $state<Side>();
	/** The camera goes along to the rear window, unless one turned it by hand. */
	let follows = false;

	/** Pieces with one name that follow each other are one part. The front nozzles and their hoses are twins. */
	const groups = $derived(
		SIDES.map((side) => {
			const out: { name: string; nodes: string[] }[] = [];
			for (const node of washers.pumps[side].parts) {
				const name = nameOf(node);
				const before = out.at(-1);
				if (before?.name === name) before.nodes.push(node);
				else out.push({ name, nodes: [node] });
			}
			const twins = out.filter(({ name }, k) => out.some((one, j) => j !== k && one.name === name));
			twins.forEach((one, k) => {
				one.name = `${one.name} (${k < twins.length / 2 ? t.side.right : t.side.left})`;
			});
			return { side, parts: out };
		})
	);
	const offName = $derived(
		groups.flatMap(({ parts }) => parts).find(({ nodes }) => nodes[0] === off[0])?.name ?? ''
	);

	function press(side: Side) {
		if (dry) return;
		last = side;
		washers.press(side);
		const cut = off.length && washers.pumps[side].parts.includes(off[0]);
		follows = false;
		if (cut) return;
		if (side === 'front') stage.go(LOOKS.front);
		else if (washers.pumps.rear.come > 0.8) stage.go(LOOKS.rear);
		else {
			stage.go(LOOKS.whole);
			follows = true;
		}
	}
	const release = () => washers.release();
	function key(event: KeyboardEvent, side: Side) {
		if (event.key !== ' ' && event.key !== 'Enter') return;
		// Its own click would start it a second time.
		event.preventDefault();
		if (!event.repeat && event.type === 'keydown') press(side);
		if (event.type === 'keyup') release();
	}
	/** Of a screen reader: there was no finger and no key. */
	function click(event: MouseEvent, side: Side) {
		if (event.detail) return;
		press(side);
		release();
	}
	$effect(() => {
		const stop = () => (follows = false);
		stage.controls.addEventListener('start', stop);
		return () => stage.controls.removeEventListener('start', stop);
	});
	$effect(() => {
		// `follows` is no state, so what changes has to be read first.
		if (told.side !== 'rear' || told.come < 0.72 || !follows) return;
		follows = false;
		stage.go(LOOKS.rear);
	});
	export function show(nodes: string[]) {
		const lines = SIDES.flatMap((side) => washers.pumps[side].lines);
		const line = lines.find(({ off: gone }) => gone && nodes.includes(gone.node));
		if (line) stage.goTo(line.place(line.end).map((v) => v / 1000) as At, 1.6);
	}

	const title = $derived(
		told.state === 'rest'
			? t.ready
			: told.state === 'spraying'
				? t.spraying[told.side ?? last ?? 'front']
				: t[told.state]
	);
	const says = $derived(
		dry
			? t.first
			: told.state === 'leaking'
				? t.nothing(offName)
				: told.state === 'coming'
					? t.reached(Math.round(told.come * 100), told.at ? nameOf(told.at) : f.start)
					: told.state === 'spraying'
						? t.rate(Math.round(told.flow))
						: last === undefined || off.length
							? told.used < 1
								? t.start
								: ''
							: last === 'front'
								? t.held
								: t.back
	);
	const full = $derived(lab.loops['Washer fluid']?.full ?? 0);
</script>

<div class="wash">
	{#each SIDES as side (side)}
		<button
			class="pill"
			aria-pressed={told.side === side}
			disabled={dry}
			data-wash={side}
			onpointerdown={(event) => {
				if (event.button) return;
				event.currentTarget.setPointerCapture(event.pointerId);
				press(side);
			}}
			onpointerup={release}
			onpointercancel={release}
			onkeydown={(event) => key(event, side)}
			onkeyup={(event) => key(event, side)}
			onblur={release}
			onclick={(event) => click(event, side)}
			oncontextmenu={(event) => event.preventDefault()}
		>
			{t.wash[side]}
		</button>
	{/each}
</div>
<p class="quiet">{t.hint}</p>

<h2 aria-live="polite">{title}</h2>
<p class="says" data-full="true" data-washing={told.state}>{says}</p>
<dl data-used={told.used}>
	<dt>{t.used}</dt>
	<dd>{liters(told.used)}</dd>
	<dt>{t.left}</dt>
	<dd>{liters(Math.max(0, full * 1000 - told.used))}</dd>
</dl>
<div class="row again">
	<button class="pill" onclick={() => washers.refill()}>{t.refill}</button>
	<button class="pill" onclick={() => washers.dry()}>{t.dry}</button>
	{#if off.length}
		<button class="pill" onclick={() => ontake([])}>{f.back}</button>
	{/if}
</div>
{#if blocked}<p class="warn note">{t.blocked(blocked)}</p>{/if}

<h2>{f.take}</h2>
{#each groups as { side, parts } (side)}
	<h3>{t.take[side]}</h3>
	<div class="list">
		{#each parts as { name, nodes } (nodes[0])}
			<button
				aria-pressed={off.includes(nodes[0])}
				onclick={() => ontake(off.includes(nodes[0]) ? [] : nodes)}
			>
				{name}
			</button>
		{/each}
	</div>
{/each}

<style>
	.wash {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 8px;
		margin: 14px 0 6px;
	}
	.wash button {
		min-height: 52px;
		justify-content: center;
		text-align: center;
		line-height: 1.2;
		font-weight: 600;
		/* On a phone the picture stays on top of the page. */
		scroll-margin-top: calc(46svh + var(--head) + 16px);
		touch-action: manipulation;
		user-select: none;
		-webkit-user-select: none;
		-webkit-touch-callout: none;
	}
	.wash button[aria-pressed='true'] {
		background: #58a6ff;
		color: #06121f;
	}
	.wash button:disabled {
		opacity: 0.45;
	}
	/* So that the numbers below don't jump while the water runs. */
	.says {
		min-height: 3em;
	}
	.again {
		margin-top: 12px;
	}
	.note {
		margin-top: 14px;
		font-size: 14.5px;
	}
	h3 {
		margin: 12px 0 4px;
		color: var(--quiet);
		font-size: 14.5px;
		font-weight: 600;
	}
	.list button[aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
</style>
