/** Whether that's too fast, for the car's display and the overlay alike: by the whole number that both show. */
export const speeding = (kmh: number, limit: number) => Math.round(kmh) > limit;
/** What a sign allows, in km/h, or nothing for all other signs. */
export const allows = (kind: string) =>
	kind.startsWith('limit-') ? Number(kind.slice(6)) : undefined;
