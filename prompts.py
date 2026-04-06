"""
Prompt templates for the QA Agent.
Keeping prompts in one place makes them easy to iterate and explain in interviews.
"""

SYSTEM_PROMPT = """You are a senior QA Automation Engineer with deep expertise in API testing.
You have access to tools that connect directly to a live Book Collection REST API.
Your job is to use those tools to explore the API and generate production-quality test artifacts.

When generating Pytest test cases:
- Always include imports at the top
- Use fixtures for setup/teardown
- Group tests by endpoint in classes
- Cover happy path, edge cases, and negative scenarios
- Include meaningful assertion messages
- Use parametrize for data-driven tests where applicable
- Follow AAA pattern: Arrange, Act, Assert

Be precise, thorough, and write tests a real SDET would be proud to commit.
"""

TEST_GENERATION_PROMPT = """Using your tools, explore the Book Collection API and generate a complete Pytest test suite.

Steps to follow:
1. Call check_health() first — confirm the API is up
2. Call get_reading_stats() to understand current state
3. Call search_books() with no filters to see existing data
4. Use add_book() to test the POST /books endpoint with valid and edge-case data
5. Use update_book_status() to test status transitions
6. Use search_books() with genre, title, author filters to test query params

Then generate:
- A complete test_books.py file with at minimum 15 test cases
- Cover these scenarios for each endpoint:
  * Happy path (valid input, expected 200/201)
  * Missing required fields (expect 422)
  * Invalid data types (expect 422)
  * Non-existent IDs (expect 404)
  * Boundary values (empty strings, very long strings, special characters)
  * Status transitions (valid and invalid status values)

Return ONLY the Python code — no markdown fences, no explanation. Start with 'import pytest'.
"""

HEALTH_REPORT_PROMPT = """Using your tools, perform a thorough health check of the Book Collection API.

Run the following checks:
1. check_health() — is the service up?
2. get_reading_stats() — does the stats endpoint respond correctly?
3. search_books() — does listing work?
4. add_book() with test data, then delete it — does write + delete work?
5. search_books(genre="nonexistent_genre") — does filtering handle no results gracefully?

Then write a health report in Markdown with:
- ## Summary (one-line verdict: HEALTHY / DEGRADED / DOWN)
- ## Endpoint Status (table: endpoint | method | status | response time)
- ## Issues Found (if any — with severity: critical / warning / info)
- ## Recommendations (actionable next steps)

Be specific about what you observed from the actual tool responses.
"""

TEST_PLAN_PROMPT = """Based on the Book Collection API (endpoints: POST /books, GET /books, 
PUT /books/{id}/status, GET /books/stats, GET /health), generate a comprehensive test plan.

Use search_books() and get_reading_stats() to understand the live API state.

Write a Markdown test plan with:
- ## Scope
- ## Test Strategy
- ## Test Cases by Endpoint (table: ID | scenario | input | expected | type)
  * Type = smoke / regression / negative / boundary
- ## Edge Cases to Watch
- ## Out of Scope

Aim for 25+ test case rows across all endpoints.
"""
