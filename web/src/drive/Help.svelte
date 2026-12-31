<script lang="ts">
	/** All that one doesn't need for driving: behind the “?”, and it stops the drive while it's open. */
	import { untrack } from 'svelte';
	import { T } from '../texts';
	import Icon from '../ui/Icon.svelte';
	import type { Quality } from '../car/pace';
	import type icons from '../icons.json';
	import type { DriveScene, State } from './view/scene';

	interface Props {
		scene?: DriveScene;
		now?: State;
		inside: boolean;
		loud: boolean;
		large: boolean;
		look: () => void;
		sound: () => void;
		enlarge: () => void;
		/** What turns inside. */
		machine: boolean;
		open: () => void;
		close: () => void;
		/** So that the next visit has the same picture. */
		keepQuality: (quality: Quality) => void;
		/** The trip, or the free drive. */
		begin: (trip: boolean) => void;
	}
	let {
		scene,
		now,
		inside,
		loud,
		large,
		look,
		sound,
		enlarge,
		machine,
		open,
		close,
		keepQuality,
		begin
	}: Props = $props();

	const NEXT = { auto: 'high', high: 'low', low: 'auto' } as const;
	let quality = $state(untrack(() => scene?.quality ?? 'auto'));
	let talks = $state(untrack(() => scene?.talks ?? true));
	const LIGHTS: Record<State['lights'], keyof typeof icons> = {
		off: 'bulb-off',
		position: 'sun-low',
		low: 'bulb',
		high: 'sun-high'
	};
	const t = T.drive;
	const lights = $derived(now?.lights ?? 'low');
	const rows = $derived<
		{ name: string; is: string; icon: keyof typeof icons; key: string; act: () => void }[]
	>([
		{
			name: t.rows.look,
			is: inside ? t.rows.seat : t.rows.behind,
			icon: inside ? 'steering-wheel' : 'car',
			key: 'C',
			act: look
		},
		{
			name: t.rows.lights,
			is: t.lights[lights],
			icon: LIGHTS[lights],
			key: 'L',
			act: () => scene?.turnLights()
		},
		{
			name: t.rows.stability,
			is: now?.stability ? t.rows.on : t.rows.slides,
			icon: now?.stability ? 'shield-check' : 'shield-off',
			key: 'T',
			act: () => scene?.setStability()
		},
		{
			name: t.rows.gear,
			is: now?.low ? t.rows.b : t.rows.d,
			icon: 'automatic-gearbox',
			key: 'B',
			act: () => scene?.shift()
		},
		...(now?.wash
			? [
					{
						name: t.rows.wipers,
						is: t.rows.lever[now.wash.lever],
						icon: 'wiper' as const,
						key: 'V',
						act: () => scene?.turnWipers()
					},
					{
						name: t.rows.rear,
						is: t.rows.rears[now.wash.rear],
						icon: 'wiper' as const,
						key: 'N',
						act: () => scene?.turnRear()
					},
					{
						name: t.rows.washFront,
						is: t.rows.tank(Math.round(now.wash.tank * 100)),
						icon: 'wiper-wash' as const,
						key: 'J',
						act: () => wash('front')
					},
					{
						name: t.rows.washRear,
						is: t.rows.far,
						icon: 'wiper-wash' as const,
						key: 'U',
						act: () => wash('rear')
					}
				]
			: []),
		{
			name: t.rows.display,
			is: large ? t.rows.large : t.rows.small,
			icon: large ? 'zoom-out' : 'zoom-in',
			key: 'Z',
			act: enlarge
		},
		{
			name: t.machine.row,
			is: machine ? t.machine.shown : t.machine.hidden,
			icon: 'engine',
			key: 'G',
			act: open
		},
		{
			name: t.rows.sound,
			is: loud ? t.rows.on : t.rows.off,
			icon: loud ? 'volume' : 'volume-off',
			key: 'M',
			act: sound
		},
		{
			name: t.rows.picture,
			is: t.rows.quality[quality],
			icon: 'photo',
			key: '',
			act: () => {
				quality = NEXT[quality];
				scene?.setQuality(quality);
				keepQuality(quality);
			}
		},
		...(now?.trip
			? [
					{
						name: t.rows.talks,
						is: talks ? t.rows.on : t.rows.off,
						icon: 'message-circle' as const,
						key: '',
						act: () => {
							talks = !talks;
							scene?.setTalks(talks);
						}
					}
				]
			: [])
	]);
	/** The drive goes on for it, or one wouldn't see it. */
	function wash(side: 'front' | 'rear') {
		close();
		scene?.spray(side);
		scene?.spray();
	}
	const focus = (button: HTMLButtonElement) => button.focus({ preventScroll: true });
</script>

<div class="help" role="dialog" aria-label={t.controls}>
	<header>
		<h2>{t.controls}</h2>
		<button aria-label={t.close} onclick={close} {@attach focus}><Icon name="x" /></button>
	</header>
	<ul>
		{#each rows as { name, is, icon, key, act } (name)}
			<li>
				<button aria-label="{name}: {is}" onclick={act}>
					<Icon name={icon} /><span>{name} <i>{is}</i></span>{#if key}<kbd>{key}</kbd>{/if}
				</button>
			</li>
		{/each}
		<li>
			<button onclick={() => begin(!now?.trip)}>
				<Icon name={now?.trip ? 'road' : 'school'} />
				<span>{now?.trip ? t.toFree : t.toTrip} <i>{t.rows.anew}</i></span>
			</button>
		</li>
	</ul>
	<div class="keys">
		<h3>{t.keysTitle}</h3>
		<dl>
			{#each t.keys as [all, what] (all)}
				<div>
					<dt>
						{#each all.split(' ') as key (key)}<kbd>{key}</kbd>{/each}
					</dt>
					<dd>{what}</dd>
				</div>
			{/each}
		</dl>
	</div>
	<p class="touch">{t.touch}</p>
	<p>{t.stuck}</p>
	<p>{t.windows}</p>
	<p>{t.notes}</p>
</div>

<style>
	.help {
		position: absolute;
		top: calc(var(--head) + 8px);
		right: clamp(8px, 1.8vw, 20px);
		z-index: 3;
		width: min(420px, calc(100% - 16px));
		max-height: calc(100% - var(--head) - 16px);
		overflow-y: auto;
		padding: 14px 18px 18px;
		border-radius: 20px;
		background: rgb(16 19 23 / 0.94);
		box-shadow: 0 6px 30px rgb(0 0 0 / 0.5);
	}
	header {
		display: flex;
		align-items: center;
		justify-content: space-between;
	}
	header button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		margin-right: -10px;
	}
	h2 {
		font-size: 20px;
	}
	li button {
		display: flex;
		align-items: center;
		gap: 14px;
		width: 100%;
		min-height: 46px;
		border-bottom: 1px solid var(--line);
		text-align: left;
	}
	li span {
		flex: 1;
	}
	i {
		color: var(--quiet);
		font-style: normal;
	}
	p {
		margin-top: 12px;
		color: var(--quiet);
		font-size: 15px;
	}
	kbd {
		display: inline-block;
		min-width: 1.7em;
		padding: 0 0.4em;
		border-radius: 6px;
		background: var(--lifted);
		color: var(--ink);
		font: inherit;
		font-size: 0.88em;
		text-align: center;
	}
	h3 {
		margin: 16px 0 6px;
		font-size: 16px;
	}
	dl div {
		display: grid;
		grid-template-columns: 8.4em 1fr;
		padding: 3px 0;
		font-size: 15px;
	}
	dt {
		display: flex;
		gap: 4px;
	}
	dd {
		margin: 0;
		color: var(--quiet);
	}
	.touch {
		display: none;
	}
	@media (pointer: coarse) {
		.touch {
			display: block;
		}
		.keys,
		kbd {
			display: none;
		}
	}
	@media (max-height: 520px) {
		.help {
			width: min(640px, calc(100% - 16px));
		}
		ul {
			display: grid;
			grid-template-columns: 1fr 1fr;
			column-gap: 24px;
		}
	}
</style>
