import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  ArrowDownRight, ArrowRight, ArrowUpRight, Beaker, BookOpen, Bot, Braces,
  Check, ChevronRight, CircleHelp, Compass, FlaskConical, GitBranch, Layers3,
  Lightbulb, Play, Search, Settings2, Sparkles, Terminal, Wrench, X,
} from 'lucide-react';
import { curriculum } from '../../ui/src/data/curriculum.js';
import './styles.css';

const repo = 'https://github.com/gpad1234/BuildingAgents/blob/main/';
const lessons = [
  { number: '01', title: 'The agent loop', description: 'Understand how an agent thinks, acts, and observes.', tag: 'FOUNDATIONS', icon: GitBranch, path: 'guide.md#the-core-mental-model' },
  { number: '02', title: 'Tools & function calling', description: 'Give an agent the ability to interact with the world.', tag: 'BUILDING BLOCKS', icon: Wrench, path: 'guide.md#chapter-1-tool-use' },
  { number: '03', title: 'State & memory', description: 'Give your agent context that carries through a task.', tag: 'CORE CONCEPT', icon: Layers3, path: 'guide.md#chapter-2-state-and-langgraph-workflows' },
];
const toolsList = [
  { name: 'add', label: 'Add', detail: 'Add two numbers together' },
  { name: 'multiply', label: 'Multiply', detail: 'Multiply two numbers' },
  { name: 'exponentiate', label: 'Exponentiate', detail: 'Raise a number to a power' },
];
const defaultPrompt = 'What is 393 * 12.25? Also, what is 11 + 49?';

async function request(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error('Cannot reach the lab API. Start the Python server and try again.');
  }
  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error('The lab API returned an invalid response. Check that the Python server is running.');
  }
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status}).`);
  return data;
}

function SectionHeading({ eyebrow, title, description, children }) {
  return <div className="section-heading">
    <div><div className="eyebrow">{eyebrow}</div><h2>{title}</h2><p>{description}</p></div>
    {children}
  </div>;
}

function BookChapters() {
  return <section className="book-section">
    <div className="eyebrow">IN THE BOOK</div>
    <h2>Read alongside<span className="accent">.</span></h2>
    <p className="book-note">What to read in <em>Building Applications with AI Agents</em> for each part of the guide. The guide’s chapter numbers differ from the book’s, so go by the title if your edition is numbered differently.</p>
    <div className="panel book-list">{curriculum.map(({ id, title, book }) => <div className="book-row" key={id}>
      <strong>{title.replace(/^Chapter /, 'Guide ')}</strong>
      <ul>{book.map(({ chapter, title: bookTitle, focus }) => <li key={chapter}><strong>Book chapter {chapter}: {bookTitle}.</strong> Focus on {focus}.</li>)}</ul>
    </div>)}</div>
  </section>;
}

function App() {
  const [page, setPage] = useState('Overview');
  const [enabledTools, setEnabledTools] = useState(['add', 'multiply', 'exponentiate']);
  const [instructions, setInstructions] = useState('Use the available tools for calculations. Explain your answer clearly.');
  const [prompt, setPrompt] = useState(defaultPrompt);
  const [expected, setExpected] = useState('4814.25');
  const [result, setResult] = useState(null);
  const [runError, setRunError] = useState('');
  const [running, setRunning] = useState(false);
  const [query, setQuery] = useState('AI agent evaluation');
  const [papers, setPapers] = useState(null);
  const [searchError, setSearchError] = useState('');
  const [searching, setSearching] = useState(false);
  const [searched, setSearched] = useState('');

  const navigation = [
    { label: 'Overview', icon: Compass },
    { label: 'Learn', icon: BookOpen },
    { label: 'Build', icon: Braces },
    { label: 'Test', icon: FlaskConical },
    { label: 'Research', icon: Sparkles },
  ];

  function toggleTool(name) {
    setEnabledTools(current => current.includes(name) ? current.filter(item => item !== name) : [...current, name]);
  }

  async function runAgent(event) {
    event.preventDefault();
    setRunError('');
    setResult(null);
    setRunning(true);
    try {
      const data = await request('/api/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt, instructions, tools: enabledTools }),
      });
      setResult({ ...data, expectedText: expected.trim() });
    } catch (error) {
      setRunError(error.message);
    } finally {
      setRunning(false);
    }
  }

  async function searchResearch(event) {
    event.preventDefault();
    setSearchError('');
    setPapers(null);
    setSearching(true);
    try {
      const data = await request(`/api/research?q=${encodeURIComponent(query.trim())}`);
      setPapers(data.papers);
      setSearched(query.trim());
    } catch (error) {
      setSearchError(error.message);
    } finally {
      setSearching(false);
    }
  }

  const answer = typeof result?.answer === 'string' ? result.answer : JSON.stringify(result?.answer ?? '');
  const matches = result?.expectedText && answer.toLowerCase().includes(result.expectedText.toLowerCase());

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Bot size={20} strokeWidth={2.2} /></div><div><strong>agent<span>studio</span></strong><small>BUILDING AGENTS</small></div></div>
      <div className="workspace-label">WORKSPACE</div>
      <nav aria-label="Main navigation">
        {navigation.map(({ label, icon: Icon }) => <button key={label} onClick={() => setPage(label)} className={`nav-item ${page === label ? 'active' : ''}`} aria-label={label} aria-current={page === label ? 'page' : undefined}>
          <Icon size={18} /><span>{label}</span>{page === label && <span className="active-dot" />}
        </button>)}
      </nav>
      <div className="sidebar-bottom">
        <div className="sidebar-callout"><span className="callout-icon"><Lightbulb size={17} /></span><strong>Made for curious minds.</strong><p>A little progress every day adds up to something big.</p></div>
        <a className="sidebar-help" href={repo + 'guide.md'} target="_blank" rel="noreferrer"><CircleHelp size={17} /> Learning guide <ArrowUpRight size={14} /></a>
        <div className="sidebar-profile"><div className="avatar">Y</div><div><strong>Your workspace</strong><small>Local learning lab</small></div><Settings2 size={16} /></div>
      </div>
    </aside>

    <main className="main">
      <header className="topbar"><div className="breadcrumbs">Workspace <ChevronRight size={14} /> <strong>{page}</strong></div><div className="top-right"><span className="status-dot" /> LOCAL WORKSPACE <span className="top-divider" /><div className="top-avatar">Y</div></div></header>
      <div className="content">
        {page === 'Overview' && <>
          <div className="welcome-row"><div><div className="eyebrow"><span className="tiny-spark">✳</span> YOUR AGENT LEARNING SPACE</div><h1>Big ideas start <em>small.</em></h1><p>Learn how agents work, bring your ideas to life, and explore what’s next. All in one place.</p></div><div className="date-pill"><span /> YOUR LEARNING JOURNEY</div></div>
          <div className="hero-card">
            <div className="hero-copy"><div className="hero-label"><span /> YOUR WORKSPACE FOR WHAT’S NEXT</div><h2>Get to know<br />your agents<span>.</span></h2><p>From first principles to your first agent. Explore, experiment, and learn by doing.</p><button className="button button-light" onClick={() => setPage('Learn')}>Start learning <ArrowRight size={16} /></button></div>
            <div className="hero-art" aria-hidden="true"><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="orbit orbit-three" /><div className="art-dot art-dot-one" /><div className="art-dot art-dot-two" /><div className="art-dot art-dot-three" /><div className="agent-orb"><div className="orb-face"><span /><span /></div></div><div className="art-label art-label-top"><Sparkles size={14} /> IDEAS IN MOTION</div><div className="art-label art-label-bottom"><span /> READY TO EXPLORE</div><div className="art-cross">✳</div></div>
            <div className="hero-index">01 — 04</div>
          </div>
          <div className="overview-grid">
            <section className="learning-section"><div className="section-title-row"><div><div className="eyebrow">A GOOD PLACE TO BEGIN</div><h2>Learn the fundamentals<span className="accent">.</span></h2></div><button className="text-button" onClick={() => setPage('Learn')}>View learning path <ArrowRight size={15} /></button></div><div className="lesson-list">{lessons.map(({ number, title, description, tag, icon: Icon, path }) => <a className="lesson-row" href={repo + path} target="_blank" rel="noreferrer" key={number}><span className="lesson-number">{number}</span><span className={`lesson-icon lesson-icon-${number}`}><Icon size={20} /></span><span className="lesson-text"><strong>{title}</strong><small>{description}</small></span><span className="lesson-tag">{tag}</span><ArrowUpRight className="lesson-arrow" size={17} /></a>)}</div></section>
            <aside className="next-section"><div className="section-title-row"><div><div className="eyebrow">KEEP THE MOMENTUM</div><h2>Your next step<span className="accent">.</span></h2></div></div><div className="next-card"><div className="next-top"><span className="next-icon"><Beaker size={19} /></span><span className="mini-label">HANDS-ON</span></div><h3>Make it your own</h3><p>Configure a real calculator agent, then put its behavior to the test.</p><button className="text-button dark" onClick={() => setPage('Build')}>Open the builder <ArrowRight size={15} /></button><div className="next-decoration"><span /><span /><span /></div></div></aside>
          </div>
          <div className="bottom-banner"><span className="banner-icon"><Sparkles size={18} /></span><div><strong>Curious about what’s next?</strong><span>Explore the latest research shaping the future of agents.</span></div><button className="text-button" onClick={() => setPage('Research')}>Explore research <ArrowRight size={15} /></button></div>
        </>}

        {page === 'Learn' && <section><SectionHeading eyebrow="01 / LEARN" title="Start with the fundamentals." description="A practical path from the agent loop to building and evaluating real systems." /><div className="page-intro"><BookOpen size={22} /><div><strong>Learn by doing</strong><p>Follow the repository’s learning guide, then try the calculator agent in the builder.</p></div><a className="button button-dark" href={repo + 'guide.md'} target="_blank" rel="noreferrer">Open full guide <ArrowUpRight size={16} /></a></div><div className="lesson-list standalone">{lessons.map(({ number, title, description, tag, icon: Icon, path }) => <a className="lesson-row" href={repo + path} target="_blank" rel="noreferrer" key={number}><span className="lesson-number">{number}</span><span className={`lesson-icon lesson-icon-${number}`}><Icon size={20} /></span><span className="lesson-text"><strong>{title}</strong><small>{description}</small></span><span className="lesson-tag">{tag}</span><ArrowUpRight className="lesson-arrow" size={17} /></a>)}</div><div className="info-note">Next up: skill selection, reflection, multi-agent systems, evaluation, and observability are covered in the full guide.</div><BookChapters /><button className="button button-dark" onClick={() => setPage('Build')}>Go to builder <ArrowRight size={16} /></button></section>}

        {page === 'Build' && <section><SectionHeading eyebrow="02 / BUILD" title="Make an agent your own." description="Configure the existing LangChain calculator example. Your settings are used when you run a test." /><div className="workspace-grid"><div className="panel"><div className="panel-heading"><div className="panel-icon"><Bot size={19} /></div><div><h3>Calculator agent</h3><p>LangChain · Claude Haiku</p></div><span className="pill">EXAMPLE 01</span></div><label className="field-label" htmlFor="instructions">SYSTEM INSTRUCTIONS <span>OPTIONAL</span></label><textarea id="instructions" value={instructions} maxLength={2000} onChange={event => setInstructions(event.target.value)} rows={5} /><p className="field-hint">Guide how the agent approaches the task and communicates its answer.</p><div className="field-label tools-label">AVAILABLE TOOLS <span>{enabledTools.length} SELECTED</span></div><div className="tool-list">{toolsList.map(tool => <label className="tool-item" key={tool.name}><span className="tool-symbol"><Wrench size={16} /></span><span><strong>{tool.label}</strong><small>{tool.detail}</small></span><input type="checkbox" checked={enabledTools.includes(tool.name)} onChange={() => toggleTool(tool.name)} /></label>)}</div>{enabledTools.length === 0 && <p className="error-text">Select at least one tool before testing.</p>}<button className="button button-dark" onClick={() => setPage('Test')} disabled={!enabledTools.length}>Continue to test <ArrowRight size={16} /></button></div><div><div className="panel side-panel"><div className="eyebrow">BEHIND THE SCENES</div><h3>What are you building?</h3><p>A tool-using agent decides which calculator functions to call, executes them, then uses their results to answer.</p><div className="flow"><span>YOUR PROMPT</span><ArrowDownRight size={16} /><span>MODEL + TOOLS</span><ArrowDownRight size={16} /><span>RESPONSE</span></div><a className="text-link" href={repo + 'src/frameworks/langchain/calculator_tool_use.py'} target="_blank" rel="noreferrer">View example code <ArrowUpRight size={14} /></a></div><div className="info-note">Runs use the server’s Anthropic API key and may incur API charges. Settings are lost when you refresh the page.</div></div></div></section>}

        {page === 'Test' && <section><SectionHeading eyebrow="03 / TEST" title="Put behavior to the test." description="Run your configured agent and inspect what happened along the way." /><div className="workspace-grid"><form className="panel" onSubmit={runAgent}><div className="panel-heading"><div className="panel-icon"><FlaskConical size={19} /></div><div><h3>Test scenario</h3><p>Send a prompt to your calculator agent</p></div></div><label className="field-label" htmlFor="prompt">PROMPT</label><textarea id="prompt" value={prompt} maxLength={4000} required onChange={event => setPrompt(event.target.value)} rows={5} /><label className="field-label" htmlFor="expected">EXPECTED TEXT <span>OPTIONAL</span></label><input id="expected" value={expected} onChange={event => setExpected(event.target.value)} placeholder="e.g. 4814.25" /><p className="field-hint">A simple case-insensitive check against the agent’s final answer, not an AI judge.</p><div className="test-summary"><span><Wrench size={15} /> {enabledTools.length} tools enabled</span><button type="button" className="text-button" onClick={() => setPage('Build')}>Edit configuration</button></div><button className="button button-dark" type="submit" disabled={running || !enabledTools.length || !prompt.trim()}><Play size={15} fill="currentColor" /> {running ? 'Running agent…' : 'Run test'}</button>{runError && <p className="error-text" role="alert">{runError}</p>}</form><div className="panel results-panel"><div className="panel-heading"><div className="panel-icon"><Terminal size={19} /></div><div><h3>Run output</h3><p>Response and tool activity</p></div></div>{!result ? <div className="empty-state"><div><Terminal size={23} /></div><strong>{running ? 'Agent is working…' : 'Ready when you are'}</strong><p>{running ? 'Waiting for the model and tools to respond.' : 'Run a test to see the response and tool calls here.'}</p></div> : <div className="result-content" aria-live="polite">{result.expectedText && <div className={`check-result ${matches ? 'passed' : 'failed'}`}>{matches ? <Check size={16} /> : <X size={16} />}{matches ? 'Expected text found' : 'Expected text not found'}</div>}<div className="field-label">FINAL ANSWER</div><div className="answer">{answer}</div><div className="field-label">TOOL CALLS <span>{result.tool_calls.length} TOTAL</span></div>{result.tool_calls.length ? result.tool_calls.map((call, index) => <div className="trace" key={index}><strong><Wrench size={14} /> {call.name}</strong><code>{JSON.stringify(call.args)}</code><small>Result: {call.result}</small></div>) : <p className="field-hint">The model did not call a tool on this run.</p>}</div>}</div></div></section>}

        {page === 'Research' && <section><SectionHeading eyebrow="04 / RESEARCH" title="Follow your curiosity." description="Explore published work and discover new directions for agent systems." /><div className="research-hero"><div><div className="eyebrow">IDEAS WORTH EXPLORING</div><h3>What could agents become?</h3><p>Search Crossref’s live index of scholarly works. Explore a topic, follow the source, and form your own questions.</p></div><Sparkles size={36} /></div><form className="search-form" onSubmit={searchResearch}><Search size={20} /><input aria-label="Research query" value={query} onChange={event => setQuery(event.target.value)} maxLength={300} placeholder="Search agent research…" required /><button className="button button-dark" type="submit" disabled={searching || !query.trim()}>{searching ? 'Searching…' : 'Search papers'} <ArrowRight size={16} /></button></form><div className="suggestions"><span>TRY A TOPIC</span>{['AI agent evaluation', 'multi-agent systems', 'agent memory'].map(topic => <button key={topic} onClick={() => setQuery(topic)}>{topic}</button>)}</div>{searchError && <p className="error-text" role="alert">{searchError}</p>}{papers && <div className="research-results"><div className="section-title-row"><div><div className="eyebrow">LIVE CROSSREF RESULTS</div><h2>Results for “{searched}”<span className="accent">.</span></h2></div><span className="results-count">{papers.length} RESULTS</span></div>{papers.length ? papers.map((paper, index) => <div className="paper" key={`${paper.title}-${index}`}><div className="paper-icon"><BookOpen size={18} /></div><div><h3>{paper.title}</h3><p>{[paper.authors, paper.year].filter(Boolean).join(' · ') || 'Publication details unavailable'}</p></div>{paper.url && <a href={paper.url} target="_blank" rel="noreferrer" aria-label={`Open ${paper.title}`}><ArrowUpRight size={18} /></a>}</div>) : <div className="info-note">No papers found. Try a broader search.</div>}</div>}</section>}
        <footer><span>BUILDING AGENTS <span className="footer-dot">✳</span> A SPACE TO EXPLORE</span><span>LEARN. BUILD. EXPERIMENT.</span></footer>
      </div>
    </main>
  </div>;
}

createRoot(document.getElementById('root')).render(<App />);
