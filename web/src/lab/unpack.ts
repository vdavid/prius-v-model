/** Reads what `prepare/lab/pack.mjs` wrote. */
const KINDS = { Uint8Array, Uint16Array, Int32Array, Uint32Array };
type Kind = keyof typeof KINDS;

export function unpack<Head>(data: ArrayBuffer): {
	head: Head;
	arrays: Record<string, Uint8Array | Uint16Array | Int32Array | Uint32Array>;
} {
	const long = new DataView(data).getUint32(0, true);
	const { arrays: list, ...head } = JSON.parse(
		// It's filled up to a multiple of four with zeros.
		new TextDecoder().decode(new Uint8Array(data, 4, long)).replace(/\0+$/, '')
	) as { arrays: [string, Kind, number][] };
	let at = 4 + long;
	const arrays = Object.fromEntries(
		list.map(([name, kind, length]) => {
			const one = new KINDS[kind](data, at, length);
			at += Math.ceil(one.byteLength / 4) * 4;
			return [name, one];
		})
	);
	return { head: head as Head, arrays };
}
