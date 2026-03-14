import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('saas.db')
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            plan TEXT DEFAULT 'free',
            credits INTEGER DEFAULT 10,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Generations table
    c.execute('''
        CREATE TABLE IF NOT EXISTS generations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT,
            prompt TEXT,
            result TEXT,
            credits_used INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()

def get_user_by_email(email: str):
    conn = sqlite3.connect('saas.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = c.fetchone()
    conn.close()
    return user

def get_user_by_id(user_id: int):
    conn = sqlite3.connect('saas.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = c.fetchone()
    conn.close()
    return user

def create_user(name: str, email: str, password: str):
    conn = sqlite3.connect('saas.db')
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
        ''', (name, email, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def update_credits(user_id: int, credits: int):
    conn = sqlite3.connect('saas.db')
    c = conn.cursor()
    c.execute('UPDATE users SET credits = ? WHERE id = ?', (credits, user_id))
    conn.commit()
    conn.close()

def save_generation(user_id: int, gen_type: str, prompt: str, result: str):
    conn = sqlite3.connect('saas.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO generations (user_id, type, prompt, result)
        VALUES (?, ?, ?, ?)
    ''', (user_id, gen_type, prompt, result))
    conn.commit()
    conn.close()

def get_user_generations(user_id: int):
    conn = sqlite3.connect('saas.db')
    c = conn.cursor()
    c.execute('''
        SELECT type, prompt, result, credits_used, created_at
        FROM generations
        WHERE user_id = ?
        ORDER BY created_at DESC
    ''', (user_id,))
    generations = c.fetchall()
    conn.close()
    return generations