<script lang="ts">
	import Rich from '../course/Rich.svelte';
	import type { Progress } from '../facts';
	import data from '../generated/progress.json';
	import { day, num, T } from '../texts';
	import { thousands } from '../words';

	const t = T.progress;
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
	const percent = (value: number, of: number) => `${num((100 * value) / of, 1)}%`;
	const placed = Object.values(snapshot.placed).reduce((sum, one) => sum + one, 0);
	const row = [
		{ name: t.rows.reason, value: snapshot.placed.reason, color: 'var(--charge)' },
		{ name: t.rows.unwritten, value: snapshot.placed.unwritten, color: '#6f98c4' },
		{ name: t.rows.room, value: snapshot.placed.room, color: '#55799f' },
		{ name: t.rows.guessed, value: snapshot.placed.guessed, color: '#3f5b79' },
		{ name: t.rows.shared, value: snapshot.placed.shared, color: '#4b545d' },
		{ name: t.rows.missing, value: snapshot.named - placed, color: '#23292f' }
	];
	const sorted = [...snapshot.systems].sort((a, b) => b.modeled / b.named - a.modeled / a.named);
	const known = Object.values(reasons).reduce((sum, one) => sum + one, 0);
	const of = (texts: typeof T.car.shapes, counts: Record<string, number>) =>
		Object.entries(texts).flatMap(([id, one]) =>
			counts[id] ? [{ id, ...one, n: counts[id] }] : []
		);
</script>

{#snippet kinds(all: ReturnType<typeof of>)}
	<dl>
		{#each all as { id, short, long, n } (id)}<div>
				<dt>{short}</dt>
				<dd>{thousands(n)}</dd>
				<p>{long}</p>
			</div>{/each}
	</dl>
{/snippet}

<main class="page">
	<h1>{t.title(thousands(snapshot.placed.reason), thousands(snapshot.named))}</h1>
	<p class="lead">
		{t.lead(
			percent(snapshot.placed.reason, snapshot.named),
			thousands(placed),
			thousands(snapshot.named),
			day(snapshot.date)
		)}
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
		<h2>{t.systems}</h2>
		<p class="note">{t.systemsNote}</p>
		<ul class="systems">
			{#each sorted as { id, named, modeled: has } (id)}
				<li>
					<span>{t.names[id] ?? systems[id] ?? id}</span><span class="line" aria-hidden="true">
						<i style:width={`${(100 * has) / named}%`}></i>
					</span><b>{t.of(thousands(has), thousands(named))}</b>
				</li>
			{/each}
		</ul>
	</section>

	<div class="two">
		<section>
			<h2>{t.shapes}</h2>
			<p class="note">{t.shapesNote(thousands(modeled), thousands(list))}</p>
			{@render kinds(of(T.car.shapes, shapes))}
		</section>
		<section>
			<h2>{t.places}</h2>
			<p class="note">{t.placesNote}</p>
			{@render kinds(of(T.car.places, places))}
		</section>
	</div>

	<section>
		<h2>{t.more}</h2>
		<ul class="more">
			<li><Rich text={t.moving(thousands(moving), thousands(joints), thousands(couplings))} /></li>
			<li>
				<Rich
					text={t.reasons(
						thousands(known),
						thousands(reasons.known ?? 0),
						thousands(reasons.likely ?? 0),
						thousands(reasons.guess ?? 0)
					)}
				/>
			</li>
			<li><Rich text={t.weights(thousands(weights))} /></li>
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
