// Curriculum derived from BuildingAgents/guide.md.
// Each chapter is a learning unit with a goal, key files to read, a short
// exercise summary, and a completion checkpoint.
//
// `book` lists the matching chapters of "Building Applications with AI Agents".
// Its numbering differs from the numbering here. Titles come from public listings.
// Agent Studio (lab/) shows this list too.

export const curriculum = [
  {
    id: "ch1",
    title: "Chapter 1 — Tool use",
    time: "1-2 hours",
    goal: "Understand how a model chooses a typed function, how arguments are extracted, how the function runs, and how the result is returned to the model.",
    book: [
      { chapter: 4, title: "Tool Use", focus: "local tools" },
    ],
    read: [
      "src/frameworks/langchain/calculator_tool_use.py",
      "src/frameworks/autogen_agents/calculator_tool_use.py",
    ],
    exercise:
      "Add a divide tool to the LangChain calculator, wire it into the tool list and name-to-tool mapping, then try a divide-by-zero request and decide how the error should surface to the user.",
    checkpoint:
      "You can explain why the LLM should not calculate arithmetic itself when a calculator tool is available.",
  },
  {
    id: "ch2",
    title: "Chapter 2 — State and LangGraph workflows",
    time: "2-3 hours",
    goal: "Replace an implicit while loop with explicit state, nodes, and transitions.",
    book: [
      { chapter: 5, title: "Orchestration", focus: "ReAct agents, tool execution, and graphs" },
    ],
    read: ["src/frameworks/langgraph_agents/langgraph_tool.py"],
    exercise:
      "Sketch the agent -> action -> agent loop, then extend it with a validate node that rejects tool calls exceeding an application limit. Define the new state fields, validator input/output, and user-facing failure message.",
    checkpoint:
      "You can describe every graph transition and termination condition without guessing from a model's output.",
  },
  {
    id: "ch3",
    title: "Chapter 3 — Memory",
    time: "2 hours",
    goal: "Separate conversation memory from knowledge retrieval and avoid storing information without a purpose.",
    book: [
      { chapter: 6, title: "Knowledge and Memory", focus: "conversation memory and stored knowledge" },
    ],
    read: [
      "src/frameworks/langgraph_agents/short_term_memory.py",
      "src/frameworks/langgraph_agents/semantic_memory_langgraph.py",
      "src/common/evaluation/memory_evaluation.py",
    ],
    exercise:
      "Write a memory policy for a support agent: what's visible per-request, what persists across a conversation, what's searchable long-term, what's never stored, and the deletion/expiration rule for each category.",
    checkpoint:
      "You can explain the difference between 'the model forgot' and 'the application did not preserve or retrieve the required state.'",
  },
  {
    id: "ch4",
    title: "Chapter 4 — Tool and skill selection",
    time: "2-3 hours",
    goal: "Use retrieval or hierarchy to reduce the number of tools exposed to the model at one time.",
    book: [
      { chapter: 5, title: "Orchestration", focus: "standard, semantic, and hierarchical tool selection" },
    ],
    read: [
      "src/frameworks/langchain/semantic_skill_selection.py",
      "src/frameworks/langchain/langchain_embedding_skill_selection.py",
      "src/frameworks/langchain/hierarchical_skill_selection.py",
    ],
    exercise:
      "Invent ten support tools grouped under account, orders, billing, and technical support. Write a classifier/retrieval rule per group, then trace five sample requests through expected group, tool, arguments, and a safe fallback.",
    checkpoint:
      "You can compare native, semantic, and hierarchical tool selection and explain the control/flexibility tradeoff of each.",
  },
  {
    id: "ch5",
    title: "Chapter 5 — Reflection and iterative improvement",
    time: "2 hours",
    goal: "Understand agent patterns where a model creates a candidate, critiques it, and revises it.",
    book: [
      { chapter: 7, title: "Learning in Agentic Systems", focus: "Reflexion and experiential learning" },
      { chapter: 5, title: "Orchestration", focus: "reflection agents" },
    ],
    read: [
      "src/frameworks/langgraph_agents/reflexion.py",
      "src/frameworks/langgraph_agents/experiential_learning.py",
    ],
    exercise:
      "Design a two-round agent (draft -> check -> revise once -> finish) with a structured rubric, and decide which checks are deterministic versus model- or human-judged.",
    checkpoint:
      "You can distinguish a retry (same operation repeated) from reflection (explicit feedback loop) from experiential learning (retained outcomes changing future behavior), and you always bound iterations, tokens, time, and side effects.",
  },
  {
    id: "ch6",
    title: "Chapter 6 — A domain agent",
    time: "3-4 hours",
    goal: "Build a reliable application, not only a chat demo.",
    book: [
      { chapter: 2, title: "Designing Agent Systems", focus: "core components and design trade-offs" },
      { chapter: 13, title: "Human-Agent Collaboration", focus: "how much an agent should do on its own" },
    ],
    read: [
      "src/frameworks/langgraph_agents/ecommerce_customer_support/customer_support_agent.py",
      "src/frameworks/langgraph_agents/financial_services/financial_services_agent.py",
      "src/frameworks/langgraph_agents/healthcare/healthcare_patient_intake_agent.py",
      "src/frameworks/langgraph_agents/it_helpdesk/it_helpdesk_agent.py",
      "src/frameworks/langgraph_agents/legal/legal_document_review_agent.py",
    ],
    exercise:
      "Choose one domain and write an agent contract (input, allowed actions, forbidden actions, success criteria, escalation conditions) before changing any code. Then add one safe tool returning simulated data, tested first.",
    checkpoint:
      "For each domain you review, you can list the user goal, tools, state fields, business policies, irreversible actions, required approvals, and success criteria.",
  },
  {
    id: "ch7",
    title: "Chapter 7 — Multi-agent systems",
    time: "3-4 hours",
    goal: "Learn when specialization helps and how to route and coordinate work.",
    book: [
      { chapter: 8, title: "From One Agent to Many", focus: "when to use several agents, and how they coordinate" },
    ],
    read: [
      "src/frameworks/langgraph_agents/supply_chain/supply_chain_logistics_multi_agent.py",
      "src/frameworks/langgraph_agents/supply_chain/redis_streams_multi_agent_supply_chain.py",
      "src/frameworks/langgraph_agents/supply_chain/ray_supply_chain_multi_agent.py",
      "src/frameworks/langgraph_agents/supply_chain/temporal_supply_chain_multi_agent.py",
    ],
    exercise:
      "Draw a responsibility matrix (owns / may call / may not do) for supervisor, inventory, transportation, and supplier specialists. Identify ambiguous requests, cross-specialist operations, and a failure that should escalate instead of reroute forever.",
    checkpoint:
      "You can justify when multiple agents are worth the added coordination cost versus a single well-typed graph.",
  },
  {
    id: "ch8",
    title: "Chapter 8 — MCP and A2A",
    time: "2-3 hours",
    goal: "Separate an agent's orchestration from capabilities supplied by another process or agent.",
    book: [
      { chapter: 4, title: "Tool Use", focus: "Model Context Protocol" },
    ],
    read: [
      "src/common/mcp/MCP_math_server.py",
      "src/common/mcp/MCP_weather_server.py",
      "src/frameworks/langgraph_agents/langgraph_mcp_client.py",
      "src/frameworks/autogen_agents/autogen_mcp_client.py",
      "src/common/a2a/agent_server.py",
      "src/common/a2a/agent_client.py",
    ],
    exercise:
      "Treat one MCP server as a small product: document its input/output/error schemas, add client-side timeout behavior, write a test for malformed input, and record which operations are read-only versus side-effecting.",
    checkpoint:
      "You can distinguish an MCP-style capability connection from an A2A-style peer connection, and you know neither replaces authn/authz, timeouts, or auditing.",
  },
  {
    id: "ch9",
    title: "Chapter 9 — Evaluation",
    time: "3-4 hours",
    goal: "Turn an agent from 'looks good' into something measurable.",
    book: [
      { chapter: 9, title: "Validation and Measurement", focus: "how to test and score agents" },
    ],
    read: [
      "src/common/evaluation/metrics.py",
      "src/common/evaluation/ai_judge.py",
      "src/common/evaluation/batch_evaluation.py",
    ],
    exercise:
      "Select five test cases for one agent (happy path, missing information, invalid arguments, ambiguous intent, policy-sensitive action), and define expected tools/outcomes before running the agent.",
    checkpoint:
      "You can name the four evaluation layers (tool, trajectory, outcome, quality) and know to prefer deterministic assertions before model-based judges.",
    runCommand: "pytest -q tests/evaluation",
  },
  {
    id: "ch10",
    title: "Chapter 10 — Observability and debugging",
    time: "2-3 hours",
    goal: "Diagnose agent behavior using evidence instead of prompt guesses.",
    book: [
      { chapter: 10, title: "Monitoring in Production", focus: "metrics, logs, and traces" },
    ],
    read: [
      "src/common/observability/loki_logger.py",
      "src/common/observability/instrument_tempo.py",
      "src/common/observability/docker-compose.yaml",
      "tests/observability/",
    ],
    exercise:
      "Build a timeline for one multi-step request (request accepted -> routing -> tool call -> result), including one simulated tool timeout. Decide whether/how many times to retry, what to preserve, and the final user-visible error.",
    checkpoint:
      "When an agent is wrong, you check the request/state, the model's tool calls, argument validation, tool output, post-tool state, and routing/termination — in that order — before touching the prompt.",
  },
  {
    id: "ch11",
    title: "Chapter 11 — Fine-tuning",
    time: "3-5 hours",
    goal: "Understand fine-tuning as a measurable behavior change, not the default answer to every agent problem.",
    book: [
      { chapter: 7, title: "Learning in Agentic Systems", focus: "fine-tuning" },
    ],
    read: [
      "src/fine_tuning/supervised_fine_tuning.py",
      "src/fine_tuning/direct_preference_optimization.py",
      "src/fine_tuning/reinforcement_learning_with_verifiable_rewards.py",
      "src/fine_tuning/training_data/",
    ],
    exercise:
      "Freeze an evaluation set, record baseline metrics/cost, build non-overlapping train/val/test splits, train or simulate the tuning, re-run the same evaluation, and check for regressions outside the target task.",
    checkpoint:
      "You can decide whether to fine-tune (stable behavior, many high-quality examples, unreliable at runtime) versus improving prompts/tools/retrieval instead.",
  },
  {
    id: "capstone",
    title: "Capstone project",
    time: "open-ended",
    goal: "Build a small operations assistant that ties every chapter together end to end.",
    book: [
      { chapter: 11, title: "Improvement Loops", focus: "feedback and experiments" },
      { chapter: 12, title: "Protecting Agentic Systems", focus: "keeping the agent safe" },
      { chapter: 13, title: "Human-Agent Collaboration", focus: "approvals" },
    ],
    read: [],
    exercise:
      "Accept a typed request, retrieve the relevant record, select one specialist/tool category, validate proposed side effects, request approval for sensitive changes, execute approved actions, record state, return a structured result, and emit logs/traces — backed by a deterministic evaluation suite. Keep the tool count small: two read-only tools, one reversible write tool, one escalation tool.",
    checkpoint:
      "Correct tool selection on normal requests, invalid arguments never reach the write tool, missing information leads to clarification, duplicate requests don't duplicate side effects, sensitive actions require approval, tool timeouts have bounded retries, and ten scenario tests pass.",
  },
];
