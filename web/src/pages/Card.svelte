<script lang="ts">
	/** The card of what's picked: where in the car it is, and what one can do with it. What's below that is the caller's. */
	import type { Snippet } from 'svelte';
	import type { Thing } from '../car/things';
	import Icon from '../ui/Icon.svelte';

	interface Props {
		name: string;
		quantity?: number;
		/** The things around it, the biggest first. */
		path: Thing[];
		/** Its layer, for what's in no thing. */
		layer?: { name: string; go: () => void };
		/** Nothing else shows. */
		alone: boolean;
		/** Its shape has arrived. */
		here: boolean;
		/** Can be taken apart here: 0 to 1. */
		apart: number;
		onapart: (by: number) => void;
		onpath: (thing: Thing | undefined) => void;
		onalone: () => void;
		onhide: () => void;
		ongo: () => void;
		oncopy: () => Promise<void>;
		onclose: () => void;
		children: Snippet;
	}
	let {
		name,
		quantity = 1,
		path,
		layer,
		alone,
		here,
		apart,
		onapart,
		onpath,
		onalone,
		onhide,
		ongo,
		oncopy,
		onclose,
		children
	}: Props = $props();

	let copied = $state<'yes' | 'no'>();
	async function copy() {
		copied = await oncopy().then(
			() => 'yes' as const,
			() => 'no' as const
		);
		setTimeout(() => (copied = undefined), 1800);
	}
</script>

<section aria-label={name}>
	<header>
		<div>
			<nav aria-label="Where it is">
				<ol>
					<li><button onclick={() => onpath(undefined)}>Car</button></li>
					{#each path as thing (thing.id)}
						<li><button onclick={() => onpath(thing)}>{thing.name}</button></li>
					{/each}
					{#if layer && !path.length}
						<li><button onclick={layer.go}>{layer.name}</button></li>
					{/if}
				</ol>
			</nav>
			<h2>
				{name}{#if quantity > 1}{' '}<span>× {quantity}</span>{/if}
			</h2>
		</div>
		<button class="close" aria-label="Close" title="Close (Escape)" onclick={onclose}>
			<Icon name="x" />
		</button>
	</header>
	<div class="do">
		<button
			aria-pressed={alone}
			title={alone ? 'Show the whole car (O)' : 'Show only this (O)'}
			onclick={onalone}
		>
			<Icon name={alone ? 'car' : 'eye'} size={20} />{alone ? 'Whole car' : 'Only this'}
		</button>
		<button title="Hide this (Backspace)" onclick={onhide}>
			<Icon name="eye-off" size={20} /><span>Hide <kbd aria-hidden="true">⌫</kbd></span>
		</button>
		<button disabled={!here} title="Go there (G)" onclick={ongo}>
			<Icon name="focus-2" size={20} />Go there
		</button>
		<button title="Copy a link to what you see (C)" onclick={copy}>
			<Icon name={copied === 'yes' ? 'check' : 'link'} size={20} />
			<span aria-live="polite">
				{copied === 'yes' ? 'Copied' : copied === 'no' ? 'Didn’t copy' : 'Copy link'}
			</span>
		</button>
	</div>
	{#if alone}
		<label class="apart">
			Take it apart
			<input
				type="range"
				min="0"
				max="1"
				step="0.01"
				value={apart}
				oninput={(event) => onapart(event.currentTarget.valueAsNumber)}
			/>
		</label>
	{/if}
	<div class="in">{@render children()}</div>
</section>

<style>
	section {
		position: absolute;
		z-index: 2;
		top: calc(var(--head) + 12px);
		left: 24px;
		display: flex;
		flex-direction: column;
		width: 340px;
		max-height: calc(100dvh - var(--head) - 110px);
		border-radius: 16px;
		background: var(--glass);
		backdrop-filter: blur(18px);
	}
	header {
		display: flex;
		justify-content: space-between;
		gap: 12px;
		padding: 12px 8px 10px 20px;
	}
	ol {
		display: flex;
		flex-wrap: wrap;
		color: var(--quiet);
		font-size: 14px;
	}
	li {
		display: flex;
		align-items: center;
	}
	li + li::before {
		content: '›';
		padding: 0 6px;
	}
	li button {
		padding: 4px 0;
		text-align: left;
	}
	li button:hover {
		color: var(--ink);
		text-decoration: underline;
		text-underline-offset: 0.2em;
	}
	h2 {
		margin-top: 2px;
		color: var(--point);
		font-size: 22px;
		letter-spacing: -0.01em;
	}
	h2 span {
		color: var(--quiet);
		font-weight: 450;
	}
	.close {
		display: grid;
		flex: none;
		place-items: center;
		width: 44px;
		height: 44px;
		margin-top: -4px;
		color: var(--quiet);
	}
	.do {
		display: grid;
		flex: none;
		grid-template-columns: repeat(4, 1fr);
		gap: 6px;
		padding: 2px 14px 12px;
	}
	.do button {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: 5px;
		min-height: 58px;
		padding: 0 2px;
		border-radius: 12px;
		background: var(--lifted);
		font-size: 13.5px;
		font-weight: 550;
		line-height: 1.1;
		white-space: nowrap;
		transition: background 0.15s;
	}
	.do button:hover:not([aria-pressed='true']) {
		background: #2a323a;
	}
	.do button:disabled {
		opacity: 0.45;
	}
	.do [aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
	kbd {
		color: var(--quiet);
		font: inherit;
	}
	/* No keyboard, no key. */
	@media (hover: none) {
		kbd {
			display: none;
		}
	}
	.apart {
		flex: none;
		padding: 0 20px 8px;
		font-size: 15px;
		font-weight: 550;
	}
	.in {
		padding: 4px 20px 20px;
		overflow-y: auto;
	}
	@media (max-width: 860px) {
		section {
			z-index: 4;
			inset: auto 0 0;
			width: auto;
			max-height: 52dvh;
			border-radius: 18px 18px 0 0;
			background: var(--raised);
		}
		li button {
			min-height: 36px;
		}
		.in {
			padding-bottom: calc(20px + env(safe-area-inset-bottom));
		}
	}
</style>
