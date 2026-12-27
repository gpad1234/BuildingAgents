import CopyButton from "./CopyButton.jsx";

function Step({ title, children, command }) {
  return (
    <div className="step">
      <h3>{title}</h3>
      <div>{children}</div>
      {command && (
        <div className="run-command">
          <code>{command}</code>
          <CopyButton text={command} />
        </div>
      )}
    </div>
  );
}

export default function HowToRun() {
  return (
    <div className="page">
      <header className="page-header">
        <h1>How to Run</h1>
        <p className="page-subtitle">
          Get a working environment before opening any scenario. This repository is a
          collection of runnable examples, not a single deployable app — each script is run
          directly.
        </p>
      </header>

      <section className="card steps">
        <Step title="1. Move into the project" command="cd BuildingAgents" />

        <Step
          title="2. Create an environment"
          command={"python3.12 -m venv venv\nsource venv/bin/activate"}
        >
          <p>
            Already have a <code>venv/</code> folder? Just run the second line. You need to
            activate it again in each new terminal.
          </p>
        </Step>

        <Step
          title="3. Install dependencies"
          command="python -m pip install -r requirements.txt"
        >
          <p>
            This covers the Claude domain agents, the evaluation judge, and the tests. Other
            examples (Redis, Ray, Temporal, fine-tuning, and those still using OpenAI) need
            extra packages.
          </p>
        </Step>

        <Step title="4. Set your API key" command='export ANTHROPIC_API_KEY="..."'>
          <p>
            Keep keys in your shell environment or an untracked local file — never commit them.
          </p>
        </Step>

        <Step
          title="5. Verify the checkout"
          command={"pytest -q \\\n  tests/evaluation/test_memory_evaluation.py \\\n  tests/observability/test_loki_logger.py"}
        >
          <p>A small, offline test subset that doesn't need any API key.</p>
        </Step>

        <Step
          title="6. Run an agent"
          command="python -m src.frameworks.langgraph_agents.ecommerce_customer_support.customer_support_agent"
        >
          <p>
            Run it from the repo root with <code>python -m</code>, or you'll see{" "}
            <code>ModuleNotFoundError: No module named 'src'</code>. It uses Claude Haiku and
            costs a small fraction of a cent. For harder work, put{" "}
            <code>AGENT_MODEL=claude-opus-5-5</code> in front of the command.
          </p>
        </Step>

        <Step title="7. Check your tokens and cost" command="python -m src.common.claude">
          <p>
            Tokens are small chunks of text. You pay for what you send (input) and what Claude
            writes (output). Each run prints its own estimate, and this command shows your
            totals. The Claude Console has your actual bill.
          </p>
        </Step>

        <Step
          title="8. (Optional) Start observability"
          command="docker compose -f src/common/observability/docker-compose.yaml up"
        >
          <p>
            Starts Loki, Grafana, Promtail, and Tempo locally. Grafana is available at{" "}
            <code>http://localhost:3000</code> once it's running.
          </p>
        </Step>

        <Step
          title="9. Run the wider test suite"
          command="pytest -q --ignore=tests/fine_tuning"
        >
          <p>
            Two of these tests call Claude, which costs a fraction of a cent. The skipped
            fine-tuning test needs PyTorch.
          </p>
        </Step>
      </section>
    </div>
  );
}
