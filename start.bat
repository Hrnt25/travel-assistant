@echo off
echo Starting Travel Agent...

start "Search MCP" python search_mcp.py
start "Weather MCP" python weather_mcp.py
start "Flights MCP" python amadeus_mcp.py

echo MCPs started, launching agent...
timeout /t 2

python agent.py