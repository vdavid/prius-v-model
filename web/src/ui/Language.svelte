<script lang="ts">
	/** The quiet switch between the languages in the header. It keeps the place. */
	import { T } from '../texts';
	import { keeps, other } from './language';

	/** The open path. */
	let { path }: { path: string } = $props();
</script>

<a
	class="switch"
	{...keeps(path)}
	hreflang={other}
	lang={other}
	title={T.site.otherTitle}
	data-other
>
	<span class="long">{T.site.other}</span><span class="short" aria-hidden="true">
		{other.toUpperCase()}
	</span>
</a>

<style>
	.switch {
		/* The header over the car lets touches through. */
		pointer-events: auto;
		display: flex;
		flex: none;
		align-items: center;
		min-height: 44px;
		padding: 0 6px;
		color: var(--quiet);
		font-size: 14px;
		text-decoration: none;
	}
	.switch:hover {
		color: var(--ink);
	}
	.short {
		display: none;
	}
	@container (max-width: 860px) {
		.long {
			position: absolute;
			clip-path: inset(50%);
		}
		.short {
			display: inline;
		}
	}
</style>
