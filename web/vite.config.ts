import { join } from 'node:path';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { defineConfig } from 'vitest/config';

const root = join(import.meta.dirname, '..');

// Everything comes from the site itself. `wasm-unsafe-eval` is for the shapes' decoder, a small WebAssembly module inside the bundle, and
// `blob:` for the labels' pictures, which come out of the car's files.
const policy =
	"default-src 'none'; script-src 'self' 'wasm-unsafe-eval' https://anal.veszelovszki.com; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; media-src 'self'; font-src 'self'; connect-src 'self' blob: https://anal.veszelovszki.com; base-uri 'none'; form-action 'none'";

export default defineConfig({
	test: { include: ['src/**/*.test.ts', 'prepare/**/*.test.ts'] },
	plugins: [
		svelte(),
		{
			// The repo's own rules for motion run in the browser as they are. They only read files when they aren't given their lists.
			name: 'no-files',
			enforce: 'pre',
			resolveId: (source, importer) =>
				/^node:(fs|path)$/.test(source) && importer?.startsWith(join(root, 'blender/'))
					? join(import.meta.dirname, 'src/car/no-files.ts')
					: undefined,
			transform: (code, id) =>
				id.startsWith(join(root, 'blender/'))
					? code.replaceAll('process.argv', "['', '']")
					: undefined
		},
		{
			// The dev server puts scripts into the page, so the policy is in the built one only.
			name: 'content-security-policy',
			apply: 'build',
			transformIndexHtml: () => [
				{
					tag: 'meta',
					attrs: { 'http-equiv': 'Content-Security-Policy', content: policy },
					injectTo: 'head-prepend'
				}
			]
		}
	],
	server: {
		host: '127.0.0.1',
		port: Number(process.env.PORT ?? 23417),
		strictPort: true,
		fs: { allow: [root] }
	},
	preview: { host: '127.0.0.1', port: Number(process.env.PORT ?? 23418), strictPort: true },
	build: { target: 'chrome130', assetsInlineLimit: 0, chunkSizeWarningLimit: 900 }
});
