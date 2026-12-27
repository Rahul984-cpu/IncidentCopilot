import json
import random
import sqlite3
from pathlib import Path


def seed(path, tenant, observation):
    randomizer = random.Random(42)
    db = sqlite3.connect(path)
    try:
        db.executescript(Path(__file__).with_name("schema.sql").read_text())
        db.execute("INSERT INTO tenants VALUES (?,?,?,?,?,?)", (tenant, "Demo account", "enterprise", "eu", 500, None))
        db.execute("INSERT INTO api_keys VALUES (?,?,?,?,?)", ("key_01", tenant, "demo_eu", 1, "2026-12-20"))
        orders = []
        for i in range(600):
            stamp = "2026-12-21T01:00:00+05:30" if i < 4 else "2026-12-20T12:00:00Z"
            orders.append((f"ord_{i}", tenant, randomizer.randrange(100, 5000), None, "paid", stamp))
        db.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", orders)
        db.execute("INSERT INTO webhook_deliveries VALUES (?,?,?,?,?,?,?,?)",
                   ("delivery_01", tenant, "ord_0", "invoice-1", 429, 256, 1, "2026-12-20T12:00:00Z"))
        db.executemany("INSERT INTO observations VALUES (?,?)", [(k, json.dumps(v)) for k, v in observation.items()])
        db.commit()
    finally:
        db.close()
