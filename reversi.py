#אור בן גלים, ת.ז: 212925937
import sys
import numpy as np

BOARD_SIZE = 8
PLAYER1 = 1
PLAYER2 = 2
EMPTY = 0
PLAYERS_CHAR = {PLAYER1: 'x', PLAYER2: 'o', EMPTY: '-'}
DIRECTIONS = [(-1, -1), (-1, 0), (-1, 1),
              (0, -1), (0, 1),
              (1, -1), (1, 0), (1, 1)]


class ReversiGame:
    def __init__(self, size=BOARD_SIZE):
        self.size = size
        self.board = np.zeros((size, size), dtype=np.uint8)
        self._initialize_board()
        self.current_player = PLAYER1
        self.state_counter = 0

    def _initialize_board(self):
        # שם 4 דיסקיות במרכז
        mid = self.size // 2
        self.board[mid - 1, mid - 1] = PLAYER1
        self.board[mid - 1, mid] = PLAYER2
        self.board[mid, mid - 1] = PLAYER2
        self.board[mid, mid] = PLAYER1

    def display(self, state_num=None, player_moved=None, action=None, result_after_move=False):
        if state_num is not None:
            print(f"State {state_num}")

        # הדפסת מספרי עמודות
        print("  " + " ".join(map(str, range(self.size))))

        for r in range(self.size):
            row_str = " ".join(PLAYERS_CHAR[self.board[r, c]] for c in range(self.size))
            print(f"{r} {row_str}")

        if player_moved is not None and action is not None:
            action_str = f"({action[0]}, {action[1]})"
            print(f"State {state_num + 1}, Player {player_moved} moved"
                  f" ({PLAYERS_CHAR[player_moved]}), Action {action_str}")
            if result_after_move:
                p1_count, p2_count = self.get_score()
                print(
                    f"Result – Player 1: {p1_count} disks, Player 2: {p2_count} disks, Total: {p1_count + p2_count} disks")
        print("-" * (self.size * 2 + 5))

    def get_score(self):
        # מחזיר את כמות הדיסקיות של כל שחקן
        p1_count = np.sum(self.board == PLAYER1)
        p2_count = np.sum(self.board == PLAYER2)
        return p1_count, p2_count

    def get_opponent(self, player):
        # מחליף שחקן
        return PLAYER2 if player == PLAYER1 else PLAYER1

    def is_valid_coordinate(self, r, c):
        # בודק אם הקואורדינטות נמצאות על הלוח
        return 0 <= r < self.size and 0 <= c < self.size

    def find_flips(self, r_start, c_start, player):
        # מוצא את כל הדיסקיות של היריב שיתהפכו אם נבצע את הפעולה (r_start, c_start)
        # מחזיר רשימה של קואורדינטות להפיכה
        if self.board[r_start, c_start] != EMPTY:
            return []

        opponent = self.get_opponent(player)
        flips = []
        for dr, dc in DIRECTIONS:
            r, c = r_start + dr, c_start + dc
            path_to_flip = []

            while self.is_valid_coordinate(r, c) and self.board[r, c] == opponent:
                path_to_flip.append((r, c))
                r, c = r + dr, c + dc

            if self.is_valid_coordinate(r, c) and self.board[r, c] == player:
                flips.extend(path_to_flip)

        return flips

    def get_legal_actions(self, player):
        # מחזיר את כל הפעולות החוקיות מהמצב הנוכחי
        legal_moves = []
        for r in range(self.size):
            for c in range(self.size):
                # אם התא ריק והפעולה תוביל להפיכת תאי יריב אז הפעולה חוקית
                if self.board[r, c] == EMPTY and self.find_flips(r, c, player):
                        legal_moves.append((r, c))
        return legal_moves

    def apply_action(self, action, player):
        # מבצע את הפעולה (r, c) על הלוח
        r, c = action
        flips = self.find_flips(r, c, player)
        if not flips:
            return None

        new_board = self.board.copy()
        new_board[r, c] = player
        for fr, fc in flips:
            new_board[fr, fc] = player

        self.current_player = self.get_opponent(player)
        return new_board

    def is_terminal(self):
        # בודק אם המשחק הסתיים
        p1_moves = self.get_legal_actions(PLAYER1)
        p2_moves = self.get_legal_actions(PLAYER2)

        return not p1_moves and not p2_moves

    def utility(self, player):
        # מחזיר את התועלת לשחקן הנתון
        p1_score, p2_score = self.get_score()
        if player == PLAYER1:
            return p1_score - p2_score
        else:
            return p2_score - p1_score


# פונקציות לשאלה 1
def methodical_simulation(n_moves_to_display):
    # מריץ סימולציה שבה שני השחקנים בוחרים תמיד את הפעולה הראשונה החוקית
    game = ReversiGame()
    move_count = 0
    game.display(state_num=game.state_counter)

    while not game.is_terminal():
        current_player = game.current_player
        legal_actions = game.get_legal_actions(current_player)

        if legal_actions:
            action = legal_actions[0]
            state_before = game.state_counter
            game.board = game.apply_action(action, current_player)
            game.state_counter += 1

            # תציג את הלוח
            if move_count < n_moves_to_display:
                game.display(state_before, current_player, action, result_after_move=True)

            move_count += 1
        else:
            # דלג על תור אם אין מהלכים חוקיים
            print(f"Player {current_player} has no legal moves. Passing turn.")
            game.current_player = game.get_opponent(current_player)

    # הצגת מצב סיום המשחק
    if move_count >= n_moves_to_display:
        print("--- Final State ---")
        game.display(game.state_counter, result_after_move=True)

    print("\nGame Over!")
    p1_score, p2_score = game.get_score()
    winner = "Player 1" if p1_score > p2_score else "Player 2" if p2_score > p1_score else "Draw"
    print(f"Final Result: P1: {p1_score}, P2: {p2_score}. Winner: {winner}")


def display_all_actions(num_disks):
    # מדפיס את כל הפעולות האפשריות כאשר יש num_disks דיסקיות על הלוח
    game = ReversiGame()

    # הפעלה שיטתית עד שמגיעים למצב עם לפחות num_disks דיסקיות
    while sum(game.get_score()) < num_disks and not game.is_terminal():
        current_player = game.current_player
        legal_actions = game.get_legal_actions(current_player)

        if legal_actions:
            action = legal_actions[0]
            game.board = game.apply_action(action, current_player)
            game.state_counter += 1
        else:
            game.current_player = game.get_opponent(current_player)

    if sum(game.get_score()) < num_disks:
        print(f"Error: Could not reach a state with at least {num_disks} disks using methodical play.")
        return

    print(f"--- Demonstration from State with {sum(game.get_score())} disks (State {game.state_counter}) ---")

    # מצב מוצא
    initial_state_num = game.state_counter
    game.display(state_num=initial_state_num)

    player_to_move = game.current_player
    legal_actions = game.get_legal_actions(player_to_move)

    print(f"Player {player_to_move} ({PLAYERS_CHAR[player_to_move]}) has {len(legal_actions)} legal actions:")

    # הדגמת מודל המעברים לכל פעולה אפשרית
    for i, action in enumerate(legal_actions):
        # יצירת עותק חדש של המשחק כדי לבצע את הפעולה מבלי לשנות את המצב המקורי
        temp_game = ReversiGame(game.size)
        temp_game.board = game.board.copy()
        temp_game.state_counter = initial_state_num

        temp_game.board = temp_game.apply_action(action, player_to_move)
        temp_game.state_counter += 1

        print(f"\n--- Action {i + 1}/{len(legal_actions)} ---")
        temp_game.display(initial_state_num, player_to_move, action, result_after_move=True)

    if not legal_actions:
        print(f"No legal actions for Player {player_to_move} in State {initial_state_num}.")


# פונקציות לשאלה 2
def players_diff_heuristic(game_state, player):
    # פונקציית הערכה יוריסטית
    p1_score, p2_score = game_state.get_score()
    return p1_score - p2_score if player == PLAYER1 else p2_score - p1_score


def choose_action_depth_1(game, player, legal_actions, heuristic_func):
    # מחזיר את הפעולה עבורה הערך היוריסטי בצעד הבא מקסימלי
    best_value = -float('inf')
    best_action = legal_actions[0]

    for action in legal_actions:
        # יצירת מצב יעד
        next_game_state = ReversiGame()
        next_game_state.board = game.apply_action(action, player)
        next_game_state.state_counter += 1
        next_game_state.current_player = game.get_opponent(player)

        current_value = heuristic_func(next_game_state, player)
        if current_value > best_value:
            best_value = current_value
            best_action = action

    return best_action


# פונקציות לשאלה 3
def minimax_recursive(current_game_state, depth, maximizing_player_turn, max_player_id, heuristic_func):
    # אלגוריתם Minimax רקורסיבי.
    current_player_turn = current_game_state.current_player

    if depth == 0 or current_game_state.is_terminal():
        return heuristic_func(current_game_state, max_player_id)

    actions = current_game_state.get_legal_actions(current_player_turn)

    if not actions:
        # אם אין פעולות, דלג על השחקן הנוכחי
        next_state = current_game_state
        next_state.current_player = next_state.get_opponent(current_player_turn)
        return minimax_recursive(next_state, depth - 1, not maximizing_player_turn, max_player_id, heuristic_func)

    if maximizing_player_turn:
        max_val = -float('inf')
        for action in actions:
            next_game_state = ReversiGame()
            next_game_state.board = current_game_state.apply_action(action, current_player_turn)
            next_game_state.state_counter += 1
            next_game_state.current_player = current_game_state.get_opponent(current_player_turn)
            val = minimax_recursive(next_game_state, depth - 1, not maximizing_player_turn, max_player_id, heuristic_func)
            max_val = max(max_val, val)
        return max_val
    else:
        min_val = float('inf')
        for action in actions:
            next_game_state = ReversiGame()
            next_game_state.board = current_game_state.apply_action(action, current_player_turn)
            next_game_state.state_counter += 1
            next_game_state.current_player = current_game_state.get_opponent(current_player_turn)
            val = minimax_recursive(next_game_state, depth - 1, not maximizing_player_turn, max_player_id, heuristic_func)
            min_val = min(min_val, val)
        return min_val


def choose_action_minimax(game, player, legal_actions, heuristic_func, depth):
    # הפעלת פונקציית מינימקס
    best_value = -float('inf')
    best_action = legal_actions[0]

    for action in legal_actions:
        # יוצר משחק עם לוח לאחר שהופעל עליו פעולה
        next_game_state = ReversiGame()
        next_game_state.board = game.apply_action(action, player)
        next_game_state.state_counter += 1
        next_game_state.current_player = game.get_opponent(player)

        # מחשב את ערך התועלת של הפעולה בעזרת מינימקס
        current_value = minimax_recursive(next_game_state, depth - 1,
                                          False, player, heuristic_func)

        if current_value > best_value:
            best_value = current_value
            best_action = action

    return best_action


def play(heuristic_func, depth=1):
    # הרצת משחק הנעזר ביוריסטיקה
    game = ReversiGame()
    print(f"--- Starting Heuristic Game (Depth {depth}) ---")

    move_count = 0
    # הצגת מצב התחלה
    game.display(state_num=game.state_counter)

    while not game.is_terminal():
        current_player = game.current_player
        legal_actions = game.get_legal_actions(current_player)

        if legal_actions:
            if depth == 1:
                best_action = choose_action_depth_1(game, current_player, legal_actions, heuristic_func)
            else:
                best_action = choose_action_minimax(game, current_player, legal_actions, heuristic_func, depth)

            game.board = game.apply_action(best_action, current_player)
            game.state_counter += 1
            move_count += 1

        else:
            # דלג על תור
            print(f"Player {current_player} ({PLAYERS_CHAR[current_player]}) has no legal moves. Passing turn.")
            game.current_player = game.get_opponent(current_player)

    # הצגת מצב סיום המשחק כנדרש
    print("\n--- Final State ---")
    game.display(game.state_counter, result_after_move=True)

    p1_score, p2_score = game.get_score()
    winner = "Player 1" if p1_score > p2_score else "Player 2" if p2_score > p1_score else "Draw"
    print(f"Game Over! Final Result: P1: {p1_score}, P2: {p2_score}. Winner: {winner}")


def main():
    # מפעיל את הפונקציה הנכונה
    if len(sys.argv) < 2:
        print("Options:")
        print("reversi.py --displayAllActions <num>")
        print("reversi.py --methodical <n>")
        print("reversi.py H")
        print("reversi.py H --ahead <depth>")
        return

    if sys.argv[1] == '--methodical':
        if len(sys.argv) < 3:
            print("Error: missing argument for methodical.")
            return
        try:
            n = int(sys.argv[2])
            methodical_simulation(n)
        except ValueError:
            print("Error: n must be an integer.")

    elif sys.argv[1] == '--displayAllActions':
        if len(sys.argv) < 3:
            print("Error: missing argument for displayAllActions.")
            return
        try:
            num = int(sys.argv[2])
            display_all_actions(num)
        except ValueError:
            print("Error: num must be an integer.")

    elif sys.argv[1] == 'H':
        if len(sys.argv) == 2:
            play(players_diff_heuristic, depth=1)

        elif len(sys.argv) == 4 and sys.argv[2] == '--ahead':
            try:
                depth = int(sys.argv[3])
                if depth < 1:
                    raise ValueError
                play(players_diff_heuristic, depth=depth)
            except ValueError:
                print("Error: Depth must be an integer >= 1.")
        else:
            print("Invalid arguments for heuristic/minimax mode.")

    else:
        print("Invalid primary argument.")


if __name__ == '__main__':
    main()