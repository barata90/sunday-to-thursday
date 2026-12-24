import assert from 'node:assert/strict';
import { test } from 'node:test';
import { again } from '../src/lib/again.ts';

const failing = (times: number) => {
  let asked = 0;
  return async () => {
    if (++asked <= times) throw new Error(`failure ${asked}`);
    return asked;
  };
};

test('a download that works is asked for once', async () => assert.equal(await again(failing(0), [0, 0]), 1));

test('a download that fails twice still arrives', async () => assert.equal(await again(failing(2), [0, 0]), 3));

test('after the last attempt the visitor hears why', async () => assert.rejects(again(failing(9), [0, 0]), /failure 3/));
