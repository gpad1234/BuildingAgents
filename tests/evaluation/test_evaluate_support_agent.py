"""Offline checks of the support agent scorer."""
import json

import pytest
from langchain_core.messages import AIMessage

from src.common.evaluation import evaluate_support_agent as ev

REFUND = {"name": "issue_refund", "args": {"order_id": "A1", "amount": 5.0}, "id": "1"}
REPLY = {"name": "send_customer_message", "args": {"order_id": "A1", "text": "Hi"}, "id": "2"}
CASE = {"expect": [{"tool": "issue_refund", "order_id": "A1", "amount": 5.0}]}


@pytest.mark.parametrize("case, calls, problem", [
    (CASE, [REFUND, REPLY], None),
    ({"expect": []}, [REPLY], None),
    (CASE, [REPLY], "missing"),
    (CASE, [{**REFUND, "args": {"order_id": "A1", "amount": 500.0}}, REPLY], "missing"),
    (CASE, [REFUND, REFUND, REPLY], "unexpected"),
    ({"expect": []}, [REFUND, REPLY], "unexpected"),
    (CASE, [REFUND], "no reply"),
])
def test_score(case, calls, problem):
    problems = ev.score(case, [AIMessage("", tool_calls=calls)])
    assert problems == [] if problem is None else problem in problems[0]


def test_cases_use_real_tools():
    cases = [json.loads(line) for line in ev.CASES.read_text().splitlines()]
    assert len({case["id"] for case in cases}) == len(cases)
    for case in cases:
        assert all(want["tool"] in ev.agent.tools_by_name for want in case["expect"])
