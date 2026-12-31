/** The build's data for the lab, with its types. */
import json from '../generated/lab.json';
import contactsJson from './contacts.json';
import { num, T } from '../texts';
import { names } from '../texts/data';
import type { ContactRun, Lab } from './types';

export const lab = json as unknown as Lab;
export const contacts = contactsJson as unknown as Record<string, ContactRun>;

/** What a node is called in the parts list. The right side's copies share the left one's name. */
export function nameOf(node: string) {
	const plain = node.replace(/@right$/, '');
	const name = names[plain] ?? names[plain.replace(/-(left|right|\d+)$/, '')];
	return name ? (node.endsWith('@right') ? T.lab.right(name) : name) : plain.replaceAll('-', ' ');
}
export const liters = (ml: number) =>
	ml >= 1000 ? `${num(ml / 1000, ml < 10000 ? 1 : 0)} l` : `${Math.round(ml)} ml`;
