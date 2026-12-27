"""Local API for the agent learning lab."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.parse import urlencode, urlparse, parse_qs
from urllib.request import Request, urlopen

MAX_BODY = 16384


def search_papers(query):
    params = urlencode({"query": query, "rows": 8, "select": "title,author,published,DOI,URL"})
    request = Request(
        "https://api.crossref.org/works?" + params,
        headers={"User-Agent": "BuildingAgentsLab/1.0 (local educational project)"},
    )
    with urlopen(request, timeout=15) as response:
        items = json.load(response)["message"]["items"]
    papers = []
    for item in items:
        title = item.get("title", [])
        if not title:
            continue
        authors = [" ".join(filter(None, (a.get("given"), a.get("family")))) for a in item.get("author", [])]
        date_parts = item.get("published", {}).get("date-parts", [[]])
        year = date_parts[0][0] if date_parts and date_parts[0] else None
        doi = item.get("DOI")
        papers.append({
            "title": title[0],
            "authors": ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else ""),
            "year": year,
            "url": "https://doi.org/" + doi if doi else None,
        })
    return papers


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/research":
            self.send_json(404, {"error": "Not found."})
            return
        query = parse_qs(parsed.query).get("q", [""])[0].strip()
        if not query or len(query) > 300:
            self.send_json(400, {"error": "Enter a research query of up to 300 characters."})
            return
        try:
            self.send_json(200, {"papers": search_papers(query)})
        except (URLError, TimeoutError, ValueError, KeyError, OSError) as exc:
            self.log_error("Research request failed: %s", exc)
            self.send_json(502, {"error": "Crossref search failed. Check your connection and try again."})

    def do_POST(self):
        if self.path != "/api/run":
            self.send_json(404, {"error": "Not found."})
            return
        origin = self.headers.get("Origin")
        if origin and origin not in ("http://localhost:5174", "http://127.0.0.1:5174",
                                     "http://localhost:8765", "http://127.0.0.1:8765"):
            self.send_json(403, {"error": "Origin not allowed."})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Expected JSON."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY:
                raise ValueError("Invalid request size.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object.")
            prompt = data.get("prompt")
            instructions = data.get("instructions", "")
            tools = data.get("tools")
            if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 4000:
                raise ValueError("Enter a prompt of up to 4000 characters.")
            if not isinstance(instructions, str) or len(instructions) > 2000:
                raise ValueError("Instructions must be at most 2000 characters.")
            if not isinstance(tools, list) or not tools or any(
                not isinstance(name, str) or name not in ("add", "multiply", "exponentiate") for name in tools
            ):
                raise ValueError("Select at least one valid calculator tool.")
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
            return
        if not os.environ.get("ANTHROPIC_API_KEY"):
            self.send_json(503, {"error": "Set ANTHROPIC_API_KEY in the server environment to run the agent."})
            return
        try:
            from src.frameworks.langchain.calculator_tool_use import run_calculator
            result = run_calculator(prompt.strip(), tools, instructions.strip())
            self.send_json(200, result)
        except ImportError as exc:
            self.log_error("Agent dependency error: %s", exc)
            self.send_json(503, {"error": "Agent dependencies are missing. Install requirements.txt in the server environment."})
        except Exception as exc:
            self.log_error("Agent run failed: %s", exc)
            self.send_json(502, {"error": "Agent run failed. Check the server logs and your API configuration."})


if __name__ == "__main__":
    print("Agent lab API listening at http://127.0.0.1:8765", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
