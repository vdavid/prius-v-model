import car from './car';
import drive from './drive';
import lab from './lab';
import pages from './pages';
import site from './site';

const texts = { site, car, drive, lab, ...pages };
export default texts;
export type Texts = typeof texts;
