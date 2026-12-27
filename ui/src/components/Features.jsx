import { useMemo, useState } from "react";
import { categories, items } from "../data/catalog.js";
import FeatureCard from "./FeatureCard.jsx";

export default function Features() {
  const [activeCategory, setActiveCategory] = useState("all");
  const [query, setQuery] = useState("");

  const filtered = useMemo(() => {
    return items.filter((item) => {
      if (activeCategory !== "all" && item.category !== activeCategory) return false;
      if (!query.trim()) return true;
      const haystack = `${item.name} ${item.description} ${item.path}`.toLowerCase();
      return haystack.includes(query.trim().toLowerCase());
    });
  }, [activeCategory, query]);

  const grouped = useMemo(() => {
    const map = new Map();
    for (const item of filtered) {
      const list = map.get(item.category) || [];
      list.push(item);
      map.set(item.category, list);
    }
    return map;
  }, [filtered]);

  return (
    <div className="page">
      <header className="page-header">
        <h1>Explore Features</h1>
        <p className="page-subtitle">
          Every runnable scenario in the repository, with the exact module to run and what it
          needs. Run commands assume you've activated the project's virtual environment from
          the repo root.
        </p>
      </header>

      <div className="feature-controls">
        <input
          className="feature-search"
          placeholder="Search by name, path, or description…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <div className="category-tabs">
          <button
            className={"category-tab" + (activeCategory === "all" ? " active" : "")}
            onClick={() => setActiveCategory("all")}
            type="button"
          >
            All
          </button>
          {categories.map((cat) => (
            <button
              key={cat.id}
              className={"category-tab" + (activeCategory === cat.id ? " active" : "")}
              onClick={() => setActiveCategory(cat.id)}
              type="button"
            >
              {cat.label}
            </button>
          ))}
        </div>
      </div>

      {filtered.length === 0 && <p className="empty-state">No scenarios match your search.</p>}

      {categories
        .filter((cat) => activeCategory === "all" || activeCategory === cat.id)
        .map((cat) => {
          const catItems = grouped.get(cat.id) || [];
          if (catItems.length === 0) return null;
          return (
            <section className="feature-section" key={cat.id}>
              <h2>{cat.label}</h2>
              <p className="feature-section-description">{cat.description}</p>
              <div className="feature-grid">
                {catItems.map((item) => (
                  <FeatureCard item={item} key={item.path} />
                ))}
              </div>
            </section>
          );
        })}
    </div>
  );
}
