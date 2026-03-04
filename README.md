⚠️ **Note:** This is a school project and is not a final product. It is intended for educational purposes to demonstrate Model Context Protocol (MCP) concepts and Claude API integration.

---

# Travel Assistant with Model Context Protocol

## 1. Project Overview

This project demonstrates an AI-powered travel assistant built using the **Model Context Protocol (MCP)** ecosystem. It combines Claude AI with specialized MCP servers that provide real-time travel capabilities including web search, weather forecasting, and flight availability.

### What It Does

The travel assistant helps users plan trips by:
- **Searching the web** for destinations, attractions, and travel tips
- **Checking weather forecasts** for trip planning
- **Finding flight options** between origin and destination airports (one-way searches only; round-trip searches not yet implemented)

### Core Technology Stack

- **Claude API** (Anthropic) - The LLM backbone orchestrating all tools
- **Model Context Protocol (MCP)** - Server-based tool architecture for clean separation of concerns
- **Python** - Implementation language for servers and agent
- **External APIs**:
  - SerpApi for web search
  - Open-Meteo for weather and geocoding
  - Amadeus for flight data

### How It Works

The agent uses a conversational interface where Claude processes natural language requests, determines which tools are needed, calls the appropriate MCP servers, and synthesizes results into helpful travel advice. Each MCP server runs independently, making the system modular and scalable.

---

## 2. Project Structure

### File Organization

```
├── agent.py                 # Main agent orchestrator
├── search_mcp.py           # Web search MCP server
├── weather_mcp.py          # Weather & geocoding MCP server
├── amadeus_mcp.py          # Flight search MCP server
├── start.bat               # Batch script to launch the agent
├── requirements.txt        # Python package dependencies
├── .env                    # Environment variables (API keys)
└── README.md              # This documentation
```

### Core Modules

**`agent.py`**
- Orchestrates all MCP servers and Claude API interactions
- Manages the conversation loop with the user
- Routes tool calls from Claude to the appropriate MCP server
- Handles multi-turn conversations with context maintenance

**`search_mcp.py`**
- Implements web search using SerpApi
- Provides tool to find information about destinations, attractions, and travel tips
- Returns search results and links for user reference

**`weather_mcp.py`**
- Connects to Open-Meteo API for weather data
- Provides geocoding to convert city names to coordinates
- Returns forecasts and current weather conditions for trip planning

**`amadeus_mcp.py`**
- Integrates with Amadeus travel API
- Searches for flight options between airports
- Provides pricing and schedule information

**`requirements.txt`**
- Lists all Python dependencies needed to run the project
- Includes Anthropic SDK, MCP libraries, and API clients

**`.env`**
- Stores sensitive API keys and credentials
- Not committed to version control for security

---

## 3. Quick Start

### Prerequisites

- Python 3.10 or higher
- API keys for:
  - Anthropic (Claude API)
  - SerpApi (web search)
  - Open-Meteo (weather - free, no key required)
  - Amadeus (flight search)

### Installation & Setup

1. Clone or download the project
2. Create a virtual environment: `python -m venv .venv`
3. Activate it: `.venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Create `.env` file and add your API keys
6. Run `start.bat` or `python agent.py`

---

## 4. Configuration

### Environment Variables (.env)

Create a `.env` file in the project root and add these API keys:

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

The agent will automatically select the right tools and combine results into helpful responses.

---

## 6. Architecture

### Data Flow

```
User Input
    ↓
Agent (agent.py)
    ↓
Claude API (processes request, identifies needed tools)
    ↓
MCP Servers (execute tools in parallel)
    ├─ search_mcp.py (web search)
    ├─ weather_mcp.py (weather/geocoding)
    └─ amadeus_mcp.py (flights)
    ↓
Claude (synthesizes results)
    ↓
User Response
```

Each MCP server runs as an independent process, communicating via stdio. Claude determines which tools to call and aggregates results automatically.

---

## 7. References & Resources

- [Model Context Protocol (MCP) Documentation](https://modelcontextprotocol.io)
- [Anthropic Claude API Docs](https://docs.anthropic.com)
- [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector)
- [SerpApi Documentation](https://serpapi.com/docs)
- [Amadeus API Docs](https://developers.amadeus.com/self-service/category/air-shopping)
- [Open-Meteo API](https://open-meteo.com)

---

## 8. Testing & Debugging

### Using MCP Inspector

Test individual MCP servers using the inspector:

```bash
npx @modelcontextprotocol/inspector python search_mcp.py
npx @modelcontextprotocol/inspector python weather_mcp.py
npx @modelcontextprotocol/inspector python amadeus_mcp.py
```

This opens a web interface to test tools and inspect messages in real-time.

### Running the Agent in Debug Mode

Add print statements in `agent.py` to see tool calls and responses. Check the console output when running `python agent.py`.

---

## 9. Troubleshooting

**Issue**: Agent doesn't connect to servers
- Verify all `.env` variables are set correctly
- Check Python version (3.10+)
- Ensure dependencies installed: `pip install -r requirements.txt`

**Issue**: API calls fail
- Verify API keys are valid and have appropriate permissions
- Check internet connection
- Some APIs have rate limits; wait and try again

**Issue**: Start.bat doesn't work
- Try running directly: `python agent.py`
- Check that venv is activated

---

## 10. License & Notes

This project is created for educational purposes as part of a school assignment. It demonstrates MCP patterns and Claude API integration.

**Disclaimer**: This is not production-ready software. It's a learning project focusing on architecture and integration patterns.