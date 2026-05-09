"""
ai_logic.py — Bagh-Chaal AI
=============================
The AI combines TWO algorithms:

1. BACKTRACKING (from backtracking.py)
   - First priority: find capture moves using backtracking search
   - Find blocking moves for goat side using backtracking
   - Directly explores move sequences and backtracks dead ends

2. MINIMAX with Alpha-Beta Pruning
   - Used as fallback when backtracking finds no special move
   - Evaluates board positions and picks the best overall move
"""

import copy
from backtracking import find_tiger_win, find_goat_block, find_best_capture


class AIPlayer:
    def __init__(self, depth=3):
        self.depth = depth

    def evaluate(self, game):
        """
        Board evaluation function.
        Positive = good for tiger, Negative = good for goat.
        """
        score = 0

        # Captures are most important
        score += game.goats_captured * 150

        # Mobility
        tiger_moves = len(game.get_all_valid_moves_for("tiger"))
        goat_moves  = len(game.get_all_valid_moves_for("goat"))
        score += tiger_moves * 5
        score -= goat_moves  * 3

        # Penalise blocked tigers
        for tiger in game.tigers:
            if len(game.get_valid_moves(*tiger)) == 0:
                score -= 80

        return score

    def minimax(self, game, depth, alpha, beta, is_maximizing):
        """Minimax with alpha-beta pruning — fallback evaluator."""
        if depth == 0 or game.is_game_over():
            return self.evaluate(game), None

        best_move = None

        if is_maximizing:
            max_eval = float("-inf")
            for from_pos, to_pos in game.get_all_valid_moves_for("tiger"):
                new_game = copy.deepcopy(game)
                new_game.move_piece(from_pos, to_pos)
                val, _ = self.minimax(new_game, depth-1, alpha, beta, False)
                if val > max_eval:
                    max_eval  = val
                    best_move = (from_pos, to_pos)
                alpha = max(alpha, val)
                if beta <= alpha:
                    break
            return max_eval, best_move

        else:
            min_eval = float("inf")
            if game.goats_to_place > 0:
                # Placement phase
                for r in range(5):
                    for c in range(5):
                        if game.board[r][c] is None:
                            new_game = copy.deepcopy(game)
                            new_game.place_goat(r, c)
                            val, _ = self.minimax(new_game, depth-1, alpha, beta, True)
                            if val < min_eval:
                                min_eval  = val
                                best_move = ((r,c), None)
                            beta = min(beta, val)
                            if beta <= alpha:
                                break
            else:
                for from_pos, to_pos in game.get_all_valid_moves_for("goat"):
                    new_game = copy.deepcopy(game)
                    new_game.move_piece(from_pos, to_pos)
                    val, _ = self.minimax(new_game, depth-1, alpha, beta, True)
                    if val < min_eval:
                        min_eval  = val
                        best_move = (from_pos, to_pos)
                    beta = min(beta, val)
                    if beta <= alpha:
                        break
            return min_eval, best_move

    def get_best_move(self, game):
        """
        Main decision function — combines Backtracking + Minimax.

        TIGER turn:
          Step 1 → Backtracking: look for a capture sequence
          Step 2 → Backtracking: find best winning path
          Step 3 → Minimax fallback

        GOAT turn:
          Step 1 → Backtracking: find best blocking move
          Step 2 → Minimax fallback
        """
        if game.turn == "tiger":
            # ── Step 1: Backtracking — look for capture move first ──
            capture_move = find_best_capture(game)
            if capture_move:
                return capture_move

            # ── Step 2: Backtracking — find winning path ──
            win_move = find_tiger_win(game, depth=3)
            if win_move:
                return win_move

            # ── Step 3: Minimax fallback ──
            _, move = self.minimax(game, self.depth,
                                   float("-inf"), float("inf"), True)
            return move

        else:
            # ── Step 1: Backtracking — find best blocking move ──
            block_move = find_goat_block(game, depth=3)
            if block_move:
                return block_move

            # ── Step 2: Minimax fallback ──
            _, move = self.minimax(game, self.depth,
                                   float("-inf"), float("inf"), False)
            return move