import test from 'node:test';
import assert from 'node:assert/strict';
import { matches } from '../web/establishments.mjs';

test('searches establishment numbers as text, retaining leading zeroes', () => {
  const row = { number: '051', licensee: 'Cargill Limited', operator: 'Cargill Meat Solutions', city: 'Guelph', province: 'ON', address: '' };
  assert.equal(matches(row, '051'), true);
  assert.equal(matches(row, 'guelph'), true);
  assert.equal(matches(row, '926'), false);
});
