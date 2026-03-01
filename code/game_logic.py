BOARD_SIZE = 5

# All valid diagonal connections on the Bagh-Chaal board
# In real Bagh-Chaal, diagonals only exist at specific intersections
DIAGONAL_CONNECTIONS = {
    (0,0): [(1,1)],
    (0,2): [(1,1),(1,3)],
    (0,4): [(1,3)],
    (1,1): [(0,0),(0,2),(2,0),(2,2)],
    (1,3): [(0,2),(0,4),(2,2),(2,4)],
    (2,0): [(1,1),(3,1)],
    (2,2): [(1,1),(1,3),(3,1),(3,3)],
    (2,4): [(1,3),(3,3)],
    (3,1): [(2,0),(2,2),(4,0),(4,2)],
    (3,3): [(2,2),(2,4),(4,2),(4,4)],
    (4,0): [(3,1)],
    (4,2): [(3,1),(3,3)],
    (4,4): [(3,3)],
}

class GameLogic:
    def __init__(self):
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.turn = "goat"          # Goats always go first
        self.goats_to_place = 20   # Phase 1: place all 20 goats
        self.goats_captured = 0
        self.tigers = [(0,0),(0,4),(4,0),(4,4)]
        self.goats_on_board = []
        self.winner = None

        for r, c in self.tigers:
            self.board[r][c] = "tiger"

    def get_neighbors(self, r, c):
        """Get all valid adjacent positions (orthogonal + diagonal based on board rules)."""
        neighbors = []
        # Orthogonal
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                neighbors.append((nr, nc))
        # Diagonal (only where board lines exist)
        for nr, nc in DIAGONAL_CONNECTIONS.get((r,c), []):
            neighbors.append((nr, nc))
        return neighbors

    def get_valid_moves(self, r, c):
        """Return list of valid destination squares for piece at (r,c)."""
        piece = self.board[r][c]
        if piece is None:
            return []

        moves = []
        neighbors = self.get_neighbors(r, c)

        for nr, nc in neighbors:
            if self.board[nr][nc] is None:
                moves.append((nr, nc))
            elif piece == "tiger" and self.board[nr][nc] == "goat":
                # Check jump: continue in the same direction
                dr, dc = nr - r, nc - c
                jr, jc = nr + dr, nc + dc
                if 0 <= jr < BOARD_SIZE and 0 <= jc < BOARD_SIZE:
                    # Jump must also be a valid neighbor direction
                    if (jr, jc) in self.get_neighbors(nr, nc) and self.board[jr][jc] is None:
                        moves.append((jr, jc))

        return moves

    def get_all_valid_moves_for(self, piece_type):
        """Get all (from, to) moves for all pieces of given type."""
        all_moves = []
        pieces = self.tigers if piece_type == "tiger" else self.goats_on_board
        for pos in pieces:
            for dest in self.get_valid_moves(*pos):
                all_moves.append((pos, dest))
        return all_moves

    def move_piece(self, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos

        piece = self.board[fr][fc]
        if piece is None:
            return False

        self.board[fr][fc] = None
        self.board[tr][tc] = piece

        # Tiger captures by jumping
        if piece == "tiger" and (abs(fr-tr) == 2 or abs(fc-tc) == 2 or
                                  (abs(fr-tr) == 2 and abs(fc-tc) == 2)):
            mr, mc = (fr+tr)//2, (fc+tc)//2
            if self.board[mr][mc] == "goat":
                self.board[mr][mc] = None
                if (mr, mc) in self.goats_on_board:
                    self.goats_on_board.remove((mr, mc))
                self.goats_captured += 1

        # Update piece tracking
        if piece == "tiger":
            if from_pos in self.tigers:
                self.tigers.remove(from_pos)
            self.tigers.append(to_pos)
        else:
            if from_pos in self.goats_on_board:
                self.goats_on_board.remove(from_pos)
            self.goats_on_board.append(to_pos)

        self.turn = "goat" if self.turn == "tiger" else "tiger"
        self.check_winner()
        return True

    def place_goat(self, r, c):
        """Place a goat on the board (Phase 1)."""
        if self.board[r][c] is None and self.goats_to_place > 0 and self.turn == "goat":
            self.board[r][c] = "goat"
            self.goats_on_board.append((r, c))
            self.goats_to_place -= 1
            self.turn = "tiger"
            self.check_winner()
            return True
        return False

    def check_winner(self):
        # Tigers win if 5 or more goats captured
        if self.goats_captured >= 5:
            self.winner = "tiger"
            return

        # Goats win if all tigers are blocked
        tiger_moves = self.get_all_valid_moves_for("tiger")
        if len(tiger_moves) == 0:
            self.winner = "goat"

    def is_game_over(self):
        return self.winner is not None