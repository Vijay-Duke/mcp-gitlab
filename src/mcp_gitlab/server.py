from __future__ import annotations

import json
import logging
import os
import sys
from typing import List

try:
    from mcp.server import Server
    import mcp.server.stdio
    import mcp.types as types
except ImportError as e:
    print(f"Error importing MCP: {e}", file=sys.stderr)
    raise ImportError(f"Failed to import MCP SDK. Make sure 'mcp' is installed: {e}")

import gitlab.exceptions
from dotenv import load_dotenv
from jsonschema import Draft202012Validator

# Keep direct script execution working without swallowing dependency import errors.
if not __package__:
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mcp_gitlab.constants import (
    DEFAULT_GITLAB_URL,
    ERROR_AUTH_FAILED,
    ERROR_GENERIC,
    ERROR_INVALID_INPUT,
    ERROR_NOT_FOUND,
    ERROR_NO_TOKEN,
    ERROR_RATE_LIMIT,
    JSON_LOGGING,
    LOG_FORMAT,
    LOG_LEVEL,
    MAX_RESPONSE_SIZE,
)
from mcp_gitlab.gitlab_client import GitLabClient, GitLabConfig
from mcp_gitlab.tool_definitions import TOOLS
from mcp_gitlab.tool_handlers import TOOL_HANDLERS
from mcp_gitlab.utils import GitLabClientManager, sanitize_error, truncate_response
from mcp_gitlab.version import __version__

load_dotenv()

# Configure logging based on environment settings
if JSON_LOGGING:
    # Use python-json-logger for structured logging
    from pythonjsonlogger import jsonlogger
    
    handler = logging.StreamHandler()
    formatter = jsonlogger.JsonFormatter(
        fmt='%(timestamp)s %(level)s %(name)s %(message)s',
        rename_fields={'timestamp': 'asctime', 'level': 'levelname'}
    )
    handler.setFormatter(formatter)
    
    # Configure root logger
    logging.root.handlers = [handler]
    logging.root.setLevel(getattr(logging, LOG_LEVEL.upper()))
else:
    # Use traditional logging format
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper()),
        format=LOG_FORMAT
    )

logger = logging.getLogger(__name__)

client_manager = GitLabClientManager()


def get_gitlab_client() -> GitLabClient:
    """Get GitLab client using singleton manager"""
    config = GitLabConfig(
        url=os.getenv("GITLAB_URL", DEFAULT_GITLAB_URL),
        private_token=os.getenv("GITLAB_PRIVATE_TOKEN"),
        oauth_token=os.getenv("GITLAB_OAUTH_TOKEN")
    )
    return client_manager.get_client(config)


_TOOLS = {tool.name: tool for tool in TOOLS}


async def handle_list_tools() -> List[types.Tool]:
    return list(_TOOLS.values())


async def handle_call_tool(
    name: str, arguments: dict | None
) -> List[types.ContentBlock]:
    """Handle tool execution with comprehensive error handling"""
    try:
        client = get_gitlab_client()
        
        # Check if tool exists
        handler = TOOL_HANDLERS.get(name)
        if not handler:
            raise ValueError(f"Unknown tool: {name}")
        
        # Execute the handler
        result = handler(client, arguments)
        
        # Truncate response if too large
        result = truncate_response(result, MAX_RESPONSE_SIZE)
        
        return [types.TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
        
    except gitlab.exceptions.GitlabAuthenticationError as e:
        logger.error(f"Authentication failed: {e}")
        error_response = sanitize_error(e, ERROR_AUTH_FAILED)
        return [types.TextContent(type="text", text=json.dumps(error_response, indent=2))]
    except gitlab.exceptions.GitlabGetError as e:
        response_code = getattr(e, 'response_code', None)
        if response_code == 404:
            logger.warning(f"Resource not found: {e}")
            error_response = sanitize_error(e, ERROR_NOT_FOUND)
        elif response_code == 429:
            logger.warning(f"Rate limit exceeded: {e}")
            error_response = sanitize_error(e, ERROR_RATE_LIMIT)
        else:
            logger.error(f"GitLab API error: {e}")
            error_response = sanitize_error(e)
        return [types.TextContent(type="text", text=json.dumps(error_response, indent=2))]
    except gitlab.exceptions.GitlabError as e:
        logger.error(f"General GitLab error: {e}")
        error_response = sanitize_error(e)
        return [types.TextContent(type="text", text=json.dumps(error_response, indent=2))]
    except ValueError as e:
        logger.warning(f"Invalid input: {e}")
        error_response = sanitize_error(e, ERROR_INVALID_INPUT)
        return [types.TextContent(type="text", text=json.dumps(error_response, indent=2))]
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        error_response = sanitize_error(e, ERROR_GENERIC)
        return [types.TextContent(type="text", text=json.dumps(error_response, indent=2))]


async def _list_tools(_context, _params) -> types.ListToolsResult:
    return types.ListToolsResult(tools=await handle_list_tools())


async def _call_tool(_context, params: types.CallToolRequestParams) -> types.CallToolResult:
    # The SDK 2 low-level server delegates input validation to its callbacks.
    tool = _TOOLS.get(params.name)
    arguments = params.arguments or {}
    if tool is None or not Draft202012Validator(tool.input_schema).is_valid(arguments):
        return types.CallToolResult(
            is_error=True,
            content=[types.TextContent(type="text", text=ERROR_INVALID_INPUT)],
        )
    return types.CallToolResult(content=await handle_call_tool(params.name, arguments))


server = Server(
    "mcp-gitlab",
    version=__version__,
    on_list_tools=_list_tools,
    on_call_tool=_call_tool,
)


async def main():
    """Run the robust MCP GitLab server"""
    try:
        logger.info("Starting robust MCP GitLab server...")
        
        if not (os.getenv("GITLAB_PRIVATE_TOKEN") or os.getenv("GITLAB_OAUTH_TOKEN")):
            logger.warning(ERROR_NO_TOKEN)
        
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            logger.info("Server streams initialized")
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options(),
            )
    except Exception as e:
        logger.error(f"Server error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise


if __name__ == "__main__":
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
