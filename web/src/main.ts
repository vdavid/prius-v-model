import { mount } from 'svelte';
import './app.css';
import App from './App.svelte';

/** `index.html` names it for Umami: a visit to the car counts as one page, whatever part somebody looks at. */
Object.assign(window, {
	plainVisit: (_: string, visit: { url?: string; title?: string }) =>
		new URL(visit.url ?? '/', location.origin).pathname === '/'
			? { ...visit, title: 'Prius Plus' }
			: visit
});

mount(App, { target: document.getElementById('app')! });
