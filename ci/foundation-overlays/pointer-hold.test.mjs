import test from 'node:test';
import assert from 'node:assert/strict';
import { PointerHoldState } from '../src/input/PointerHoldState.ts';

test('sprint stays held when a different finger is released', () => {
  const state = new PointerHoldState();
  assert.equal(state.press(11), true);
  assert.equal(state.isDown, true);

  // A joystick finger may go up while the sprint finger is still down.
  assert.equal(state.release(22), false);
  assert.equal(state.isDown, true);

  assert.equal(state.release(11), true);
  assert.equal(state.isDown, false);
});

test('a second pointer cannot take over an active hold', () => {
  const state = new PointerHoldState();
  assert.equal(state.press(4), true);
  assert.equal(state.press(9), false);
  assert.equal(state.release(9), false);
  assert.equal(state.isDown, true);
  assert.equal(state.release(4), true);
});

test('pointer cancellation releases only the matching hold', () => {
  const state = new PointerHoldState();
  state.press(3);
  assert.equal(state.release(5), false);
  assert.equal(state.isDown, true);
  assert.equal(state.release(3), true);
  assert.equal(state.isDown, false);
});

test('clearing input resets a held pointer after focus loss', () => {
  const state = new PointerHoldState();
  state.press(7);
  state.clear();
  assert.equal(state.isDown, false);
  assert.equal(state.release(7), false);
});
