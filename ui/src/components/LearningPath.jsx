import { useState } from "react";
import { curriculum } from "../data/curriculum.js";
import CopyButton from "./CopyButton.jsx";

export default function LearningPath({ progress, onToggle }) {
  const [expanded, setExpanded] = useState(() => new Set([curriculum[0]?.id]));

  function toggleExpanded(id) {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  return (
    <div className="page">
      <header className="page-header">
        <h1>Learning Path</h1>
        <p className="page-subtitle">
          Complete the chapters in order. Check off each one as you finish it — your progress
          is saved locally in this browser.
        </p>
        <p className="page-subtitle">
          Chapter numbers here differ from the book&rsquo;s. &ldquo;In the book&rdquo; shows
          what to read in <em>Building Applications with AI Agents</em>. Go by the title if
          your edition is numbered differently.
        </p>
      </header>

      <ol className="chapter-list">
        {curriculum.map((chapter, index) => {
          const isDone = progress.includes(chapter.id);
          const isOpen = expanded.has(chapter.id);
          return (
            <li key={chapter.id} className={"chapter-item" + (isDone ? " done" : "")}>
              <div className="chapter-row" onClick={() => toggleExpanded(chapter.id)}>
                <label
                  className="chapter-checkbox"
                  onClick={(e) => e.stopPropagation()}
                >
                  <input
                    type="checkbox"
                    checked={isDone}
                    onChange={() => onToggle(chapter.id)}
                  />
                </label>
                <span className="chapter-index">{index + 1}</span>
                <div className="chapter-title-group">
                  <span className="chapter-title">{chapter.title}</span>
                  <span className="chapter-time">{chapter.time}</span>
                </div>
                <span className="chapter-chevron">{isOpen ? "▾" : "▸"}</span>
              </div>

              {isOpen && (
                <div className="chapter-body">
                  <p className="chapter-goal">{chapter.goal}</p>

                  <h4>In the book</h4>
                  <ul className="chapter-book">
                    {chapter.book.map(({ chapter: number, title, focus }) => (
                      <li key={number}>
                        <strong>
                          Book chapter {number}: {title}
                        </strong>{" "}
                        <span>Focus on {focus}.</span>
                      </li>
                    ))}
                  </ul>

                  {chapter.read.length > 0 && (
                    <>
                      <h4>Read the code</h4>
                      <ul className="chapter-files">
                        {chapter.read.map((path) => (
                          <li key={path}>
                            <code>{path}</code>
                          </li>
                        ))}
                      </ul>
                    </>
                  )}

                  <h4>Exercise</h4>
                  <p>{chapter.exercise}</p>

                  <h4>Completion checkpoint</h4>
                  <p className="chapter-checkpoint">{chapter.checkpoint}</p>

                  {chapter.runCommand && (
                    <div className="run-command">
                      <code>{chapter.runCommand}</code>
                      <CopyButton text={chapter.runCommand} />
                    </div>
                  )}
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
