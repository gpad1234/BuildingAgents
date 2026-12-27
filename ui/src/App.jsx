import { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import Home from "./components/Home.jsx";
import LearningPath from "./components/LearningPath.jsx";
import Features from "./components/Features.jsx";
import HowToRun from "./components/HowToRun.jsx";
import { curriculum } from "./data/curriculum.js";

const STORAGE_KEY = "building-agents-ui:progress";

function loadProgress() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export default function App() {
  const [view, setView] = useState("home");
  const [progress, setProgress] = useState(loadProgress);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(progress));
    } catch {
      // Ignore storage errors (e.g. private browsing quota).
    }
  }, [progress]);

  function toggleChapter(id) {
    setProgress((prev) =>
      prev.includes(id) ? prev.filter((c) => c !== id) : [...prev, id]
    );
  }

  return (
    <div className="app-shell">
      <Sidebar
        active={view}
        onSelect={setView}
        progress={progress}
        totalChapters={curriculum.length}
      />
      <main className="app-main">
        {view === "home" && <Home onNavigate={setView} />}
        {view === "path" && <LearningPath progress={progress} onToggle={toggleChapter} />}
        {view === "features" && <Features />}
        {view === "run" && <HowToRun />}
      </main>
    </div>
  );
}
