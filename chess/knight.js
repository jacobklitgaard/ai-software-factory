// Knight move generation. Position format matches board.js: { 'e2': { color, type }, ... }.
// Knights jump, so intermediate squares are ignored. Excludes check detection.
(function (root) {
  var FILES = 'abcdefgh';
  var JUMPS = [[1, 2], [2, 1], [2, -1], [1, -2], [-1, -2], [-2, -1], [-2, 1], [-1, 2]];

  function sq(file, rank) {
    if (file < 0 || file > 7 || rank < 1 || rank > 8) return null;
    return FILES[file] + rank;
  }

  // Returns target squares (e.g. ['f3', 'h3']) for the knight on `square`.
  function knightMoves(pos, square) {
    var knight = pos[square];
    if (!knight || knight.type !== 'knight') return [];
    var file = FILES.indexOf(square[0]);
    var rank = Number(square[1]);
    var moves = [];
    JUMPS.forEach(function (j) {
      var t = sq(file + j[0], rank + j[1]);
      if (t && (!pos[t] || pos[t].color !== knight.color)) moves.push(t);
    });
    return moves;
  }

  var api = { knightMoves: knightMoves };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.ChessKnight = api;
})(this);
