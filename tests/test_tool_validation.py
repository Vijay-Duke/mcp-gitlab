"""Offline tests for tool decorators, argument checks and response rendering."""

from unittest.mock import AsyncMock, Mock

import pytest
from gitlab.exceptions import GitlabGetError
from mcp import types

from mcp_gitlab.decorators import format_response, gitlab_tool
from mcp_gitlab.validation import validate_tool_args


def request(**arguments):
    return types.CallToolRequest(params=types.CallToolRequestParams(name="read", arguments=arguments))


@pytest.mark.asyncio
async def test_required_optional_unexpected_and_valid_tool_arguments():
    handler = AsyncMock(return_value=types.CallToolResult(content=[]))
    read = validate_tool_args({"name": str}, {"page": int})(handler)
    assert "Missing required argument: name" in (await read(request())).content[0].text
    assert "expected str" in (await read(request(name=5))).content[0].text
    assert "expected int" in (await read(request(name="Ada", page="2"))).content[0].text
    assert "Unexpected arguments: a, z" in (await read(request(name="Ada", z=1, a=2))).content[0].text
    handler.assert_not_awaited()
    valid = request(name="Ada", page=1)
    assert (await read(valid)).content == []
    handler.assert_awaited_once_with(valid)


@pytest.mark.asyncio
async def test_pagination_checks_precede_dispatch_and_api_errors_stay_private(caplog):
    client = Mock()
    handler = AsyncMock(side_effect=GitlabGetError("sensitive response body", response_code=403))
    read = gitlab_tool(requires_auth=False, paginated=True, max_per_page=30)(handler)
    assert "positive integer" in (await read(client, request(page=0))).content[0].text
    assert "between 1 and 30" in (await read(client, request(per_page=31))).content[0].text
    handler.assert_not_awaited()
    response = await read(client, request(per_page=30))
    assert "Access denied" in response.content[0].text
    assert "sensitive response body" not in caplog.text
    client.is_authenticated.assert_not_called()


def test_list_and_dictionary_display_rules():
    assert format_response([]).content[0].text == "No results found."
    assert format_response(list(range(52))).content[0].text.endswith("49\n\n... and 2 more items")
    fields = {"small": [1, 2], "long": [1, 2, 3, 4], "count": 6}
    assert format_response(fields).content[0].text == "small: 1, 2\nlong: list\ncount: 6"
    assert format_response(fields, "{data[count]} total").content[0].text == "6 total"
