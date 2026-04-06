# 📚 Book API QA Agent

> An AI-powered QA automation tool that uses **Claude API + MCP (Model Context Protocol)** to connect directly to a live REST API, explore its behavior, and generate production-ready Pytest test suites — automatically.

---

## 🧠 What This Project Does

This agent connects Claude (Anthropic's AI) to a live FastAPI Book Collection API using the **Model Context Protocol (MCP)**. Claude uses MCP tools to:

1. **Call your real API** — health checks, create books, search, update status
2. **Reason about the responses** — understand data shapes, edge cases, failure modes
3. **Generate Pytest test code** — with fixtures, parametrize, AAA pattern, 15+ test cases
4. **Write a health report** — Markdown summary of endpoint statuses and issues found
5. **Produce a test plan** — 25+ test case rows covering all endpoints

No hardcoded templates. Claude reasons over your live API and writes tests based on what it actually observes.

---

## 🏗️ Architecture

```
You (CLI)
   │
   ▼
qa_agent.py  ──────────────────────► Claude claude-sonnet-4 (reasoning)
   │                                        │
   │                                        │ decides which tools to call
   │                                        ▼
   └──────────────────────────────► mcp_server.py (MCP tools)
                                            │
                                            │ HTTP calls
                                            ▼
                                    FastAPI Book API
                                    (your existing server)
                                            │
                                            ▼
                                    outputs/
                                    ├── test_books.py
                                    ├── health_report.md
                                    └── test_plan.md
```

---

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| AI Reasoning | Claude claude-sonnet-4 via Anthropic API |
| Tool Protocol | Model Context Protocol (MCP) |
| API Under Test | FastAPI (Book Collection REST API) |
| Test Framework | Pytest |
| HTTP Client | httpx |
| Language | Python 3.11+ |

---

## 🚀 Quick Start

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/book-api-qa-agent.git
cd book-api-qa-agent
pip install -r requirements.txt
```

### 2. Set your API key

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY=your_key_here
```

### 3. Start your FastAPI server

```bash
uvicorn main:app --reload
# Server runs at http://127.0.0.1:8000
# Swagger UI at http://127.0.0.1:8000/docs
```

### 4. Run the QA Agent

```bash
# Full pipeline: tests + health report + test plan
python cli.py

# Or individual modes:
python cli.py --tests-only      # Generate Pytest file
python cli.py --health-only     # Health report only
python cli.py --plan-only       # Test plan only
python cli.py --run-tests       # Generate AND execute tests
```

---

## 📂 Project Structure

```
book-api-qa-agent/
├── mcp_server.py        # MCP tools wrapping your Book API endpoints
├── qa_agent.py          # Claude-powered orchestrator (core logic)
├── prompts.py           # Prompt templates (easy to iterate)
├── cli.py               # CLI entry point with argparse
├── requirements.txt
├── .env.example
└── outputs/             # Generated files land here
    ├── test_books.py
    ├── health_report.md
    └── test_plan.md
```

---

## 🧪 MCP Tools Defined

| Tool | What It Does |
|---|---|
| `check_health()` | Calls `GET /health`, returns status |
| `add_book(title, author, genre, year)` | Calls `POST /books` |
| `search_books(genre, title, author)` | Calls `GET /books` with filters |
| `update_book_status(book_id, status)` | Calls `PUT /books/{id}/status` |
| `get_reading_stats()` | Calls `GET /books/stats` |
| `delete_book(book_id)` | Calls `DELETE /books/{id}` — for test teardown |

Claude uses these tools autonomously during the agentic loop — it decides how many times to call them and in what order.

---

## 💡 Why MCP Over Direct API Calls?

With plain function calls, you hardcode *what* to test. With MCP:

- Claude **decides dynamically** which endpoints to probe based on its reasoning
- The same agent can be pointed at **any API** by swapping the MCP server
- Tool definitions are **separate from prompt logic** — clean, maintainable
- Demonstrates real-world agentic patterns used in production AI systems

---

## 📋 Sample Generated Output

**`test_books.py` (generated):**
```python
import pytest
import httpx

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture
def created_book():
    response = httpx.post(f"{BASE_URL}/books", json={
        "title": "Test Book", "author": "Test Author",
        "genre": "fiction", "year": 2024
    })
    book = response.json()
    yield book
    httpx.delete(f"{BASE_URL}/books/{book['id']}")  # teardown

class TestHealth:
    def test_health_returns_200(self):
        response = httpx.get(f"{BASE_URL}/health")
        assert response.status_code == 200, "Health endpoint should return 200"

    def test_health_body_has_status_key(self):
        response = httpx.get(f"{BASE_URL}/health")
        assert "status" in response.json(), "Health response must contain 'status' key"

# ... 13+ more test cases generated by Claude
```

---

## 🎓 Certifications Applied

This project was built applying the following Anthropic certifications:

- ✅ **Building with the Claude API** — core API usage, model selection, token management
- ✅ **Introduction to Agent Skills** — agentic loop, tool use, autonomous decision-making
- ✅ **Introduction to MCP** — MCP server setup, tool definitions, client-server protocol
- ✅ **Claude Code in Action** — prompt engineering, structured output, code generation

---

## 🤝 Author

**Haarthi** — QA Automation Engineer | 6 years experience  
Stack: Python · Playwright · Pytest · Postman · Jenkins · Kubernetes · Claude API · MCP

---

## 📄 License

MIT
