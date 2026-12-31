<script lang="ts">
	/** All that one doesn't need for driving: behind the “?”, and it stops the drive while it's open. */
	import { untrack } from 'svelte';
	import Icon from '../ui/Icon.svelte';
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
		begin
	}: Props = $props();

	let talks = $state(untrack(() => scene?.talks ?? true));
	const LIGHTS: Record<State['lights'], [string, keyof typeof icons]> = {
		off: ['off', 'bulb-off'],
		position: ['position lights', 'sun-low'],
		low: ['low beams', 'bulb'],
		high: ['high beams', 'sun-high']
	};
	const lights = $derived(LIGHTS[now?.lights ?? 'low']);
	const rows = $derived<
		{ name: string; is: string; icon: keyof typeof icons; key: string; act: () => void }[]
	>([
		{
			name: 'Look from',
			is: inside ? 'the driver’s seat' : 'behind',
			icon: inside ? 'steering-wheel' : 'car',
			key: 'C',
			act: look
		},
		{ name: 'Lights', is: lights[0], icon: lights[1], key: 'L', act: () => scene?.turnLights() },
		{
			name: 'Stability control',
			is: now?.stability ? 'on' : 'off, so the car slides more',
			icon: now?.stability ? 'shield-check' : 'shield-off',
			key: 'T',
			act: () => scene?.setStability()
		},
		{
			name: 'Gear',
			is: now?.low ? 'B: slows down more without gas, for long ways down' : 'D: the usual one',
			icon: 'automatic-gearbox',
			key: 'B',
			act: () => scene?.shift()
		},
		{
			name: 'The car’s display',
			is: large ? 'large' : 'in the car',
			icon: large ? 'zoom-out' : 'zoom-in',
			key: 'Z',
			act: enlarge
		},
		{
			name: 'What turns inside',
			is: machine ? 'shown' : 'hidden',
			icon: 'engine',
			key: 'G',
			act: open
		},
		{
			name: 'Sound',
			is: loud ? 'on' : 'off',
			icon: loud ? 'volume' : 'volume-off',
			key: 'M',
			act: sound
		},
		...(now?.trip
			? [
					{
						name: 'What the kids say',
						is: talks ? 'on' : 'off',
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
	const focus = (button: HTMLButtonElement) => button.focus({ preventScroll: true });
</script>

<div class="help" role="dialog" aria-label="Controls">
	<header>
		<h2>Controls</h2>
		<button aria-label="Close" onclick={close} {@attach focus}><Icon name="x" /></button>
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
				<span>{now?.trip ? 'Free drive' : 'Drive to the preschool'} <i>starts anew</i></span>
			</button>
		</li>
	</ul>
	<p class="keys">
		Also: <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> to drive, <kbd>Q</kbd> <kbd>E</kbd> to
		signal, <kbd>I</kbd> and <kbd>O</kbd> for the display’s pages and its trip, <kbd>P</kbd> to
		pause, <kbd>K</kbd> to look back at the kids, <kbd>F</kbd> to change a flat tire, and
		<kbd>R</kbd> to get back to the road.
	</p>
	<p class="touch">
		Slide a finger anywhere on the picture to steer. Stop, hold the brake again, and the car goes
		backward.
	</p>
	<p>Off the road and not getting anywhere? “Back to the road” shows up after two seconds.</p>
	<p>
		A hedgehog or nails can puncture a tire. Stop, and put the spare on: there’s one. Liters are
		estimates, close to what owners of this car log. So is the eco score on the car’s display.
	</p>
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
