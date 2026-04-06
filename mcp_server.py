"""
MCP Server for Book Collection API
Exposes API endpoints as MCP tools so Claude can reason over them directly.
"""

import json
import httpx
from mcp.server.fastmcp import FastMCP

# -------------------------------------------------------------------
# Config — matches your FastAPI app's base URL
# -------------------------------------------------------------------
BASE_URL = "http://127.0.0.1:8000"

mcp = FastMCP("Book API QA Server")


# -------------------------------------------------------------------
# Tool 1: Health check
# -------------------------------------------------------------------
@mcp.tool()
def check_health() -> dict:
    """Check if the Book API is up and returning a healthy response."""
    try:
        response = httpx.get(f"{BASE_URL}/health", timeout=5)
        return {
            "status_code": response.status_code,
            "healthy": response.status_code == 200,
            "body": response.json(),
        }
    except httpx.RequestError as e:
        return {"healthy": False, "error": str(e)}


# -------------------------------------------------------------------
# Tool 2: Add a book
# -------------------------------------------------------------------
@mcp.tool()
def add_book(title: str, author: str, genre: str, year: int = 2024) -> dict:
    """
    Add a new book to the collection.
    Returns the created book object with its assigned ID.
    """
    payload = {"title": title, "author": author, "genre": genre, "year": year}
    response = httpx.post(f"{BASE_URL}/books", json=payload, timeout=5)
    return {
        "status_code": response.status_code,
        "body": response.json(),
    }


# -------------------------------------------------------------------
# Tool 3: Search / list books
# -------------------------------------------------------------------
@mcp.tool()
def search_books(genre: str = "", title: str = "", author: str = "") -> dict:
    """
    Search the book collection. All parameters are optional filters.
    Returns a list of matching books.
    """
    params = {}
    if genre:
        params["genre"] = genre
    if title:
        params["title"] = title
    if author:
        params["author"] = author

    response = httpx.get(f"{BASE_URL}/books", params=params, timeout=5)
    return {
        "status_code": response.status_code,
        "count": len(response.json()) if response.status_code == 200 else 0,
        "body": response.json(),
    }


# -------------------------------------------------------------------
# Tool 4: Update reading status
# -------------------------------------------------------------------
@mcp.tool()
def update_book_status(book_id: str, status: str) -> dict:
    """
    Update reading status for a book.
    Valid statuses: 'reading', 'finished', 'to_read'
    """
    response = httpx.put(
        f"{BASE_URL}/books/{book_id}/status",
        json={"status": status},
        timeout=5,
    )
    return {
        "status_code": response.status_code,
        "body": response.json(),
    }


# -------------------------------------------------------------------
# Tool 5: Get reading stats
# -------------------------------------------------------------------
@mcp.tool()
def get_reading_stats() -> dict:
    """
    Fetch aggregated reading statistics from the API.
    Returns counts by status and genre breakdown.
    """
    response = httpx.get(f"{BASE_URL}/books/stats", timeout=5)
    return {
        "status_code": response.status_code,
        "body": response.json(),
    }


# -------------------------------------------------------------------
# Tool 6: Delete a book (for cleanup in tests)
# -------------------------------------------------------------------
@mcp.tool()
def delete_book(book_id: str) -> dict:
    """Delete a book by ID. Useful for test cleanup / teardown."""
    response = httpx.delete(f"{BASE_URL}/books/{book_id}", timeout=5)
    return {
        "status_code": response.status_code,
        "deleted": response.status_code in (200, 204),
    }


if __name__ == "__main__":
    mcp.run()
