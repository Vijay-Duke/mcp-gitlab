"""Regression tests for the GitLab API retry decorator."""

from unittest.mock import Mock, call, patch

import pytest
from gitlab.exceptions import GitlabHttpError

from mcp_gitlab.utils import retry_on_error


def test_negative_retries_cannot_silently_skip_the_request():
    with pytest.raises(ValueError, match="max_retries"):
        retry_on_error(max_retries=-1)


@patch("mcp_gitlab.utils.time.sleep")
def test_retry_keeps_arguments_and_caps_delay(sleep):
    request = Mock(side_effect=[GitlabHttpError("busy"), GitlabHttpError("busy"), "done"])

    @retry_on_error(max_retries=2, delay=2, backoff_factor=2, max_delay=3)
    def read(project: int, *, page: int) -> str:
        return request(project, page=page)

    assert read(42, page=3) == "done"
    assert request.call_args_list == [call(42, page=3)] * 3
    assert sleep.call_args_list == [call(2), call(3)]


@pytest.mark.parametrize("code,retries", [(429, 2), (503, 0)])
@patch("mcp_gitlab.utils.time.sleep")
def test_rate_limits_and_no_retry_preserve_the_original_error(sleep, code, retries):
    original = GitlabHttpError("unavailable", response_code=code)

    @retry_on_error(max_retries=retries)
    def read() -> None:
        raise original

    with pytest.raises(GitlabHttpError) as caught:
        read()
    assert caught.value is original
    sleep.assert_not_called()
