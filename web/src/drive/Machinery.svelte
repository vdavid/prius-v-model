<script lang="ts">
	/** What turns inside the car while it drives, with who gives and who takes. All its words are here. */
	import type { DriveScene, State } from './view/scene';

	let { scene, now }: { scene?: DriveScene; now?: State } = $props();
	const all = $derived(now?.machinery);
	const turns = (rpm: number) => Math.abs(Math.round(rpm / 10) * 10).toLocaleString('en-US');
	const kw = (one: number) => `${Math.abs(one).toFixed(Math.abs(one) < 9.95 ? 1 : 0)} kW`;
	const electric = (name: string, { rpm, kw: power }: { rpm: number; kw: number }) => ({
		name,
		turns: turns(rpm),
		tone: Math.abs(power) < 0.25 ? 'quiet' : power > 0 ? 'out' : 'in',
		does:
			Math.abs(power) < 0.25 ? 'turns along' : `${power > 0 ? 'pushes with' : 'makes'} ${kw(power)}`
	});
	const rows = $derived(
		all
			? [
					{
						name: 'Engine',
						turns: turns(all.engine.rpm),
						tone: all.engine.burns ? 'fuel' : 'quiet',
						does: all.engine.burns
							? `gives ${kw(Math.max(all.engine.kw, 0))}`
							: all.engine.rpm > 50
								? 'turns without fuel'
								: 'rests'
					},
					electric('Generator', all.generator),
					electric('Motor', all.motor)
				]
			: []
	);
	function picture(element: HTMLElement) {
		scene?.setMachine(element);
		return () => scene?.setMachine();
	}
</script>

<p>Slowed down {all?.slower ?? 200} times</p>
<div class="picture" {@attach picture} aria-hidden="true"></div>
<dl>
	{#each rows as { name, turns, tone, does } (name)}
		<div>
			<dt class={tone}>{name}</dt>
			<dd>{turns} rpm</dd>
			<dd>{does}</dd>
		</div>
	{/each}
</dl>

<style>
	.picture {
		aspect-ratio: 2.1;
	}
	dl {
		display: grid;
		gap: 2px;
		margin: -1px 0 0;
		padding: 8px 12px 9px;
		background: #0d1013;
	}
	dl div {
		display: grid;
		grid-template-columns: 5.6em 6.2em 1fr;
		font-size: 15px;
		line-height: 1.35;
		white-space: nowrap;
	}
	dt {
		font-weight: 600;
	}
	dd {
		margin: 0;
	}
	p {
		position: absolute;
		top: 6px;
		left: 12px;
		color: var(--quiet);
		font-size: 13px;
	}
	.fuel {
		color: var(--fuel);
	}
	.out {
		color: var(--use);
	}
	.in {
		color: var(--charge);
	}
	.quiet {
		color: var(--quiet);
	}
	@media (max-width: 760px), (max-height: 520px) {
		dl div {
			grid-template-columns: 5.2em 5.6em 1fr;
			font-size: 12px;
		}
		dl {
			padding: 4px 8px 5px;
		}
		p {
			left: 8px;
			font-size: 11px;
		}
	}
	/* On its side, a phone has the pedals right below. */
	@media (max-height: 520px) {
		.picture {
			aspect-ratio: 2.7;
		}
		dl {
			gap: 0;
		}
		dl div {
			font-size: 11px;
			line-height: 1.25;
		}
	}
</style>
