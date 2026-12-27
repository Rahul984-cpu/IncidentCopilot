import sqlite3

import pytest

from run import CATALOG, evidence, verify
from tools import readonly_sql
from sandbox_app.seed_db import seed


@pytest.mark.parametrize("route", CATALOG)
def test_repro(route):
    trace = evidence(route, "north")
    verdict = {**trace, "signature": trace["observed"]}
    assert verify(verdict, trace, route, "north") == ""
    for key in ("log_id", "source", "signature"):
        assert verify({**verdict, key: "invented"}, trace, route, "north")


def test_database_guard(tmp_path):
    path = tmp_path / "test.db"
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE orders(id INTEGER)")
    db.execute("INSERT INTO orders VALUES (1)")
    db.commit()
    db.close()
    for query in ("DROP TABLE orders", "UPDATE orders SET id=2", "DELETE FROM orders", "ATTACH 'other' AS other"):
        with pytest.raises(ValueError):
            readonly_sql(path, query)
    assert readonly_sql(path, "SELECT id FROM orders") == [(1,)]


def test_seeded_billing_diagnostics(tmp_path):
    path = tmp_path / "case.db"
    seed(path, "south", {"listed": 0})
    assert readonly_sql(path, "SELECT count(*) FROM orders") == [(600,)]
    assert readonly_sql(path, "SELECT count(*) FROM tenants") == [(1,)]
    assert readonly_sql(path, "SELECT count(*) FROM tenants INNER JOIN billing_profiles "
                              "ON billing_profile_id=profile_id") == [(0,)]
