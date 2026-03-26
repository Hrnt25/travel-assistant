⚠️ **Note:** This is a school project and is not a final product. It is intended for educational purposes to demonstrate Model Context Protocol (MCP) concepts and Claude Agent SDK integration.

---

# Travel Assistant — Level 3 (Claude Agent SDK)

## 1. Project Overview

Level 3 is a refactored version of the Level 2 travel assistant, migrated from raw Anthropic API calls to the **official Claude Agent SDK**. It retains the same three MCP servers (web search, weather, flights) but replaces all manual plumbing with SDK-managed sessions, tool routing, and conversation context.

### What It Does

The travel assistant helps users plan trips by:
- **Searching the web** for destinations, attractions, and travel tips
- **Checking weather forecasts** for trip planning
- **Finding flight options** between origin and destination airports (one-way searches only; round-trip searches not yet implemented)
- **Asking clarifying questions** mid-task via the built-in `AskUserQuestion` tool

### Core Technology Stack

- **Claude Agent SDK** (`claude-agent-sdk`) — replaces raw `anthropic.Anthropic()` client
- **Model Context Protocol (MCP)** — server-based tool architecture (unchanged from Level 2)
- **Python** — implementation language
- **External APIs**:
  - SerpApi for web search
  - Open-Meteo for weather and geocoding
  - Amadeus for flight data

---

## 2. Project Structure

```
Level3/
├── agent-l3.py          # Main agent (SDK-based)
├── search_mcp.py        # Web search MCP server
├── weather_mcp.py       # Weather & geocoding MCP server
├── amadeus_mcp.py       # Flight search MCP server
├── requirements.txt     # Python package dependencies
├── .env                 # Environment variables (API keys)
└── README.md            # This documentation
```

### Core Modules

**`agent-l3.py`**
- Wraps `ClaudeSDKClient` with `ClaudeAgentOptions` (system prompt, MCP servers, allowed tools)
- Outer loop handles user input; inner loop processes the SDK message stream
- Detects `AskUserQuestion` calls surfaced as `UserMessage` and prompts the user inline
- Tracks `session_id` for conversation continuity and `session_cost` printed on exit

**`search_mcp.py`**, **`weather_mcp.py`**, **`amadeus_mcp.py`**
- Unchanged from Level 2 — same FastMCP-based servers registered via stdio

---

## 3. Quick Start

### Prerequisites

- Python 3.10 or higher
- API keys for:
  - Anthropic (Claude API)
  - SerpApi (web search)
  - Open-Meteo (weather — free, no key required)
  - Amadeus (flight search)

### Installation & Setup

1. Clone or download the project
2. Create a virtual environment: `python -m venv .venv`
3. Activate it: `.venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Create `.env` file and add your API keys
6. Run: `python agent-l3.py`

---

## 4. Configuration

### Environment Variables (.env)

```
ANTHROPIC_API_KEY=your_anthropic_key_here
SERPAPI_API_KEY=your_serpapi_key_here
AMADEUS_CLIENT_ID=your_amadeus_id_here
AMADEUS_CLIENT_SECRET=your_amadeus_secret_here
```

### API Setup Links

- **Anthropic**: https://console.anthropic.com
- **SerpApi**: https://serpapi.com
- **Amadeus**: https://developers.amadeus.com
- **Open-Meteo**: Free (no key needed)

---

## 5. Usage Examples

Once the agent is running, try asking:

- "What flights are available from New York to Paris tomorrow?"
- "What's the weather like in Barcelona next week?"
- "Find me things to do in Tokyo"
- "Search for hotels in Sydney and tell me the weather there"

Type `quit` or `exit` to end the session — the total session cost will be printed on exit.

---

## 6. Architecture

### Data Flow

```
User Input
    ↓
TravelAgent (agent-l3.py)
    ↓
ClaudeSDKClient  ←──────────────────────────────┐
    ↓                                            │
Claude (processes request, identifies tools)     │
    ↓                                            │
MCP Servers (auto-wired by SDK)                  │
    ├─ search_mcp.py  (web search)               │
    ├─ weather_mcp.py (weather/geocoding)        │
    └─ amadeus_mcp.py (flights)                  │
    ↓                                            │
AssistantMessage / UserMessage / ResultMessage ──┘
    ↓
User Response
```

The SDK manages the full conversation context across turns — no manual history replay needed.

---

## 7. What Changed from Level 2

| Area | Level 2 (`agent.py`) | Level 3 (`agent-l3.py`) |
|---|---|---|
| **API client** | Raw `anthropic.Anthropic()` | `ClaudeSDKClient` from `claude-agent-sdk` |
| **MCP wiring** | Manual `stdio_client` + `ClientSession` per server | Declared once in `ClaudeAgentOptions(mcp_servers=...)` |
| **Tool routing** | Manual `if/elif` dispatch to each server | Handled automatically by the SDK |
| **Conversation history** | Manually replayed `messages` list each turn | SDK maintains session context internally |
| **Mid-task clarification** | Not supported | `AskUserQuestion` built-in tool — Claude can pause and ask the user |
| **Session identity** | None | `session_id` captured from `ResultMessage`, printed on first turn |
| **Cost tracking** | None | `session_cost` accumulated across turns, printed on exit |
| **Message types** | Raw dict responses | Typed: `AssistantMessage`, `UserMessage`, `ResultMessage` |
| **Dependencies** | `anthropic`, `mcp`, `fastmcp` | `claude-agent-sdk`, `fastmcp` |

---

## 8. References & Resources

- [Claude Agent SDK Docs](https://docs.anthropic.com)
- [Model Context Protocol (MCP) Documentation](https://modelcontextprotocol.io)
- [SerpApi Documentation](https://serpapi.com/docs)
- [Amadeus API Docs](https://developers.amadeus.com/self-service/category/air-shopping)
- [Open-Meteo API](https://open-meteo.com)

---

## 9. Testing & Debugging

### Using MCP Inspector

Test individual MCP servers using the inspector:

```bash
npx @modelcontextprotocol/inspector python search_mcp.py
npx @modelcontextprotocol/inspector python weather_mcp.py
npx @modelcontextprotocol/inspector python amadeus_mcp.py
```

### Running the Agent

```bash
cd Level3
python agent-l3.py
```

---

## 10. Troubleshooting

**Issue**: Agent doesn't connect to servers
- Verify all `.env` variables are set correctly
- Check Python version (3.10+)
- Ensure dependencies installed: `pip install -r requirements.txt`

**Issue**: API calls fail
- Verify API keys are valid and have appropriate permissions
- Check internet connection
- Some APIs have rate limits; wait and try again

---

## 11. License & Notes

This project is created for educational purposes as part of a school assignment. It demonstrates MCP patterns and Claude Agent SDK integration.

**Disclaimer**: This is not production-ready software. It's a learning project focusing on architecture and integration patterns.
