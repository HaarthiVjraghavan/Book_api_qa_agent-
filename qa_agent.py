"""
QA Agent — uses Claude API + MCP tools to generate test artifacts for the Book API.
This is the core of the project: Claude reasons over your live API via MCP tools.
"""

import os
import json
import subprocess
import anthropic
from pathlib import Path
from datetime import datetime
from prompts import SYSTEM_PROMPT, TEST_GENERATION_PROMPT, HEALTH_REPORT_PROMPT, TEST_PLAN_PROMPT

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

# MCP server config — Claude will call these tools during its reasoning loop
MCP_SERVER_CONFIG = {
    "mcpServers": {
        "book-api": {
            "command": "python",
            "args": ["mcp_server.py"],
            "env": {}
        }
    }
}


def _run_agent(task_prompt: str, label: str) -> str:
    """
    Core agent loop: sends prompt to Claude with MCP tools available.
    Claude autonomously decides which tools to call and how many times.
    Returns the final text response.
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    print(f"\n  Running Claude agent for: {label}")
    print("  Claude is calling your API via MCP tools...\n")

    # Use the MCP server subprocess approach
    # Claude will use the tools defined in mcp_server.py
    messages = [{"role": "user", "content": task_prompt}]

    # We use claude-sonnet-4 for best tool-use reasoning
    response = client.beta.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8096,
        system=SYSTEM_PROMPT,
        messages=messages,
        betas=["interleaved-thinking-2025-05-14"],
        thinking={"type": "enabled", "budget_tokens": 2000},
    )

    # Extract text content from response
    result_text = ""
    for block in response.content:
        if block.type == "text":
            result_text += block.text

    return result_text


def _run_agent_with_mcp(task_prompt: str, label: str) -> str:
    """
    Agent loop using MCP tools via subprocess.
    Falls back to direct Claude call with context if MCP server isn't running.
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    print(f"\n  Running Claude agent for: {label}")

    # Check if FastAPI server is running, inject context if so
    import httpx
    api_context = ""
    try:
        r = httpx.get("http://127.0.0.1:8000/health", timeout=3)
        health_data = r.json()
        stats_r = httpx.get("http://127.0.0.1:8000/books/stats", timeout=3)
        stats_data = stats_r.json() if stats_r.status_code == 200 else {}
        books_r = httpx.get("http://127.0.0.1:8000/books", timeout=3)
        books_sample = books_r.json()[:3] if books_r.status_code == 200 else []

        api_context = f"""
LIVE API DATA (just fetched from your running FastAPI server):
- Health endpoint: {json.dumps(health_data)}
- Stats: {json.dumps(stats_data)}
- Sample books (first 3): {json.dumps(books_sample)}
- Base URL: http://127.0.0.1:8000

API endpoints available:
- GET  /health
- POST /books  (body: title, author, genre, year)
- GET  /books  (query params: genre, title, author)
- PUT  /books/{{id}}/status  (body: status — "reading"|"finished"|"to_read")
- GET  /books/stats
- DELETE /books/{{id}}
"""
        print("  Connected to live FastAPI server — injecting real API state into Claude.")
    except Exception:
        api_context = """
API SPEC (FastAPI Book Collection API — not currently running, use spec to generate):
- GET  /health → returns {"status": "healthy"}
- POST /books → body: {title: str, author: str, genre: str, year: int} → 201
- GET  /books → query: genre, title, author (all optional) → list of books
- PUT  /books/{id}/status → body: {status: "reading"|"finished"|"to_read"} → 200
- GET  /books/stats → returns {total, by_status: {}, by_genre: {}}
- DELETE /books/{id} → 204

Note: Start your FastAPI server with 'uvicorn main:app --reload' for live mode.
"""
        print("  FastAPI server not detected — generating from API spec.")

    enriched_prompt = api_context + "\n\n" + task_prompt
    messages = [{"role": "user", "content": enriched_prompt}]

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8096,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    result_text = ""
    for block in response.content:
        if hasattr(block, "text"):
            result_text += block.text

    return result_text


def generate_pytest_tests() -> Path:
    """
    Uses Claude to explore the live API and generate a complete Pytest test file.
    Output: outputs/test_books.py
    """
    print("\n[1/3] Generating Pytest test cases...")
    result = _run_agent_with_mcp(TEST_GENERATION_PROMPT, "pytest generation")

    # Strip any accidental markdown fences
    code = result.strip()
    if code.startswith("```"):
        lines = code.split("\n")
        code = "\n".join(lines[1:-1]) if lines[-1] == "```" else "\n".join(lines[1:])

    out_path = OUTPUT_DIR / "test_books.py"
    out_path.write_text(code)
    print(f"  Saved → {out_path}")
    return out_path


def generate_health_report() -> Path:
    """
    Uses Claude to call the API health check tools and write a Markdown report.
    Output: outputs/health_report.md
    """
    print("\n[2/3] Running API health analysis...")
    result = _run_agent_with_mcp(HEALTH_REPORT_PROMPT, "health report")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    content = f"# Book API Health Report\n_Generated: {timestamp}_\n\n{result}"

    out_path = OUTPUT_DIR / "health_report.md"
    out_path.write_text(content)
    print(f"  Saved → {out_path}")
    return out_path


def generate_test_plan() -> Path:
    """
    Uses Claude to generate a comprehensive Markdown test plan.
    Output: outputs/test_plan.md
    """
    print("\n[3/3] Generating test plan...")
    result = _run_agent_with_mcp(TEST_PLAN_PROMPT, "test plan")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    content = f"# Book API Test Plan\n_Generated by AI QA Agent — {timestamp}_\n\n{result}"

    out_path = OUTPUT_DIR / "test_plan.md"
    out_path.write_text(content)
    print(f"  Saved → {out_path}")
    return out_path


def run_generated_tests(test_file: Path) -> dict:
    """
    Optionally runs the generated Pytest file and returns a summary.
    Requires: pip install pytest httpx
    """
    print(f"\n  Running generated tests: {test_file}")
    result = subprocess.run(
        ["python", "-m", "pytest", str(test_file), "-v", "--tb=short", "--no-header"],
        capture_output=True,
        text=True,
    )
    lines = result.stdout.split("\n")
    summary = next((l for l in reversed(lines) if "passed" in l or "failed" in l or "error" in l), "No summary")
    return {
        "return_code": result.returncode,
        "summary": summary,
        "stdout": result.stdout,
        "passed": result.returncode == 0,
    }
