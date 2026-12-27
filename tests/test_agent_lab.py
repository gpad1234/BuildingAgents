import io
import json
import os
import sys
import threading
import types
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from langchain_core.messages import AIMessage

from lab import server
from src.frameworks.langchain import calculator_tool_use as calculator


class LabApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.httpd.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()

    def post(self, payload, origin="http://127.0.0.1:5174"):
        req = Request(
            self.base + "/api/run",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "Origin": origin},
        )
        try:
            response = urlopen(req)
        except HTTPError as exc:
            response = exc
        with response:
            return response.status, json.load(response)

    def test_validation_and_missing_key(self):
        status, _ = self.post({"prompt": "hello", "tools": []})
        self.assertEqual(status, 400)
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""}):
            status, body = self.post({"prompt": "hello", "tools": ["add"]})
        self.assertEqual(status, 503)
        self.assertIn("ANTHROPIC_API_KEY", body["error"])
        status, _ = self.post({"prompt": "hello", "tools": ["add"]}, origin="https://example.com")
        self.assertEqual(status, 403)

    def test_run_passes_configuration_and_returns_trace(self):
        module = types.ModuleType("src.frameworks.langchain.calculator_tool_use")
        received = []

        def run(prompt, tools, instructions):
            received.append((prompt, tools, instructions))
            return {"answer": "4", "tool_calls": [{"name": "add", "args": {"x": 2, "y": 2}, "result": "4"}]}

        module.run_calculator = run
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}), patch.dict(
            sys.modules, {module.__name__: module}
        ):
            status, body = self.post({"prompt": "  2+2  ", "tools": ["add"], "instructions": "be brief"})
        self.assertEqual(status, 200)
        self.assertEqual(received, [("2+2", ["add"], "be brief")])
        self.assertEqual(body["tool_calls"][0]["result"], "4")

    def test_research_search_and_validation(self):
        with patch.object(server, "search_papers", return_value=[{"title": "Agent evaluation"}]) as search:
            with urlopen(self.base + "/api/research?q=agent+evaluation") as response:
                body = json.load(response)
        search.assert_called_once_with("agent evaluation")
        self.assertEqual(body["papers"][0]["title"], "Agent evaluation")
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + "/api/research?q=")
        self.assertEqual(error.exception.code, 400)
        error.exception.close()

    def test_crossref_response_mapping(self):
        payload = {"message": {"items": [{
            "title": ["A paper"], "author": [{"given": "A", "family": "Person"}],
            "published": {"date-parts": [[2025, 1, 1]]}, "DOI": "10.1234/example"
        }, {"DOI": "10.1234/no-title"}]}}
        with patch.object(server, "urlopen", return_value=io.BytesIO(json.dumps(payload).encode())):
            papers = server.search_papers("agents")
        self.assertEqual(papers, [{"title": "A paper", "authors": "A Person", "year": 2025,
                                   "url": "https://doi.org/10.1234/example"}])


class CalculatorTests(unittest.TestCase):
    def test_configured_tools_execute_and_trace(self):
        bound = []

        class FakeModel:
            def __init__(self):
                self.replies = [
                    AIMessage(content="", tool_calls=[{"name": "add", "args": {"x": 2, "y": 2}, "id": "1"}]),
                    AIMessage(content="", tool_calls=[{"name": "add", "args": {"x": 4, "y": 1}, "id": "2"}]),
                    AIMessage(content=[{"type": "text", "text": "5"}]),
                ]

            def bind_tools(self, tools):
                bound.extend(tool.name for tool in tools)
                return self

            def invoke(self, messages):
                return self.replies.pop(0)

        with patch.object(calculator, "get_llm", FakeModel):
            result = calculator.run_calculator("2+2+1", ["add"], "Be brief")
            with self.assertRaises(ValueError):
                calculator.run_calculator("2+2", [])
        self.assertEqual(bound, ["add"])
        self.assertEqual(result, {"answer": "5", "tool_calls": [
            {"name": "add", "args": {"x": 2, "y": 2}, "result": "4.0"},
            {"name": "add", "args": {"x": 4, "y": 1}, "result": "5.0"},
        ]})


if __name__ == "__main__":
    unittest.main()
