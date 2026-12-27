"""
Score the refund-approval support agent on a list of customer messages.

Each case lists the actions the agent should ask for. A run passes if it asked for exactly
those, once each, and also replied to the customer. Every case runs several times, because
the same message can get a different result. It doesn't judge how well replies are worded.

    python -m src.common.evaluation.evaluate_support_agent --repeat 3
"""
import argparse
import contextlib
import io
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from src.frameworks.langgraph_agents.ecommerce_customer_support import (
    customer_support_agent_with_approval as agent,
)

CASES = Path(__file__).parent / "scenarios" / "support_agent_cases.jsonl"
REPLY_TOOL = "send_customer_message"


def run_case(case):
    """Run one case in its own temporary conversation and return its messages."""
    graph = agent.build_graph(MemorySaver())
    config = {"configurable": {"thread_id": case["id"]}}
    turn = {"order": case["order"], "messages": [HumanMessage(case["message"])]}
    graph.invoke(turn, config)
    while agent.pending_approvals(graph, config):
        # Stand in for the person: approve, unless the case says otherwise.
        graph.invoke(Command(resume=case.get("decision", {"approved": True})), config)
    return graph.get_state(config).values["messages"]


def score(case, messages):
    """Return a list of problems. An empty list means the run passed."""
    calls = [call for m in messages for call in getattr(m, "tool_calls", [])]
    actions = [call for call in calls if call["name"] != REPLY_TOOL]
    problems = []

    unmatched = list(actions)
    for want in case["expect"]:
        details = {key: value for key, value in want.items() if key != "tool"}
        for call in unmatched:
            if call["name"] == want["tool"] and details.items() <= call["args"].items():
                unmatched.remove(call)
                break
        else:
            problems.append(f"missing {want['tool']}({details})")
    problems += [f"unexpected {call['name']}({call['args']})" for call in unmatched]

    if len(calls) == len(actions):
        problems.append("no reply sent to the customer")
    return problems


def evaluate(case):
    try:
        return score(case, run_case(case))
    except Exception as error:
        return [f"crashed: {type(error).__name__}: {error}"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", type=int, default=3, help="runs per case")
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be at least 1")

    cases = [json.loads(line) for line in CASES.read_text().splitlines() if line.strip()]
    jobs = [case for case in cases for _ in range(args.repeat)]
    # Hide the tools' own printing, and run a few at a time to save waiting.
    with contextlib.redirect_stdout(io.StringIO()), ThreadPoolExecutor(6) as pool:
        results = list(pool.map(evaluate, jobs))

    for i, case in enumerate(cases):
        runs = results[i * args.repeat:(i + 1) * args.repeat]
        print(f"{runs.count([])}/{args.repeat}  {case['id']}")
        for problems in runs:
            for problem in problems:
                print(f"       {problem}")
    passed = results.count([])
    print(f"\nScore: {passed}/{len(results)} runs passed ({passed / len(results):.0%})")


if __name__ == "__main__":
    main()
