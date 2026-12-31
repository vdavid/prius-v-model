<script lang="ts">
	/** The car's own power split, cut open in front of the planets. */
	import type { GearScene } from '../../car/gears';
	import type { Manifest } from '../../facts';
	import manifest from '../../generated/manifest.json';
	import type { Drawn } from '../types';
	import Waiting from '../Waiting.svelte';

	let { values, run, says, lang }: Drawn = $props();
	let gears = $state.raw<GearScene>();
	let phase = $state<'loading' | 'failed' | 'here'>('loading');
	let size = $state(0);

	function stage(canvas: HTMLCanvasElement) {
		let made: GearScene | undefined;
		let gone = false;
		import('../../car/gears')
			.then(({ GearScene }) => {
				if (gone) return;
				made = new GearScene(
					canvas,
					manifest as unknown as Manifest,
					() => (phase = 'here'),
					() => (phase = 'failed')
				);
				gears = made;
			})
			.catch(() => (phase = 'failed'));
		return () => {
			gone = true;
			made?.dispose();
		};
	}
	$effect(() => gears?.setSize(size));
	$effect(() => gears?.set({ kmh: values.kmh, rpm: values.rpm, run }));
</script>

<div bind:clientWidth={size}>
	<canvas {@attach stage} aria-label={says}></canvas>
	<Waiting {phase} {lang} />
</div>

<style>
	div {
		position: relative;
		aspect-ratio: 1;
	}
	canvas {
		display: block;
		width: 100%;
		height: 100%;
	}
</style>
