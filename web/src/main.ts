import { mount } from 'svelte';
import './app.css';
import { plain, ready } from './texts';

/** `index.html` names it for Umami: a visit to the car counts as one page, whatever part somebody looks at. */
Object.assign(window, {
	plainVisit: (_: string, visit: { url?: string; title?: string }) =>
		plain(new URL(visit.url ?? '/', location.origin).pathname) === '/'
			? { ...visit, title: 'Prius Plus' }
			: visit
});

// The texts come first, since everything else reads them as plain values.
await ready();
const { default: App } = await import('./App.svelte');
mount(App, { target: document.getElementById('app')! });
