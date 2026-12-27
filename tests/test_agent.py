import json
from types import SimpleNamespace

import agent


class RecordedClient:
    def __init__(self, bad=False):
        self.chat = self.completions = self
        self.bad = bad

    def create(self, **request):
        messages = request["messages"]
        turn = (len(messages) - 2) // 2
        if turn == 0:
            answer = {"tool": "logs", "hypotheses": ["missing tenant", "join drops empty profiles"]}
        elif turn == 1:
            answer = {"tool": "source", "start": 34, "end": 39}
        else:
            log = json.loads(messages[3]["content"])[0]
            ref = json.loads(messages[5]["content"])["source"]
            answer = {"tool": "verdict", "verdict": {"root_cause": "Inner join drops null profiles.",
                      "proposed_fix": "Preserve rows using a left join.", "signature": {"tenants": 1, "listed": 0},
                      "log_id": "invented" if self.bad else log["log_id"], "source": ref}}
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(answer)))])


def test_agent_repair_limit(monkeypatch):
    monkeypatch.setattr(agent, "OpenAI", lambda: RecordedClient(bad=True))
    outcome = agent.investigate("billing", "test-model")
    assert outcome["status"] == "escalated"
    assert outcome["blocker"] == "Citation missing from tool trace"


def test_agent_success(monkeypatch, tmp_path):
    monkeypatch.setattr(agent, "OpenAI", RecordedClient)
    monkeypatch.setattr(agent, "RUNBOOKS", tmp_path)
    outcome = agent.investigate("billing", "test-model")
    assert outcome["status"] == "reproduced"
    assert outcome["verdict"]["signature"] == {"tenants": 1, "listed": 0}
