"""Offline checks of the rules on actions, and that a refund never runs without approval."""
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


def start(monkeypatch, path, calls, status="Delivered", total=10.0):
    monkeypatch.setattr(agent, "llm", FakeModel(AIMessage("", tool_calls=calls), AIMessage("done")))
    graph = agent.build_graph(open_memory(path))
    graph.invoke({"order": {"order_id": "A1", "status": status, "total": total}, "messages": [HumanMessage("Refund?")]}, CONFIG)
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


def action(name, **args):
    return {"name": name, "args": {"order_id": "A1", **args}, "id": "x"}


@pytest.mark.parametrize("call, status", [
    (action("cancel_order"), "Shipped"),
    (action("cancel_order"), "Delivered"),
    (action("cancel_order"), "something new"),
    (action("update_address_for_order", shipping_address={"city": "X"}), "Delivered"),
    (action("cancel_order", order_id="Z9"), "Processing"),
    (action("issue_refund", order_id="Z9", amount=5.0), "Delivered"),
    (action("issue_refund", amount=10.01), "Delivered"),
    (action("issue_refund", amount=-5.0), "Delivered"),
    (action("issue_refund", amount=float("nan")), "Delivered"),
])
def test_blocked_without_running_or_asking(monkeypatch, db, capsys, call, status):
    graph = start(monkeypatch, db, [call, MESSAGE], status)
    assert "[TOOL]" not in capsys.readouterr().out
    assert not graph.get_state(CONFIG).next
    assert "Not allowed" in graph.get_state(CONFIG).values["messages"][2].content


@pytest.mark.parametrize("status", ["Pending", "processing"])
def test_cancel_before_shipping_runs(monkeypatch, db, capsys, status):
    start(monkeypatch, db, [action("cancel_order")], status)
    assert "[TOOL] cancel_order" in capsys.readouterr().out


def test_refunds_cannot_add_up_to_more_than_the_total(monkeypatch, db, capsys):
    graph = start(monkeypatch, db, [REFUND, {**REFUND, "id": "r2"}], total=9.99)
    assert not agent.pending_approvals(graph, CONFIG)

    # Also across separate messages in the same conversation.
    later = start(monkeypatch, db.with_name("second.db"), [REFUND], total=9.99)
    later.invoke(Command(resume={"approved": True}), CONFIG)
    agent.llm.replies = [AIMessage("", tool_calls=[{**REFUND, "id": "r3"}]), AIMessage("done")]
    order = {"order_id": "A1", "status": "Delivered", "total": 9.99}
    result = later.invoke({"order": order, "messages": [HumanMessage("Again?")]}, CONFIG)
    assert "at most 4.99" in result["messages"][-2].content
    assert capsys.readouterr().out.count("[TOOL] issue_refund") == 1
