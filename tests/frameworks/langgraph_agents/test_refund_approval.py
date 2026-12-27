"""Offline checks that a refund never runs without a person's approval."""
import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.types import Command

from src.common.memory import open_memory
from src.frameworks.langgraph_agents.ecommerce_customer_support import (
    customer_support_agent_with_approval as agent,
)

CONFIG = {"configurable": {"thread_id": "t"}}
REFUND = {"name": "issue_refund", "args": {"order_id": "A1", "amount": 5.0}, "id": "r1"}
MESSAGE = {"name": "send_customer_message", "args": {"order_id": "A1", "text": "Refunded!"}, "id": "m1"}


class FakeModel:
    def __init__(self, *replies):
        self.replies = list(replies)

    def invoke(self, messages):
        return self.replies.pop(0)


def start(monkeypatch, path, calls):
    monkeypatch.setattr(agent, "llm", FakeModel(AIMessage("", tool_calls=calls), AIMessage("done")))
    graph = agent.build_graph(open_memory(path))
    graph.invoke({"order": {"order_id": "A1", "total": 5.0}, "messages": [HumanMessage("Refund?")]}, CONFIG)
    return graph


@pytest.fixture
def db(tmp_path):
    return tmp_path / "memory.db"


def test_pauses_before_running_anything(monkeypatch, db, capsys):
    graph = start(monkeypatch, db, [MESSAGE, REFUND])
    assert agent.pending_approvals(graph, CONFIG)[0]["args"] == REFUND["args"]
    assert "[TOOL]" not in capsys.readouterr().out


def test_approved_after_restart_runs_once(monkeypatch, db, capsys):
    start(monkeypatch, db, [REFUND, MESSAGE])
    reopened = agent.build_graph(open_memory(db))
    reopened.invoke(Command(resume={"approved": True}), CONFIG)
    out = capsys.readouterr().out
    assert out.count("[TOOL] issue_refund") == 1
    assert out.count("[TOOL] send_customer_message") == 1
    assert not reopened.get_state(CONFIG).next


@pytest.mark.parametrize("decision", [{"approved": False, "reason": "too late"}, {"approved": "yes"}, {"reason": "?"}])
def test_anything_but_approval_runs_nothing(monkeypatch, db, capsys, decision):
    graph = start(monkeypatch, db, [REFUND, MESSAGE])
    result = graph.invoke(Command(resume=decision), CONFIG)
    assert "[TOOL]" not in capsys.readouterr().out
    assert "Declined" in result["messages"][2].content


def test_each_refund_needs_its_own_approval(monkeypatch, db, capsys):
    graph = start(monkeypatch, db, [REFUND, {**REFUND, "id": "r2"}])
    graph.invoke(Command(resume={"approved": True}), CONFIG)
    assert len(agent.pending_approvals(graph, CONFIG)) == 1
    assert "[TOOL]" not in capsys.readouterr().out
