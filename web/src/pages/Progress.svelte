<script lang="ts">
	import data from '../generated/progress.json';
	import type { Progress } from '../facts';
	import { PLACE, SHAPE, thousands } from '../words';

	const {
		snapshot,
		systems,
		list,
		modeled,
		shapes,
		places,
		moving,
		joints,
		couplings,
		reasons,
		weights
	} = data as Progress;
	const percent = (value: number, of: number) => `${((100 * value) / of).toFixed(1)}%`;
	const placed = Object.values(snapshot.placed).reduce((sum, one) => sum + one, 0);
	const missing = snapshot.named - placed;
	const row = [
		{
			name: 'Own shape, at a place we have a reason for',
			value: snapshot.placed.reason,
			color: 'var(--charge)'
		},
		{
			name: 'Own shape, and nobody noted how we know its place',
			value: snapshot.placed.unwritten,
			color: '#6f98c4'
		},
		{ name: 'Own shape, put where there was room', value: snapshot.placed.room, color: '#55799f' },
		{ name: 'Own shape, at a guessed place', value: snapshot.placed.guessed, color: '#3f5b79' },
		{ name: 'Part of another part’s shape', value: snapshot.placed.shared, color: '#4b545d' },
		{ name: 'Not in the model', value: missing, color: '#23292f' }
	];
	const sorted = [...snapshot.systems].sort((a, b) => b.modeled / b.named - a.modeled / a.named);
</script>

<main class="page">
	<h1>
		{thousands(snapshot.placed.reason)} of {thousands(snapshot.named)} parts are where they belong
	</h1>
	<p class="lead">
		That’s {percent(snapshot.placed.reason, snapshot.named)} of the parts that have a name on this car:
		they have a shape of their own, and a reason for where they sit.
		{thousands(placed)} are in the model somehow. Counted against the parts catalog on {snapshot.date}.
	</p>

	<div class="bar" aria-hidden="true">
		{#each row as { name, value, color } (name)}<i style:flex={value} style:background={color}
			></i>{/each}
	</div>
	<ul class="key">
		{#each row as { name, value, color } (name)}<li>
				<i style:background={color}></i><span>{name}</span><b>{thousands(value)}</b>
			</li>{/each}
	</ul>

	<section>
		<h2>By system</h2>
		<p class="note">
			How many of a system’s named parts are in the model somehow, guesses included.
		</p>
		<ul class="systems">
			{#each sorted as { id, named, modeled: has } (id)}
				<li>
					<span>{systems[id] ?? id}</span><span class="line" aria-hidden="true">
						<i style:width={percent(has, named)}></i>
					</span><b>{has} of {named}</b>
				</li>
			{/each}
		</ul>
	</section>

	<div class="two">
		<section>
			<h2>How true the shapes are</h2>
			<p class="note">
				Of the {thousands(modeled)} parts in our own list of {thousands(list)} that have a shape.
			</p>
			<dl>
				{#each Object.entries(SHAPE).filter(([id]) => shapes[id]) as [id, { short, long }] (id)}<div>
						<dt>{short}</dt>
						<dd>{thousands(shapes[id])}</dd>
						<p>{long}</p>
					</div>{/each}
			</dl>
		</section>
		<section>
			<h2>How we know their places</h2>
			<p class="note">The same parts, and where each one’s place comes from.</p>
			<dl>
				{#each Object.entries(PLACE).filter(([id]) => places[id]) as [id, { short, long }] (id)}<div>
						<dt>{short}</dt>
						<dd>{thousands(places[id])}</dd>
						<p>{long}</p>
					</div>{/each}
			</dl>
		</section>
	</div>

	<section>
		<h2>What else it knows</h2>
		<ul class="more">
			<li>
				<b>{thousands(moving)}</b> parts move, in {thousands(joints)} joints, and {couplings} rules say
				what moves along.
			</li>
			<li>
				<b>{thousands(Object.values(reasons).reduce((sum, one) => sum + one, 0))}</b> parts have a
				purpose written down. For {reasons.known ?? 0} a source says it. {thousands(
					reasons.likely ?? 0
				)} are likely, and {reasons.guess ?? 0} are guesses.
			</li>
			<li><b>{weights}</b> parts have a published weight.</li>
		</ul>
	</section>
</main>

<style>
	.bar {
		display: flex;
		gap: 2px;
		height: 22px;
		margin-top: clamp(36px, 6vw, 64px);
		border-radius: 6px;
		overflow: hidden;
	}
	.key {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr));
		gap: 10px 48px;
		margin-top: 20px;
	}
	.key li {
		display: grid;
		grid-template-columns: 12px 1fr auto;
		gap: 12px;
		align-items: baseline;
	}
	.key i {
		width: 12px;
		height: 12px;
		border-radius: 3px;
		box-shadow: inset 0 0 0 1px rgb(255 255 255 / 0.12);
	}
	section {
		margin-top: clamp(48px, 7vw, 80px);
	}
	h2 {
		font-size: 24px;
		letter-spacing: -0.01em;
	}
	.note,
	dl p {
		color: var(--quiet);
	}
	.note {
		margin-top: 6px;
	}
	.systems {
		margin-top: 20px;
	}
	.systems li {
		display: grid;
		grid-template-columns: minmax(130px, 220px) 1fr 100px;
		gap: 16px;
		align-items: center;
		min-height: 36px;
	}
	.systems b {
		font-weight: 500;
		text-align: right;
	}
	.line {
		height: 6px;
		border-radius: 3px;
		background: var(--line);
	}
	.line i {
		display: block;
		height: 100%;
		border-radius: 3px;
		background: var(--use);
	}
	@media (max-width: 640px) {
		.systems li {
			grid-template-columns: 1fr auto;
			gap: 4px 16px;
			padding: 8px 0;
		}
		.line {
			grid-row: 2;
			grid-column: 1 / -1;
		}
	}
	.two {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 380px), 1fr));
		gap: 0 64px;
	}
	dl {
		margin-top: 18px;
	}
	dl div {
		display: grid;
		grid-template-columns: 1fr auto;
		padding: 12px 0;
		border-top: 1px solid var(--line);
	}
	dl p {
		grid-column: 1;
		font-size: 15px;
	}
	dt,
	dd {
		font-weight: 600;
	}
	.more {
		display: grid;
		gap: 12px;
		max-width: 44em;
		margin-top: 18px;
		font-size: 18px;
	}
</style>
