import os
import anthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from typing import List
import asyncio
import signal
from pathlib import Path

load_dotenv()

MCP_SERVER_DIR = Path(__file__).resolve().parent.parent / "chatbot-mcp"

# Maximum LLM round trips per query: stops a model that keeps calling tools
MAX_ITERATIONS = 10

class MCP_ChatBot:
    def __init__(self):
        self.session: ClientSession = None
        self.client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            base_url=os.getenv("ANTHROPIC_API_URL"))
        self.available_tools: List[dict] = []

    async def process_query(self, query):
        messages = [{'role': 'user', 'content': query}]
        response = self.client.messages.create(
            max_tokens=2024,
            model='deepseek-flash',
            tools=self.available_tools,
            messages=messages)
        process_query = True
        iterations = 0
        while process_query:
            iterations += 1
            if iterations > MAX_ITERATIONS:
                print(f"\nStopped: the model kept calling tools for more than {MAX_ITERATIONS} rounds.")
                break

            assistant_content = list(response.content)

            for content in response.content:
                if content.type == 'text':
                    print(content.text)

            tool_calls = [c for c in response.content if c.type == 'tool_use']
            if not tool_calls:
                process_query = False
                continue

            messages.append({'role': 'assistant', 'content': assistant_content})

            tool_results = []
            for content in tool_calls:
                tool_id = content.id
                tool_args = content.input
                tool_name = content.name

                print(f"Calling tool {tool_name} with args {tool_args}")

                result = await self.session.call_tool(tool_name, arguments=tool_args)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_id,
                    "content": result.content[0].text
                })

            messages.append({"role": "user", "content": tool_results})

            response = self.client.messages.create(
                max_tokens=2024,
                model='deepseek-flash',
                tools=self.available_tools,
                messages=messages)

    async def chat_loop(self):
        """Run an interactive chat loop"""
        print("\nMCP Chatbot Started!")
        print("Type your queries or 'quit' to exit.")
        while True:
            try:
                query = input("\nQuery: ").strip()
                if query.lower() == 'quit':
                    break
        
                await self.process_query(query)
                print("\n")
            except EOFError:
                break
            except Exception as e:
                print(f"\nError: {str(e)}")

    async def connect_to_server_and_run(self):
        server_params = StdioServerParameters(
            command="uv",
            args=["run", "--directory", str(MCP_SERVER_DIR), "chatbot-mcp"],
            env=None,
        )
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                self.session = session
                await session.initialize()
    
                response = await session.list_tools()
                
                tools = response.tools
                print("\nConnected to server with tools:", [tool.name for tool in tools])
                
                self.available_tools = [{
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.input_schema
                } for tool in response.tools]
    
                await self.chat_loop()

def _raise_keyboard_interrupt(signum, frame):
    raise KeyboardInterrupt

def main():
    chatbot = MCP_ChatBot()
    signal.signal(signal.SIGINT, _raise_keyboard_interrupt)
    try:
        asyncio.run(chatbot.connect_to_server_and_run())
    except* KeyboardInterrupt:
        print("\nChatbot closed.")

if __name__ == "__main__":
    main()