"""Validate, find, save, or migrate checkpoints.

python3 workflow.py validate WORKFLOW_ID
python3 workflow.py find WORKSPACE
python3 workflow.py save [DOCUMENT.json]
python3 workflow.py migrate FILE.json
"""
import argparse
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / 'references/workflow.schema.json').read_text())
VERSION = 1
DDL = """
CREATE TABLE IF NOT EXISTS workflow (
    workflow_id TEXT PRIMARY KEY CHECK (length(workflow_id) > 0),
    goal TEXT NOT NULL CHECK (length(goal) > 0),
    workspace TEXT NOT NULL CHECK (length(workspace) > 0),
    status TEXT NOT NULL CHECK (status IN ('running', 'blocked', 'interrupted', 'completed', 'cancelled')),
    created_at TEXT NOT NULL CHECK (length(created_at) > 0),
    updated_at TEXT NOT NULL CHECK (length(updated_at) > 0),
    next_action TEXT
);
CREATE TABLE IF NOT EXISTS baseline (
    workflow_id TEXT NOT NULL REFERENCES workflow(workflow_id) ON DELETE CASCADE,
    position INTEGER NOT NULL CHECK (position >= 0),
    value TEXT NOT NULL CHECK (length(value) > 0),
    PRIMARY KEY (workflow_id, position)
);
CREATE TABLE IF NOT EXISTS constraint_item (
    workflow_id TEXT NOT NULL REFERENCES workflow(workflow_id) ON DELETE CASCADE,
    position INTEGER NOT NULL CHECK (position >= 0),
    value TEXT NOT NULL CHECK (length(value) > 0),
    PRIMARY KEY (workflow_id, position)
);
CREATE TABLE IF NOT EXISTS todo (
    workflow_id TEXT NOT NULL REFERENCES workflow(workflow_id) ON DELETE CASCADE,
    position INTEGER NOT NULL CHECK (position >= 0),
    id TEXT NOT NULL CHECK (length(id) > 0),
    action TEXT NOT NULL CHECK (length(action) > 0),
    status TEXT NOT NULL CHECK (status IN ('pending', 'running', 'completed', 'blocked', 'skipped')),
    acceptance TEXT NOT NULL CHECK (length(acceptance) > 0),
    updated_at TEXT NOT NULL CHECK (length(updated_at) > 0),
    note TEXT,
    PRIMARY KEY (workflow_id, position),
    UNIQUE (workflow_id, id)
);
CREATE INDEX IF NOT EXISTS workflow_workspace ON workflow(workspace);
"""


def db_path():
    return Path.home() / '.local/state/impy/workflow.sqlite3'


def validate(data):
    def check(value, spec, location):
        types = {'object': dict, 'array': list, 'string': str, 'null': type(None)}
        expected = spec.get('type', [])
        expected = [expected] if isinstance(expected, str) else expected
        if expected and not any(isinstance(value, types[t]) for t in expected):
            raise ValueError(f'{location}: invalid type')
        if 'enum' in spec and value not in spec['enum']:
            raise ValueError(f'{location}: invalid status')
        if isinstance(value, dict):
            if set(spec.get('required', [])) - value.keys():
                raise ValueError(f'{location}: missing fields')
            if spec.get('additionalProperties') is False and value.keys() - spec['properties'].keys():
                raise ValueError(f'{location}: unknown fields')
            for key, item in value.items():
                check(item, spec['properties'][key], f'{location}.{key}')
        elif isinstance(value, list):
            if len(value) < spec.get('minItems', 0):
                raise ValueError(f'{location}: empty list')
            for item in value:
                check(item, spec['items'], location + '[]')
        elif isinstance(value, str):
            if len(value) < spec.get('minLength', 0):
                raise ValueError(f'{location}: empty string')
            if spec.get('format') == 'date-time':
                if 'T' not in value or datetime.fromisoformat(value.replace('Z', '+00:00')).tzinfo is None:
                    raise ValueError(f'{location}: timestamp needs timezone')

    check(data, SCHEMA, 'workflow')
    todos = data['todos']
    if len({t['id'] for t in todos}) != len(todos):
        raise ValueError('duplicate todo IDs')
    for todo in todos:
        if todo['status'] in ('completed', 'skipped', 'blocked') and not (todo['note'] or '').strip():
            raise ValueError('completed/skipped/blocked todo needs a result or reason')
    terminal = data['status'] in ('completed', 'cancelled')
    if terminal and data['next_action'] is not None:
        raise ValueError('terminal workflow must have null next_action')
    if not terminal and not (data['next_action'] or '').strip():
        raise ValueError('unfinished workflow needs next_action')
    if data['status'] == 'completed' and any(t['status'] not in ('completed', 'skipped') for t in todos):
        raise ValueError('completed workflow has unresolved todos')


def connect():
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    conn.execute('PRAGMA journal_mode=DELETE').fetchone()
    conn.execute('PRAGMA busy_timeout=5000')
    version = conn.execute('PRAGMA user_version').fetchone()[0]
    if version == 0:
        conn.executescript(DDL)
        conn.execute('PRAGMA foreign_keys=ON')
        conn.execute(f'PRAGMA user_version={VERSION}')
        conn.commit()
    elif version != VERSION:
        conn.close()
        raise ValueError(f'{path}: unsupported checkpoint version {version}')
    return conn


def _read(conn, workflow_id):
    row = conn.execute(
        'SELECT workflow_id, goal, workspace, status, created_at, updated_at, next_action'
        ' FROM workflow WHERE workflow_id=?',
        (workflow_id,)).fetchone()
    if row is None:
        raise ValueError(f'No workflow {workflow_id}')
    data = dict(row)
    data['baseline'] = [item[0] for item in conn.execute(
        'SELECT value FROM baseline WHERE workflow_id=? ORDER BY position', (workflow_id,))]
    data['constraints'] = [item[0] for item in conn.execute(
        'SELECT value FROM constraint_item WHERE workflow_id=? ORDER BY position', (workflow_id,))]
    data['todos'] = [
        dict(item) for item in conn.execute(
            'SELECT id, action, status, acceptance, updated_at, note FROM todo'
            ' WHERE workflow_id=? ORDER BY position',
            (workflow_id,))]
    return data


def load(workflow_id):
    conn = connect()
    try:
        return _read(conn, workflow_id)
    finally:
        conn.close()

def _replace(conn, data):
    workflow_id = data['workflow_id']
    conn.execute('DELETE FROM todo WHERE workflow_id=?', (workflow_id,))
    conn.execute('DELETE FROM baseline WHERE workflow_id=?', (workflow_id,))
    conn.execute('DELETE FROM constraint_item WHERE workflow_id=?', (workflow_id,))
    conn.execute('DELETE FROM workflow WHERE workflow_id=?', (workflow_id,))
    conn.execute(
        'INSERT INTO workflow(workflow_id, goal, workspace, status, created_at, updated_at, next_action)'
        ' VALUES (?, ?, ?, ?, ?, ?, ?)',
        (data['workflow_id'], data['goal'], data['workspace'], data['status'],
         data['created_at'], data['updated_at'], data['next_action']))
    conn.executemany(
        'INSERT INTO baseline(workflow_id, position, value) VALUES (?, ?, ?)',
        ((workflow_id, index, value) for index, value in enumerate(data['baseline'])))
    conn.executemany(
        'INSERT INTO constraint_item(workflow_id, position, value) VALUES (?, ?, ?)',
        ((workflow_id, index, value) for index, value in enumerate(data['constraints'])))
    conn.executemany(
        'INSERT INTO todo(workflow_id, position, id, action, status, acceptance, updated_at, note)'
        ' VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
        ((workflow_id, index, todo['id'], todo['action'], todo['status'], todo['acceptance'],
          todo['updated_at'], todo['note']) for index, todo in enumerate(data['todos'])))


def save(data):
    validate(data)
    conn = connect()
    try:
        with conn:
            _replace(conn, data)
    finally:
        conn.close()
    return db_path()


def migrate(source):
    save(json.loads(Path(source).read_text()))
    return db_path()


def find(workspace):
    root = Path(workspace).resolve()
    conn = connect()
    try:
        matches = []
        for row in conn.execute('SELECT workflow_id, workspace FROM workflow ORDER BY workflow_id'):
            try:
                if Path(row['workspace']).resolve() != root:
                    continue
            except OSError:
                continue
            try:
                validate(_read(conn, row['workflow_id']))
            except ValueError as error:
                print(f'Invalid checkpoint {row["workflow_id"]}: {error}', file=sys.stderr)
                continue
            matches.append(row['workflow_id'])
        return matches
    finally:
        conn.close()


def _document(source):
    text = Path(source).read_text() if source else sys.stdin.read()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f'workflow document is not JSON: {error}') from error
    if not isinstance(data, dict):
        raise ValueError('workflow document must be an object')
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['validate', 'find', 'save', 'migrate'])
    parser.add_argument('path', nargs='?')
    parser.add_argument('extra', nargs='?')
    args = parser.parse_args()
    try:
        if args.extra or (args.action != 'save' and not args.path):
            parser.error(f'{args.action} arguments do not match its usage')
        if args.action == 'validate':
            validate(load(args.path))
            print('Valid checkpoint')
        elif args.action == 'find':
            for match in find(args.path):
                print(match)
        elif args.action == 'save':
            print(save(_document(args.path)))
        else:
            print(migrate(args.path))
    except (ValueError, OSError, json.JSONDecodeError) as error:
        parser.exit(1, f'{error}\n')
