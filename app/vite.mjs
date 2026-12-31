/** What the detailed car needs of Vite: its rules for motion can also read files, and in a page there are none. */
import { join } from 'node:path';

const site = join(import.meta.dirname, '../site');
const rules = join(site, 'blender/');

export default {
	name: 'no-files',
	enforce: 'pre',
	resolveId: (source, importer) =>
		/^node:(fs|path)$/.test(source) && importer?.startsWith(rules)
			? join(site, 'web/src/car/no-files.ts')
			: undefined,
	transform: (code, id) =>
		id.startsWith(rules) ? code.replaceAll('process.argv', "['', '']") : undefined
};
