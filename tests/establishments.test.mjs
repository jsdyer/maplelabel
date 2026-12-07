import test from 'node:test';
import assert from 'node:assert/strict';
import { matches } from '../web/establishments.mjs';

test('searches establishment numbers as text, retaining leading zeroes', () => {
  const row = { number: '051', licensee: 'Cargill Limited', operator: 'Cargill Meat Solutions', city: 'Guelph', province: 'ON', address: '' };
  assert.equal(matches(row, '051'), true);
  assert.equal(matches(row, 'guelph'), true);
  assert.equal(matches(row, '926'), false);
});

test('recognizes printed prefixes and spaces without dropping letters or leading zeros', () => {
  assert.equal(matches({number:'051'}, 'EST. 051'), true);
  assert.equal(matches({number:'S136'}, 'Est. S 136'), true);
  assert.equal(matches({number:'136'}, 'Est. S 136'), false);
  assert.equal(matches({number:'EST-04270'}, 'EST-04270'), true);
  assert.equal(matches({number:'051'}, 'est. 51'), false);
});
