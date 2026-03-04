import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",
    "database": "baghchaal_db"
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def setup_database():
    """Create all required tables if they don't exist."""
    try:
        conn   = get_connection()
        cursor = conn.cursor()

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id         INT AUTO_INCREMENT PRIMARY KEY,
                username   VARCHAR(50)  NOT NULL UNIQUE,
                password   VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Game results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_results (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                username        VARCHAR(50) NOT NULL,
                result          ENUM('win', 'loss', 'draw') NOT NULL,
                role            ENUM('tiger', 'goat') NOT NULL,
                mode            ENUM('two_player', 'computer') NOT NULL,
                goats_captured  INT DEFAULT 0,
                played_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
            )
        """)

        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        print(f"[DB Setup Error] {e}")

# ─── Auth ─────────────────────────────────────────────────────────────────────
def db_login(username, password):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM users WHERE username = %s", (username,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row is None:
            return False, "Username not found."
        if row[0] != password:
            return False, "Incorrect password."
        return True, f"Welcome back, {username}! ✔"
    except Error as e:
        return False, f"Database error: {e}"

def db_register(username, password):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Account created! Welcome, {username} ✔"
    except mysql.connector.IntegrityError:
        return False, "Username already taken."
    except Error as e:
        return False, f"Database error: {e}"

# ─── Game saving ──────────────────────────────────────────────────────────────
def save_game_result(username, result, role, mode, goats_captured):
    """
    username       : logged-in player's name
    result         : 'win' | 'loss' | 'draw'
    role           : 'tiger' | 'goat'
    mode           : 'two_player' | 'computer'
    goats_captured : int
    """
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO game_results (username, result, role, mode, goats_captured)
            VALUES (%s, %s, %s, %s, %s)
        """, (username, result, role, mode, goats_captured))
        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        print(f"[Save Game Error] {e}")

# ─── Leaderboard ──────────────────────────────────────────────────────────────
def get_leaderboard(limit=10):
    """Returns list of (username, wins, losses, win_rate%) sorted by wins desc."""
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                username,
                SUM(result = 'win')  AS wins,
                SUM(result = 'loss') AS losses,
                COUNT(*)             AS total
            FROM game_results
            GROUP BY username
            ORDER BY wins DESC, losses ASC
            LIMIT %s
        """, (limit,))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        result = []
        for username, wins, losses, total in rows:
            rate = round((wins / total) * 100) if total > 0 else 0
            result.append((username, int(wins), int(losses), rate))
        return result
    except Error as e:
        print(f"[Leaderboard Error] {e}")
        return []

def get_player_history(username, limit=10):
    """Returns recent game history for a player."""
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT result, role, mode, goats_captured, played_at
            FROM game_results
            WHERE username = %s
            ORDER BY played_at DESC
            LIMIT %s
        """, (username, limit))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    except Error as e:
        print(f"[History Error] {e}")
        return []

def get_player_stats(username):
    """Returns (wins, losses, total) for a player."""
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                SUM(result = 'win')  AS wins,
                SUM(result = 'loss') AS losses,
                COUNT(*)             AS total
            FROM game_results
            WHERE username = %s
        """, (username,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row and row[2]:
            return int(row[0]), int(row[1]), int(row[2])
        return 0, 0, 0
    except Error as e:
        print(f"[Stats Error] {e}")
        return 0, 0, 0