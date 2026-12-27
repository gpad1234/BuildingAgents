const NAV_ITEMS = [
  { id: "home", label: "Overview", icon: "🏠" },
  { id: "path", label: "Learning Path", icon: "🧭" },
  { id: "features", label: "Explore Features", icon: "🧩" },
  { id: "run", label: "How to Run", icon: "▶" },
];

export default function Sidebar({ active, onSelect, progress, totalChapters }) {
  const done = progress.length;
  const pct = totalChapters === 0 ? 0 : Math.round((done / totalChapters) * 100);

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="sidebar-brand-title">Building Applications</div>
        <div className="sidebar-brand-subtitle">with AI Agents</div>
      </div>

      <nav className="sidebar-nav">
        {NAV_ITEMS.map((item) => (
          <button
            key={item.id}
            className={"sidebar-nav-item" + (active === item.id ? " active" : "")}
            onClick={() => onSelect(item.id)}
            type="button"
          >
            <span className="sidebar-nav-icon">{item.icon}</span>
            {item.label}
          </button>
        ))}
      </nav>

      <div className="sidebar-progress">
        <div className="sidebar-progress-label">
          Curriculum progress: {done}/{totalChapters}
        </div>
        <div className="progress-bar">
          <div className="progress-bar-fill" style={{ width: `${pct}%` }} />
        </div>
      </div>

      <div className="sidebar-footer">
        <a
          href="https://www.oreilly.com/library/view/building-applications-with/9781098176495/"
          target="_blank"
          rel="noreferrer"
        >
          O'Reilly book page ↗
        </a>
      </div>
    </aside>
  );
}
