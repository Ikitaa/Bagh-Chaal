"""
backtracking.py — Bagh-Chaal Backtracking Engine
=================================================
This module uses BACKTRACKING to solve Bagh-Chaal board positions.

Backtracking works by:
  1. Try a move
  2. Recursively check if it leads to a winning state
  3. If NOT → UNDO the move (backtrack) and try the next one
  4. Repeat until a winning sequence is found or all moves exhausted

Used for:
  - find_tiger_win()  : Can tigers win from this position? Returns winning move.
  - find_goat_block() : Can goats trap all tigers? Returns best blocking move.
  - is_tiger_trapped(): Check if a specific tiger is completely surrounded.
"""

import copy


# ─── Backtracking: Tiger side ─────────────────────────────────────────────────

def find_tiger_win(game, depth=4):
    """
    Use backtracking to find a move for tigers that leads toward winning
    (capturing all 20 goats).

    Returns the best (from_pos, to_pos) move, or None.

    Algorithm:
      - Try every tiger move
      - If it captures a goat → recurse deeper to confirm it's a good path
      - If no progress found → backtrack and try next move
    """
    best_move   = [None]
    best_captures = [0]

    def backtrack(g, depth_left, captures_so_far):
        # Base case: no more depth to search
        if depth_left == 0:
            return captures_so_far

        if g.is_game_over():
            return captures_so_far

        tiger_moves = g.get_all_valid_moves_for("tiger")
        if not tiger_moves:
            return captures_so_far   # dead end — backtrack

        max_captures = captures_so_far

        for from_pos, to_pos in tiger_moves:
            # ── Make the move ──
            saved_game  = copy.deepcopy(g)
            cap_before  = g.goats_captured
            g.move_piece(from_pos, to_pos)
            cap_after   = g.goats_captured
            captured    = cap_after - cap_before

            # ── Recurse ──
            result = backtrack(g, depth_left - 1, captures_so_far + captured)

            # ── Backtrack (undo) ──
            g.__dict__.update(saved_game.__dict__)

            # Track best result
            if result > max_captures:
                max_captures = result
                if depth_left == depth:   # top-level call — save the move
                    best_move[0]      = (from_pos, to_pos)
                    best_captures[0]  = result

        return max_captures

    backtrack(game, depth, 0)
    return best_move[0]


# ─── Backtracking: Goat side ──────────────────────────────────────────────────

def find_goat_block(game, depth=4):
    """
    Use backtracking to find the best goat move that works toward
    trapping all tigers.

    Returns:
      - (pos, None)       if it's a placement move  → place goat at pos
      - (from_pos, to_pos) if it's a movement move  → move goat
      - None              if no good move found

    Algorithm:
      - Try every goat action (place or move)
      - Count how many tigers become blocked after the action
      - Recurse to see if the path continues to block more tigers
      - Backtrack if the path doesn't improve tiger blocking
    """
    best_move    = [None]
    best_blocked = [-1]

    def count_blocked_tigers(g):
        """Count how many tigers have zero valid moves."""
        blocked = 0
        for tiger in g.tigers:
            if len(g.get_valid_moves(*tiger)) == 0:
                blocked += 1
        return blocked

    def backtrack(g, depth_left, blocked_so_far):
        if depth_left == 0 or g.is_game_over():
            return count_blocked_tigers(g)

        is_top = (depth_left == depth)
        best   = blocked_so_far

        # ── Placement phase ──
        if g.goats_to_place > 0 and g.turn == "goat":
            for r in range(5):
                for c in range(5):
                    if g.board[r][c] is None:
                        saved = copy.deepcopy(g)

                        # Make move
                        g.place_goat(r, c)

                        # Recurse
                        result = backtrack(g, depth_left - 1, count_blocked_tigers(g))

                        # Backtrack
                        g.__dict__.update(saved.__dict__)

                        if result > best:
                            best = result
                            if is_top:
                                best_move[0]    = ((r, c), None)
                                best_blocked[0] = result

        # ── Movement phase ──
        else:
            goat_moves = g.get_all_valid_moves_for("goat")
            if not goat_moves:
                return blocked_so_far

            for from_pos, to_pos in goat_moves:
                saved = copy.deepcopy(g)

                # Make move
                g.move_piece(from_pos, to_pos)

                # Recurse
                result = backtrack(g, depth_left - 1, count_blocked_tigers(g))

                # Backtrack
                g.__dict__.update(saved.__dict__)

                if result > best:
                    best = result
                    if is_top:
                        best_move[0]    = (from_pos, to_pos)
                        best_blocked[0] = result

        return best

    backtrack(game, depth, count_blocked_tigers(game))
    return best_move[0]


# ─── Utility: Check if a tiger is trapped ─────────────────────────────────────

def is_tiger_trapped(game, tiger_pos):
    """
    Use backtracking to check if a tiger at tiger_pos
    is completely trapped with NO escape route even in future moves.

    Returns True if trapped, False if it can escape.
    """
    def can_escape(g, pos, depth_left, visited):
        if depth_left == 0:
            return False
        if pos in visited:
            return False
        visited.add(pos)

        moves = g.get_valid_moves(*pos)
        if moves:
            return True   # has at least one move — not trapped

        # No direct moves — check if adjacent tigers can help open space
        # (backtrack through neighbor positions)
        r, c = pos
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < 5 and 0 <= nc < 5:
                if g.board[nr][nc] == "tiger":
                    saved = copy.deepcopy(g)
                    tiger_moves = g.get_valid_moves(nr, nc)
                    for tm in tiger_moves:
                        g.move_piece((nr,nc), tm)
                        if can_escape(g, pos, depth_left-1, visited):
                            g.__dict__.update(saved.__dict__)
                            return True
                        g.__dict__.update(saved.__dict__)

        return False

    return not can_escape(game, tiger_pos, depth=3, visited=set())


# ─── Utility: Find best capture move using backtracking ──────────────────────

def find_best_capture(game):
    """
    Backtracking search specifically for capture moves.
    Returns the capture move (from_pos, to_pos) that leads to
    the most captures in the next few moves, or None.
    """
    best_move     = [None]
    best_total    = [0]

    def backtrack(g, depth_left, total_captures):
        if depth_left == 0 or g.is_game_over():
            return total_captures

        tiger_moves = g.get_all_valid_moves_for("tiger")
        best = total_captures

        for from_pos, to_pos in tiger_moves:
            saved      = copy.deepcopy(g)
            cap_before = g.goats_captured
            g.move_piece(from_pos, to_pos)
            new_caps   = g.goats_captured - cap_before

            result = backtrack(g, depth_left - 1, total_captures + new_caps)

            # Backtrack
            g.__dict__.update(saved.__dict__)

            if result > best:
                best = result
                if depth_left == 3 and new_caps > 0:
                    best_move[0]  = (from_pos, to_pos)
                    best_total[0] = result

        return best

    backtrack(game, 3, 0)
    return best_move[0]