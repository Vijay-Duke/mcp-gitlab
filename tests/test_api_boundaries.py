"""Offline regression tests for SDK responses and read-only tool dispatch."""

from types import SimpleNamespace
from unittest.mock import Mock, patch

import gitlab
import pytest
from mcp import types

from mcp_gitlab.decorators import gitlab_tool
from mcp_gitlab.git_detector import GitDetector
from mcp_gitlab.gitlab_client import GitLabClient, GitLabConfig
from mcp_gitlab.rate_limiter import RateLimitConfig, RateLimiter
from mcp_gitlab.server import _call_tool
from mcp_gitlab.tool_handlers import get_project_id_or_detect
from mcp_gitlab.utils import timed_cache
from mcp_gitlab.validation import validate_gitlab_id


@pytest.fixture
def client():
    instance = GitLabClient.__new__(GitLabClient)
    instance.gl = Mock()
    instance.config = GitLabConfig()
    return instance


def test_artifact_metadata_does_not_download_the_archive(client):
    job = client.gl.projects.get.return_value.jobs.get.return_value
    job.attributes = {"artifacts": [{"filename": "build.zip", "size": 13, "file_type": "archive"}]}
    result = client.download_job_artifact("group/example", 4)
    assert result["artifacts"] == [{"filename": "build.zip", "size": 13}]
    job.artifacts.assert_not_called()


def test_snippet_preview_decodes_bytes_and_checks_author_before_reading(client):
    client.gl.users.list.return_value = [SimpleNamespace(id=1, username="ada")]
    client.gl.snippets.list.return_value = [
        SimpleNamespace(id=8, author={"id": 2}),
        SimpleNamespace(
            id=9,
            author={"id": 1},
            title="Sample",
            file_name="notes",
            visibility="private",
            created_at=None,
            updated_at=None,
            web_url=None,
        ),
    ]
    preview = "ö" * 500
    client.gl.snippets.get.return_value.content.return_value = (preview + "!").encode()
    snippets = client.get_user_snippets("ada")["snippets"]
    assert len(snippets) == 1
    assert snippets[0]["content_preview"] == preview + "..."
    assert snippets[0]["content_size"] == 1001
    client.gl.snippets.get.assert_called_once_with(9)


@pytest.mark.asyncio
async def test_advertised_batch_format_dispatches_without_changing_arguments(client):
    import json

    project = client.gl.projects.get.return_value
    project.issues.list.return_value = []
    project.mergerequests.list.return_value = []
    project.commits.list.return_value = []
    args = {
        "project_id": "group/project",
        "operations": [
            {"name": "issues", "tool": "gitlab_list_issues", "arguments": {"state": "closed"}},
            {"name": "mrs", "tool": "gitlab_list_merge_requests", "arguments": {}},
            {"name": "history", "tool": "gitlab_list_commits", "arguments": {"page": 2}},
        ],
    }
    params = types.CallToolRequestParams(name="gitlab_batch_operations", arguments=args)
    with patch("mcp_gitlab.server.get_gitlab_client", return_value=client):
        response = await _call_tool(None, params)
    assert not response.is_error
    result = json.loads(response.content[0].text)
    assert result["success_count"] == 3
    assert [item["name"] for item in result["results"]] == ["issues", "mrs", "history"]
    assert project.issues.list.call_args.kwargs["state"] == "closed"
    project.mergerequests.list.assert_called_once()
    assert project.commits.list.call_args.kwargs["page"] == 2
    assert args["operations"][0]["arguments"] == {"state": "closed"}


@pytest.mark.parametrize("invalid", [None, {}, {"type": "create_commit"}, {"tool": "gitlab_batch_operations"}])
def test_batch_rejects_nonreaders_and_obeys_stop_on_error(client, invalid):
    operations = [invalid, {"type": "list_issues", "params": {"state": "all"}}]
    client.gl.projects.get.return_value.issues.list.return_value = []
    stopped = client.batch_operations("42", operations)
    assert stopped["executed_count"] == 1
    assert stopped["success_count"] == 0
    client.gl.projects.get.assert_not_called()
    continued = client.batch_operations("42", operations, stop_on_error=False)
    assert continued["executed_count"] == 2
    assert continued["success_count"] == 1
    assert operations[1]["params"] == {"state": "all"}


def test_batch_api_error_is_sanitized_and_other_reads_continue(client):
    project = client.gl.projects.get.return_value
    project.issues.get.side_effect = gitlab.exceptions.GitlabGetError("Private detail")
    project.files.get.return_value = SimpleNamespace(content="ok")
    operations = [
        {"type": "get_issue", "params": {"issue_iid": 5}},
        {"type": "get_file_content", "params": {"file_path": "README.md"}},
    ]
    result = client.batch_operations("42", operations, stop_on_error=False)
    assert result["success_count"] == 1
    assert "Private detail" not in str(result)
    project.files.get.assert_called_once_with(file_path="README.md", ref="HEAD")


def test_unexpected_api_response_is_handled(client):
    project = client.gl.projects.get.return_value
    project.repository_compare.return_value = object()
    assert "error" in client.compare_refs("42", "before", "after")
    assert "error" in client.smart_diff("42", "before", "after")
    assert "error" in client.cherry_pick_commit("42", "abc", "branch")
    assert "error" in client.get_merge_request_changes("42", 12)
    assert "error" in client.summarize_merge_request("42", 12)


def test_diff_limit_uses_utf8_bytes(client):
    project = client.gl.projects.get.return_value
    project.repository_compare.return_value = {"diffs": [{"diff": "éé"}]}
    result = client.smart_diff("42", "before", "after", max_file_size=3)
    assert "too large" in result["diffs"][0]["diff"]


def test_project_detection_does_not_pollute_cached_project_or_expose_url_credentials(client, tmp_path):
    repo = tmp_path / ".git"
    repo.mkdir()
    (repo / "config").write_text('[remote "origin"]\nurl = https://user:secret@gitlab.com/a/b.git?token=secret\n')
    client.gl.projects.get.return_value = SimpleNamespace(id=42)
    detected = client.get_project_from_git(str(tmp_path))
    assert detected["git_info"]["remote_url"] == "https://gitlab.com/a/b.git"
    assert "git_info" not in client.get_project("a/b")
    assert not GitDetector.is_gitlab_url("https://a.www.gitlab.com/a/b.git", "a.gitlab.com")
    assert get_project_id_or_detect(client, {"project_id": 42}) == "42"
    with patch.object(client, "get_project_from_git", return_value=detected):
        assert get_project_id_or_detect(client, {}) == "42"


def test_timed_cache_maintains_controls_and_expires():
    with patch("mcp_gitlab.utils.time.monotonic", return_value=100) as clock:
        get = Mock(return_value=1)

        @timed_cache(5)
        def cached(key: str) -> int:
            return get(key)

        assert cached("one") == cached("one") == 1
        assert cached.cache_info().hits == 1
        clock.return_value = 105
        get.return_value = 2
        assert cached("one") == 2
        cached.cache_clear()
        assert cached.cache_info().currsize == 0


@pytest.mark.asyncio
async def test_authenticated_handler_uses_sdk_user(client):
    @gitlab_tool()
    async def read(_client, _request):
        return types.CallToolResult(content=[])

    request = types.CallToolRequest(params=types.CallToolRequestParams(name="read"))
    client.gl.user = None
    assert "authentication required" in (await read(client, request)).content[0].text
    client.gl.user = SimpleNamespace(id=42)
    assert (await read(client, request)).content == []


@pytest.mark.parametrize("value", [True, False, object(), None])
def test_untrusted_non_id_is_rejected(value):
    assert not validate_gitlab_id(value)


def test_quota_counts_only_complete_tokens():
    limiter = RateLimiter(RateLimitConfig(burst_size=2))
    with patch("mcp_gitlab.rate_limiter.time.time", return_value=100) as clock:
        assert limiter.check_rate_limit("client")[0]
        clock.return_value = 100.5
        assert limiter.check_rate_limit("client")[0]
        assert limiter.get_remaining_quota("client")["burst_remaining"] == 0
        clock.return_value = 101
        assert limiter.check_rate_limit("client")[0]
