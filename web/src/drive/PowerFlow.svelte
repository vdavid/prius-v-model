<script lang="ts">
	import { untrack } from 'svelte';
	import { prefersReducedMotion } from 'svelte/motion';
	import {
		barShare,
		colorsOf,
		drawPower,
		GAP,
		remember,
		TRACE,
		type Moment
	} from './power-picture';

	let {
		battery,
		engine,
		moving,
		time,
		still
	}: {
		/** kW, out of the battery is positive. */
		battery: number;
		engine: boolean;
		/** Whether light runs along the bar. */
		moving: boolean;
		/** Seconds of driving. */
		time: number;
		/** Nothing moves: paused, or over. */
		still: boolean;
	} = $props();

	/** 30 pictures a second are enough for it. */
	const FRAME = 1000 / 30;
	/** A new value is there after about half a second, and nothing goes on from it. */
	const EASE = 140;
	const share = $derived(barShare(battery));

	function play(canvas: HTMLCanvasElement) {
		const pen = canvas.getContext('2d')!;
		const colors = colorsOf(canvas);
		let size = { width: 0, height: 0 };
		let trace: Moment[] = [];
		let shown = untrack(() => ({ share, warm: engine ? 1 : 0 }));
		let told = { time: 0, at: 0 };
		let run = 0;
		let drawn = 0;
		let frame = 0;

		const ease = (from: number, to: number, ms: number) => {
			if (prefersReducedMotion.current) return to;
			const next = to + (from - to) * Math.exp(-ms / EASE);
			return Math.abs(next - to) < 0.004 ? to : next;
		};
		function draw(at: number) {
			const ms = Math.min(200, at - drawn);
			drawn = at;
			shown = {
				share: ease(shown.share, share, ms),
				warm: ease(shown.warm, engine ? 1 : 0, ms)
			};
			const runs = moving && !still && !prefersReducedMotion.current;
			if (runs) run = (run + ((22 + 90 * Math.abs(shown.share)) * ms) / 1000) % GAP;
			pen.setTransform(canvas.width / size.width, 0, 0, canvas.height / size.height, 0, 0);
			drawPower(pen, colors, {
				...size,
				...shown,
				// The game tells ten times a second, and the trace sinks on in between.
				now: told.time + (still ? 0 : Math.min((at - told.at) / 1000, 0.1)),
				trace,
				run: runs ? run : undefined
			});
		}
		const tick = (at: number) => {
			frame = 0;
			if (at - drawn > FRAME - 4) draw(at);
			if (!still) frame = requestAnimationFrame(tick);
		};
		const resize = new ResizeObserver(() => {
			const { clientWidth: width, clientHeight: height } = canvas;
			const dense = Math.min(3, devicePixelRatio);
			size = { width, height };
			canvas.width = Math.round(width * dense);
			canvas.height = Math.round(height * dense);
			// A new size empties the canvas.
			if (width) draw(performance.now());
		});
		resize.observe(canvas);
		$effect(() => {
			const moment = { at: time, share, engine };
			const last = trace.at(-1);
			// A new drive, or a jump.
			if (last && (last.at > time || time - last.at > TRACE)) trace = [];
			told = { time, at: performance.now() };
			// Four a second tell as much as ten.
			if (time - (trace.at(-1)?.at ?? -1) > 0.24) trace = remember(trace, moment);
			if (!still || size.width) frame ||= requestAnimationFrame(tick);
		});
		return () => {
			resize.disconnect();
			cancelAnimationFrame(frame);
		};
	}
</script>

<canvas aria-hidden="true" {@attach play}></canvas>

<style>
	canvas {
		display: block;
		width: 100%;
		height: 100%;
	}
</style>
