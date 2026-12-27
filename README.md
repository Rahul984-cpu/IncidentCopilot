# IncidentCopilot

A FastAPI troubleshooting lab with 15 isolated application behaviors and 10 repeat runs. Each case compares a failing response with a healthy control, cites a source range, reproduces the observed result and writes a Markdown runbook.

Run `python benchmark.py --replay` for the measured configuration comparison. The metric counts exact observed signatures with matching evidence references. It measures grounded symptom reproduction. Free-text causal correctness needs an independent grade.

| Local Qwen2.5 1.5B configuration | Grounded reproductions | Mean reported tokens |
| --- | ---: | ---: |
| Ticket only | 0/25 | 232.8 |
| Evidence supplied | 18/25 | 361.2 |
| Evidence and verification feedback | 21/25 | 458.6 |
| Feedback and previous resolution on repeats | 23/25 | 447.0 |

On the ten repeat fixtures, verification alone reproduced 6/10 symptoms at 624.0 mean tokens. Supplying the prior resolution reproduced 8/10 at 589.6 mean tokens. These counts compare the two recorded configurations on the same ten fixtures.

One ticket-only generation aborted without token usage. Its failure counts in the denominator of 25, and the token mean covers 24. Earlier recordings used service-scoped log identifiers; later recordings used per-request identifiers. These fixtures and the fixed evidence prompts limit what can be inferred about production triage. The recorded benchmark repeats the original wording for a second tenant. The interactive replay includes paraphrased tickets.

For the agent that chooses its own tools, run `python agent.py --route billing --model qwen2.5:1.5b`. It can inspect logs, query a read-only observation snapshot, compare HTTP responses, request numbered source ranges and search runbooks. After eight steps or two failed verdicts it returns an escalation packet. The comparison above uses the benchmark driver.

    python -m pip install -r requirements.txt
    python run.py --replay
    python run.py --route billing
    python -m uvicorn sandbox_app.app:app

For local Ollama in PowerShell, set `$env:OPENAI_BASE_URL='http://127.0.0.1:11434/v1'` and `$env:OPENAI_API_KEY='local'`. The benchmark defaults to qwen2.5:1.5b. Live investigations search the initial guides and captured runbooks using BM25. Install requirements-hybrid.txt and set HYBRID_RETRIEVAL=1 for BGE, FAISS and reciprocal rank fusion. This optional mode downloads model weights on first use.

Open /docs on the local server to run an individual diagnostic. The CLI uses the same routes in process. For a live diagnosis set OPENAI_API_KEY and run python run.py --route billing --model MODEL_NAME.

The offline mode uses reference diagnoses to exercise verification. Runbooks are written under runbooks/. The strict reproduction suite and repair/escalation tests run with `python -m pytest -q`.

## Observed failure traces

- Region routing. The model nested both the observed response and control inside its signature. The verifier expected the failing response itself and returned a reproduction mismatch.
- Billing. The evidence-only answer supplied the right signature and an empty array for the root cause. The live agent now requires a nonempty string before writing a runbook.
- Dashboard. Ticket-only generation hit the local model's token-repeat limit. The benchmark records an unsuccessful attempt and leaves usage missing when the runtime reports none.
