// Bishop move generation. Position format matches board.js: { 'e2': { color, type }, ... }.
// Bishops slide diagonally. Excludes check detection.
(function (root) {
  var FILES = 'abcdefgh';
  var DIRS = [[1, 1], [1, -1], [-1, -1], [-1, 1]];

  function sq(file, rank) {
    if (file < 0 || file > 7 || rank < 1 || rank > 8) return null;
    return FILES[file] + rank;
  }

  // Returns target squares (e.g. ['a5', 'd8']) for the bishop on `square`.
  function bishopMoves(pos, square) {
    var bishop = pos[square];
    if (!bishop || bishop.type !== 'bishop') return [];
    var file = FILES.indexOf(square[0]);
    var rank = Number(square[1]);
    var moves = [];
    DIRS.forEach(function (d) {
      var f = file + d[0];
      var r = rank + d[1];
      var t;
      while ((t = sq(f, r))) {
        if (pos[t]) {
          if (pos[t].color !== bishop.color) moves.push(t);
          break;
        }
        moves.push(t);
        f += d[0];
        r += d[1];
      }
    });
    return moves;
  }

  var api = { bishopMoves: bishopMoves };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.ChessBishop = api;
})(this);
