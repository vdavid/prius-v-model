<script lang="ts">
	import { lab } from '../../lab/data';

	/** The day of the oldest result that no longer fits the model. */
	const older = Object.values(lab.packs)
		.flatMap(({ old, day }) => (old ? [day] : []))
		.sort()[0];
	const VIEWS = [
		{
			path: '/lab/rain',
			name: 'Rain',
			kind: 'Live, simplified',
			text: 'Pour rain or a hose over the car, open a door in it, and follow the water into the door and out below.'
		},
		{
			path: '/lab/fluids',
			name: 'Fluids',
			kind: 'Live, simplified',
			text: 'Fill a loop, watch where the pump sends it, and pull off a hose.'
		},
		{
			path: '/lab/open',
			name: 'Open and move',
			kind: 'Recorded',
			text: 'Move doors, windows, seats, and wheels, and see what our model’s parts run into.'
		},
		{
			path: '/lab/balance',
			name: 'Balance and weight',
			kind: 'Live, simplified',
			text: 'Load people and luggage, and see what each axle and spring carries. Or let go of the tailgate.'
		}
	];
	const MORE = [
		{
			path: '/course/generator',
			name: 'The power split, slowed down',
			text: 'A lesson to turn yourself.'
		},
		{
			path: '/films',
			name: 'A cylinder over two turns, and more',
			text: 'Films of the same tests.'
		}
	];
</script>

<main class="page">
	<h1>Lab</h1>
	<p class="lead">
		Tests of the 3D model to play with. They look for faults in it, so what you see is our model’s
		doing: where it leaks, the real car likely doesn’t.
	</p>
	{#if older}
		<p class="older" data-older>
			Some results are from an older version of the model, the oldest from {older}. Rain and Fluids
			say which.
		</p>
	{/if}
	<ul class="views">
		{#each VIEWS as { path, name, kind, text } (path)}
			<li>
				<a href={path}>
					<h2>{name}</h2>
					<p>{text}</p>
					<small class={{ live: kind !== 'Recorded' }}>{kind}</small>
				</a>
			</li>
		{/each}
	</ul>
	<h2 class="more">Elsewhere on the site</h2>
	<ul>
		{#each MORE as { path, name, text } (path)}
			<li><a href={path}>{name}</a> <span>{text}</span></li>
		{/each}
	</ul>
</main>

<style>
	.older {
		margin-top: 18px;
		color: var(--fuel);
	}
	.views {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 380px), 1fr));
		gap: 14px;
		margin-top: 48px;
	}
	.views a {
		display: grid;
		align-content: start;
		gap: 8px;
		height: 100%;
		padding: 24px;
		border-radius: 18px;
		background: var(--raised);
		text-decoration: none;
		transition: background 0.15s;
	}
	.views a:hover {
		background: var(--lifted);
	}
	.views h2 {
		font-size: 26px;
		letter-spacing: -0.012em;
	}
	.views p,
	li span {
		color: var(--quiet);
	}
	small {
		color: var(--fuel);
		font-size: 14px;
		font-weight: 600;
	}
	small.live {
		color: var(--charge);
	}
	.more {
		margin: 48px 0 12px;
		font-size: 20px;
	}
	.more + ul {
		display: grid;
		gap: 10px;
	}
</style>
