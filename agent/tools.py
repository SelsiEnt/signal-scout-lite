import json
from typing import Any

from agent.config import config
from agent.tool_handlers import search, fetch, state, sheets

TOOL_SCHEMAS = [
    {
        "name": "web_search",
        "description": (
            "Search the web for independent bookstores or related information. "
            "Returns a list of results with title, URL, and a content snippet."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query, e.g. 'independent bookstores Atlanta Georgia'",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default 8, max 10)",
                    "default": 8,
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "fetch_page",
        "description": (
            "Fetch a webpage and extract its text content, links, emails, and social media URLs. "
            "Use this to get contact details from a bookstore's website."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The full URL to fetch",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "store_bookstore",
        "description": (
            "Save a bookstore record to memory. Automatically deduplicates by name+region. "
            "When 'suggest_write' is true in the response, call write_to_sheet."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Bookstore name (required)"},
                "region": {
                    "type": "string",
                    "enum": ["georgia_usa", "ottawa_canada"],
                    "description": "Region identifier",
                },
                "address": {"type": "string", "description": "Physical address"},
                "email": {"type": "string", "description": "Contact email address"},
                "phone": {"type": "string", "description": "Phone number"},
                "website": {"type": "string", "description": "Website URL"},
                "facebook": {"type": "string", "description": "Facebook page URL"},
                "instagram": {"type": "string", "description": "Instagram profile URL"},
                "tiktok": {"type": "string", "description": "TikTok profile URL"},
            },
            "required": ["name", "region"],
        },
    },
    {
        "name": "write_to_sheet",
        "description": (
            "Persist all stored bookstores to the Google Sheet. "
            "Call this every ~10 new bookstores and at the very end."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "get_stored_bookstores",
        "description": (
            "Return a summary of all bookstores currently stored in memory, "
            "grouped by region with counts. Use to track progress."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
]


def dispatch(tool_name: str, tool_input: dict[str, Any]) -> Any:
    if tool_name == "web_search":
        return search.web_search(
            query=tool_input["query"],
            api_key=config.tavily_api_key,
            max_results=tool_input.get("max_results", 8),
        )

    if tool_name == "fetch_page":
        return fetch.fetch_page(url=tool_input["url"])

    if tool_name == "store_bookstore":
        return state.store_bookstore(tool_input)

    if tool_name == "write_to_sheet":
        all_bookstores = state.get_all_bookstores()
        return sheets.write_to_sheet(
            sheet_id=config.google_sheet_id,
            client_id=config.google_client_id,
            client_secret=config.google_client_secret,
            token_path=config.google_token_path,
            bookstores=all_bookstores,
        )

    if tool_name == "get_stored_bookstores":
        return state.get_stored_bookstores()

    return {"error": f"Unknown tool: {tool_name}"}
