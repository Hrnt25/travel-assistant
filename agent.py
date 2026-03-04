import asyncio
from typing import Optional
from contextlib import AsyncExitStack
from anthropic import Anthropic
from anthropic.types import TextBlock, ToolParam
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv
import os

load_dotenv()

class TravelAgent:
    def __init__(self):
        self.anthropic = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.exit_stack = AsyncExitStack()
        self.sessions: list[ClientSession] = []
        self.tools = []
        self.conversation_history = []

    async def connect_to_server(self, script_path: str):
        """Connect to a single MCP server and collect its tools."""
        server_params = StdioServerParameters(command="python", args=[script_path], env=None)
        transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
        session = await self.exit_stack.enter_async_context(ClientSession(*transport))
        await session.initialize()

        response = await session.list_tools()
        for tool in response.tools:
            self.tools.append({
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema,
                "session": session,
            })
        print(f"Connected to {script_path} — tools: {[t.name for t in response.tools]}")

    async def connect_all(self):
        await self.connect_to_server("search_mcp.py")
        await self.connect_to_server("weather_mcp.py")
        await self.connect_to_server("amadeus_mcp.py")

    async def chat(self, user_message: str) -> str:
        self.conversation_history.append({"role": "user", "content": user_message})

        # Format tools for Claude (without the session field)
        claude_tools = [
            ToolParam(
                name=t["name"],
                description=t["description"],
                input_schema=t["input_schema"],
            )
            for t in self.tools
        ]

        while True:
            response = self.anthropic.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=1024,
                system="You are a helpful travel assistant. Use your tools to find flights, check weather, and search for things to do at destinations.",
                messages=self.conversation_history,
                tools=claude_tools,
            )

            # If Claude wants to use a tool
            if response.stop_reason == "tool_use":
                # Add Claude's response to history
                self.conversation_history.append({"role": "assistant", "content": response.content})

                # Process each tool call
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        # Find the right session for this tool
                        tool = next(t for t in self.tools if t["name"] == block.name)
                        result = await tool["session"].call_tool(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": str(result.content),
                        })

                # Add tool results to history
                self.conversation_history.append({"role": "user", "content": tool_results})

            else:
                # Final text response
                assistant_message = next(
                    (block.text for block in response.content if isinstance(block, TextBlock)),
                    "No response"
                )
                self.conversation_history.append({"role": "assistant", "content": assistant_message})
                return assistant_message

    async def run(self):
        await self.connect_all()
        print("\nTravel Assistant ready! Type 'quit' to exit.")
        while True:
            user_input = input("\nYou: ")
            if user_input.lower() == "quit":
                break
            response = await self.chat(user_input)
            print(f"\nAssistant: {response}")

async def main():
    async with AsyncExitStack() as stack:
        agent = TravelAgent()
        await stack.enter_async_context(agent.exit_stack)
        await agent.run()

if __name__ == "__main__":
    asyncio.run(main())