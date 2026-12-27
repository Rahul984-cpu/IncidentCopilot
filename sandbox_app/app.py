from fastapi import FastAPI, HTTPException
from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import uuid4
from fastapi import Response
from .service import observe

app = FastAPI()


@app.get("/diagnostics/{route}")
def probe(route: str, response: Response, healthy: bool = False, tenant: str = "north"):
    try:
        result = observe(route, healthy, tenant)
        log_id = uuid4().hex
        event = {"ts": datetime.now(timezone.utc).isoformat(), "log_id": log_id,
                 "service": route, "level": "INFO", "tenant_id": tenant,
                 "correlation_id": log_id, "message": json.dumps(result, sort_keys=True)}
        folder = Path(__file__).resolve().parents[1] / "logs"
        folder.mkdir(exist_ok=True)
        with (folder / "events.jsonl").open("a", encoding="utf8") as stream:
            stream.write(json.dumps(event) + "\n")
        response.headers["X-Request-ID"] = log_id
        return result
    except KeyError:
        raise HTTPException(404, "Unknown diagnostic")
