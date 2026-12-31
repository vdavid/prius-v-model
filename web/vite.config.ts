import { execFileSync } from 'node:child_process';
import { createReadStream, existsSync, statSync } from 'node:fs';
import type { IncomingMessage, ServerResponse } from 'node:http';
import { basename, dirname, extname, join } from 'node:path';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { defineConfig } from 'vitest/config';

const root = join(import.meta.dirname, '..');

// Everything comes from the site itself. `wasm-unsafe-eval` is for the shapes' decoder, a small WebAssembly module inside the bundle, and
// `blob:` for the labels' pictures, which come out of the car's files.
const policy =
	"default-src 'none'; script-src 'self' 'wasm-unsafe-eval' https://anal.veszelovszki.com; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; media-src 'self'; font-src 'self'; connect-src 'self' blob: https://anal.veszelovszki.com; base-uri 'none'; form-action 'none'";

/** What `pnpm gallery` made, for the servers on this machine. On the site, worker/index.ts has the bucket for it. */
function gallery(request: IncomingMessage, response: ServerResponse, next: () => void) {
	const { pathname } = new URL(request.url ?? '/', 'http://localhost');
	if (!pathname.startsWith('/gallery/files/')) return next();
	const common = execFileSync('git', ['rev-parse', '--path-format=absolute', '--git-common-dir']);
	const file = join(dirname(String(common).trim()), 'web/.cache-gallery', basename(pathname));
	if (!existsSync(file)) return void response.writeHead(404).end();
	const { size } = statSync(file);
	const type = { '.json': 'application/json', '.mp4': 'video/mp4', '.webp': 'image/webp' };
	const [, from, to] = request.headers.range?.match(/bytes=(\d+)-(\d*)/) ?? [];
	const [start, end] = [Number(from ?? 0), to ? Number(to) : size - 1];
	response.writeHead(from ? 206 : 200, {
		'Content-Type': type[extname(file) as keyof typeof type] ?? 'image/png',
		'Content-Length': end - start + 1,
		'Accept-Ranges': 'bytes',
		...(from && { 'Content-Range': `bytes ${start}-${end}/${size}` })
	});
	createReadStream(file, { start, end }).pipe(response);
}

export default defineConfig({
	test: {
		setupFiles: ['src/texts/setup.ts'],
		include: ['src/**/*.test.ts', 'prepare/**/*.test.ts', 'worker/**/*.test.ts']
	},
	plugins: [
		svelte(),
		{
			name: 'gallery',
			configureServer: ({ middlewares }) => void middlewares.use(gallery),
			configurePreviewServer: ({ middlewares }) => void middlewares.use(gallery)
		},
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
