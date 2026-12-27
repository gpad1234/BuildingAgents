# Learning Guide: Building Applications with AI Agents

## Purpose

This repository is a hands-on companion for learning how to design, build,
evaluate, and operate AI-agent applications. It is best understood as a
laboratory rather than as one deployable application: individual scripts
demonstrate a particular idea using LangChain, LangGraph, AutoGen, OpenAI
APIs, MCP, A2A, evaluation, observability, and fine-tuning.

This guide provides a recommended learning order. Start at the beginning even
if you already know Python, because the important skill is not only calling an
LLM. It is designing a controlled loop around a probabilistic component.

## Learning outcomes

After completing this guide, you should be able to:

1. Explain the difference between an LLM call and an agent.
2. Define typed tools and connect their schemas to an LLM.
3. Trace an agent from a user request through tool calls and final output.
4. Model an agent as explicit state and transitions.
5. Add short-term and long-term memory deliberately.
6. Select tools or specialists when a model has many capabilities.
7. Build multi-agent systems with clear ownership and routing.
8. Connect agents to external capabilities through MCP and A2A.
9. Evaluate behavior instead of relying on a few impressive demos.
10. Add traces, logs, and error analysis.
11. Decide when fine-tuning helps and when better prompts, tools, or
    evaluation are more appropriate.

## The core mental model

An agent application is a loop:

```text
goal
  -> reason about the current state
  -> choose a tool or the next agent
  -> execute deterministic application code
  -> observe the result
  -> update state
  -> repeat or return an answer
```

The language model is usually the probabilistic part. Tool implementations,
state reducers, routing rules, schemas, permissions, and evaluations are the
engineering that make the model useful and controllable.

Do not think of an agent as a model that "knows how to do everything." Think
of it as a decision-maker operating within a deliberately constrained
environment.

## Repository map

### Shared capabilities

- [`src/common/evaluation/`](src/common/evaluation/) — metrics, model-based
  judging, scenario datasets, memory checks, and batch evaluation.
- [`src/common/observability/`](src/common/observability/) — Loki logging,
  OpenTelemetry/Tempo instrumentation, and local infrastructure.
- [`src/common/mcp/`](src/common/mcp/) — small MCP-style math and weather
  servers.
- [`src/common/a2a/`](src/common/a2a/) — agent-to-agent server and client
  examples.
- [`src/common/graph_rag.py`](src/common/graph_rag.py) — a graph-retrieval
  example.

### Framework examples

- [`src/frameworks/langchain/`](src/frameworks/langchain/) — direct tool use
  and tool/skill selection patterns.
- [`src/frameworks/langgraph_agents/`](src/frameworks/langgraph_agents/) —
  graph-based stateful agents, memory, reflection, and domain workflows.
- [`src/frameworks/autogen_agents/`](src/frameworks/autogen_agents/) —
  conversational agents and tool execution.
- [`src/frameworks/open_ai/`](src/frameworks/open_ai/) — direct OpenAI
  examples, including realtime voice and automated system design.

### Learning domains

The LangGraph domain examples apply the same architecture to different
problems:

- customer support;
- financial services;
- healthcare intake;
- IT help desk;
- legal review;
- security operations;
- supply-chain logistics.

Use one domain deeply before comparing all of them. The workflows differ more
in business rules and tools than in their underlying agent mechanics.

### Quality material

- [`tests/`](tests/) — focused examples of evaluation and observability
  behavior.
- [`src/fine_tuning/`](src/fine_tuning/) — supervised fine-tuning, direct
  preference optimization, and reinforcement learning examples.

## Prerequisites

You should be comfortable with:

- Python functions, classes, decorators, and type hints;
- virtual environments and environment variables;
- JSON and basic HTTP concepts;
- async ideas, although most introductory examples are synchronous.

Useful knowledge before reaching the advanced chapters:

- semantic search and embeddings;
- graph terminology such as node, edge, and state;
- pytest and structured logs;
- basic OpenTelemetry concepts.

## Environment setup

From the repository root, with Python 3.12:

```bash
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

If you use Conda:

```bash
conda env create -f environment.yml
conda activate building-agents
```

These packages cover the Claude business agents, the AI judge, and the tests.
Some other examples import additional packages or connect to external
services. Install those only when beginning the corresponding lesson rather
than treating all examples as one dependency set.

### API credentials

The business agents and the AI judge use Claude, so set an Anthropic API key:

```bash
export ANTHROPIC_API_KEY="..."
```

Keep secrets in your shell environment or an untracked local secret file.
Never commit API keys. Many of the smaller framework examples are still
written for OpenAI and have not been moved to Claude yet; the
[README](README.md#what-works-today) lists what works today. Other examples may
require credentials for systems such as Slack, Zapier, Redis, or external data
providers; read the selected file before running it.

### Tokens and cost

Every agent run calls a paid API and ends with an estimate of its tokens and
cost. The default model, Claude Haiku, costs a fraction of a cent per run. To
see your totals:

```bash
python -m src.common.claude
```

### Verify the checkout

Run a small collection of offline tests:

```bash
pytest -q \
  tests/evaluation/test_memory_evaluation.py \
  tests/observability/test_loki_logger.py
```

## Important repository conventions

When reading a script, identify these elements in order:

1. **Goal** — What user task is being automated?
2. **Tools** — Which actions can application code perform?
3. **State** — What information survives between nodes or turns?
4. **Model** — Which model makes decisions?
5. **Control flow** — Is the flow linear, conditional, or recursive?
6. **Observations** — How are tool results returned to the model?
7. **Termination** — What condition stops the loop?
8. **Evaluation** — How is correct behavior measured?

Also separate these modes:

- **Reasoning output:** a model's proposed decision.
- **Tool call:** structured intent to perform an action.
- **Tool execution:** deterministic application code.
- **State update:** recorded information for the next step.
- **Final response:** user-facing communication.

## Recommended curriculum

Complete the chapters in order. Estimated time assumes active code reading and
small exercises, not only passive reading.

| Chapter | Time | Focus |
| --- | ---: | --- |
| 1. Tool use | 1-2 hours | Turn Python functions into LLM-callable tools |
| 2. Graph workflows | 2-3 hours | Make state and control flow explicit |
| 3. Memory | 2 hours | Distinguish conversation state from semantic memory |
| 4. Skill selection | 2-3 hours | Work with larger tool sets |
| 5. Reflection | 2 hours | Generate, critique, and revise |
| 6. Domain agents | 3-4 hours | Build one complete business workflow |
| 7. Multi-agent systems | 3-4 hours | Route work to specialized agents |
| 8. Protocols and interoperability | 2-3 hours | Use MCP and A2A boundaries |
| 9. Evaluation | 3-4 hours | Measure tool and task behavior |
| 10. Observability | 2-3 hours | Debug with traces and logs |
| 11. Fine-tuning | 3-5 hours | Learn the data and training lifecycle |

---

## Chapter 1: Tool use

### Goal

Understand how a model chooses a typed function, how arguments are extracted,
how the function runs, and how the result is returned to the model.

### Read

Start with:

- [`src/frameworks/langchain/calculator_tool_use.py`](src/frameworks/langchain/calculator_tool_use.py)
- [`src/frameworks/autogen_agents/calculator_tool_use.py`](src/frameworks/autogen_agents/calculator_tool_use.py)

In the LangChain example, find:

- `@tool`;
- the list named `tools`;
- `bind_tools`;
- `ai_msg.tool_calls`;
- the tool-result message;
- the second model call.

In the AutoGen example, notice that:

- one agent reasons about tool use;
- the other component executes the registered function;
- termination is controlled separately from reasoning.

### Walkthrough

For the request:

```text
What is 393 * 12.25? Also, what is 11 + 49?
```

Trace this sequence:

```text
human message
-> model selects multiply with structured arguments
-> Python calculates 4814.25
-> model receives that result
-> model selects add with structured arguments
-> Python calculates 60
-> model receives all results
-> model answers the original request
```

### Exercise 1

Add a `divide` tool to the LangChain calculator:

```python
@tool
def divide(x: float, y: float) -> float:
    """Divide x by y."""
    if y == 0:
        raise ValueError("y cannot be zero")
    return x / y
```

Then:

1. Add it to the tool list.
2. Add it to the name-to-tool mapping.
3. Ask a question that requires both division and addition.
4. Ask a divide-by-zero question and observe the behavior.
5. Decide where the error should be converted into a useful agent response.

### Completion checkpoint

You should be able to explain why the LLM should not calculate the arithmetic
itself when a calculator tool is available.

---

## Chapter 2: State and LangGraph workflows

### Goal

Replace an implicit `while` loop with explicit state, nodes, and transitions.

### Read

- [`src/frameworks/langgraph_agents/langgraph_tool.py`](src/frameworks/langgraph_agents/langgraph_tool.py)

Identify:

- `AgentState`;
- `call_model`;
- `should_continue`;
- `call_tools`;
- `START` or entry-point configuration;
- conditional edges;
- `END`.

Then compare it with the direct LangChain calculator loop. The same behavior is
expressed differently: LangGraph makes orchestration a first-class object.

### State design rule

State should contain what the next node needs, but not arbitrary global data.
Ask these questions:

- Which values are immutable facts?
- Which values accumulate?
- Which values should be replaced?
- Which values must be persisted across process restarts?
- Which values are sensitive and must be redacted or omitted?

### Exercise 2

Draw the graph on paper:

```text
agent
  |-- tool_calls exist --> action --> agent
  \-- no tool_calls ----> END
```

Modify the graph conceptually to include:

```text
agent -> validate -> action -> agent
```

`validate` should reject tool calls that exceed an application limit. Write
down:

- the new state fields;
- the validator input and output;
- the routing condition;
- what the user sees when validation fails.

### Completion checkpoint

You can describe every graph transition and termination condition without
guessing from a model's output.

---

## Chapter 3: Memory

### Goal

Separate conversation memory from knowledge retrieval and avoid storing
information without a purpose.

### Read

- [`src/frameworks/langgraph_agents/short_term_memory.py`](src/frameworks/langgraph_agents/short_term_memory.py)
- [`src/frameworks/langgraph_agents/semantic_memory_langgraph.py`](src/frameworks/langgraph_agents/semantic_memory_langgraph.py)
- [`src/common/evaluation/memory_evaluation.py`](src/common/evaluation/memory_evaluation.py)

### Three different concepts

| Concept | Example | Main question |
| --- | --- | --- |
| Context | Messages in the current request | What can the model see now? |
| Short-term memory | Checkpointed state for a thread | What should survive into the next turn? |
| Long-term semantic memory | Embedded notes or documents | What can be retrieved when relevant? |

The `short_term_memory.py` example shows why a stateless graph can forget a
user's name and why a checkpointer changes that behavior.

The semantic-memory example introduces embedding and retrieval. The final
retrieved documents are not automatically useful merely because they were
found: the application must decide how and where to insert them.

### Exercise 3

Make a memory policy for a support agent:

1. List data that should be available during one request.
2. List data that should persist across a conversation.
3. List data that should be searchable long term.
4. List data that should never be stored.
5. Define an expiration or deletion rule for each stored category.

### Completion checkpoint

You can explain the difference between "the model forgot" and "the application
did not preserve or retrieve the required state."

---

## Chapter 4: Tool and skill selection

### Goal

Use retrieval or hierarchy to reduce the number of tools exposed to the model
at one time.

### Read

- [`src/frameworks/langchain/semantic_skill_selection.py`](src/frameworks/langchain/semantic_skill_selection.py)
- [`src/frameworks/langchain/langchain_embedding_skill_selection.py`](src/frameworks/langchain/langchain_embedding_skill_selection.py)
- [`src/frameworks/langchain/hierarchical_skill_selection.py`](src/frameworks/langchain/hierarchical_skill_selection.py)

These files are concept demonstrations, so study them after completing the
basic calculator loop. Some contain placeholder integrations or dependencies
not included in the minimal requirements.

Compare:

1. **Native tool selection:** bind all tools and let the model choose.
2. **Semantic selection:** retrieve relevant tool descriptions first.
3. **Hierarchical selection:** choose a category, then a specific capability.

### Design tradeoff

More tools give a model more flexibility but weaken selection reliability and
increase prompt size. Fewer tools improve control but require better routing
and coverage. Evaluation should measure the chosen strategy.

### Exercise 4

Invent ten support tools. Group them under:

- account;
- orders;
- billing;
- technical support.

Write one classifier or retrieval rule for each group. For five example user
requests, record:

- expected group;
- expected tool;
- required arguments;
- a safe fallback.

---

## Chapter 5: Reflection and iterative improvement

### Goal

Understand agent patterns in which a model creates a candidate, critiques it,
and revises it.

### Read

- [`src/frameworks/langgraph_agents/reflexion.py`](src/frameworks/langgraph_agents/reflexion.py)
- [`src/frameworks/langgraph_agents/experiential_learning.py`](src/frameworks/langgraph_agents/experiential_learning.py)

Distinguish reflection from retries:

- A **retry** repeats the same operation after a failure.
- **Reflection** introduces explicit feedback about the previous candidate.
- **Experiential learning** changes future behavior based on retained outcomes.

Always limit iterations, token usage, elapsed time, and external side effects.

### Exercise 5

Design a two-round agent:

```text
produce draft -> check requirements -> revise once -> finish
```

Add a structured rubric:

- Did it use the required facts?
- Did it call required tools?
- Did it avoid unsupported claims?
- Did it satisfy the requested output format?

Decide which checks are deterministic and which need a model or a human.

---

## Chapter 6: A domain agent

### Goal

Build a reliable application, not only a chat demo.

### Recommended path

Begin with:

- [`src/frameworks/langgraph_agents/ecommerce_customer_support/customer_support_agent.py`](src/frameworks/langgraph_agents/ecommerce_customer_support/customer_support_agent.py)
- its corresponding dataset under
  [`src/common/evaluation/scenarios/`](src/common/evaluation/scenarios/).

Then compare with one more domain:

- [`src/frameworks/langgraph_agents/financial_services/financial_services_agent.py`](src/frameworks/langgraph_agents/financial_services/financial_services_agent.py)
- [`src/frameworks/langgraph_agents/healthcare/healthcare_patient_intake_agent.py`](src/frameworks/langgraph_agents/healthcare/healthcare_patient_intake_agent.py)
- [`src/frameworks/langgraph_agents/it_helpdesk/it_helpdesk_agent.py`](src/frameworks/langgraph_agents/it_helpdesk/it_helpdesk_agent.py)
- [`src/frameworks/langgraph_agents/legal/legal_document_review_agent.py`](src/frameworks/langgraph_agents/legal/legal_document_review_agent.py)

For each domain, list:

1. user goal;
2. relevant tools;
3. state fields;
4. business policies;
5. irreversible actions;
6. required human approvals;
7. success criteria.

### Exercise 6

Choose one domain and write an agent contract before changing code:

```text
Input:
  - user request
  - known business record

Allowed actions:
  - ...

Forbidden actions:
  - ...

Success:
  - ...

Escalation conditions:
  - ...
```

Then add one safe tool that returns simulated data. Use a test first to verify
its argument validation and expected output.

---

## Chapter 7: Multi-agent systems

### Goal

Learn when specialization helps and how to route and coordinate work.

### Read

Start with one supervisor-and-specialist implementation:

- [`src/frameworks/langgraph_agents/supply_chain/supply_chain_logistics_multi_agent.py`](src/frameworks/langgraph_agents/supply_chain/supply_chain_logistics_multi_agent.py)

The same directory also contains examples using other coordination
mechanisms:

- Redis Streams;
- Ray;
- Temporal.

Do not begin with the infrastructure-specific versions. First understand:

- supervisor responsibility;
- specialist responsibility;
- the shared state;
- the routing result;
- how tool results return;
- the end condition.

### When to use multiple agents

Use multiple agents when there is a real boundary:

- different tool permissions;
- different domain instructions;
- independent work that can run in parallel;
- a supervisor that selects among well-defined specialists;
- separate ownership or deployment requirements.

Do not add multiple agents only to make an architecture diagram more
impressive. A well-typed single graph is often easier to test and operate.

### Exercise 7

Draw a responsibility matrix for the supply-chain example:

| Role | Owns | May call | May not do |
| --- | --- | --- | --- |
| Supervisor | ... | ... | ... |
| Inventory specialist | ... | ... | ... |
| Transportation specialist | ... | ... | ... |
| Supplier specialist | ... | ... | ... |

Then identify:

- ambiguous requests that need clarification;
- operations that require more than one specialist;
- a failure that should escalate rather than reroute forever.

---

## Chapter 8: MCP and A2A

### Goal

Separate an agent's orchestration from capabilities supplied by another
process or agent.

### Read

- [`src/common/mcp/MCP_math_server.py`](src/common/mcp/MCP_math_server.py)
- [`src/common/mcp/MCP_weather_server.py`](src/common/mcp/MCP_weather_server.py)
- [`src/frameworks/langgraph_agents/langgraph_mcp_client.py`](src/frameworks/langgraph_agents/langgraph_mcp_client.py)
- [`src/frameworks/autogen_agents/autogen_mcp_client.py`](src/frameworks/autogen_agents/autogen_mcp_client.py)
- [`src/common/a2a/agent_server.py`](src/common/a2a/agent_server.py)
- [`src/common/a2a/agent_client.py`](src/common/a2a/agent_client.py)

### Protocol distinction

An MCP-style connection exposes capabilities such as tools or resources.
An A2A-style connection lets one agent communicate with another agent as a
peer. Neither replaces the need for authentication, authorization, timeouts,
schemas, and auditing.

### Exercise 8

Treat one MCP server as a small product:

1. Document its input schema.
2. Document its output and error schemas.
3. Add timeout behavior to the client design.
4. Add a test for malformed input.
5. Record which operations are read-only and which have side effects.

---

## Chapter 9: Evaluation

### Goal

Turn an agent from "looks good" into something measurable.

### Read

- [`src/common/evaluation/README_Evaluations.md`](src/common/evaluation/README_Evaluations.md)
- [`src/common/evaluation/metrics.py`](src/common/evaluation/metrics.py)
- [`src/common/evaluation/ai_judge.py`](src/common/evaluation/ai_judge.py)
- [`src/common/evaluation/batch_evaluation.py`](src/common/evaluation/batch_evaluation.py)
- the JSONL files under
  [`src/common/evaluation/scenarios/`](src/common/evaluation/scenarios/).

### Four evaluation layers

1. **Tool tests:** validate names, schemas, arguments, permissions, and
   side effects.
2. **Trajectory tests:** validate the sequence of decisions and tool calls.
3. **Outcome tests:** validate the task result.
4. **Quality tests:** evaluate response clarity, grounding, tone, and policy.

Use deterministic assertions before model-based judges. A model judge is useful
for semantic properties, but it can introduce its own errors and costs.

### Metric examples

- tool recall;
- tool precision;
- parameter accuracy;
- required phrase recall;
- task success;
- latency;
- token cost;
- retry count;
- escalation rate.

### Exercise 9

Select five cases for one agent:

| Case | Purpose |
| --- | --- |
| happy path | expected ordinary behavior |
| missing information | clarification or safe fallback |
| invalid arguments | deterministic rejection |
| ambiguous intent | correct routing or clarification |
| policy-sensitive action | approval or escalation |

Define expected tools and outcomes before running the agent. If the same model
is used to produce and judge the result, mention that shared limitation in the
evaluation report.

### Run tests

```bash
pytest -q tests/evaluation
```

Consult the evaluation README for dataset-specific commands. Some paths in
that document reflect earlier repository layouts, so confirm the agent and
dataset path before execution.

---

## Chapter 10: Observability and debugging

### Goal

Diagnose agent behavior using evidence instead of prompt guesses.

### Read

- [`src/common/observability/loki_logger.py`](src/common/observability/loki_logger.py)
- [`src/common/observability/instrument_tempo.py`](src/common/observability/instrument_tempo.py)
- [`src/common/observability/docker-compose.yaml`](src/common/observability/docker-compose.yaml)
- [`tests/observability/`](tests/observability/)

Capture:

- request or trace identifier;
- selected agent and tool;
- validated tool arguments with secrets redacted;
- tool status and duration;
- model and token usage where available;
- retries;
- final task status.

Do not log secrets, raw credentials, or sensitive user data without a defined
redaction and retention policy.

### Debugging order

When an agent is wrong:

1. Confirm the user request and application state.
2. Inspect the model's tool calls.
3. Inspect tool argument validation.
4. Inspect actual tool output.
5. Inspect state after the tool result.
6. Inspect routing and termination.
7. Only then adjust the prompt.

### Exercise 10

For one multi-step request, create a timeline:

```text
12:00:00 request accepted
12:00:01 supervisor selected inventory
12:00:02 tool call validated
12:00:03 tool completed
12:00:04 result summarized
```

Include one simulated tool timeout and decide:

- whether to retry;
- how many times;
- what information to preserve;
- what the final user-visible error should say.

---

## Chapter 11: Fine-tuning

### Goal

Understand fine-tuning as a measurable behavior change, not as the default
answer to every agent problem.

### Read

- [`src/fine_tuning/supervised_fine_tuning.py`](src/fine_tuning/supervised_fine_tuning.py)
- [`src/fine_tuning/direct_preference_optimization.py`](src/fine_tuning/direct_preference_optimization.py)
- [`src/fine_tuning/reinforcement_learning_with_verifiable_rewards.py`](src/fine_tuning/reinforcement_learning_with_verifiable_rewards.py)
- training data under
  [`src/fine_tuning/training_data/`](src/fine_tuning/training_data/).

### Decide whether to tune

Prefer prompt, tool, retrieval, or workflow improvements when:

- requirements are changing quickly;
- examples are scarce;
- the model needs current external information;
- deterministic validation is missing;
- a small workflow change solves the issue.

Consider fine-tuning when:

- the desired behavior is stable;
- many high-quality examples are available;
- the required skill is not reliably induced at runtime;
- evaluation proves a baseline and improvement;
- ongoing model/version management is acceptable.

### Exercise 11

Compare a baseline with one proposed training task:

1. Freeze an evaluation set.
2. Record baseline metrics and cost.
3. Build training, validation, and test splits without overlap.
4. Train or simulate the tuning process.
5. Re-run the same evaluation.
6. Check whether behavior outside the target task regressed.
7. Document whether the improvement justifies added operational complexity.

## Capstone project

Build a small operations assistant that:

1. accepts a typed request;
2. retrieves the relevant customer or system record;
3. selects one specialist or tool category;
4. validates proposed side effects;
5. requests approval for sensitive changes;
6. executes approved actions;
7. records conversation state;
8. returns a structured result;
9. emits logs and traces;
10. has a deterministic evaluation suite.

### Suggested capstone scope

Choose one of:

- ecommerce order support;
- IT access request;
- shipment-status assistant;
- document intake assistant.

Keep the number of tools small:

- two read-only tools;
- one reversible write tool;
- one escalation tool.

### Acceptance criteria

- Correct tool selected for normal requests.
- Invalid arguments never reach the write tool.
- Missing information leads to clarification.
- Duplicate requests do not cause duplicate side effects.
- Sensitive actions require explicit approval.
- Tool timeouts have bounded retries.
- Ten scenario tests pass.
- Logs permit reconstruction of one request.
- The final report includes latency, cost, and task metrics.

## Common pitfalls

### Treating a prompt as security

Prompts are instructions, not an authorization boundary. Enforce permissions
and argument constraints in application code.

### Exposing every tool

Large tool sets increase ambiguity. Select tools by category, permissions, or
task context.

### Storing all conversation data

Store information because the next workflow requires it. Define purpose,
retention, and deletion.

### Confusing retries with recovery

Do not retry an irreversible action without idempotency protection. A timeout
does not necessarily mean the action did not complete.

### Judging only final text

An agent can produce a good sentence after a bad tool call, policy violation,
or unnecessary side effect.

### Changing prompts before collecting traces

Inspect state, tool arguments, and results first. Prompt changes can hide
orchestration defects temporarily.

### Assuming every script is immediately runnable

This repository mixes focused runnable examples with integration sketches and
chapter concepts. Treat missing optional dependencies or placeholders as
signals to read the file's integration requirements, not as permission to
install every package indiscriminately.

## Suggested study schedule

### Week 1: Foundations

- Read and run the calculator example.
- Re-implement the agent loop manually.
- Move the loop into LangGraph.
- Add tests for calculator tool validation.

### Week 2: State and memory

- Compare stateless and checkpointed graphs.
- Add short-term memory with a thread identifier.
- Build a retrieval example from local text.
- Write a memory-retention policy.

### Week 3: Domain workflow

- Select ecommerce, IT, or supply chain.
- Model state and tool contracts.
- Add a reversible side effect.
- Build five deterministic evaluation cases.

### Week 4: Production concerns

- Add tracing and structured logs.
- Add protocol boundaries or a service stub.
- Add redaction, timeouts, and idempotency.
- Measure task success, latency, and cost.

## Progress checklist

Use this as the working plan:

- [ ] Environment created with Python 3.12.
- [ ] Anthropic API key configured without committing it.
- [ ] Calculator tool loop traced end to end.
- [ ] One custom tool added and validated.
- [ ] LangGraph state and routing understood.
- [ ] Conversation memory and semantic memory compared.
- [ ] Tool selection strategy evaluated.
- [ ] Reflection loop bounded and tested.
- [ ] One domain agent analyzed.
- [ ] Multi-agent responsibility boundaries documented.
- [ ] MCP or A2A example traced.
- [ ] Five evaluation scenarios completed.
- [ ] Logs and traces added to one workflow.
- [ ] Fine-tuning decision documented.
- [ ] Capstone project completed.

## Questions to keep beside each example

1. What is allowed to vary?
2. What must remain deterministic?
3. What can fail?
4. What is the safe fallback?
5. Which action is irreversible?
6. What state is retained, and for how long?
7. How will we know it worked?
8. How will we know it worked for the wrong reason?
9. What should be logged without leaking sensitive data?
10. What is simpler than adding another agent?
