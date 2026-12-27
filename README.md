# Building Applications with AI Agents

[Overview](#overview) • [Book](#book) • [What works today](#what-works-today) • [Installation](#installation) • [Usage](#usage) • [Tokens and cost](#tokens-and-cost) • [Learning UI](#learning-ui) • [Agent Studio](#agent-studio) • [Evaluation](#evaluation) • [Observability](#observability) • [Directory structure](#directory-structure) • [Testing](#testing) • [Contributing](#contributing)

---

## Overview

Runnable examples for learning to design, build, and evaluate AI agents. It is a collection of separate scripts, not a single app.

* **Eight business agents** built with LangGraph and Claude, including one with a supervisor and three specialists.
* **Focused examples** of tool use, memory, reflection, and tool selection in LangChain, LangGraph, and AutoGen.
* **Shared code** for Claude setup, token and cost tracking, evaluation, logging, and tracing.
* **A learning guide** ([guide.md](guide.md)) and a [React learning UI](#learning-ui) to go with it.

The business agents' tools are stand-ins: they print and log what they would do, and never touch a real system.

---

## Book

This repository accompanies the O’Reilly Media book
[**Building Applications with AI Agents: Designing and Implementing Multi-Agent Systems**](https://www.oreilly.com/library/view/building-applications-with/9781098176495/).
All scenarios, architectural patterns, and observability examples reflect the lessons and code samples from the book. Feel free to follow along chapter by chapter or dive straight into the code!

<div align="center">
  <a href="https://www.oreilly.com/library/view/building-applications-with/9781098176495/">
    <img src="resources/book_cover.jpeg" alt="Building Applications with AI (O’Reilly)">
  </a>
</div>

---

## What works today

| Part | Model | Status |
|---|---|---|
| Customer support, financial services, IT help desk, healthcare intake, legal review, SOC analyst, supply chain (single agent and supervisor) | Claude | Working |
| Customer support with action checks and refund approval (pauses for a person) | Claude | Working |
| AI judge (`src/common/evaluation/ai_judge.py`) | Claude | Working |
| LangChain calculator and Agent Studio (`lab/`) | Claude | Working |
| LangGraph tool loop, Wikipedia lookup, short-term memory, reflexion, experiential learning | Claude | Working |
| Semantic memory | Claude, plus a local embedding model | Working, with `pip install -r requirements-semantic-memory.txt` (large download) |
| Other LangChain and LangGraph basics, AutoGen, graph RAG, voice agent | OpenAI | Not yet moved to Claude; some need fixes |
| Supply chain on Redis, Ray, or Temporal | OpenAI | Not yet moved to Claude; the Temporal version needs a fix |
| Support agent evaluation (`src/common/evaluation/evaluate_support_agent.py`) | Claude | Working |
| Batch evaluation | Any | Needs extra packages, and doesn't read Claude's tool calls yet |
| Fine-tuning | Open models | Needs PyTorch and other extra packages; a GPU is recommended |

The learning UI marks the examples that still use OpenAI or don't run yet, with the reason.

---

## Installation

You need **Python 3.12** and an [Anthropic API key](https://platform.claude.com/).

1. **Clone the repo**

   ```bash
   git clone https://github.com/gpad1234/BuildingAgents.git
   cd BuildingAgents
   ```

2. **Create an environment and install the packages**

   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   python -m pip install -r requirements.txt
   ```

   Or with Conda:

   ```bash
   conda env create -f environment.yml
   conda activate building-agents
   ```

3. **Set your API key**

   ```bash
   export ANTHROPIC_API_KEY="..."
   ```

   Never commit API keys.

---

## Usage

Run everything from the repo root with `python -m`. Running a file directly fails with `No module named 'src'`.

### Run an agent

```bash
python -m src.frameworks.langgraph_agents.ecommerce_customer_support.customer_support_agent
```

The other agents under `src/frameworks/langgraph_agents/`:

| Agent | Module (after `src.frameworks.langgraph_agents.`) |
|---|---|
| Financial services | `financial_services.financial_services_agent` |
| IT help desk | `it_helpdesk.it_helpdesk_agent` |
| Healthcare intake | `healthcare.healthcare_patient_intake_agent` |
| Legal review | `legal.legal_document_review_agent` |
| SOC analyst | `soc.soc_analyst_agent` |
| Supply chain | `supply_chain.supply_chain_logistics_agent` |
| Supply chain with supervisor | `supply_chain.supply_chain_logistics_multi_agent` |

Messages such as `[loki] not reachable` or `Missing Traceloop API key` only mean that optional logging or tracing is off.

### Call an agent from Python

```python
from langchain_core.messages import HumanMessage

from src.common.claude import message_text
from src.frameworks.langgraph_agents.ecommerce_customer_support.customer_support_agent import graph

result = graph.invoke({
    "order": {"order_id": "A12345", "status": "Delivered", "total": 19.99},
    "messages": [HumanMessage(content="My mug arrived broken. Refund?")],
})
print(message_text(result["messages"][-1]))
```

### Choose a model

The agents use Claude Haiku (`claude-haiku-5-5`) by default to keep costs low. To use a stronger model for one run:

```bash
AGENT_MODEL=claude-opus-5-5 python -m src.frameworks.langgraph_agents.legal.legal_document_review_agent
```

---

## Tokens and cost

Tokens are small chunks of text. You pay for what you send (input) and what Claude writes (output). Each run ends with an estimate:

```
[usage] customer_support: 3 model calls, 3,022 tokens in, 403 tokens out, about $0.0005
```

To see your totals by agent:

```bash
python -m src.common.claude
```

Counts are saved to `usage_log.csv`, which git ignores and which never contains message text. The figures are estimates based on the price table in `src/common/claude.py`, and nothing here limits spending. Your actual bill is in the [Claude Console](https://platform.claude.com/).

---

## Learning UI

A local React app with the chapter guide, searchable example cards, and copyable commands. With Node.js installed:

```bash
cd ui
npm install
npm run dev
```

Then open the address it prints, normally <http://localhost:5173>.

---

## Agent Studio

A local React app in `lab/` for configuring and testing the calculator agent, with a learning path and paper search through Crossref. It is not intended for public deployment. It needs Node.js 20.19+ (20.x) or 22.12+.

1. In one terminal, from the repo root with your environment active and `ANTHROPIC_API_KEY` set:

   ```bash
   python -m lab.server
   ```

2. In a second terminal:

   ```bash
   cd lab
   npm install
   npm run dev
   ```

3. Open <http://127.0.0.1:5174>. The learning UI uses port 5173, so both can run together.

Agent runs use Claude Haiku and are included in your cost totals. Learning and paper search need no API key; research queries are sent to Crossref. The test view checks whether the final response contains the expected text and shows the actual tool calls; it does not grade whether the answer is correct. Settings and results are kept in the page only and are lost on refresh.

---

## Evaluation

The AI judge scores an answer from 0 to 1, with or without a reference answer:

```bash
python -m src.common.evaluation.ai_judge \
  --prediction "Paris is in Germany." \
  --reference "Paris is in France."
```

To score the refund-approval support agent on 19 customer messages, three times each:

```bash
python -m src.common.evaluation.evaluate_support_agent --repeat 3
```

It reports two scores and lists what went wrong: *asked* is whether Claude requested the right actions, and *ran* is whether the right actions happened and the customer got a reply. The cases are in `src/common/evaluation/scenarios/support_agent_cases.jsonl`. A full run costs about $0.03 with Claude Haiku.

Test cases for each business area are in `src/common/evaluation/scenarios/`. Two known problems: the healthcare file contains e-commerce cases, and the batch evaluator (`batch_evaluation.py`) doesn't work with the Claude agents yet.

---

## Observability

Logging and tracing are optional. With Docker installed, this starts Loki, Tempo, Promtail, and Grafana (<http://localhost:3000>):

```bash
docker compose -f src/common/observability/docker-compose.yaml up
```

* **Logs:** the agents' tools call `log_to_loki(label, message)`, which posts to `http://localhost:3100`.
* **Traces:** the agents start Traceloop, which needs its own API key. `instrument_tempo.py` is a separate OpenTelemetry example, but it currently sends to port 3200 rather than Tempo's receiver on 4317.

---

## Directory structure

```
BuildingAgents/
├── guide.md                    # 11-chapter learning guide
├── requirements.txt            # Packages for the Claude agents and tests
├── requirements-semantic-memory.txt  # Extras for the semantic memory example
├── environment.yml             # The same packages, for Conda
├── src/
│   ├── common/
│   │   ├── claude.py           # Model setup, tool loop, token and cost tracking
│   │   ├── evaluation/         # AI judge, metrics, batch evaluation, scenarios/
│   │   ├── observability/      # Loki, Tempo, Grafana setup
│   │   ├── mcp/                # MCP-style demo servers
│   │   ├── a2a/                # Agent-to-agent demo
│   │   └── graph_rag.py
│   ├── fine_tuning/            # SFT, DPO, and reinforcement learning
│   └── frameworks/
│       ├── langgraph_agents/   # Business agents, memory, reflexion
│       ├── langchain/          # Tool use and tool selection
│       ├── autogen_agents/
│       └── open_ai/            # Voice agent, automated agent design
├── lab/                        # Agent Studio: React app and local API
├── tests/
└── ui/                         # React learning UI
```

`langgraph_env.yml` is an older environment export and isn't needed.

---

## Testing

A small set that needs no API key:

```bash
pytest -q tests/evaluation tests/observability tests/test_agent_lab.py
```

Everything except fine-tuning, which needs PyTorch:

```bash
pytest -q --ignore=tests/fine_tuning
```

The second command includes two tests that call Claude, at a fraction of a cent.

---

## Contributing

1. For a new agent, add a folder under `src/frameworks/langgraph_agents/`. Use `make_llm` and `run_tool_loop` from `src/common/claude.py` so its cost is tracked.
2. Add its evaluation cases to `src/common/evaluation/scenarios/` as JSONL.
3. Add tests under `tests/`, and run `pytest -q --ignore=tests/fine_tuning`.
4. Update this README and `ui/src/data/catalog.js`, then open a pull request.
