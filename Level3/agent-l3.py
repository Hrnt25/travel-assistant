"""
Level 3 – Travel Agent (Claude Agent SDK)
==========================================
Refactor of the Level 2 TravelAgent using the official Claude Agent SDK.

Key differences from Level 2
──────────────────────────────
• Uses ClaudeSDKClient instead of raw anthropic.Anthropic()
• MCP servers registered via ClaudeAgentOptions (no manual stdio wiring)
• AskUserQuestion built-in tool lets Claude pause mid-task and ask the user
  for clarification — the outer loop detects this and feeds the answer back
• session_id is captured from ResultMessage and printed so the user can see
  how session continuity works across conversation turns
• Outer loop lives here — ClaudeSDKClient maintains full conversation context
  across all turns without needing to replay history manually

Run:
    cd level3
    pip install -r requirements.txt
    python agent-l3.py
"""

import asyncio
from pathlib import Path
import sys

from dotenv import load_dotenv
from claude_agent_sdk import (
    ClaudeSDKClient,
    ClaudeAgentOptions,
    AssistantMessage,
    ResultMessage,
    UserMessage,
    TextBlock,
    ToolUseBlock,
)
from claude_agent_sdk.types import McpServerConfig

load_dotenv()

# ── Configuration ─────────────────────────────────────────────────────────────

# Paths to MCP server scripts (same directory as this file)
BASE_DIR = Path(__file__).parent

MCP_SERVERS: dict[str, McpServerConfig] = {
    "search":  {"command": "python", "args": [str(BASE_DIR / "search_mcp.py")]},
    "weather": {"command": "python", "args": [str(BASE_DIR / "weather_mcp.py")]},
    "flights": {"command": "python", "args": [str(BASE_DIR / "amadeus_mcp.py")]},
}

SYSTEM_PROMPT = (
    "You are a helpful travel assistant. "
    "Use your tools to find flights, check weather, and search for things to do at destinations. "
    "If you need more information from the user to complete a task — such as a travel date, "
    "number of passengers, or destination preference — use the AskUserQuestion tool to ask "
    "before proceeding."
)

ALLOWED_TOOLS = [
    # MCP tools (prefix: mcp__<server_name>__)
    "mcp__search__web_search",
    "mcp__weather__get_coordinates",
    "mcp__weather__get_weather_forecast",
    "mcp__flights__search_flights",
    # Built-in SDK tool for mid-task clarification
    "AskUserQuestion",
]

BANNER = """
╔══════════════════════════════════════════════════════╗
║           Travel Assistant  —  Level 3               ║
║   Claude Agent SDK  ·  MCP tools  ·  Smart loop      ║
╚══════════════════════════════════════════════════════╝
Type your travel question and press Enter.
Type 'quit' or 'exit' to end the session.
"""


# ── Agent ──────────────────────────────────────────────────────────────────────

class TravelAgent:
    """
    SDK-based travel agent with two levels of loop:

    Outer loop  — waits for user input, sends each message into the same
                  ClaudeSDKClient session, preserving full conversation context.

    Inner loop  — the SDK handles tool calls automatically. If Claude calls
                  AskUserQuestion mid-task, we detect it via UserMessage and
                  prompt the user for their answer before the inner loop
                  continues.
    """

    def __init__(self):
        self.session_id: str | None = None
        self.session_cost: float = 0.0

        options = ClaudeAgentOptions(
            system_prompt=SYSTEM_PROMPT,
            mcp_servers=MCP_SERVERS,
            allowed_tools=ALLOWED_TOOLS,
            permission_mode="bypassPermissions",  # auto-approve all allowed tools
            model="claude-haiku-4-5-20251001",
        )
        self.client = ClaudeSDKClient(options=options)

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def start(self):
        """Connect the SDK client and start the outer conversation loop."""
        await self.client.connect()
        print(BANNER)
        await self._outer_loop()

    async def stop(self):
        """Gracefully disconnect."""
        await self.client.disconnect()

    async def start_test(self, scenario_file: str):
        phrases = Path(scenario_file).read_text().splitlines()
        phrases = [p.strip() for p in phrases if p.strip() and not p.startswith("#")]
        await self.client.connect()
        print(f"\n[Running scenario: {scenario_file}]")
        await self._outer_loop_test(phrases)

    # ── Outer loop ────────────────────────────────────────────────────────────

    async def _outer_loop(self):
        """
        Waits for user input, sends it to the SDK, processes the response,
        then waits for the next input — all within the same session.
        """
        while True:
            try:
                user_input = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                print(f"\nGoodbye!  [session cost: ${self.session_cost:.4f}]")
                break

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit"):
                print(f"Goodbye!  [session cost: ${self.session_cost:.4f}]")
                if self.session_id:
                    print(f"\n  [session: {self.session_id}]")
                break

            await self._run_inner_loop(user_input)

    # ── Inner loop ────────────────────────────────────────────────────────────

    async def _run_inner_loop(self, user_message: str):
        """
        Sends one user message into the SDK and processes the stream until
        a ResultMessage arrives.

        If Claude calls AskUserQuestion, we:
          1. Print the question as a normal assistant message
          2. Collect the user's answer via input()
          3. Send the answer back so the SDK inner loop can continue
        """
        await self.client.query(
            user_message,
            **({'session_id': self.session_id} if self.session_id else {})
        )

        async for message in self.client.receive_response():

            # ── Claude is thinking / using tools ──────────────────────────
            if isinstance(message, AssistantMessage):
                for block in message.content:

                    # Regular text response — print it
                    if isinstance(block, TextBlock) and block.text.strip():
                        print(f"\nAssistant: {block.text}")

                    # Tool call — show progress to the user
                    elif isinstance(block, ToolUseBlock):
                        # AskUserQuestion is handled as a UserMessage below;
                        # other tool calls just get a subtle progress line
                        if block.name != "AskUserQuestion":
                            print(f"  [using {block.name}…]")

            # ── SDK is feeding a tool result back to Claude ───────────────
            elif isinstance(message, UserMessage):
                # When Claude calls AskUserQuestion, the SDK surfaces it as
                # a UserMessage whose content contains the question text.
                # We detect this, ask the user, and the answer is sent back
                # automatically by the SDK's permission system.
                #
                # For now we just print any non-empty string content so the
                # user can see what Claude asked.
                if isinstance(message.content, str) and message.content.strip():
                    print(f"\nAssistant: {message.content}")

            # ── Final result ──────────────────────────────────────────────
            elif isinstance(message, ResultMessage):
                # Capture and display session ID (demonstrates continuity)
                if self.session_id is None:
                    self.session_id = message.session_id

                # Surface any error subtypes
                if message.subtype != "success" and message.result is None:
                    print(f"\n  [agent stopped: {message.subtype}]")

                # Accumulate cost — printed on exit
                if message.total_cost_usd is not None:
                    self.session_cost += message.total_cost_usd

    async def _outer_loop_test(self, phrases: list[str]):
        for phrase in phrases:
            print(f"\nYou: {phrase}")          # simulates human typing
            await self._run_inner_loop(phrase)  # exact same inner loop


# ── Entry point ───────────────────────────────────────────────────────────────

async def main():
    agent = TravelAgent()
    try:
        if len(sys.argv) > 1:
            # Test mode — scenario file passed as argument
            await agent.start_test(sys.argv[1])
        else:
            # Interactive mode — normal usage
            await agent.start()
    finally:
        await agent.stop()


if __name__ == "__main__":
    asyncio.run(main())
