from mcp.server.fastmcp import FastMCP
from typing import Dict, Any, List
import requests
from dotenv import load_dotenv
import os

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")

mcp = FastMCP("SearchTools")

@mcp.tool()
def web_search(query: str, num_results: int = 5) -> Dict[str, Any]:
    """Search the web using SerpApi Google Search."""
    r = requests.get("https://serpapi.com/search", params={
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "q": query,
        "num": num_results,
    }, timeout=20)
    r.raise_for_status()
    data = r.json()

    results: List[Dict[str, Any]] = []
    for item in data.get("organic_results", []):
        results.append({
            "title": item.get("title"),
            "link": item.get("link"),
            "snippet": item.get("snippet"),
        })

    return {"query": query, "results": results}

if __name__ == "__main__":
    mcp.run()