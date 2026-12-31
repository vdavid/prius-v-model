import type { Texts } from '../en';

const site: Texts['site'] = {
	names: {
		'/': 'Autó',
		'/course': 'Tanfolyam',
		'/drive': 'Vezetés',
		'/lab': 'Labor',
		'/lab/rain': 'Eső',
		'/lab/fluids': 'Folyadékok',
		'/lab/open': 'Nyisd ki, mozgasd meg',
		'/lab/balance': 'Súly és egyensúly',
		'/films': 'Filmek',
		'/progress': 'Haladás',
		'/gallery': 'Galéria',
		'/credits': 'Köszönet'
	},
	sections: 'Menü',
	other: 'English',
	otherTitle: 'Read it in English',
	broken: 'Ez az oldal nem töltődött be',
	brokenWhy:
		'Lehet, hogy megszakadt a kapcsolat, vagy épp most frissült az oldal. Általában segít, ha újratöltöd.',
	reload: 'Újratöltöm',
	nothing: 'Ezen a címen nincs semmi',
	nothingWhy: 'Lehet, hogy elköltözött az oldal, vagy elírás van a linkben.',
	toCar: 'Vissza az autóhoz'
};
export default site;
