import copy

class AIPlayer:
    def __init__(self, depth=3):
        self.depth = depth

    def evaluate(self, game):
        """
        Positive = good for tiger, Negative = good for goat.
        """
        score = 0

        # Captured goats are very valuable for tiger
        score += game.goats_captured * 100

        # Mobility: tigers with more moves = better for tiger
        tiger_moves = len(game.get_all_valid_moves_for("tiger"))
        goat_moves = len(game.get_all_valid_moves_for("goat"))
        score += tiger_moves * 5
        score -= goat_moves * 3

        # Penalize if tigers are surrounded
        for tiger in game.tigers:
            moves = game.get_valid_moves(*tiger)
            if len(moves) == 0:
                score -= 50  # Blocked tiger is very bad

        return score

    def minimax(self, game, depth, alpha, beta, is_maximizing):
        if depth == 0 or game.is_game_over():
            return self.evaluate(game), None

        best_move = None

        if is_maximizing:  # Tiger's turn
            max_eval = float("-inf")
            moves = game.get_all_valid_moves_for("tiger")
            if not moves:
                return self.evaluate(game), None

            for from_pos, to_pos in moves:
                new_game = copy.deepcopy(game)
                new_game.move_piece(from_pos, to_pos)
                eval_score, _ = self.minimax(new_game, depth-1, alpha, beta, False)
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = (from_pos, to_pos)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval, best_move

        else:  # Goat's turn
            min_eval = float("inf")

            if game.goats_to_place > 0:
                # Goat placement phase
                best_placement = None
                for r in range(5):
                    for c in range(5):
                        if game.board[r][c] is None:
                            new_game = copy.deepcopy(game)
                            new_game.place_goat(r, c)
                            eval_score, _ = self.minimax(new_game, depth-1, alpha, beta, True)
                            if eval_score < min_eval:
                                min_eval = eval_score
                                best_placement = ((r,c), None)  # placement, no to_pos needed
                            beta = min(beta, eval_score)
                            if beta <= alpha:
                                break
                    if beta <= alpha:
                        break
                return min_eval, best_placement
            else:
                moves = game.get_all_valid_moves_for("goat")
                if not moves:
                    return self.evaluate(game), None

                for from_pos, to_pos in moves:
                    new_game = copy.deepcopy(game)
                    new_game.move_piece(from_pos, to_pos)
                    eval_score, _ = self.minimax(new_game, depth-1, alpha, beta, True)
                    if eval_score < min_eval:
                        min_eval = eval_score
                        best_move = (from_pos, to_pos)
                    beta = min(beta, eval_score)
                    if beta <= alpha:
                        break
                return min_eval, best_move

    def get_best_move(self, game):
        """Returns best move for current AI role."""
        is_tiger_turn = (game.turn == "tiger")
        _, move = self.minimax(game, self.depth, float("-inf"), float("inf"), is_tiger_turn)
        return move