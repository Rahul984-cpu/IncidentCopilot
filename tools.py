import json
import os
import re
import sqlite3
import time
from pathlib import Path


def search_logs(path, correlation_id, limit=25):
    rows = []
    with path.open(encoding="utf8") as stream:
        for line in stream:
            event = json.loads(line)
            if event["correlation_id"] == correlation_id:
                rows.append(event)
                if len(rows) == limit:
                    break
    return rows


def readonly_sql(path, query):
    if not re.match(r"^\s*select\b", query, re.I):
        raise ValueError("Expected SELECT")
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        functions = {"count", "sum", "min", "max", "avg", "round", "coalesce", "length", "date", "like"}
        db.set_authorizer(lambda action, a, b, *_: sqlite3.SQLITE_OK if action in
                          (sqlite3.SQLITE_READ, sqlite3.SQLITE_SELECT) or
                          (action == sqlite3.SQLITE_FUNCTION and b in functions) else sqlite3.SQLITE_DENY)
        deadline = time.monotonic() + 2
        db.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 100000)
        return db.execute(query).fetchmany(30)
    finally:
        db.close()


def runbooks(query, folder):
    from retrieval import rank
    files = sorted(Path(folder).glob("*.md")) + sorted((Path(folder).parent / "guides").glob("*.md"))
    passages = [p.read_text(encoding="utf8")[:1500] for p in files]
    encoder = None
    if passages and os.getenv("HYBRID_RETRIEVAL") == "1":
        from sentence_transformers import SentenceTransformer
        encoder = SentenceTransformer("BAAI/bge-small-en-v1.5")
    return [passages[i] for i in rank(query, passages, encoder)] if passages else []
