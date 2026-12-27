export default function Home({ onNavigate }) {
  return (
    <div className="page">
      <header className="page-header">
        <h1>Building Applications with AI Agents</h1>
        <p className="page-subtitle">
          A hands-on companion for designing, building, evaluating, and operating AI-agent
          applications — the lab, not a single deployable app.
        </p>
      </header>

      <section className="card">
        <h2>The core mental model</h2>
        <pre className="loop-diagram">{`goal
  -> reason about the current state
  -> choose a tool or the next agent
  -> execute deterministic application code
  -> observe the result
  -> update state
  -> repeat or return an answer`}</pre>
        <p>
          The language model is usually the probabilistic part. Tool implementations, state
          reducers, routing rules, schemas, permissions, and evaluations are the engineering
          that make the model useful and controllable. Think of an agent as a decision-maker
          operating within a deliberately constrained environment — not a model that
          &ldquo;knows how to do everything.&rdquo;
        </p>
      </section>

      <section className="card">
        <h2>What you'll be able to do</h2>
        <ol className="outcomes-list">
          <li>Explain the difference between an LLM call and an agent.</li>
          <li>Define typed tools and connect their schemas to an LLM.</li>
          <li>Trace an agent from a user request through tool calls to final output.</li>
          <li>Model an agent as explicit state and transitions.</li>
          <li>Add short-term and long-term memory deliberately.</li>
          <li>Select tools or specialists when a model has many capabilities.</li>
          <li>Build multi-agent systems with clear ownership and routing.</li>
          <li>Connect agents to external capabilities through MCP and A2A.</li>
          <li>Evaluate behavior instead of relying on a few impressive demos.</li>
          <li>Add traces, logs, and error analysis.</li>
          <li>Decide when fine-tuning helps and when it doesn't.</li>
        </ol>
      </section>

      <section className="card-grid">
        <button className="action-card" onClick={() => onNavigate("path")} type="button">
          <div className="action-card-title">🧭 Start the Learning Path</div>
          <div className="action-card-body">
            Follow the 11-chapter curriculum in order, track your progress, and jump straight
            to the files each chapter asks you to read.
          </div>
        </button>
        <button className="action-card" onClick={() => onNavigate("features")} type="button">
          <div className="action-card-title">🧩 Explore Features</div>
          <div className="action-card-body">
            Browse every runnable scenario — shared capabilities, framework fundamentals,
            domain agents, and fine-tuning — with ready-to-copy run commands.
          </div>
        </button>
        <button className="action-card" onClick={() => onNavigate("run")} type="button">
          <div className="action-card-title">▶ How to Run</div>
          <div className="action-card-body">
            Set up the environment, configure API keys, and run the test suite before diving
            into any scenario.
          </div>
        </button>
      </section>

      <section className="card">
        <h2>Common pitfalls to avoid</h2>
        <ul className="pitfalls-list">
          <li>
            <strong>Treating a prompt as security</strong> — enforce permissions and argument
            constraints in application code, not in instructions.
          </li>
          <li>
            <strong>Exposing every tool</strong> — large tool sets increase ambiguity; select by
            category, permission, or task context.
          </li>
          <li>
            <strong>Storing all conversation data</strong> — store information because the next
            workflow step requires it, with a defined retention/deletion rule.
          </li>
          <li>
            <strong>Confusing retries with recovery</strong> — never retry an irreversible action
            without idempotency protection.
          </li>
          <li>
            <strong>Judging only final text</strong> — a good sentence can follow a bad tool call
            or policy violation.
          </li>
          <li>
            <strong>Changing prompts before collecting traces</strong> — inspect state, tool
            arguments, and results first.
          </li>
        </ul>
      </section>
    </div>
  );
}
