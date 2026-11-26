"""Local evidence store. Never store tool stdout, credentials or source code here."""
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


def identifier(value: str) -> str:
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}', value):
        raise ValueError('Invalid identifier')
    return value


def connect(state: Path) -> sqlite3.Connection:
    state.mkdir(exist_ok=True)
    db = sqlite3.connect(state / 'history.sqlite3', timeout=15)
    db.execute('PRAGMA journal_mode=WAL')
    db.executescript('''CREATE TABLE IF NOT EXISTS runs (
      id TEXT PRIMARY KEY, at TEXT NOT NULL, project TEXT NOT NULL, task TEXT NOT NULL,
      tool TEXT NOT NULL, revision TEXT NOT NULL, exit_code INTEGER NOT NULL,
      seconds REAL NOT NULL, benchmark TEXT NOT NULL);
      CREATE INDEX IF NOT EXISTS run_lookup ON runs(project,task,at);
      CREATE TABLE IF NOT EXISTS documents(project TEXT, name TEXT, body TEXT,
        PRIMARY KEY(project,name));
      CREATE TABLE IF NOT EXISTS tasks(project TEXT, task TEXT, title TEXT, status TEXT,
        PRIMARY KEY(project,task));''')
    return db


def save_run(state: Path, project: str, task: str, tool: str, revision: str,
             code: int, seconds: float, benchmark: str = '') -> dict:
    row = dict(id=uuid4().hex, at=datetime.now(timezone.utc).isoformat(),
               project=identifier(project), task=identifier(task), tool=identifier(tool),
               revision=revision, exit_code=code, seconds=round(seconds,3),
               benchmark=identifier(benchmark) if benchmark else '')
    with connect(state) as db:
        db.execute('INSERT INTO runs VALUES (:id,:at,:project,:task,:tool,:revision,:exit_code,:seconds,:benchmark)', row)
    return row


def save_task(state: Path, project: str, task: str, title: str, status: str) -> None:
    if status not in {'planned','in-progress','review','done','blocked'}:
        raise ValueError('Invalid task status')
    with connect(state) as db:
        db.execute('INSERT INTO tasks VALUES (?,?,?,?) ON CONFLICT(project,task) DO UPDATE SET title=excluded.title,status=excluded.status',
                   (identifier(project),identifier(task),title[:200],status))


def export_document(state: Path, project: str, name: str, body: str) -> None:
    if len(body.encode()) > 128_000:
        raise ValueError('Document exceeds 128 kB')
    with connect(state) as db:
        db.execute('INSERT OR REPLACE INTO documents VALUES (?,?,?)', (identifier(project),identifier(name),body))


def read_data(state: Path) -> dict:
    if not (state / 'history.sqlite3').exists():
        return {'runs': [], 'tasks': [], 'documents': []}
    # Read-only mount, no dashboard writes. WAL sidecars must remain available.
    with sqlite3.connect((state/'history.sqlite3').resolve().as_uri()+'?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        return {name:[dict(row) for row in db.execute(query)] for name,query in {
            'runs':'SELECT * FROM runs ORDER BY at DESC LIMIT 10000',
            'tasks':'SELECT * FROM tasks ORDER BY project,task',
            'documents':'SELECT project,name,body FROM documents ORDER BY project,name'}.items()}
