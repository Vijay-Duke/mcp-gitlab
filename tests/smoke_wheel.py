"""Exercise the installed package over stdio without GitLab credentials."""

import asyncio
import sys
from importlib.metadata import version

from mcp import Client, StdioServerParameters

from mcp_gitlab.tool_handlers import TOOL_HANDLERS


async def main() -> None:
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-I", "-m", "mcp_gitlab"],
        env={"PYTHON_DOTENV_DISABLED": "1"},
    )
    async with Client(parameters, read_timeout_seconds=30) as client:
        assert client.server_info.version == version("mcp-gitlab")
        tools = (await client.list_tools()).tools
        assert {tool.name for tool in tools} == TOOL_HANDLERS.keys()
        assert len(tools) == len(TOOL_HANDLERS)
        # Missing required project_id must be rejected before authentication.
        result = await client.call_tool("gitlab_get_project", {})
        assert result.is_error
        print(f"Verified {len(tools)} tools over stdio with MCP {version('mcp')}")


if __name__ == "__main__":
    asyncio.run(main())
