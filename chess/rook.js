// Rook move generation. Position format matches board.js: { 'e2': { color, type }, ... }.
// Rooks slide along ranks and files. Excludes castling and check detection.
(function (root) {
  var FILES = 'abcdefgh';
  var DIRS = [[0, 1], [1, 0], [0, -1], [-1, 0]];

  function sq(file, rank) {
    if (file < 0 || file > 7 || rank < 1 || rank > 8) return null;
    return FILES[file] + rank;
  }

  // Returns target squares (e.g. ['a5', 'd8']) for the rook on `square`.
  function rookMoves(pos, square) {
    var rook = pos[square];
    if (!rook || rook.type !== 'rook') return [];
    var file = FILES.indexOf(square[0]);
    var rank = Number(square[1]);
    var moves = [];
    DIRS.forEach(function (d) {
      var f = file + d[0];
      var r = rank + d[1];
      var t;
      while ((t = sq(f, r))) {
        if (pos[t]) {
          if (pos[t].color !== rook.color) moves.push(t);
          break;
        }
        moves.push(t);
        f += d[0];
        r += d[1];
      }
    });
    return moves;
  }

  var api = { rookMoves: rookMoves };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.ChessRook = api;
})(this);
