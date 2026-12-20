import hashlib
import hmac
import os
import secrets
import sqlite3

from flask import Flask, request, session, abort


app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY')
if not app.secret_key or len(app.secret_key.encode('utf-8')) < 32:
    raise RuntimeError("Set FLASK_SECRET_KEY to at least 32 bytes of random data")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
)

HASH_LENGTH = 64


def hash_secret(value):
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(value.encode('utf-8'), salt=salt, n=2**14, r=8, p=1, dklen=HASH_LENGTH)
    return salt.hex(), digest.hex()


def verify_secret(value, salt, expected_hash):
    digest = hashlib.scrypt(
        value.encode('utf-8'),
        salt=bytes.fromhex(salt),
        n=2**14,
        r=8,
        p=1,
        dklen=HASH_LENGTH,
    )
    return hmac.compare_digest(digest.hex(), expected_hash)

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
  <input name="password" type="password" placeholder="Пароль" required>
  <input name="secret_question" placeholder="Ваше таємне запитання" required>
  <input name="secret_answer" placeholder="Відповідь" required>
  <button type="submit">Увійти</button>
</form>

<h2>Реєстрація</h2>
<form method="post" action="/register">
  <input name="name" placeholder="Ім'я" required>
  <input name="password" type="password" placeholder="Пароль (мінімум 12 символів)" minlength="12" required>
  <input name="secret_question" placeholder="Створіть таємне запитання" required>
  <input name="secret_answer" placeholder="Відповідь" required>
  <button type="submit">Зареєструватись</button>
</form>
"""

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return LOGIN_PAGE

    name = request.form.get('name', '').strip()
    password = request.form.get('password', '')
    secret_question = request.form.get('secret_question', '').strip()
    secret_answer = request.form.get('secret_answer', '').strip().casefold()

    if len(password) > 1024 or len(secret_question) > 256 or len(secret_answer) > 256:
        return "Невірні облікові дані", 401

    conn = get_db()
    user = conn.execute(
        """SELECT id, password_salt, password_hash, secret_question,
                  answer_salt, answer_hash
           FROM users WHERE name = ?""",
        (name,),
    ).fetchone()
    conn.close()

    if (
        user is None
        or not user['password_salt']
        or not user['password_hash']
        or not user['secret_question']
        or not user['answer_salt']
        or not user['answer_hash']
        or secret_question != user['secret_question']
        or not verify_secret(password, user['password_salt'], user['password_hash'])
        or not verify_secret(secret_answer, user['answer_salt'], user['answer_hash'])
    ):
        return "Невірні облікові дані", 401

    session.clear()
    session['user_id'] = user['id']
    return "Вхід виконано", 200

@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name', '').strip()
    password = request.form.get('password', '')
    secret_question = request.form.get('secret_question', '').strip()
    secret_answer = request.form.get('secret_answer', '').strip().casefold()
    if (
        not name
        or len(name) > 256
        or len(password) < 12
        or len(password) > 1024
        or not secret_question
        or len(secret_question) > 256
        or not secret_answer
        or len(secret_answer) > 256
    ):
        abort(400)

    
    password_salt, password_hash = hash_secret(password)
    answer_salt, answer_hash = hash_secret(secret_answer)
    conn = get_db()
    try:
        exists = conn.execute("SELECT id FROM users WHERE name = ?", (name,)).fetchone()
        if exists:
            conn.close()
            return "Ім'я вже використовується або очікує налаштування адміністратором", 409
        conn.execute(
            """INSERT INTO users
               (name, password_salt, password_hash, secret_question, answer_salt, answer_hash)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (name, password_salt, password_hash, secret_question, answer_salt, answer_hash),
        )
        conn.commit()
    finally:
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
      
