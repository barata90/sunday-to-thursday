import assert from 'node:assert/strict';
import { test } from 'node:test';
import { checkText } from '../src/lib/check-text.ts';
import { claims, type ClaimName } from '../src/lib/data.ts';

const verdicts = (text: string) => checkText(text).map((f) => [f.text, f.verdict]);

test('every published number is recognised when it is quoted as it stands on the site', () => {
  for (const name of Object.keys(claims) as ClaimName[]) {
    const { display, form, value } = claims[name];
    if (form === 'date' || (form === 'int' && Number(value) < 11)) continue; // dates and small counts are left to the reader
    const found = checkText(`The number is ${display}${form === 'per100' ? ' of 100' : ''} in this sentence.`);
    assert.equal(found[0]!.verdict, 'published', `${name}: ${display}`);
  }
});

test('an invented number is named, with the published one next to it', () => {
  const [found] = checkText('Land became 9% dearer since 2024.');
  assert.equal(found!.verdict, 'unknown');
  assert.equal(found!.text, '9%');
});

test('48 of 100 and 48% are the same statement', () => {
  assert.deepEqual(verdicts('On the list it was 48 of every 100, or 48%.'), [
    ['48', 'published'],
    ['100', 'skipped'],
    ['48%', 'published'],
  ]);
});

test('a rounded number passes, a number that claims more than it should does not', () => {
  assert.equal(checkText('QAR 18 billion was never paid')[0]!.verdict, 'published');
  assert.equal(checkText('QAR 18.4 billion was never paid')[0]!.verdict, 'unknown');
});

test('the unit has to fit', () => {
  assert.equal(checkText('It costs £770')[0]!.verdict, 'unknown');
  assert.equal(checkText('It brings $770')[0]!.verdict, 'published');
});

test('a small number counts when it is a share', () => {
  assert.equal(checkText('Among the biggest it was 8 of 100.')[0]!.verdict, 'published');
  assert.equal(checkText('Among the biggest it was 9 of 100.')[0]!.verdict, 'unknown');
});

test('dates, years and small counts are left alone', () => {
  assert.deepEqual(verdicts('On 24 December 2026 we compared 3 lists.'), [
    ['24', 'skipped'],
    ['2026', 'skipped'],
    ['3', 'skipped'],
  ]);
});
