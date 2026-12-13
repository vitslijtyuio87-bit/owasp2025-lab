import sqlite3
from flask import Flask, request, session, abort

app = Flask(__name__)
app.secret_key = 'dev_secret_key'

def get_db():
    conn = sqlite3.connect('notes.db')
    conn.row_factory = sqlite3.Row
    return conn

# 1. ╨Ы╨╛╨│╤Ц╨╜
LOGIN_PAGE = """
<h2>╨Т╤Е╤Ц╨┤</h2>
<form method="post" action="/login">
  <input name="name" placeholder="╨Ж╨╝'╤П" required>
  <button type="submit">╨г╨▓╤Ц╨╣╤В╨╕</button>
</form>

<h2>╨а╨╡╤Ф╤Б╤В╤А╨░╤Ж╤Ц╤П</h2>
<form method="post" action="/register">
  <input name="name" placeholder="╨Ж╨╝'╤П" required>
  <button type="submit">╨Ч╨░╤А╨╡╤Ф╤Б╤В╤А╤Г╨▓╨░╤В╨╕╤Б╤М</button>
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

    return "╨Ч╨░╨┐╨╕╤В ╨╛╨▒╤А╨╛╨▒╨╗╨╡╨╜╨╛", 200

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

    return "╨У╨╛╤В╨╛╨▓╨╛", 200

# 2. ╨Т╤А╨░╨╖╨╗╨╕╨▓╨╕╨╣ ╨┐╨╡╤А╨╡╨│╨╗╤П╨┤ ╨╜╨╛╤В╨░╤В╨║╨╕ (IDOR): ╨╜╨╡╨╝╨░╤Ф ╨┐╨╡╤А╨╡╨▓╤Ц╤А╨║╨╕ ╨▓╨╗╨░╤Б╨╜╨╕╨║╨░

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
