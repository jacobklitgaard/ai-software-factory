// Pawn move generation. Position format matches board.js: { 'e2': { color, type }, ... }.
// Excludes en passant, promotion and check detection.
(function (root) {
  var FILES = 'abcdefgh';

  function sq(file, rank) {
    if (file < 0 || file > 7 || rank < 1 || rank > 8) return null;
    return FILES[file] + rank;
  }

  // Returns target squares (e.g. ['e3', 'e4']) for the pawn on `square`.
  function pawnMoves(pos, square) {
    var pawn = pos[square];
    if (!pawn || pawn.type !== 'pawn') return [];
    var file = FILES.indexOf(square[0]);
    var rank = Number(square[1]);
    var dir = pawn.color === 'white' ? 1 : -1;
    var startRank = pawn.color === 'white' ? 2 : 7;
    var moves = [];

    var one = sq(file, rank + dir);
    if (one && !pos[one]) {
      moves.push(one);
      var two = sq(file, rank + 2 * dir);
      if (rank === startRank && two && !pos[two]) moves.push(two);
    }
    [-1, 1].forEach(function (df) {
      var t = sq(file + df, rank + dir);
      if (t && pos[t] && pos[t].color !== pawn.color) moves.push(t);
    });
    return moves;
  }

  var api = { pawnMoves: pawnMoves };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.ChessPawn = api;
})(this);
