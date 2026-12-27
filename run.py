import argparse
import inspect
import json
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import BaseModel, Field, ValidationError
from sandbox_app.app import app
from sandbox_app.service import operation
from tools import runbooks, search_logs

ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT / "catalog.json").read_text())
REPEATS = json.loads((ROOT / "repeat_tickets.json").read_text())
CLIENT = TestClient(app)


class Diagnosis(BaseModel):
    root_cause: str = Field(min_length=1)
    log_id: str
    source: str
    signature: dict
    proposed_fix: str = Field(min_length=1)


def evidence(route, tenant):
    path = "/diagnostics/" + route
    response = CLIENT.get(path, params={"tenant": tenant})
    observed = response.json()
    log_id = response.headers["X-Request-ID"]
    event = search_logs(ROOT / "logs/events.jsonl", log_id)[0]
    control = CLIENT.get(path, params={"tenant": tenant, "healthy": True}).json()
    lines, start = inspect.getsourcelines(operation)
    index = next(i for i, line in enumerate(lines) if f'route == "{route}"' in line)
    end = next((i for i in range(index + 1, len(lines)) if 'if route ==' in lines[i]), len(lines))
    return {"log_id": event["log_id"], "message": event["message"], "source": f"sandbox_app/service.py:{start + index}-{start + end - 1}",
            "code": "".join(lines[index:end]), "observed": observed, "control": control}


def verify(verdict, trace, route, tenant):
    if any(verdict.get(k) != trace[k] for k in ["log_id", "source"]):
        return "Unobserved citation"
    reproduced = CLIENT.get("/diagnostics/" + route, params={"tenant": tenant}).json()
    if verdict.get("signature") != reproduced or reproduced == trace["control"]:
        return "Reproduction mismatch"
    return ""


def investigate(route, tenant, model=None):
    trace = evidence(route, tenant)
    ticket, reference = CATALOG[route]
    if tenant == "south":
        ticket = REPEATS.get(route, ticket)
    prompt = {"ticket": ticket, "evidence": trace, "instruction":
              "Return JSON with root_cause, log_id, source, signature (the observed JSON), and proposed_fix."}
    if model:
        prompt["related_runbooks"] = runbooks(ticket, ROOT / "runbooks")
    for _ in range(2):
        if model:
            from openai import OpenAI
            answer = OpenAI().chat.completions.create(model=model, messages=[
                {"role": "user", "content": json.dumps(prompt)}], response_format={"type": "json_object"})
            try:
                verdict = json.loads(answer.choices[0].message.content)
            except ValueError:
                verdict = {}
        else:
            verdict = {"root_cause": reference, "log_id": trace["log_id"], "source": trace["source"],
                       "signature": trace["observed"]}
        if not isinstance(verdict, dict):
            verdict = {}
        problem = verify(verdict, trace, route, tenant)
        if model and not problem:
            try:
                Diagnosis.model_validate(verdict)
            except ValidationError as error:
                problem = str(error)
        if not problem and verdict.get("root_cause"):
            folder = ROOT / "runbooks"
            folder.mkdir(exist_ok=True)
            (folder / f"{route}.md").write_text(f"# {ticket}\n\n{verdict['root_cause']}\n\n"
                    f"Evidence: {trace['source']}\n\nObserved: {trace['observed']}\n\n"
                    f"Healthy control: {trace['control']}\n", encoding="utf8")
            return {"status": "reproduced", "verdict": verdict}
        prompt["repair"] = problem or "Missing root cause"
    return {"status": "escalated", "blocker": prompt["repair"], "evidence": trace}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--route", choices=CATALOG)
    parser.add_argument("--model")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    routes = [args.route] if args.route else list(CATALOG)
    for tenant in ["north", "south"]:
        for route in routes if tenant == "north" else routes[:10]:
            print(json.dumps(investigate(route, tenant, None if args.replay else args.model)))
