const test = require('node:test');
const assert = require('node:assert');
const { rookMoves } = require('./rook.js');
const { initialPosition } = require('./board.js');

const R = { color: 'white', type: 'rook' };
const W = { color: 'white', type: 'pawn' };
const B = { color: 'black', type: 'pawn' };
const sorted = (a) => [...a].sort();

test('rook on empty board slides along all four directions', () => {
  assert.deepStrictEqual(
    sorted(rookMoves({ d4: R }, 'd4')),
    sorted([
      'd1', 'd2', 'd3', 'd5', 'd6', 'd7', 'd8',
      'a4', 'b4', 'c4', 'e4', 'f4', 'g4', 'h4',
    ])
  );
});

test('rook is blocked by friendly pieces in each direction', () => {
  const pos = { d4: R, d6: W, d2: W, b4: W, f4: W };
  assert.deepStrictEqual(sorted(rookMoves(pos, 'd4')), ['c4', 'd3', 'd5', 'e4']);
});

test('rook captures first opposing piece and cannot go beyond', () => {
  const pos = { d4: R, d6: B, d8: B, f4: B, h4: B, d2: B, b4: B };
  assert.deepStrictEqual(
    sorted(rookMoves(pos, 'd4')),
    ['b4', 'c4', 'd2', 'd3', 'd5', 'd6', 'e4', 'f4']
  );
});

test('rook on edge and corner stays within the board', () => {
  assert.deepStrictEqual(
    sorted(rookMoves({ a1: R }, 'a1')),
    sorted(['a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'b1', 'c1', 'd1', 'e1', 'f1', 'g1', 'h1'])
  );
  assert.deepStrictEqual(
    sorted(rookMoves({ h4: R }, 'h4')),
    sorted(['h1', 'h2', 'h3', 'h5', 'h6', 'h7', 'h8', 'a4', 'b4', 'c4', 'd4', 'e4', 'f4', 'g4'])
  );
});

test('starting position: a1 rook has no moves', () => {
  assert.deepStrictEqual(rookMoves(initialPosition(), 'a1'), []);
});

test('non-rook or empty square returns []', () => {
  assert.deepStrictEqual(rookMoves({}, 'd4'), []);
  assert.deepStrictEqual(rookMoves({ d4: W }, 'd4'), []);
});
