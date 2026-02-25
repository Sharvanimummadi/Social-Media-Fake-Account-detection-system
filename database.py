import sqlite3

DB_NAME = "fake_accounts.db"

def connect():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def create_tables():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS accounts(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT,
        phone TEXT,
        platform TEXT,
        followers INTEGER,
        posts INTEGER,
        account_age INTEGER,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()