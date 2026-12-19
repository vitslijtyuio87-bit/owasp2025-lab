import sqlite3
from flask import Flask, request, session, abort

app = Flask(__name__)
app.secret_key = 'dev_secret_key'

def get_db():
    conn = sqlite3.connect('notes.db')
    conn.row_factory = sqlite3.Row
    return conn

# 1. Логін
@app.route('/login', methods=['POST'])
def login():
    name = request.form.get('name', '')

    conn = get_db()
    user = conn.execute("SELECT id FROM users WHERE name = ?", (name,)).fetchone()
    conn.close()

    if user:
        session['user_id'] = user['id']

    return "Запит оброблено", 200

# 2. Вразливий перегляд нотатки (IDOR): немає перевірки власника

@app.route('/notes/<int:note_id>', methods=['GET'])
def view_note(note_id):
    if 'user_id' not in session:
        abort(401)

    conn = get_db()
    note = conn.execute("SELECT text FROM notes WHERE id = ?", (note_id,)).fetchone()
    conn.close()

    if note is None:
        abort(404)

    return note['text']

@app.route('/notes/<int:note_id>/delete', methods=['POST'])
def delete_note(note_id):
    if 'user_id' not in session:
        abort(401)

    conn = get_db()
    cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        abort(404)

    return "deleted"

if __name__ == '__main__':
    app.run(debug=True)
