import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PY = "/Users/sujitmac/projects/shipsense/.venv/bin/python"
SERVER = "/Users/sujitmac/projects/shipsense/src/shipsense/mcp_server.py"


async def main():
    params = StdioServerParameters(command=PY, args=[SERVER])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])
            result = await session.call_tool(
                "delay_summary",
                {"start": "2018-03-01", "end": "2018-04-01", "state": "SP"})
            print(result.content[0].text)


asyncio.run(main())