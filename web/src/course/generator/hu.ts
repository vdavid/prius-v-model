import type { Lesson } from '../types';
import { figure } from './gears';
import { where } from './where';

const lesson: Lesson = {
	goal: 'A végére bármilyen sebességnél és motorfordulatnál ki tudod számolni, mennyivel forog a generátor.',
	steps: [
		{
			id: 'where',
			name: 'Hol van a generátor?',
			blocks: [
				{
					journey: where('Az autó, benne a hajtómű és a két villanymotor.', [
						{
							name: 'Itt van a hajtómű',
							text: 'Elöl, a benzinmotor mellett. Ebben ül a generátor is. Görgess, és belenézünk.',
							tags: ['Hajtómű']
						},
						{
							name: 'A motor és a kerekek között',
							text: 'Szemből nézve balra a benzinmotor, jobbra a hajtómű. Kívülről majdnem olyan, mint egy átlagos váltó. Csak hát ebben nincs se kuplung, se nyomatékváltó, és önindító sincs mellette.',
							tags: ['Benzinmotor', 'Hajtómű', 'Bal első kerék']
						},
						{
							name: 'Két villanymotor, köztük a fogaskerekek',
							text: 'Ház nélkül. A motor felőli oldalon ül a **generátor**, a másikon a nagyobb **hajtómotor**. A réz a tekercsük. Kettejük között van egy bolygómű, és az osztja szét, ki mennyit forog.',
							tags: ['Generátor', 'Bolygómű', 'Hajtómotor', 'A benzinmotortól']
						},
						{
							name: 'Három tengely, egy bolygómű',
							text: 'Középen a **napkerék**: ez forog a generátorral. Körülötte négy bolygókerék egy közös **tartón**: ezt a benzinmotor forgatja. Kívül a **gyűrűkerék**: ez megy az autó kerekeihez. Egyik se tud úgy forogni, hogy a többi ne érezné.',
							tags: ['Generátor és napkerék', 'Benzinmotor: a tartó', 'Kerekek: a gyűrűkerék']
						}
					])
				}
			]
		},
		{
			id: 'remember',
			blocks: [
				{
					text: 'Két kérdés, mielőtt megforgatod. Ha elakadsz, semmi baj: görgess vissza, vagy nézd meg a választ.'
				},
				{
					ask: 'Mi forog együtt a napkerékkel, a bolygókerekek tartójával és a gyűrűkerékkel?',
					answer:
						'Középen a napkerékkel a generátor (MG1), a négy bolygókerék tartójával a benzinmotor, a külső gyűrűkerék pedig az autó kerekeivel van összekötve.'
				},
				{
					ask: 'Ha a gyűrűkerék áll, mit csinál a napkerék, amikor a benzinmotor forog?',
					answer: 'Ugyanarra forog, mint a benzinmotor, csak 3,6-szer olyan gyorsan.'
				}
			]
		},
		{
			id: 'predict',
			blocks: [
				{
					guess: {
						question:
							'50 km/h-val mész, és a benzinmotor áll. Mit csinál közben a generátor? Azt is mondd meg magadnak, mennyire vagy biztos benne.',
						options: ['Áll', 'Lassan forog előre', 'Gyorsan forog hátrafelé'],
						right: 2,
						replies: [
							'Rendben. Most forgasd meg, és kiderül, így van-e!',
							'Rendben. Most forgasd meg, és kiderül, így van-e!',
							'Rendben. Szerinted milyen gyorsan? Most forgasd meg, és kiderül!'
						]
					}
				}
			]
		},
		{
			id: 'turn',
			blocks: [
				{
					text: 'Ezek az autó saját fogaskerekei a modellből, a bolygókerekek előtt felvágva, a benzinmotor felől nézve.'
				},
				{
					figure: figure({
						unit: 'fordulat/perc a generátoron',
						still: 'A generátor szinte áll.',
						backward: 'A generátor hátrafelé forog, a gyűrűkerékkel ellentétesen.',
						forward: 'A generátor előre forog, a benzinmotorral együtt.',
						held: 'A kerekek tartják a gyűrűkereket, ezért minden a generátorra jut.',
						road: 'Sebesség: a gyűrűkereket forgatja',
						engine: 'Benzinmotor: a tartót forgatja',
						rpm: 'ford./perc',
						cases: ['50, a motor áll', 'Állunk, a motor jár', '50, a motor jár', '90, a motor jár'],
						note: 'A valóságosnál 200-szor lassabb. A kék a generátor.'
					})
				}
			]
		},
		{
			id: 'rule',
			blocks: [
				{ equation: '30 × generátor + 78 × gyűrűkerék = 108 × benzinmotor' },
				{
					text: 'A napkeréknek 30, a gyűrűkeréknek 78 foga van. 50 km/h-nál a gyűrűkerék percenként 1556-ot fordul. Ha a benzinmotor áll, a generátornak −4044-gyel kell forognia. Számold ki egyszer kézzel, aztán ellenőrizd fent!'
				}
			]
		},
		{
			id: 'break',
			blocks: [
				{
					ask: 'Maradj 50 km/h-nál. Milyen motorfordulatnál áll meg a generátor?',
					answer:
						'Körülbelül 1123-nál. Ez alatt hátrafelé forog, fölötte előre. Az autó tehát bármilyen sebességnél olyan motorfordulatot választhat, amilyet akar. Ez a „váltó”.'
				}
			]
		},
		{
			id: 'check',
			blocks: [
				{
					text: 'Ha a diagnosztikai csatlakozón át rögzíted az útjaidat: nyisd meg a legutóbbit, és keress egy szakaszt 40 és 60 km/h között, ahol a benzinmotor fordulata 0. Számold ki, mit csinált ott a generátor. Mindig az út után nézd, sose vezetés közben!'
				},
				{
					text: 'Van olyan alkalmazás, amelyik a generátor fordulatát is le tudja kérdezni. Ezen az autón ezt még nem erősítettük meg. Ha a tiéd válaszol, összevetheted a számoddal.',
					quiet: true
				}
			]
		},
		{
			id: 'sure',
			blocks: [
				{
					list: [
						'**Közzétett adat**: a gyűrűkerék 3,703-at fordul, amíg az autó kereke egyet.',
						'**Laborban megszámolták**: 30, 23 és 78 fog, egy 2010-es Prius azonos típusú hajtóművében. A tiédben valószínűleg ugyanennyi van.',
						'**Tipp**: hogyan vannak feltekercselve a villanymotorok. [Az autóban](/) látod őket, de itt semmi sem kérdez rájuk.'
					]
				}
			]
		},
		{
			id: 'keep',
			blocks: [
				{
					ask: 'Előbb egy új eset, a fogaskerekek nélkül: 90 km/h, a motor 1800-on. Hátra vagy előre?',
					answer: 'Hátrafelé, körülbelül 800-zal.'
				},
				{
					cards: [
						{
							ask: '50 km/h, a benzinmotor áll: merre forog a generátor, és miért?',
							answer:
								'Hátrafelé. A kerekek forgatják a gyűrűkereket, a bolygókerekek tartója a benzinmotorral együtt áll, ezért a bolygókerekek ellenkező irányba forgatják a napkereket.'
						},
						{
							ask: 'A gyűrűkerék áll, a benzinmotor 1000-rel forog: mennyivel forog a generátor?',
							answer: '3600-zal: 108 ÷ 30-szor olyan gyorsan, mint a benzinmotor.'
						},
						{
							ask: 'A bolygómű melyik részével vannak összekötve az autó kerekei?',
							answer: 'A gyűrűkerékkel.'
						}
					]
				}
			]
		}
	]
};
export default lesson;
