import car from './car';
import lab from './lab';
import pages from './pages';
import site from './site';

const texts = { site, car, lab, ...pages };
export default texts;
export type Texts = typeof texts;
