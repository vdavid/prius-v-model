<script lang="ts">
	import { LESSONS, pathOf, type LessonInfo } from '../course/lessons';
	import type { Lang } from '../course/types';
	import type { Lesson, Mark } from '../facts';
	import { lang as mine, T } from '../texts';
	import { plan } from '../texts/data';
	import Icon from '../ui/Icon.svelte';

	const t = T.course;
	const { groups, children } = plan;
	const units = groups.flatMap((group) => group.units);
	const all = units.flatMap((unit) => unit.lessons);
	/** What one can take comes first in every count and every bar. The rest says what the model could show. */
	type State = 'open' | Mark;
	const made = new Map(LESSONS.map((one) => [`${one.unit}/${one.plan}`, one]));
	const stateOf = (unit: string, { plan, mark }: Lesson): State =>
		made.has(`${unit}/${plan}`) ? 'open' : mark;
	const STATES: Record<State, string> = t.states;
	const states = units.flatMap(({ id, lessons }) => lessons.map((one) => stateOf(id, one)));
	const count = (which: State, list: State[]) => list.filter((one) => one === which).length;
	const hours = Math.round(all.reduce((sum, { minutes }) => sum + minutes, 0) / 60);
	const many = (n: number) => t.numbers[n] ?? String(n);
	/** The picture on a lesson's card. */
	const PICTURE: Record<string, string> = { stop: 'spokes' };
	const CHILDREN = ['tire', 'brake', 'turned', 'latch', 'belt', 'engine'];
	const placeOf = ({ unit, number }: LessonInfo) =>
		unit === 'kids' ? t.child : t.place(unit.slice(1), number);
	const first = (info: LessonInfo) => (info.in[mine] ? mine : info.in.en ? 'en' : 'hu') as Lang;

	/** A link may name a unit, such as /course#u4. */
	const asked = location.hash.slice(1);
	const show = (node: HTMLElement) => {
		if (node.id === asked) node.scrollIntoView();
	};
</script>

{#snippet bar(list: State[])}
	<span class="bar" aria-hidden="true">
		{#each list as state, k (k)}<i class={state}></i>{/each}
	</span>
{/snippet}

<main class="page">
	<div class="hero">
		<div>
			<h1>{t.title}</h1>
			<p class="lead">
				{t.lead(many(LESSONS.length), all.length + children.length - LESSONS.length)}
			</p>
		</div>
		<img src="/course/car.webp" alt={t.picture} width="2600" height="1560" />
	</div>

	<section class="today">
		<h2>{t.now}</h2>
		<ul>
			{#each LESSONS as info (info.slug)}
				{@const lang = first(info)}
				<li>
					<img
						src={`/course/${PICTURE[info.slug] ?? info.unit}.webp`}
						alt=""
						width="1280"
						height="800"
					/>
					<small>{placeOf(info)} · {t.minutes(info.minutes)}</small>
					<h3><a href={pathOf(info.slug, lang)} {lang}>{info.in[lang]!.name}</a></h3>
					<p {lang}>{info.in[lang]!.question}</p>
					<span class="pill main"><Icon name="player-play" size={18} />{t.start}</span>
				</li>
			{/each}
		</ul>
	</section>

	<section>
		<h2>{t.path}</h2>
		<p class="intro">{t.pathText(units.length, all.length, hours)}</p>
		<div class="whole">
			{@render bar(
				[...states].sort((a, b) => Object.keys(STATES).indexOf(a) - Object.keys(STATES).indexOf(b))
			)}
			<ul class="legend">
				{#each Object.entries(STATES) as [state, words] (state)}
					{@const n = count(state as State, states)}
					{#if n}<li><i class={state}></i>{n}: {words}</li>{/if}
				{/each}
			</ul>
		</div>
	</section>

	{#each groups as { name, intro, units: list } (name)}
		<section>
			<h2>{name}</h2>
			<p class="intro">{intro}</p>
			<div class="units">
				{#each list as { id, number, name: unit, question, lessons, model, car, gaps } (id)}
					{@const its = lessons.map((one) => stateOf(id, one))}
					<details {id} open={id === asked} {@attach show}>
						<summary>
							<img src={`/course/${id}.webp`} alt="" width="1280" height="800" loading="lazy" />
							<span class="words">
								<b>{number}. {unit}</b>
								<span class="q">{question}</span>
								{@render bar(its)}
								<small>
									{t.unit(
										lessons.length,
										lessons.reduce((sum, { minutes }) => sum + minutes, 0),
										count('open', its)
									)}
								</small>
							</span>
							<Icon name="chevron-down" />
						</summary>
						<div class="in">
							<ol>
								{#each lessons as lesson, k (lesson.name)}
									{@const open = made.get(`${id}/${lesson.plan}`)}
									<li>
										{#if open}<a href={pathOf(open.slug, first(open))}>{lesson.name}</a>{:else}<b>
												{lesson.name}
											</b>{/if}
										<p>{lesson.goal}</p>
										<small>
											<i class={its[k]}></i>{t.minutes(lesson.minutes)}, {STATES[its[k]]}
										</small>
									</li>
								{/each}
							</ol>
							<dl>
								<dt>{t.model}</dt>
								<dd>{model}</dd>
								<dt>{t.own}</dt>
								<dd>{car}</dd>
								<dt>{t.gaps}</dt>
								<dd>{gaps}</dd>
							</dl>
						</div>
					</details>
				{/each}
			</div>
		</section>
	{/each}

	<section>
		<h2>{t.kids}</h2>
		<p class="intro">{t.kidsText}</p>
		<ul class="six">
			{#each children as one, k (one.name)}
				{@const open = made.get(`kids/${one.plan}`)}
				<li>
					<img
						src={`/course/${CHILDREN[k]}.webp`}
						alt=""
						width="1280"
						height="800"
						loading="lazy"
					/>
					<h3>
						{#if open}<a href={pathOf(open.slug, first(open))}>{one.name}</a>{:else}{one.name}{/if}
					</h3>
					<p>{one.goal}</p>
					<small><i class={stateOf('kids', one)}></i>{STATES[stateOf('kids', one)]}</small>
				</li>
			{/each}
		</ul>
	</section>

	<section>
		<h2>{t.know}</h2>
		<ul class="know">
			{#each t.checks as [name, text] (name)}
				<li>
					<h3>{name}</h3>
					<p>{text}</p>
				</li>
			{/each}
		</ul>
		<p class="intro">{t.shape}</p>
	</section>
</main>

<style>
	.hero {
		display: grid;
		grid-template-columns: minmax(0, 5fr) minmax(0, 6fr);
		gap: 24px;
		align-items: center;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
	}
	.hero img {
		mask-image: radial-gradient(closest-side, #000 70%, transparent);
	}
	section {
		margin-top: clamp(48px, 7vw, 84px);
	}
	h2 {
		font-size: 26px;
		letter-spacing: -0.012em;
	}
	h3 {
		font-size: 19px;
	}
	small,
	.q,
	.intro,
	.quiet,
	.in p,
	dd,
	.six p,
	.know p,
	.today p {
		color: var(--quiet);
	}
	small {
		display: block;
		font-size: 14px;
	}
	.intro {
		max-width: 42em;
		margin: 8px 0 18px;
	}
	.today {
		margin-top: clamp(28px, 4vw, 48px);
	}
	.today ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 330px), 1fr));
		gap: 20px;
		margin: 16px 0;
	}
	.today li {
		position: relative;
		overflow: hidden;
		padding-bottom: 22px;
		border-radius: 18px;
		background: var(--raised);
		transition: background 0.15s;
	}
	.today li:hover {
		background: var(--lifted);
	}
	.today li > :not(img, .pill, .other) {
		margin: 6px 22px 0;
	}
	.today li > small {
		margin-top: 18px;
	}
	.today h3 {
		font-size: 24px;
		letter-spacing: -0.012em;
	}
	.today h3 a {
		text-decoration: none;
	}
	/* The whole card starts it. */
	.today h3 a::after {
		content: '';
		position: absolute;
		inset: 0;
	}
	.today .pill {
		margin: 18px 0 0 22px;
	}
	.other {
		position: relative;
		display: inline-grid;
		align-content: center;
		min-height: 44px;
		margin-left: 14px;
		padding: 0 8px;
		color: var(--quiet);
	}
	/* Taken today, planned and shown, planned and not yet shown, and not there. */
	i {
		--stripes: repeating-linear-gradient(115deg, var(--fuel) 0 3px, transparent 3px 6px);
		display: inline-block;
		width: 18px;
		height: 7px;
		margin-right: 8px;
		border-radius: 2px;
		vertical-align: 0.1em;
	}
	i.open {
		background: var(--charge);
	}
	i.ready {
		background: #7e8890;
	}
	i.fix {
		background: var(--stripes);
	}
	i.missing {
		box-shadow: inset 0 0 0 1.5px var(--fuel);
	}
	.bar {
		display: flex;
		gap: 3px;
		margin: 10px 0 6px;
	}
	.bar i {
		flex: 1;
		width: auto;
		margin: 0;
	}
	.whole .bar {
		gap: 2px;
	}
	.whole .bar i {
		height: 12px;
	}
	.legend {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 24px;
		color: var(--quiet);
		font-size: 14px;
	}
	.units {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));
		gap: 20px;
	}
	details {
		overflow: hidden;
		border-radius: 16px;
		background: var(--raised);
		scroll-margin-top: calc(var(--head) + 16px);
	}
	details[open] {
		grid-column: 1 / -1;
	}
	summary {
		position: relative;
		cursor: pointer;
		list-style: none;
	}
	summary::-webkit-details-marker {
		display: none;
	}
	summary:hover b {
		text-decoration: underline;
		text-underline-offset: 0.2em;
	}
	summary > :global(svg) {
		position: absolute;
		top: 12px;
		right: 12px;
		color: var(--quiet);
		transition: transform 0.2s;
	}
	[open] summary > :global(svg) {
		transform: rotate(180deg);
	}
	.words {
		display: block;
		padding: 14px 18px 18px;
	}
	.words b {
		display: block;
		font-size: 19px;
		font-weight: 600;
	}
	.q {
		display: block;
		margin-top: 4px;
		font-size: 15px;
	}
	[open] summary {
		display: grid;
		grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
		align-items: center;
	}
	[open] .words {
		padding-right: 48px;
	}
	[open] .words b {
		font-size: 25px;
	}
	.in {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: 32px;
		padding: 22px 24px 28px;
	}
	.in ol {
		display: grid;
		gap: 18px;
		padding-left: 1.4em;
		list-style: decimal;
	}
	.in ol b,
	.in ol a,
	dt {
		font-weight: 600;
	}
	.in small {
		margin-top: 2px;
	}
	dd {
		margin: 2px 0 16px;
		font-size: 15px;
	}
	.six,
	.know {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));
		gap: 28px 20px;
	}
	.six img {
		border-radius: 12px;
	}
	.six h3 {
		margin: 12px 0 4px;
	}
	.six small {
		margin-top: 6px;
	}
	.know {
		margin: 18px 0;
	}
	@media (max-width: 760px) {
		.hero,
		.in,
		[open] summary {
			grid-template-columns: minmax(0, 1fr);
		}
		.in {
			gap: 20px;
			padding: 8px 18px 22px;
		}
	}
</style>
