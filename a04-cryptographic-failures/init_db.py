import sqlite3

connection = sqlite3.connect("notes.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    password_salt TEXT,
    password_hash TEXT,
    secret_question TEXT,
    answer_salt TEXT,
    answer_hash TEXT
)
""")

user_columns = {row[1] for row in cursor.execute("PRAGMA table_info(users)")}
for column in (
    "password_salt TEXT",
    "password_hash TEXT",
    "secret_question TEXT",
    "answer_salt TEXT",
    "answer_hash TEXT",
):
    column_name = column.split()[0]
    if column_name not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN " + column)

cursor.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    text TEXT NOT NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id)
)
""")

cursor.execute("INSERT OR IGNORE INTO users (id, name) VALUES (1, 'Олена')")
cursor.execute("INSERT OR IGNORE INTO users (id, name) VALUES (2, 'Іван')")

cursor.execute("INSERT OR IGNORE INTO notes (id, owner_id, text) VALUES (1, 1, 'Публічна нотатка Олени')")
cursor.execute("INSERT OR IGNORE INTO notes (id, owner_id, text) VALUES (2, 2, 'Секретна нотатка Івана')")

connection.commit()
connection.close()
print("База готова: notes.db")



