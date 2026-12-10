"""Local Ollama embeddings and a rebuildable SQLite index inside the vault."""
import hashlib
from contextlib import closing
import json
import math
from pathlib import Path
import sqlite3
import urllib.error
import urllib.request

MODEL = 'nomic-embed-text'
ENDPOINT = 'http://127.0.0.1:11434/api/embed'

class SearchUnavailable(Exception):
    pass

def embed(texts):
    payload = json.dumps({'model': MODEL, 'input': texts, 'truncate': False}).encode()
    request = urllib.request.Request(ENDPOINT, data=payload, headers={'Content-Type': 'application/json'})
    try:
        # Never use a configured proxy for private vault text.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(request, timeout=90) as response:
            result = json.load(response)['embeddings']
        if len(result) != len(texts) or not all(isinstance(v, list) and v for v in result):
            raise ValueError('Invalid embedding response')
        return result
    except (OSError, ValueError, KeyError, TypeError, urllib.error.URLError) as error:
        raise SearchUnavailable('Local Ollama or the %s model is unavailable: %s' % (MODEL, error)) from error

def chunks(text):
    lines = text.splitlines()
    for start in range(0, len(lines), 12):
        content = '\n'.join(lines[start:start + 12])
        # Bound request size even when a single line is huge.
        for offset in range(0, len(content), 2500):
            part = content[offset:offset + 2500]
            if part.strip():
                yield start + 1, part

def rank(vault, query):
    db_path = vault.root / '.search.sqlite3'
    if db_path.is_symlink():
        raise SearchUnavailable('The local search index cannot be a symbolic link.')
    try:
        with closing(sqlite3.connect(str(db_path), timeout=10)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS chunks (path TEXT, start INTEGER, chunk INTEGER, hash TEXT, model TEXT, text TEXT, vector TEXT, PRIMARY KEY(path, start, chunk))')
            current_paths = set()
            for path in vault.files():
                if path.stat().st_size > 100_000:
                    continue
                relative = path.relative_to(vault.root).as_posix()
                current_paths.add(relative)
                current_keys = set()
                for i, (line, text) in enumerate(chunks(path.read_text(encoding='utf-8'))):
                    current_keys.add((line, i))
                    digest = hashlib.sha256(text.encode()).hexdigest()
                    row = db.execute('SELECT hash, model FROM chunks WHERE path=? AND start=? AND chunk=?', (relative, line, i)).fetchone()
                    if row != (digest, MODEL):
                        vector = embed(['search_document: ' + text])[0]
                        db.execute('INSERT OR REPLACE INTO chunks VALUES (?,?,?,?,?,?,?)', (relative, line, i, digest, MODEL, text, json.dumps(vector)))
                # Remove old chunks for this file if it shrank or was edited.
                for old_line, old_chunk in db.execute('SELECT start, chunk FROM chunks WHERE path=?', (relative,)).fetchall():
                    if (old_line, old_chunk) not in current_keys:
                        db.execute('DELETE FROM chunks WHERE path=? AND start=? AND chunk=?', (relative, old_line, old_chunk))
            for (stale,) in db.execute('SELECT DISTINCT path FROM chunks').fetchall():
                if stale not in current_paths:
                    db.execute('DELETE FROM chunks WHERE path=?', (stale,))
            query_vector = embed(['search_query: ' + query])[0]
            scored = []
            for path, start, text, encoded in db.execute('SELECT path, start, text, vector FROM chunks WHERE model=?', (MODEL,)):
                vector = json.loads(encoded)
                if len(vector) != len(query_vector):
                    raise SearchUnavailable('Embedding dimensions changed. Delete the rebuildable .search.sqlite3 index while the vault is open and retry.')
                dot = sum(a*b for a,b in zip(vector, query_vector))
                norms = math.sqrt(sum(a*a for a in vector) * sum(b*b for b in query_vector))
                score = dot / norms if norms else 0
                scored.append((score, path, start, text))
            return sorted(scored, reverse=True)[:8]
    except (sqlite3.Error, OSError, UnicodeError, ValueError) as error:
        raise SearchUnavailable('Could not update the local search index: %s' % error) from error
