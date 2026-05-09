import mysql.connector
from mysql.connector import Error
import hashlib
import os

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",
    "database": "baghchaal_db"
}

def get_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        raise ConnectionError(
            f"Cannot connect to MySQL.\n\n"
            f"Make sure MySQL is running on localhost:3306.\n"
            f"Error: {e}"
        )

def setup_database():
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id         INT AUTO_INCREMENT PRIMARY KEY,
                username   VARCHAR(50)  NOT NULL UNIQUE,
                password   VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_results (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                username        VARCHAR(50) NOT NULL,
                result          ENUM('win', 'loss', 'draw') NOT NULL,
                role            ENUM('tiger', 'goat') NOT NULL,
                mode            ENUM('two_player', 'computer') NOT NULL,
                difficulty      ENUM('easy', 'medium', 'hard') DEFAULT 'medium',
                goats_captured  INT DEFAULT 0,
                played_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except (Error, ConnectionError) as e:
        print(f"[DB Setup Error] {e}")

# ── Password hashing (built-in hashlib — no extra install needed) ─────────────
def _hash_password(password):
    """
    Generate a random 16-byte salt, then SHA-256 hash (salt + password).
    Stored format:  salt_hex:hash_hex
    """
    salt   = os.urandom(16).hex()
    hashed = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}:{hashed}"

def _verify_password(password, stored):
    """
    Re-derive the hash using the stored salt and compare.
    Also handles legacy plain-text passwords (no colon separator).
    """
    if ":" not in stored:
        # Legacy plain-text — direct compare, will be upgraded on success
        return stored == password
    salt, hashed = stored.split(":", 1)
    derived = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return derived == hashed

def _upgrade_password(username, plain_password):
    """Silently upgrade a legacy plain-text password to salted SHA-256."""
    try:
        new_hash = _hash_password(plain_password)
        conn     = get_connection()
        cursor   = conn.cursor()
        cursor.execute("UPDATE users SET password = %s WHERE username = %s",
                       (new_hash, username))
        conn.commit()
        cursor.close()
        conn.close()
    except (Error, ConnectionError) as e:
        pass  # silent — not critical

# ── Auth ──────────────────────────────────────────────────────────────────────
def db_register(username, password):
    try:
        hashed = _hash_password(password)
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, hashed)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Account created! Welcome, {username} ✔"
    except mysql.connector.IntegrityError:
        return False, "Username already taken."
    except (Error, ConnectionError) as e:
        return False, f"Database unavailable. Please start MySQL."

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

        stored = row[0]
        match  = _verify_password(password, stored)

        if match:
            # Upgrade legacy plain-text password if needed
            if ":" not in stored:
                _upgrade_password(username, password)
            return True, f"Welcome back, {username}! ✔"
        else:
            return False, "Incorrect password."
    except (Error, ConnectionError) as e:
        return False, f"Database unavailable. Please start MySQL."

# ── Game saving ───────────────────────────────────────────────────────────────
def save_game_result(username, result, role, mode, goats_captured, difficulty="medium"):
    """Saves result only for logged-in users. Guests are skipped."""
    if not username:
        return
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO game_results
                (username, result, role, mode, difficulty, goats_captured)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (username, result, role, mode, difficulty, goats_captured))
        conn.commit()
        cursor.close()
        conn.close()
    except (Error, ConnectionError) as e:
        print(f"[Save Game Error] {e}")

# ── Leaderboard ───────────────────────────────────────────────────────────────
def get_leaderboard(limit=10):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT username,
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
        return [(u, int(w), int(l), round((w/t)*100) if t else 0)
                for u, w, l, t in rows]
    except (Error, ConnectionError) as e:
        print(f"[Leaderboard Error] MySQL not running — skipping.")
        return []

def get_player_stats(username):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT SUM(result='win'), SUM(result='loss'), COUNT(*)
            FROM game_results WHERE username = %s
        """, (username,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row and row[2]:
            return int(row[0]), int(row[1]), int(row[2])
        return 0, 0, 0
    except (Error, ConnectionError) as e:
        print(f"[Stats Error] MySQL not running — skipping.")
        return 0, 0, 0

def get_player_history(username, limit=10):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT result, role, mode, goats_captured, played_at
            FROM game_results WHERE username = %s
            ORDER BY played_at DESC LIMIT %s
        """, (username, limit))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    except (Error, ConnectionError) as e:
        print(f"[History Error] MySQL not running — skipping.")
        return []