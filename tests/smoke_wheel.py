"""Exercise the installed package over stdio without GitLab credentials."""

import asyncio
import sys
from importlib.metadata import version
from pathlib import Path

from mcp import Client, StdioServerParameters

from mcp_gitlab import tool_handlers


async def main() -> None:
    # The smoke test must exercise the wheel in site-packages, not an editable checkout.
    assert Path(tool_handlers.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-I", "-m", "mcp_gitlab"],
        env={"PYTHON_DOTENV_DISABLED": "1"},
    )
    async with Client(parameters, read_timeout_seconds=30) as client:
        assert client.server_info.version == version("mcp-gitlab")
        tools = (await client.list_tools()).tools
        assert {tool.name for tool in tools} == tool_handlers.TOOL_HANDLERS.keys()
        assert len(tools) == len(tool_handlers.TOOL_HANDLERS)
        # Missing required project_id must be rejected before authentication.
        result = await client.call_tool("gitlab_get_project", {})
        assert result.is_error
        print(f"Verified {len(tools)} tools over stdio with MCP {version('mcp')}")


if __name__ == "__main__":
    asyncio.run(main())
