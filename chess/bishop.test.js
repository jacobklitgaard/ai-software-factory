const test = require('node:test');
const assert = require('node:assert');
const { bishopMoves } = require('./bishop.js');
const { initialPosition } = require('./board.js');

const Bi = { color: 'white', type: 'bishop' };
const W = { color: 'white', type: 'pawn' };
const B = { color: 'black', type: 'pawn' };
const sorted = (a) => [...a].sort();

test('bishop in the corner is limited by the board edge', () => {
  assert.deepStrictEqual(
    sorted(bishopMoves({ a1: Bi }, 'a1')),
    ['b2', 'c3', 'd4', 'e5', 'f6', 'g7', 'h8']
  );
});

test('bishop on empty board from centre slides in all four diagonals', () => {
  assert.deepStrictEqual(
    sorted(bishopMoves({ d4: Bi }, 'd4')),
    sorted([
      'e5', 'f6', 'g7', 'h8',
      'e3', 'f2', 'g1',
      'c3', 'b2', 'a1',
      'c5', 'b6', 'a7',
    ])
  );
});

test('bishop is blocked by a friendly piece', () => {
  const pos = { d4: Bi, f6: W };
  assert.deepStrictEqual(
    sorted(bishopMoves(pos, 'd4')),
    sorted(['e5', 'e3', 'f2', 'g1', 'c3', 'b2', 'a1', 'c5', 'b6', 'a7'])
  );
});

test('bishop captures first opposing piece and cannot go beyond', () => {
  const pos = { d4: Bi, f6: B, h8: B };
  assert.deepStrictEqual(
    sorted(bishopMoves(pos, 'd4')),
    sorted(['e5', 'f6', 'e3', 'f2', 'g1', 'c3', 'b2', 'a1', 'c5', 'b6', 'a7'])
  );
});

test('bishop blocked in multiple directions at once', () => {
  const pos = { d4: Bi, f6: W, b2: B, a1: B, e3: W, b6: B };
  assert.deepStrictEqual(sorted(bishopMoves(pos, 'd4')), ['b2', 'b6', 'c3', 'c5', 'e5']);
});

test('starting position: c1 bishop has no moves', () => {
  assert.deepStrictEqual(bishopMoves(initialPosition(), 'c1'), []);
});

test('non-bishop or empty square returns []', () => {
  assert.deepStrictEqual(bishopMoves({}, 'd4'), []);
  assert.deepStrictEqual(bishopMoves({ d4: W }, 'd4'), []);
});
