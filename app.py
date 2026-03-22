import os
import sqlite3
import time
from flask import Flask, request, jsonify, render_template, g

app = Flask(__name__)
DATABASE = os.path.join(os.path.dirname(__file__), 'deepsesh.db')

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            started_at TEXT NOT NULL,
            ended_at TEXT,
            summary TEXT,
            key_decisions TEXT,
            tags TEXT,
            created_at TEXT NOT NULL
        )
    ''')
    db.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    ''')
    db.commit()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/sessions', methods=['GET'])
def list_sessions():
    db = get_db()
    sessions = db.execute(
        'SELECT * FROM sessions ORDER BY started_at DESC'
    ).fetchall()
    return jsonify([dict(s) for s in sessions])

@app.route('/api/sessions', methods=['POST'])
def create_session():
    data = request.json
    db = get_db()
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    cursor = db.execute(
        'INSERT INTO sessions (title, started_at, created_at) VALUES (?, ?, ?)',
        (data.get('title', 'Untitled Session'), now, now)
    )
    db.commit()
    return jsonify(dict(db.execute('SELECT * FROM sessions WHERE id = ?', (cursor.lastrowid,)).fetchone()))

@app.route('/api/sessions/<int:session_id>', methods=['GET'])
def get_session(session_id):
    db = get_db()
    session = db.execute('SELECT * FROM sessions WHERE id = ?', (session_id,)).fetchone()
    if not session:
        return jsonify({'error': 'Not found'}), 404
    events = db.execute(
        'SELECT * FROM events WHERE session_id = ? ORDER BY timestamp ASC',
        (session_id,)
    ).fetchall()
    return jsonify({
        'session': dict(session),
        'events': [dict(e) for e in events]
    })

@app.route('/api/sessions/<int:session_id>/events', methods=['POST'])
def add_event(session_id):
    data = request.json
    db = get_db()
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    db.execute(
        'INSERT INTO events (session_id, event_type, content, timestamp) VALUES (?, ?, ?, ?)',
        (session_id, data['event_type'], data['content'], now)
    )
    db.commit()
    return jsonify({'status': 'ok'})

@app.route('/api/sessions/<int:session_id>/end', methods=['POST'])
def end_session(session_id):
    data = request.json
    db = get_db()
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    summary = data.get('summary', '')
    key_decisions = data.get('key_decisions', '')
    tags = data.get('tags', '')
    db.execute(
        'UPDATE sessions SET ended_at = ?, summary = ?, key_decisions = ?, tags = ? WHERE id = ?',
        (now, summary, key_decisions, tags, session_id)
    )
    db.commit()
    return jsonify({'status': 'ok'})

@app.route('/api/sessions/<int:session_id>/summarize', methods=['POST'])
def summarize_session(session_id):
    import os, requests
    db = get_db()
    session = db.execute('SELECT * FROM sessions WHERE id = ?', (session_id,)).fetchone()
    events = db.execute(
        'SELECT * FROM events WHERE session_id = ? ORDER BY timestamp ASC',
        (session_id,)
    ).fetchall()
    
    event_text = '\n'.join([
        f"[{e['timestamp']}] {e['event_type']}: {e['content']}" 
        for e in events
    ])
    
    messages = [
        {"role": "system", "content": "You are a helpful AI that summarizes pair programming sessions. Create a concise summary with key decisions and tags."},
        {"role": "user", "content": f"Summarize this coding session:\n\n{event_text}"}
    ]
    
    headers = {
        "Authorization": f"Bearer {os.environ.get('OPENROUTER_API_KEY')}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://www.sundai.club",
        "X-Title": "DeepSesh"
    }
    
    model = os.environ.get('OPENROUTER_MODEL', 'openrouter/free')
    if model == 'openrouter/free':
        model = 'anthropic/claude-3-haiku'
    
    resp = requests.post(
        f"{os.environ.get('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')}/chat/completions",
        headers=headers,
        json={"model": model, "messages": messages},
        timeout=60,
    )
    resp.raise_for_status()
    summary = resp.json()["choices"][0]["message"]["content"]
    
    db.execute(
        'UPDATE sessions SET summary = ? WHERE id = ?',
        (summary, session_id)
    )
    db.commit()
    return jsonify({'summary': summary})

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(host='0.0.0.0', port=8080)
