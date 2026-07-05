import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

def create_tables():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            deposit REAL DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS charges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            charge REAL NOT NULL,
            description TEXT,
            FOREIGN KEY(customer_id) REFERENCES users(id)
        )
    """)

    # Check existing users table columns
    c.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in c.fetchall()]

    # If this is an old database, add the deposit column
    if "deposit" not in columns:
        c.execute("""
            ALTER TABLE users
            ADD COLUMN deposit REAL DEFAULT 0
        """)

    conn.commit()
    conn.close()

#create_table()
def add_user(username, charge, description):
    cursor.execute('''
        INSERT INTO users (name, charge, description)
        VALUES (?, ?, ?)
    ''', (username, charge, description))
    print(f"User {username} added successfully.")
    conn.commit()

def charges(charge, description):
   cursor.execute('''INSERT INTO charges (charge, description) VALUES (?, ?)''', (charge, description))
   conn.commit()

def getCustomer(customer_id):
    cursor.execute('SELECT name FROM users WHERE id = ?', (customer_id,))
    return cursor.fetchone()