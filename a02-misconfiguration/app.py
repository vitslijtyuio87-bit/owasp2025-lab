import sqlite3
from flask import Flask, request, session, abort
import os



app = Flask(__name__)
app.secret_key = 'dev_secret_key'

@app.after_request
def add_security_headers(resp):
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Content-Security-Policy'] = "default-src 'self'"
    resp.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    return resp

def get_db():
    conn = sqlite3.connect('notes.db')
    conn.row_factory = sqlite3.Row
    return conn

# 1. Логін
LOGIN_PAGE = """
<h2>Вхід</h2>
<form method="post" action="/login">
  <input name="name" placeholder="Ім'я" required>
  <button type="submit">Увійти</button>
</form>

<h2>Реєстрація</h2>
<form method="post" action="/register">
  <input name="name" placeholder="Ім'я" required>
  <button type="submit">Зареєструватись</button>
</form>
"""

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return LOGIN_PAGE

    name = request.form.get('name', '').strip()

    conn = get_db()
    user = conn.execute("SELECT id FROM users WHERE name = ?", (name,)).fetchone()
    conn.close()

    if user:
        session['user_id'] = user['id']

    return "Запит оброблено", 200

@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name', '').strip()
    if not name:
        abort(400)

    conn = get_db()
    exists = conn.execute("SELECT id FROM users WHERE name = ?", (name,)).fetchone()
    if exists is None:
        conn.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
    conn.close()

    return "Готово", 200

# 2. Вразливий перегляд нотатки (IDOR): немає перевірки власника

@app.route('/notes/<int:note_id>', methods=['GET'])
def view_note(note_id):
    if 'user_id' not in session:
        abort(401)

    conn = get_db()
    note = conn.execute("SELECT text, owner_id FROM notes WHERE id = ?", (note_id,)).fetchone()
    conn.close()

    if note is None or note['owner_id'] != session['user_id']:
        abort(404)

    return note['text']

@app.route('/notes/<int:note_id>/delete', methods=['POST'])
def delete_note(note_id):
    if 'user_id' not in session:
        abort(401)

    conn = get_db()
    cur = conn.execute("DELETE FROM notes WHERE id = ? AND owner_id = ?", (note_id, session['user_id']))
    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        abort(404)

    return "deleted", 200

if __name__ == '__main__':
      app.run(debug=os.environ.get('FLASK_DEBUG') == '1')
      