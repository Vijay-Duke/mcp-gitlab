"""Decorator utilities to reduce boilerplate in tool handlers."""

import functools
import logging
from collections.abc import Awaitable, Callable
from typing import Any

import gitlab
from mcp import types

from .gitlab_client import GitLabClient

logger = logging.getLogger(__name__)

Handler = Callable[[GitLabClient, types.CallToolRequest], Awaitable[types.CallToolResult]]


def _text_result(text: str) -> types.CallToolResult:
    return types.CallToolResult(content=[types.TextContent(type="text", text=text)])


def _pagination_error(arguments: dict[str, Any], max_per_page: int) -> str | None:
    page = arguments.get("page", 1)
    per_page = arguments.get("per_page", 20)
    if not isinstance(page, int) or page < 1:
        return "Page must be a positive integer"
    if not isinstance(per_page, int) or not 1 <= per_page <= max_per_page:
        return f"Per page must be an integer between 1 and {max_per_page}"
    return None


async def _invoke_tool(
    func: Handler,
    client: GitLabClient,
    request: types.CallToolRequest,
    *,
    requires_auth: bool,
    paginated: bool,
    max_per_page: int,
) -> types.CallToolResult:
    try:
        if requires_auth and not client.is_authenticated():
            return _text_result("GitLab authentication required. Please configure your GitLab token.")
        if paginated:
            error = _pagination_error(request.params.arguments or {}, max_per_page)
            if error:
                return _text_result(error)
        return await func(client, request)
    except gitlab.GitlabAuthenticationError:
        logger.error("GitLab authentication failed")
        return _text_result("GitLab authentication failed. Please check your token and permissions.")
    except gitlab.GitlabGetError as exc:
        logger.error("GitLab resource request failed")
        messages = {
            404: "Resource not found. Please check the ID or path provided.",
            403: "Access denied. You don't have permission to access this resource.",
        }
        return _text_result(messages.get(exc.response_code or 0, "GitLab API error."))
    except Exception:
        logger.error("Unexpected error in %s", func.__name__)
        return _text_result("An unexpected error occurred.")


def gitlab_tool(
    requires_auth: bool = True,
    paginated: bool = False,
    max_per_page: int = 100,
) -> Callable[[Handler], Handler]:
    """
    Decorator to handle common GitLab tool patterns.

    Args:
        requires_auth: Whether the tool requires GitLab authentication
        paginated: Whether the tool supports pagination
        max_per_page: Maximum items per page for paginated requests

    Returns:
        Decorated function with common error handling and client setup
    """

    def decorator(func: Handler) -> Handler:
        @functools.wraps(func)
        async def wrapper(
            client: GitLabClient,
            request: types.CallToolRequest,
        ) -> types.CallToolResult:
            return await _invoke_tool(
                func, client, request, requires_auth=requires_auth, paginated=paginated, max_per_page=max_per_page
            )

        return wrapper

    return decorator


def _format_field(value: Any) -> str:
    if isinstance(value, (str, int, float, bool, type(None))):
        return str(value)
    if isinstance(value, (list, tuple)) and len(value) <= 3:
        return ", ".join(str(item) for item in value)
    return type(value).__name__


def _response_text(data: Any, template: str | None) -> str:
    if template:
        return template.format(data=data)
    if isinstance(data, dict):
        return "\n".join(f"{key}: {_format_field(value)}" for key, value in data.items())
    if not isinstance(data, (list, tuple)):
        return str(data)
    if not data:
        return "No results found."
    text = "\n".join(str(item) for item in data[:50])
    if len(data) > 50:
        text += f"\n\n... and {len(data) - 50} more items"
    return text


def format_response(
    data: Any,
    template: str | None = None,
    max_length: int = 10000,
) -> types.CallToolResult:
    """
    Format response data consistently.

    Args:
        data: Data to format
        template: Optional template string for formatting
        max_length: Maximum response length before truncation

    Returns:
        Formatted CallToolResult
    """
    try:
        text = _response_text(data, template)
        if len(text) > max_length:
            text = text[: max_length - 50] + "\n\n[Response truncated due to length]"
        return _text_result(text)
    except Exception:
        logger.error("Error formatting response")
        return _text_result("Error formatting response.")
