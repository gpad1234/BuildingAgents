"""Shared Claude setup for the agents: model, tool loop, and token/cost tracking.

Every model call is appended to usage_log.csv (token counts only, never message
text), and a short summary is printed when the script ends. For totals, run:

    python -m src.common.claude

Costs are estimates from the PRICES table. The Claude Console has the real bill.
"""
from __future__ import annotations

import atexit
import csv
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from langchain_anthropic import ChatAnthropic
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import BaseMessage, ToolMessage

# Haiku is the low-cost default. For harder work: AGENT_MODEL=claude-opus-5-5
MODEL = os.getenv("AGENT_MODEL", "claude-haiku-5-5")

# US dollars per million tokens: (input, output, cache read, 5-minute cache write).
# From https://platform.claude.com/docs/en/about-claude/pricing on 2026-12-26.
PRICES = {
    "claude-opus-5-6": (4.00, 20.00, 0.20, 5.00),
    "claude-opus-5-5": (4.00, 20.00, 0.20, 5.00),
    "claude-opus-5": (5.00, 25.00, 0.50, 6.25),
    "claude-opus-4-8": (5.00, 25.00, 0.50, 6.25),
    "claude-sonnet-5-6": (2.00, 10.00, 0.10, 2.50),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10, 2.50),
    "claude-sonnet-5": (2.00, 10.00, 0.20, 2.50),
    # Prompts up to 100,000 tokens; longer ones cost five times as much.
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
}

USAGE_LOG = Path(__file__).resolve().parents[2] / "usage_log.csv"
FIELDS = ["time", "agent", "model", "input_tokens", "output_tokens", "cost_usd"]


def estimate_cost(model: str, usage: dict) -> float | None:
    """Estimated dollars for one call, or None if the model's price isn't listed."""
    if model not in PRICES:
        return None
    price_in, price_out, price_read, price_write = PRICES[model]
    details = usage.get("input_token_details") or {}
    read = details.get("cache_read") or 0
    write = details.get("cache_creation") or 0
    # LangChain's input_tokens already includes the cached tokens.
    fresh = usage["input_tokens"] - read - write
    cost = (
        fresh * price_in + read * price_read + write * price_write
        + usage["output_tokens"] * price_out
    ) / 1_000_000
    if model == "claude-haiku-5-5" and usage["input_tokens"] > 100_000:
        cost *= 5
    return cost


class UsageTracker(BaseCallbackHandler):
    """Records the tokens and estimated cost of every model call."""

    def __init__(self, agent: str):
        self.agent = agent
        self.calls = self.input_tokens = self.output_tokens = self.unpriced = 0
        self.cost = 0.0
        atexit.register(self.print_summary)

    def on_llm_end(self, response, **kwargs):
        message = response.generations[0][0].message
        usage = message.usage_metadata
        if not usage:
            return
        meta = message.response_metadata
        model = meta.get("model_name") or meta.get("model") or MODEL
        cost = estimate_cost(model, usage)
        self.calls += 1
        self.input_tokens += usage["input_tokens"]
        self.output_tokens += usage["output_tokens"]
        if cost is None:
            self.unpriced += 1
        else:
            self.cost += cost

        is_new = not USAGE_LOG.exists()
        with USAGE_LOG.open("a", newline="") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(FIELDS)
            writer.writerow([
                datetime.now().isoformat(timespec="seconds"), self.agent, model,
                usage["input_tokens"], usage["output_tokens"],
                "" if cost is None else f"{cost:.6f}",
            ])

    def print_summary(self):
        if not self.calls:
            return
        print(
            f"\n[usage] {self.agent}: {self.calls} model calls, "
            f"{self.input_tokens:,} tokens in, {self.output_tokens:,} tokens out, "
            f"about ${self.cost:.4f}"
        )
        if self.unpriced:
            print(f"[usage] {self.unpriced} call(s) not included: no price listed for that model")


def make_llm(agent: str) -> ChatAnthropic:
    """Claude chat model that tracks usage under the given agent name."""
    options = {}
    if MODEL.startswith(("claude-opus-5", "claude-sonnet-5-")):
        # If Claude declines a request on safety grounds, the API retries it on a
        # fallback model inside the same call.
        options["model_kwargs"] = {
            "extra_headers": {"anthropic-beta": "server-side-fallback-2026-07-01"},
            "extra_body": {"fallbacks": "default"},
        }
    return ChatAnthropic(
        model=MODEL, max_tokens=16000, callbacks=[UsageTracker(agent)], **options
    )


def message_text(message: BaseMessage) -> str:
    """Plain text of a message; Claude replies may be a list of content blocks."""
    if isinstance(message.content, str):
        return message.content
    return "".join(
        block.get("text") or "" for block in message.content
        if isinstance(block, dict) and block.get("type") == "text"
    )


def run_tool_loop(llm, prompt: list, tools: list, max_rounds: int = 5) -> list[BaseMessage]:
    """Call the model and run the tools it asks for until it stops asking.

    Claude often makes the business call and the customer reply in separate
    turns, so one round of tools isn't enough. Returns only the new messages.
    """
    by_name = {t.name: t for t in tools}
    reply = llm.invoke(prompt)
    messages = [reply]
    for _ in range(max_rounds):
        if not reply.tool_calls:
            return messages
        for call in reply.tool_calls:
            if call["name"] in by_name:
                output = str(by_name[call["name"]].invoke(call["args"]))
            else:
                output = f"Error: there is no tool named {call['name']}"
            messages.append(ToolMessage(content=output, tool_call_id=call["id"]))
        reply = llm.invoke(prompt + messages)
        messages.append(reply)
    if reply.tool_calls:
        print(f"[warning] stopped after {max_rounds} rounds of tools; the last requests were not run")
    return messages


def print_totals():
    if not USAGE_LOG.exists():
        print("No usage recorded yet.")
        return
    totals = defaultdict(lambda: [0, 0, 0, 0.0])
    unpriced = 0
    with USAGE_LOG.open(newline="") as f:
        for row in csv.DictReader(f):
            unpriced += not row["cost_usd"]
            for key in (row["agent"], "TOTAL"):
                t = totals[key]
                t[0] += 1
                t[1] += int(row["input_tokens"])
                t[2] += int(row["output_tokens"])
                t[3] += float(row["cost_usd"] or 0)
    total = totals.pop("TOTAL", None)
    if total is None:
        print("No usage recorded yet.")
        return
    print(f"{'agent':32}{'calls':>7}{'tokens in':>12}{'tokens out':>12}{'est. cost':>12}")
    for name, t in [*sorted(totals.items()), ("TOTAL", total)]:
        print(f"{name:32}{t[0]:>7}{t[1]:>12,}{t[2]:>12,}{'$%.4f' % t[3]:>12}")
    if unpriced:
        print(f"{unpriced} call(s) have no listed price and are missing from the cost.")


if __name__ == "__main__":
    print_totals()
