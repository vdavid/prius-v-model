/** Loads `.pack` files: gzipped, and unpacked here, so that the bytes on the way can be counted honestly. */
const unpack = (stream: ReadableStream<Uint8Array>) =>
	new Response(
		stream.pipeThrough(new DecompressionStream('gzip') as TransformStream<Uint8Array, Uint8Array>)
	);

export async function loadPack(
	url: string,
	onbytes?: (bytes: number) => void,
	signal?: AbortSignal
) {
	const response = await fetch(url, { signal });
	// Without a login, or for a path that isn't there, one gets a page.
	if (
		!response.ok ||
		!response.body ||
		response.headers.get('content-type')?.startsWith('text/html')
	)
		throw new Error(`${url} answered ${response.status}`);
	const counted = response.body.pipeThrough(
		new TransformStream<Uint8Array, Uint8Array>({
			transform(chunk, out) {
				onbytes?.(chunk.byteLength);
				out.enqueue(chunk);
			}
		})
	);
	return unpack(counted);
}
export const loadJson = async <T>(url: string, signal?: AbortSignal) =>
	(await (await loadPack(url, undefined, signal)).json()) as T;
