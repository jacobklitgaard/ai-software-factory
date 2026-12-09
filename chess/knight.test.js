const test = require('node:test');
const assert = require('node:assert');
const { knightMoves } = require('./knight.js');
const { initialPosition } = require('./board.js');

const N = { color: 'white', type: 'knight' };
const W = { color: 'white', type: 'pawn' };
const B = { color: 'black', type: 'pawn' };
const sorted = (a) => [...a].sort();

test('central knight has exactly 8 moves', () => {
  assert.deepStrictEqual(
    sorted(knightMoves({ d4: N }, 'd4')),
    ['b3', 'b5', 'c2', 'c6', 'e2', 'e6', 'f3', 'f5']
  );
});

test('corner knight has exactly 2 moves', () => {
  assert.deepStrictEqual(sorted(knightMoves({ a1: N }, 'a1')), ['b3', 'c2']);
  assert.deepStrictEqual(sorted(knightMoves({ h8: N }, 'h8')), ['f7', 'g6']);
});

test('knight captures opposing piece', () => {
  const moves = knightMoves({ d4: N, f5: B }, 'd4');
  assert.ok(moves.includes('f5'));
  assert.strictEqual(moves.length, 8);
});

test('knight cannot land on own piece', () => {
  const moves = knightMoves({ d4: N, f5: W }, 'd4');
  assert.ok(!moves.includes('f5'));
  assert.strictEqual(moves.length, 7);
});

test('intermediate pieces do not block', () => {
  const empty = sorted(knightMoves({ d4: N }, 'd4'));
  const pos = { d4: N, d5: W, d3: B, c4: W, e4: B, c5: B, e5: W, c3: W, e3: B };
  assert.deepStrictEqual(sorted(knightMoves(pos, 'd4')), empty);
});

test('starting position: b1 knight can reach a3 and c3', () => {
  assert.deepStrictEqual(sorted(knightMoves(initialPosition(), 'b1')), ['a3', 'c3']);
});

test('non-knight or empty square returns []', () => {
  assert.deepStrictEqual(knightMoves({}, 'd4'), []);
  assert.deepStrictEqual(knightMoves({ d4: W }, 'd4'), []);
});
