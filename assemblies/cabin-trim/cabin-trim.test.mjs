import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { seats } from '../../blender/seats.test.mjs';

const it = await seats(join(import.meta.dirname, 'cabin-trim.glb'), ['cabin-trim']);

test('nodes and joints agree with the parts list', () => it.agrees());
