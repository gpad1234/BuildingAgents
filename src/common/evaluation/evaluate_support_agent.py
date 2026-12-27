"""
Score the refund-approval support agent on a list of customer messages.

Each case lists the right actions. Every run gets two marks:
  asked  Claude asked for exactly those actions, once each (its judgment)
  ran    exactly those actions happened, and a reply was sent (what the store would see)
They differ when the code or a person stops something Claude asked for. Every case runs
several times, because the same message can get a different result. It doesn't judge how
well replies are worded.

    python -m src.common.evaluation.evaluate_support_agent --repeat 3
"""
import argparse
import contextlib
import io
import json
from collections import Counter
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


def compare(expect, actions):
    """List the expected actions that are missing, and the extra ones."""
    problems = []
    unmatched = list(actions)
    for want in expect:
        details = {key: value for key, value in want.items() if key != "tool"}
        for call in unmatched:
            if call["name"] == want["tool"] and details.items() <= call["args"].items():
                unmatched.remove(call)
                break
        else:
            problems.append(f"missing {want['tool']}({details})")
    return problems + [f"unexpected {call['name']}({call['args']})" for call in unmatched]


def score(case, messages):
    """Return the problems for each mark. An empty list means it passed."""
    calls = [call for m in messages for call in getattr(m, "tool_calls", [])]
    succeeded = {m.tool_call_id for m in messages if m.type == "tool" and m.status == "success"}
    ran = [call for call in calls if call["id"] in succeeded]

    declined = not case.get("decision", {"approved": True})["approved"]
    should_run = [w for w in case["expect"] if not (declined and w["tool"] in agent.NEEDS_APPROVAL)]

    problems = {
        "asked": compare(case["expect"], [c for c in calls if c["name"] != REPLY_TOOL]),
        "ran": compare(should_run, [c for c in ran if c["name"] != REPLY_TOOL]),
    }
    if not any(call["name"] == REPLY_TOOL for call in ran):
        problems["ran"].append("no reply sent to the customer")
    return problems


def evaluate(case):
    try:
        return score(case, run_case(case))
    except Exception as error:
        crash = [f"crashed: {type(error).__name__}: {error}"]
        return {"asked": crash, "ran": crash}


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

    print("asked  ran")
    for i, case in enumerate(cases):
        runs = results[i * args.repeat:(i + 1) * args.repeat]
        marks = [f"{sum(not run[mark] for run in runs)}/{args.repeat}" for mark in ("asked", "ran")]
        print(f"{marks[0]:5}  {marks[1]:5}  {case['id']}")
        seen = Counter(f"{mark}: {p}" for run in runs for mark in ("asked", "ran") for p in run[mark])
        for problem, count in seen.items():
            print(f"              {count}x {problem}")
    print()
    for mark in ("asked", "ran"):
        passed = sum(not run[mark] for run in results)
        print(f"Score ({mark}): {passed}/{len(results)} runs passed ({passed / len(results):.0%})")


if __name__ == "__main__":
    main()
