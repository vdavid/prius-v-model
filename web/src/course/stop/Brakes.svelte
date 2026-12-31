<script lang="ts">
	/** The car's four brakes without the wheels. They turn, and close for as long as somebody holds the button. */
	import type { Look, Stage } from '../../lab/stage';
	import type { Lang } from '../types';
	import Waiting from '../Waiting.svelte';
	import { STOP } from './words';

	let { lang }: { lang: Lang } = $props();
	const words = $derived(STOP[lang]);
	const FILES = [
		'steering-and-suspension',
		'brakes-and-wheels',
		'brake-lines',
		'pedals',
		'bay-electrics-and-fluids'
	];
	const LOOKS: Record<'near' | 'all', Look> = {
		near: { from: [1.12, 0.66, 1.98], at: [0.77, 0.34, 1.43] },
		all: { from: [2.4, 2.4, 3.1], at: [0.05, 0.25, 0.25] }
	};
	/** Millimeters that the pads stand open. In the real car it's a fraction of one: `words.truth` says so. */
	const OPEN = 16;
	const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
	let phase = $state<'loading' | 'failed' | 'here'>('loading');
	let stage = $state.raw<Stage>();
	let wide = $state(0);
	let high = $state(0);
	let view = $state<'near' | 'all'>('near');
	let held = $state(false);

	/** How far the pedal is down, from 0 to 1, how fast the discs turn, and where they are. */
	let [down, speed, angle] = [0, 1, 0];
	function pose(made: Stage) {
		const out = OPEN * (1 - down);
		const both = Object.entries({
			'front-hub-turn': angle,
			'rear-hub-turn': angle,
			'front-caliper-press-slide': out,
			'front-brake-pad-outer-press-slide': out,
			'front-brake-pad-inner-press-slide': -out,
			'rear-caliper-press-slide': out,
			'rear-brake-pad-outer-press-slide': out,
			'rear-brake-pad-inner-press-slide': -out
		}).flatMap(([id, by]) => [
			[id, by],
			[`${id}@right`, by]
		]);
		made.pose({ 'brake-pedal-turn': 20 * down, ...Object.fromEntries(both) }, true);
	}
	function draw(canvas: HTMLCanvasElement) {
		let made: Stage | undefined;
		let gone = false;
		import('../../lab/stage')
			.then(({ Stage, rgb }) => {
				if (gone) return;
				made = new Stage(
					canvas,
					LOOKS.near,
					{
						onload: (share) => {
							if (share < 1 || !made?.car) return;
							const all = made.car.names();
							// Without the calipers, one sees the pads: the hands that squeeze.
							made.car.setOff(
								all.filter((name) => /wheel|tire|cover|caliper|pad-clip|slide-pin/.test(name))
							);
							made.car.shine(
								all.filter((name) => /^(front|rear)-brake-pad-(inner|outer)(@right)?$/.test(name)),
								rgb('#ff8a70').multiplyScalar(2.6)
							);
							pose(made);
							phase = 'here';
						},
						onfail: () => (phase = 'failed')
					},
					FILES
				);
				canvas.style.touchAction = 'pan-y';
				made.controls.enableZoom = false;
				made.controls.enablePan = false;
				made.show(['brakes']);
				made.onframe = (ms) => {
					if (phase !== 'here' || !made) return false;
					const before = down;
					const to = held ? 1 : 0;
					down = still ? to : down + Math.sign(to - down) * Math.min(Math.abs(to - down), ms / 350);
					if (down !== before && (down === 0) !== (before === 0))
						made.car?.shine(
							made.car.names().filter((name) => /^(look-)?brake-tube-|brake-hose/.test(name)),
							rgb(down ? '#ffc83d' : '#ffffff').multiplyScalar(down ? 3 : 1)
						);
					// They stop only once the pads are on them.
					speed = down === 1 ? Math.max(0, speed - ms / 700) : Math.min(1, speed + ms / 1200);
					if (!still) angle += speed * ms * 0.14;
					const moves = down !== before || (!still && speed > 0);
					if (moves) pose(made);
					return moves;
				};
				stage = made;
			})
			.catch(() => (phase = 'failed'));
		return () => {
			gone = true;
			made?.dispose();
		};
	}
	const key = (event: KeyboardEvent, on: boolean) => {
		if (event.key !== ' ' && event.key !== 'Enter') return;
		event.preventDefault();
		held = on;
	};
	$effect(() => stage?.setSize(wide, high));
	$effect(() => stage?.go(LOOKS[view]));
</script>

<svelte:window onpointerup={() => (held = false)} onblur={() => (held = false)} />

<div class="stage" bind:clientWidth={wide} bind:clientHeight={high}>
	<canvas {@attach draw} aria-label={words.live}></canvas>
	<Waiting {phase} {lang} />
</div>
<button
	class={['press', { held }]}
	disabled={phase !== 'here'}
	data-press
	onpointerdown={() => (held = true)}
	onpointercancel={() => (held = false)}
	oncontextmenu={(event) => event.preventDefault()}
	onkeydown={(event) => key(event, true)}
	onkeyup={(event) => key(event, false)}
	onblur={() => (held = false)}
>
	{words.press}
</button>
<p>
	<button class="pill" aria-pressed={view === 'near'} onclick={() => (view = 'near')}>
		{words.near}
	</button>
	<button class="pill" aria-pressed={view === 'all'} onclick={() => (view = 'all')}>
		{words.all}
	</button>
</p>

<style>
	.stage {
		position: relative;
		aspect-ratio: 8 / 5;
		overflow: hidden;
		border-radius: 18px;
	}
	canvas {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
	}
	.press {
		width: 100%;
		min-height: 84px;
		margin-top: 14px;
		border-radius: 24px;
		background: var(--warn);
		color: #2a0d05;
		font-size: 26px;
		font-weight: 700;
		touch-action: none;
		user-select: none;
		-webkit-user-select: none;
		-webkit-touch-callout: none;
	}
	.press:disabled {
		opacity: 0.4;
	}
	.held {
		background: var(--charge);
		color: #04251a;
	}
	p {
		display: flex;
		gap: 10px;
		margin-top: 12px;
	}
	.pill {
		flex: 1;
		justify-content: center;
		min-height: 56px;
		font-size: 18px;
	}
	.pill[aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
</style>
