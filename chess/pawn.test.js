const test = require('node:test');
const assert = require('node:assert');
const { pawnMoves } = require('./pawn.js');
const { initialPosition } = require('./board.js');

const W = { color: 'white', type: 'pawn' };
const B = { color: 'black', type: 'pawn' };
const sorted = (a) => [...a].sort();

test('white pawn one step into empty square', () => {
  assert.deepStrictEqual(pawnMoves({ e3: W }, 'e3'), ['e4']);
});

test('white pawn two steps from starting rank', () => {
  assert.deepStrictEqual(sorted(pawnMoves({ e2: W }, 'e2')), ['e3', 'e4']);
});

test('white two-step blocked on far square', () => {
  assert.deepStrictEqual(pawnMoves({ e2: W, e4: B }, 'e2'), ['e3']);
});

test('white pawn blocked directly ahead cannot move forward', () => {
  assert.deepStrictEqual(pawnMoves({ e2: W, e3: B }, 'e2'), []);
});

test('white pawn captures opponent diagonally, not own piece', () => {
  const pos = { e4: W, d5: B, f5: { color: 'white', type: 'knight' }, e5: B };
  assert.deepStrictEqual(pawnMoves(pos, 'e4'), ['d5']);
});

test('black pawn one step', () => {
  assert.deepStrictEqual(pawnMoves({ e6: B }, 'e6'), ['e5']);
});

test('black pawn two steps from starting rank', () => {
  assert.deepStrictEqual(sorted(pawnMoves({ e7: B }, 'e7')), ['e5', 'e6']);
});

test('black pawn blocked directly ahead', () => {
  assert.deepStrictEqual(pawnMoves({ e7: B, e6: W }, 'e7'), []);
});

test('black pawn captures diagonally', () => {
  const pos = { e5: B, d4: W, f4: W };
  assert.deepStrictEqual(sorted(pawnMoves(pos, 'e5')), ['d4', 'e4', 'f4']);
});

test('edge file and last rank: no out-of-board moves, no promotion', () => {
  assert.deepStrictEqual(pawnMoves({ a3: W, b4: B }, 'a3'), ['a4', 'b4']);
  assert.deepStrictEqual(pawnMoves({ h8: W }, 'h8'), []);
});

test('starting position: each pawn has two moves', () => {
  const pos = initialPosition();
  assert.deepStrictEqual(sorted(pawnMoves(pos, 'd2')), ['d3', 'd4']);
  assert.deepStrictEqual(sorted(pawnMoves(pos, 'd7')), ['d5', 'd6']);
});

test('non-pawn or empty square returns []', () => {
  assert.deepStrictEqual(pawnMoves({}, 'e2'), []);
  assert.deepStrictEqual(pawnMoves(initialPosition(), 'e1'), []);
});
