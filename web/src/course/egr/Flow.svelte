<script lang="ts">
	/** The car's own parts, with the gas in them. Below: one cylinder, by eye. */
	import { gasOf } from '../../../../blender/gas-way.mjs';
	import type { Stage } from '../../lab/stage';
	import type { Drawn } from '../types';
	import Waiting from '../Waiting.svelte';
	import { COLORS } from './gas';
	import type { State, Way } from './way';

	let { values, run, says, lang }: Drawn = $props();
	const state_ = $derived(values as unknown as State);
	const now = $derived(gasOf(state_));
	const words = $derived(
		lang === 'hu'
			? {
					in: 'Levegő és benzin',
					back: 'Visszavezetett kipufogógáz',
					heat: 'Az égés hője',
					pull: 'Amennyit a szívás elvisz',
					less: 'kevés',
					more: 'sok'
				}
			: {
					in: 'Air and petrol',
					back: 'Exhaust gas let back in',
					heat: 'Heat of the burn',
					pull: 'Effort lost to suction',
					less: 'little',
					more: 'a lot'
				}
	);
	let stage = $state.raw<Stage>();
	let way = $state.raw<Way>();
	let phase = $state<'loading' | 'failed' | 'here'>('loading');
	let wide = $state(0);
	let high = $state(0);

	function draw(canvas: HTMLCanvasElement) {
		let gone = false;
		let made: Stage | undefined;
		const start = () =>
			Promise.all([import('../../lab/stage'), import('./way')])
				.then(([{ Stage }, { Way }]) => {
					if (gone) return;
					made = new Stage(
						canvas,
						{ from: [0.92, 1.08, 2.16], at: [0.01, 0.68, 1.46] },
						{
							onload: (share) => {
								if (share < 1 || !made) return;
								way = new Way(made);
								phase = 'here';
							},
							onfail: () => (phase = 'failed')
						},
						['intake', 'exhaust']
					);
					canvas.style.touchAction = 'pan-y';
					made.controls.enableZoom = false;
					made.controls.enablePan = false;
					stage = made;
				})
				.catch(() => (phase = 'failed'));
		const near = new IntersectionObserver(
			([{ isIntersecting }]) => {
				if (!isIntersecting) return;
				near.disconnect();
				void start();
			},
			{ rootMargin: '400px' }
		);
		near.observe(canvas);
		return () => {
			gone = true;
			near.disconnect();
			way?.dispose();
			made?.dispose();
		};
	}
	$effect(() => stage?.setSize(wide, high));
	$effect(() => {
		if (phase === 'here') way?.set({ ...state_ }, run);
	});

	/** A hundred dots at fixed places. How many are orange is the share itself. */
	const DOTS = Array.from({ length: 100 }, (_, k) => {
		const [a, b] = [
			0.618034 * k + 0.09 * Math.sin(12.9 * k) + 1,
			0.754878 * k + 0.09 * Math.sin(78.2 * k) + 1
		].map((v) => v % 1);
		return { x: 27 + a * 86, y: 34 + b * 48 };
	});
	const full = $derived(40 + 0.6 * state_.load);
	const shown = $derived(DOTS.filter((_, k) => k < full));
	const orange = $derived((now.share / 100) * full);
	const burn = $derived(`hsl(${46 - 34 * now.heat} 100% ${66 - 12 * now.heat}%)`);
	const bars = $derived([
		{ name: words.heat, by: now.heat, color: burn },
		{ name: words.pull, by: now.pull, color: 'var(--ink)' }
	]);
</script>

<div class="stage" bind:clientWidth={wide} bind:clientHeight={high}>
	<canvas {@attach draw} aria-label={says}></canvas>
	<Waiting {phase} {lang} />
</div>
<div class="below">
	<svg viewBox="0 0 140 132" role="img" aria-label={says}>
		<defs>
			<radialGradient id="egr-burn" cx="50%" cy="0%" r="100%">
				<stop offset="0" stop-color={burn} stop-opacity={0.25 + 0.7 * now.heat} />
				<stop offset="1" stop-color={burn} stop-opacity="0" />
			</radialGradient>
		</defs>
		<path class="wall" d="M14 22v106M126 22v106M14 24Q14 8 34 8h72q20 0 20 16" />
		<rect x="20" y="16" width="100" height="72" rx="8" fill="url(#egr-burn)" />
		{#each shown as { x, y }, k (k)}
			<circle cx={x} cy={y} r="2.3" fill={k < orange ? COLORS.hot : COLORS.air} />
		{/each}
		<path class="plug" d="M70 6v12M66 22h8" />
		<rect class="piston" x="18" y="90" width="104" height="26" rx="4" />
		<path class="ring" d="M18 97h104M18 103h104" />
	</svg>
	<div>
		<p class="key"><i style:background={COLORS.air}></i>{words.in}</p>
		<p class="key"><i style:background={COLORS.hot}></i>{words.back}</p>
		{#each bars as { name, by, color } (name)}
			<p class="bar">
				<span>{name}</span>
				<b><i style:width={`${Math.round(by * 100)}%`} style:background={color}></i></b>
				<small><span>{words.less}</span><span>{words.more}</span></small>
			</p>
		{/each}
	</div>
</div>

<style>
	.stage {
		position: relative;
		aspect-ratio: 16 / 11;
		overflow: hidden;
		border-radius: 14px;
	}
	canvas {
		display: block;
		width: 100%;
		height: 100%;
		cursor: grab;
	}
	.below {
		display: grid;
		grid-template-columns: minmax(120px, 0.8fr) 1fr;
		gap: 20px;
		align-items: center;
		margin-top: 16px;
	}
	svg {
		display: block;
		width: 100%;
	}
	.wall,
	.plug {
		fill: none;
		stroke: var(--quiet);
		stroke-width: 3;
		stroke-linecap: round;
	}
	.piston {
		fill: #5d666f;
	}
	.ring {
		stroke: #2b3137;
		stroke-width: 2;
	}
	.key {
		display: flex;
		gap: 8px;
		align-items: center;
		font-size: 15px;
	}
	.key i {
		flex: none;
		width: 10px;
		height: 10px;
		border-radius: 50%;
	}
	.bar {
		margin-top: 12px;
		font-size: 15px;
	}
	.bar b {
		display: block;
		height: 10px;
		margin: 4px 0 2px;
		overflow: hidden;
		border-radius: 5px;
		background: var(--glass);
	}
	.bar b i {
		display: block;
		height: 100%;
		border-radius: 5px;
		transition: width 0.3s;
	}
	.bar small {
		display: flex;
		justify-content: space-between;
		color: var(--quiet);
		font-size: 13px;
	}
	@media (prefers-reduced-motion: reduce) {
		.bar b i {
			transition: none;
		}
	}
</style>
