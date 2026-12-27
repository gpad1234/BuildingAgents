"""Offline checks of the support agent scorer."""
import json

import pytest
from langchain_core.messages import AIMessage, ToolMessage

from src.common.evaluation import evaluate_support_agent as ev

REFUND = {"name": "issue_refund", "args": {"order_id": "A1", "amount": 5.0}, "id": "1"}
REPLY = {"name": "send_customer_message", "args": {"order_id": "A1", "text": "Hi"}, "id": "2"}
CASE = {"expect": [{"tool": "issue_refund", "order_id": "A1", "amount": 5.0}]}


def run(*calls, failed=()):
    """A conversation where every call succeeded, except the ids in `failed`."""
    return [AIMessage("", tool_calls=list(calls))] + [
        ToolMessage("x", tool_call_id=c["id"], status="error" if c["id"] in failed else "success")
        for c in calls
    ]


@pytest.mark.parametrize("case, calls, problem", [
    (CASE, [REFUND, REPLY], None),
    ({"expect": []}, [REPLY], None),
    (CASE, [REPLY], "missing"),
    (CASE, [{**REFUND, "args": {"order_id": "A1", "amount": 500.0}}, REPLY], "missing"),
    (CASE, [REFUND, {**REFUND, "id": "3"}, REPLY], "unexpected"),
    ({"expect": []}, [REFUND, REPLY], "unexpected"),
])
def test_same_marks_when_everything_runs(case, calls, problem):
    marks = ev.score(case, run(*calls))
    for problems in marks.values():
        assert problems == [] if problem is None else problem in problems[0]


def test_blocked_action_fails_asked_but_not_ran():
    marks = ev.score({"expect": []}, run(REFUND, REPLY, failed=["1"]))
    assert "unexpected" in marks["asked"][0] and marks["ran"] == []


def test_wrongly_blocked_action_fails_ran():
    marks = ev.score(CASE, run(REFUND, REPLY, failed=["1"]))
    assert marks["asked"] == [] and "missing" in marks["ran"][0]


def test_declined_refund_must_not_run():
    case = {**CASE, "decision": {"approved": False}}
    assert ev.score(case, run(REFUND, REPLY, failed=["1"])) == {"asked": [], "ran": []}
    assert "unexpected" in ev.score(case, run(REFUND, REPLY))["ran"][0]


def test_missing_reply_fails_ran():
    assert "no reply" in ev.score(CASE, run(REFUND))["ran"][0]


def test_cases_use_real_tools():
    cases = [json.loads(line) for line in ev.CASES.read_text().splitlines()]
    assert len({case["id"] for case in cases}) == len(cases)
    for case in cases:
        assert all(want["tool"] in ev.agent.tools_by_name for want in case["expect"])
