"""Validation utilities for tool arguments."""

import functools
import logging
from collections.abc import Awaitable, Callable
from itertools import chain
from typing import Any

from mcp import types

logger = logging.getLogger(__name__)

Handler = Callable[[types.CallToolRequest], Awaitable[types.CallToolResult]]


def _argument_error(arguments: dict[str, Any], required: dict[str, type], optional: dict[str, type]) -> str | None:
    for name, expected in chain(required.items(), optional.items()):
        if name not in arguments:
            if name in required:
                return f"Missing required argument: {name}"
            continue
        value = arguments[name]
        if not isinstance(value, expected):
            return f"Invalid type for argument '{name}': expected {expected.__name__}, got {type(value).__name__}"
    unexpected = arguments.keys() - required.keys() - optional.keys()
    if unexpected:
        return f"Unexpected arguments: {', '.join(sorted(unexpected))}"
    return None


def validate_tool_args(
    required_args: dict[str, type] | None = None,
    optional_args: dict[str, type] | None = None,
) -> Callable[[Handler], Handler]:
    """
    Decorator to validate tool arguments at runtime.

    Args:
        required_args: Dict mapping required argument names to their expected types
        optional_args: Dict mapping optional argument names to their expected types

    Returns:
        Decorated function that validates arguments before execution
    """
    required_args = required_args or {}
    optional_args = optional_args or {}

    def decorator(func: Handler) -> Handler:
        @functools.wraps(func)
        async def wrapper(request: types.CallToolRequest) -> types.CallToolResult:
            error = _argument_error(request.params.arguments or {}, required_args, optional_args)
            if error:
                return types.CallToolResult(content=[types.TextContent(type="text", text=error)])
            return await func(request)

        return wrapper

    return decorator


def validate_gitlab_id(value: object) -> bool:
    """Validate GitLab project/user/group ID."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value > 0
    if isinstance(value, str):
        return value.strip() != "" and (value.isdigit() or "/" in value)
    return False


def validate_pagination_params(arguments: dict[str, Any]) -> str | None:
    """
    Validate pagination parameters.

    Returns:
        Error message if validation fails, None if validation passes
    """
    page = arguments.get("page")
    per_page = arguments.get("per_page")

    if page is not None and (not isinstance(page, int) or page < 1):
        return "Page must be a positive integer"

    if per_page is not None and (not isinstance(per_page, int) or per_page < 1 or per_page > 100):
        return "Per page must be an integer between 1 and 100"

    return None
