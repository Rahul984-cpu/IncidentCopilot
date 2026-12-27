import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()


def reproduce(route, tenant):
    catalog = json.loads((ROOT / "catalog.json").read_text())
    if route not in catalog:
        raise ValueError("Unknown diagnostic")
    arguments = [sys.executable, str(ROOT / "reproduce.py"), route, "--tenant", tenant]
    result = subprocess.run(arguments, capture_output=True, text=True, timeout=10, check=True)
    return json.loads(result.stdout)


if __name__ == "__main__":
    from fastapi.testclient import TestClient
    from sandbox_app.app import app

    parser = argparse.ArgumentParser()
    parser.add_argument("route", choices=json.loads((ROOT / "catalog.json").read_text()))
    parser.add_argument("--tenant", default="north")
    args = parser.parse_args()
    response = TestClient(app).get("/diagnostics/" + args.route, params={"tenant": args.tenant})
    response.raise_for_status()
    print(json.dumps(response.json()))
