import argparse
import json
import sqlite3
import tempfile
from pathlib import Path
import subprocess

from openai import OpenAI
from pydantic import ValidationError

from run import CATALOG, CLIENT, ROOT, Diagnosis
from tools import readonly_sql, runbooks, search_logs
from reproduce import reproduce
from sandbox_app.seed_db import seed

SOURCE = ROOT / "sandbox_app/service.py"
RUNBOOKS = ROOT / "runbooks"


def investigate(route, model, tenant="north"):
    ticket = CATALOG[route][0]
    first = CLIENT.get("/diagnostics/" + route, params={"tenant": tenant})
    request_id = first.headers["X-Request-ID"]
    transcript = []
    logs, sources = set(), set()
    evidence = first.json()
    messages = [{"role": "system", "content":
        "Investigate this ticket. State two hypotheses. Respond with a JSON object. Use tool=logs, sql "
        "(query), http (healthy boolean), source (start,end), or runbooks (query). The only file is "
        "sandbox_app/service.py. SQL has observations(field,value), tenants, orders, billing_profiles, "
        "api_keys and webhook_deliveries. Finish with tool=verdict and a nested "
        "verdict with root_cause and proposed_fix as strings, log_id, source and signature equal to the "
        "observed response. Cite an exact returned source range. Ask for escalation if evidence is inadequate."},
        {"role": "user", "content": json.dumps({"ticket": ticket, "service": route, "request": request_id})}]
    client = OpenAI()
    repairs = 0
    blocker = "Diagnostic step limit reached"
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "snapshot.db"
        seed(path, tenant, evidence)
        for _ in range(8):
            completion = client.chat.completions.create(model=model, max_tokens=450, temperature=0,
                messages=messages, response_format={"type": "json_object"})
            raw = completion.choices[0].message.content
            try:
                action = json.loads(raw)
                tool = action["tool"]
                if tool == "logs":
                    result = search_logs(ROOT / "logs/events.jsonl", request_id)
                    logs.update(r["log_id"] for r in result)
                elif tool == "sql":
                    result = readonly_sql(path, action["query"])
                elif tool == "http":
                    result = CLIENT.get("/diagnostics/" + route, params={"healthy": action.get("healthy") is True,
                                                                        "tenant": tenant}).json()
                elif tool == "source":
                    lines = SOURCE.read_text().splitlines()
                    start = max(1, int(action.get("start", 1)))
                    end = min(len(lines), start + 59, int(action.get("end", start + 59)))
                    if end < start:
                        raise ValueError("Invalid source range")
                    ref = f"sandbox_app/service.py:{start}-{end}"
                    result = {"source": ref, "lines": [f"{i}: {lines[i-1]}" for i in range(start, end + 1)]}
                    sources.add(ref)
                elif tool == "runbooks":
                    result = runbooks(action.get("query", ticket), RUNBOOKS)
                elif tool == "escalate":
                    blocker = str(action.get("reason", "Missing evidence"))
                    break
                elif tool == "verdict":
                    verdict = Diagnosis.model_validate(action["verdict"])
                    if verdict.log_id not in logs or verdict.source not in sources:
                        blocker = "Citation missing from tool trace"
                    elif reproduce(route, tenant) != verdict.signature:
                        blocker = "Reproduction mismatch"
                    elif CLIENT.get("/diagnostics/" + route, params={"tenant": tenant, "healthy": True}).json() == verdict.signature:
                        blocker = "Healthy control reproduces the same signature"
                    else:
                        folder = RUNBOOKS
                        folder.mkdir(exist_ok=True)
                        (folder / f"{route}.md").write_text(f"# {ticket}\n\n## Diagnosis\n{verdict.root_cause}\n\n"
                            f"## Evidence\n{verdict.log_id} · {verdict.source}\n\n## Proposed fix\n{verdict.proposed_fix}\n",
                            encoding="utf8")
                        return {"status": "reproduced", "verdict": verdict.model_dump(), "trace": transcript,
                                "repro_command": ["python", "reproduce.py", route, "--tenant", tenant]}
                    repairs += 1
                    if repairs > 1:
                        transcript.append({"model": raw, "result": {"verification_failure": blocker}})
                        break
                    result = {"verification_failure": blocker}
                else:
                    raise ValueError("Unknown tool")
            except (KeyError, TypeError, ValueError, sqlite3.Error, ValidationError, subprocess.SubprocessError) as error:
                result = {"error": str(error)[:600]}
                if isinstance(error, (ValidationError, subprocess.SubprocessError)):
                    repairs += 1
                    blocker = result["error"]
                    if repairs > 1:
                        transcript.append({"model": raw, "result": result})
                        break
            transcript.append({"model": raw, "result": result})
            messages.extend([{"role": "assistant", "content": raw}, {"role": "user", "content": json.dumps(result)[:7000]}])
    return {"status": "escalated", "ticket": ticket, "blocker": blocker, "verified_logs": sorted(logs), "trace": transcript}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--route", choices=CATALOG, required=True)
    parser.add_argument("--model", required=True)
    args = parser.parse_args()
    print(json.dumps(investigate(args.route, args.model), indent=2))
