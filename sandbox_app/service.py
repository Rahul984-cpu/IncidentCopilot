import sqlite3
from datetime import datetime, timezone


def observe(route, healthy=False, tenant="north"):
    """Exercise one isolated operation against a fresh tenant fixture."""
    db = sqlite3.connect(":memory:")
    try:
        db.executescript("""
            CREATE TABLE orders(id INTEGER PRIMARY KEY, tenant TEXT, total INTEGER);
            CREATE TABLE tenants(name TEXT, profile INTEGER);
            CREATE TABLE profiles(id INTEGER);
            CREATE TABLE deliveries(key TEXT);
        """)
        db.execute("INSERT INTO tenants VALUES (?, NULL)", (tenant,))
        db.executemany("INSERT INTO orders(tenant,total) VALUES (?,?)", [(tenant, i) for i in range(1, 601)])
        return operation(route, healthy, db)
    finally:
        db.close()


def operation(route, healthy, db):
    if route == "webhook-items":
        items = list(range(30))
        return {"sent": len(items), "received": len(items if healthy else items[:25])}
    if route == "region":
        regions = ["us", "eu"] if healthy else ["us"]
        return {"region": "eu", "route_available": "eu" in regions}
    if route == "invoice":
        for key in ["invoice-1", "invoice-1"]:
            if healthy and db.execute("SELECT 1 FROM deliveries WHERE key=?", (key,)).fetchone():
                continue
            db.execute("INSERT INTO deliveries VALUES (?)", (key,))
        return {"attempts": 2, "invoices": db.execute("SELECT count(*) FROM deliveries").fetchone()[0]}
    if route == "billing":
        join = "LEFT JOIN" if healthy else "INNER JOIN"
        count = db.execute(f"SELECT count(*) FROM tenants {join} profiles ON profile=id").fetchone()[0]
        return {"tenants": 1, "listed": count}
    if route == "export":
        stamp = datetime.fromisoformat("2026-12-21T01:00:00+05:30")
        day = stamp.astimezone(timezone.utc).date() if healthy else stamp.date()
        return {"export_date": "2026-12-20", "included": str(day) == "2026-12-20"}
    if route == "quota":
        value = "500rpm"
        limit = int(value.removesuffix("rpm")) if healthy else int(value) if value.isdigit() else 5
        return {"configured": value, "request_six": 200 if 6 <= limit else 429}
    if route == "import":
        discount = "" if healthy else None
        try:
            discount.strip().upper()
            return {"status": 200}
        except AttributeError as error:
            return {"status": 500, "error": type(error).__name__}
    if route == "json-format":
        import json
        raw = '{"amount": 15}'
        output = raw if healthy else json.dumps(json.loads(raw), separators=(",", ":"))
        return {"input_bytes": len(raw), "output_bytes": len(output)}
    if route == "currency":
        return {"currency": "JPY", "display": 1500 if healthy else 1500 / 100}
    if route == "pagination":
        offset = 20 if healthy else 10
        ids = db.execute("SELECT id FROM orders ORDER BY id LIMIT 10 OFFSET ?", (offset,)).fetchall()
        return {"page": 3, "first_id": ids[0][0]}
    if route == "clock":
        seconds = 1797800000
        return {"unit": "seconds", "timestamp": seconds if healthy else seconds * 1000}
    if route == "dashboard":
        queries = []
        db.set_trace_callback(queries.append)
        if healthy:
            db.execute("SELECT sum(total) FROM orders").fetchone()
        else:
            for (order_id,) in db.execute("SELECT id FROM orders"):
                db.execute("SELECT total FROM orders WHERE id=?", (order_id,)).fetchone()
        return {"orders": 600, "queries": len(queries)}
    if route == "retry":
        attempts = 0
        for status in [429, 429, 200]:
            attempts += 1
            if status == 200 or not healthy:
                break
        return {"attempts": attempts, "last_status": status}
    if route == "cache":
        catalog = {"stock": 8}
        cached = catalog.copy()
        catalog["stock"] = 3
        return {"stock": catalog["stock"], "display": catalog["stock"] if healthy else cached["stock"]}
    if route == "slug":
        import re
        pattern = r"[a-z-]+" if healthy else r"[a-z]+"
        return {"slug": "app-stage", "valid": bool(re.fullmatch(pattern, "app-stage"))}
    raise KeyError(route)
