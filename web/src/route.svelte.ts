/** Which path is open. Each section has its own (sections.ts), so back, forward, and links work. */
export const route = $state({
	path: location.pathname,
	/** What the car's page shows, for the title. */
	about: ''
});
addEventListener('popstate', () => (route.path = location.pathname));

export function go(path: string, search = '') {
	if (path === location.pathname && !search) return;
	history.pushState(null, '', path + search);
	route.path = path;
	// The car's page reads what to show from there, as it does after going back.
	if (search) dispatchEvent(new PopStateEvent('popstate'));
	scrollTo(0, 0);
}
/** Keeps a plain click on one of our links on this page. */
export function follow(event: MouseEvent) {
	const link = (event.target as Element).closest?.('a');
	if (
		!link ||
		link.origin !== location.origin ||
		link.target ||
		event.button ||
		event.metaKey ||
		event.ctrlKey ||
		event.shiftKey ||
		event.altKey
	)
		return;
	if (link.hash && link.pathname === location.pathname) return;
	event.preventDefault();
	go(link.pathname, link.search);
}
