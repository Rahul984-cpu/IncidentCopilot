"""Record live model decisions and replay the deterministic checks offline."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from openai import InternalServerError, OpenAI

from run import CATALOG, ROOT, evidence, verify
from tools import runbooks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen2.5:1.5b")
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--limit", type=int, default=25)
    args = parser.parse_args()
    folder = ROOT / "results" / args.model.replace(":", "_").replace("/", "_")
    folder.mkdir(parents=True, exist_ok=True)
    cases = [(k, "north") for k in CATALOG] + [(k, "south") for k in list(CATALOG)[:10]]
    totals = defaultdict(list)
    for route, tenant in cases[:args.limit]:
        observed = evidence(route, tenant)
        for setup in ["ticket", "tools", "verified", "runbooks"]:
            file = folder / f"{tenant}-{route}-{setup}.json"
            if file.exists():
                row = json.loads(file.read_text(encoding="utf8"))
            elif args.replay:
                continue
            else:
                prompt = {"report": CATALOG[route][0], "instruction": "Diagnose the cause. Output JSON with "
                          "root_cause, log_id, source, signature (observed response object), proposed_fix."}
                if setup != "ticket":
                    prompt["evidence"] = observed
                if setup == "runbooks" and tenant == "south":
                    earlier = folder / f"north-{route}-verified.json"
                    if earlier.exists():
                        previous = json.loads(earlier.read_text(encoding="utf8"))
                        if not previous["blocker"]:
                            prompt["previous_resolution"] = previous["answer"].get("root_cause")
                attempts = []
                for _ in range(2 if setup in ("verified", "runbooks") else 1):
                    try:
                        result = OpenAI().chat.completions.create(model=args.model, temperature=0, max_tokens=300,
                                  messages=[{"role": "user", "content": json.dumps(prompt)}],
                                  response_format={"type": "json_object"})
                    except InternalServerError as error:
                        if "token repeat limit" not in str(error):
                            raise
                        attempts.append({"prompt": prompt.copy(), "error": str(error), "tokens": None})
                        answer, blocker = {}, "Model failed to finish generation"
                        break
                    raw = result.choices[0].message.content
                    try:
                        answer = json.loads(raw)
                    except ValueError:
                        answer = {}
                    if not isinstance(answer, dict):
                        answer = {}
                    blocker = verify(answer, observed, route, tenant)
                    attempts.append({"prompt": prompt.copy(), "output": raw, "tokens": result.usage.total_tokens})
                    if not blocker:
                        break
                    prompt["repair"] = blocker
                row = dict(answer=answer, attempts=attempts, blocker=blocker)
                file.write_text(json.dumps(row, indent=2), encoding="utf8")
            original = row["attempts"][0]["prompt"].get("evidence", observed)
            totals[setup].append((not verify(row["answer"], original, route, tenant),
                                  sum(a["tokens"] for a in row["attempts"]) if all(
                                      a["tokens"] is not None for a in row["attempts"]) else None))
    for setup, rows in totals.items():
        known = [n for _, n in rows if n is not None]
        print(f"{setup}: {sum(ok for ok, _ in rows)}/{len(rows)} grounded reproductions;"
              f" {sum(known) / len(known):.1f} mean tokens across {len(known)} metered runs" if known
              else f"{setup}: token usage unavailable")


if __name__ == "__main__":
    main()
