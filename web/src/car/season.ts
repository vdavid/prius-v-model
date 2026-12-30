export type Season = 'summer' | 'winter';
/** Which wheels the car wears on a day: this one changes for winter in November, and back after March. */
export const seasonOn = (day: Date): Season =>
	day.getMonth() >= 10 || day.getMonth() <= 2 ? 'winter' : 'summer';
