import type { Texts } from '../en';
import car from './car';
import drive from './drive';
import lab from './lab';
import pages from './pages';
import site from './site';

const texts: Texts = { site, car, drive, lab, ...pages };
export default texts;
