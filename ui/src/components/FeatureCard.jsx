import { useState } from "react";
import CopyButton from "./CopyButton.jsx";

export default function FeatureCard({ item }) {
  const [open, setOpen] = useState(false);

  return (
    <div className="feature-card">
      <button
        className="feature-card-header"
        onClick={() => setOpen((v) => !v)}
        type="button"
      >
        <div>
          <div className="feature-card-name">{item.name}</div>
          <div className="feature-card-path">
            <code>{item.path}</code>
          </div>
        </div>
        <span className="feature-card-chevron">{open ? "▾" : "▸"}</span>
      </button>

      <p className="feature-card-description">{item.description}</p>

      {item.model && <span className="badge badge-model">model: {item.model}</span>}
      {item.broken && <span className="badge badge-warn">doesn't run yet</span>}
      {item.requires?.includes("OPENAI_API_KEY") && (
        <span className="badge badge-warn">still uses OpenAI</span>
      )}

      {open && (
        <div className="feature-card-details">
          {item.requires && item.requires.length > 0 && (
            <div className="feature-card-requires">
              <strong>Requires:</strong>{" "}
              {item.requires.map((req) => (
                <span className="badge" key={req}>
                  {req}
                </span>
              ))}
            </div>
          )}

          {item.notes && <p className="feature-card-notes">⚠ {item.notes}</p>}

          {item.runCommand && (
            <div className="run-command">
              <code>{item.runCommand}</code>
              <CopyButton text={item.runCommand} />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
