/** How the lab's grids travel: a header as JSON, then its arrays, each on a multiple of four bytes. `src/lab/unpack.ts` reads it. */
import { createHash } from 'node:crypto';
import { gzipSync } from 'node:zlib';

/** `arrays`: typed arrays by name. */
export function pack(head, arrays) {
	const list = Object.entries(arrays);
	const pad = (bytes) => Buffer.concat([bytes, Buffer.alloc((4 - (bytes.length % 4)) % 4)]);
	const words = pad(
		Buffer.from(
			JSON.stringify({
				...head,
				arrays: list.map(([name, one]) => [name, one.constructor.name, one.length])
			}).padEnd(4)
		)
	);
	const size = Buffer.alloc(4);
	size.writeUInt32LE(words.length);
	return gzipSync(
		Buffer.concat([
			size,
			words,
			...list.map(([, one]) => pad(Buffer.from(one.buffer, one.byteOffset, one.byteLength)))
		]),
		{ level: 9 }
	);
}

/** Free or wall, one bit per cube. */
export function bits(kind) {
	const out = new Uint8Array(Math.ceil(kind.length / 8));
	for (let i = 0; i < kind.length; i++) if (kind[i]) out[i >> 3] |= 1 << (i & 7);
	return out;
}

export const hash = (...data) => {
	const sum = createHash('sha256');
	for (const one of data) sum.update(one);
	return sum.digest('hex').slice(0, 12);
};
