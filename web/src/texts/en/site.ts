/** Around all pages: the menu, the titles, and what comes up when something's wrong. */
export default {
	/** By address, without the language. The lessons have their names in src/course/lessons.ts. */
	names: {
		'/': 'Car',
		'/course': 'Course',
		'/drive': 'Drive',
		'/lab': 'Lab',
		'/lab/rain': 'Rain',
		'/lab/fluids': 'Fluids',
		'/lab/open': 'Open and move',
		'/lab/balance': 'Balance and weight',
		'/films': 'Films',
		'/progress': 'Progress',
		'/gallery': 'Gallery',
		'/credits': 'Credits'
	} as Record<string, string>,
	sections: 'Sections',
	/** The other language, in itself. */
	other: 'Magyar',
	otherTitle: 'Olvasd magyarul',
	broken: 'This page didn’t load',
	brokenWhy:
		'The connection may have dropped, or the site was updated a moment ago. Loading the page again usually helps.',
	reload: 'Reload the page',
	nothing: 'There’s no page at this address',
	nothingWhy: 'It may have moved, or the link has a typo.',
	toCar: 'Go to the car'
};
