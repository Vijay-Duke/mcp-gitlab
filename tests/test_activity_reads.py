"""Regression tests for cross-project activity reads with real SDK error types."""

from types import SimpleNamespace
from unittest.mock import Mock

import gitlab
import pytest
from gitlab.exceptions import GitlabGetError, GitlabListError
from gitlab.v4.objects import ProjectMergeRequestDiscussion

from mcp_gitlab.gitlab_client import GitLabClient


@pytest.fixture
def client():
    client = GitLabClient.__new__(GitLabClient)
    client.gl = Mock()
    client.get_user_by_username = Mock(return_value={"username": "ada"})
    return client


@pytest.mark.parametrize("report", ["get_user_merge_commits", "get_user_code_changes_summary"])
def test_commit_reports_continue_after_denied_project_and_missing_commit(client, caplog, report):
    inaccessible, project = Mock(), Mock(id=1)
    client.gl.projects.list.return_value = [inaccessible, project]
    inaccessible.commits.list.side_effect = GitlabListError("private project", response_code=403)
    project.commits.list.return_value = [SimpleNamespace(id="missing"), SimpleNamespace(id="merge")]
    project.commits.get.side_effect = [
        GitlabGetError("private commit", response_code=404),
        SimpleNamespace(parent_ids=["one", "two"], stats={"additions": 7, "deletions": 2}),
    ]

    result = getattr(client, report)("ada", since="2026-01-01", until="2026-02-01", per_page=10)

    kwargs = project.commits.list.call_args.kwargs
    assert kwargs["author"] == "ada"
    assert kwargs["since"] == "2026-01-01"
    assert kwargs["until"] == "2026-02-01"
    assert kwargs["per_page"] == 10
    if report == "get_user_merge_commits":
        assert result["total_count"] == 1
        assert result["merge_commits"][0]["parent_count"] == 2
        assert kwargs["page"] == 1
    else:
        assert result["summary"]["total_changes"] == 9
        assert result["commits"][0]["id"] == "merge"
        assert kwargs["with_stats"] is True
    assert caplog.text.count("results are partial") == 2
    assert "private" not in caplog.text


@pytest.mark.parametrize(
    "report,manager,kind",
    [("get_user_issue_comments", "issues", "issue"), ("get_user_mr_comments", "mergerequests", "merge_request")],
)
def test_comments_filter_authors_sort_then_paginate_across_projects(client, caplog, report, manager, kind):
    first, denied, last = Mock(id=1), Mock(id=2), Mock(id=3)
    client.gl.projects.list.return_value = [first, denied, last]
    inaccessible, issue, other = Mock(), Mock(iid=1), Mock(iid=2)
    getattr(first, manager).list.return_value = [inaccessible, issue]
    getattr(denied, manager).list.side_effect = GitlabListError("private project", response_code=403)
    getattr(last, manager).list.return_value = [other]
    inaccessible.notes.list.side_effect = GitlabListError("private notes", response_code=404)
    issue.notes.list.return_value = [
        SimpleNamespace(id=1, author=SimpleNamespace(username="ada"), body="a" * 501, created_at="2026-02-01"),
        SimpleNamespace(id=2, author={"username": "other"}, body="ignore", created_at="2026-02-03"),
        SimpleNamespace(id=3, author={"username": "ada"}, body="ignore", created_at="2026-01-31"),
    ]
    other.notes.list.return_value = [
        {"id": 4, "author": {"username": "ada"}, "body": "recent", "created_at": "2026-02-03"}
    ]

    result = getattr(client, report)("ada", since="2026-02-01", until="2026-02-03", per_page=1, page=2)

    assert result["total_count"] == 2
    assert len(result["comments"]) == 1
    [comment] = result["comments"]
    assert comment["id"] == comment[kind]["iid"] == comment["project"]["id"] == 1
    assert comment["body"] == "a" * 500 + "..."
    assert caplog.text.count("results are partial") == 2
    assert "private" not in caplog.text


@pytest.mark.parametrize(
    "report,key",
    [("get_user_discussion_threads", "discussion_threads"), ("get_user_resolved_threads", "resolved_threads")],
)
def test_discussions_support_embedded_json_and_skip_inaccessible_resources(client, caplog, report, key):
    denied, project = Mock(), Mock(id=3)
    client.gl.projects.list.return_value = [denied, project]
    denied.mergerequests.list.side_effect = GitlabListError("private project", response_code=403)
    missing, mr = Mock(), Mock(iid=12)
    project.mergerequests.list.return_value = [missing, mr]
    missing.discussions.list.side_effect = GitlabListError("private discussion", response_code=404)
    start = {
        "author": {"username": "ada"},
        "body": "x" * 301,
        "created_at": "2026-01-01",
        "resolved": True,
        "resolved_by": {"username": "ada"},
        "resolved_at": "2026-01-03",
    }
    mr.discussions.list.return_value = [
        SimpleNamespace(id="empty", notes=[]),
        SimpleNamespace(id="done", notes=[start, {"system": True, "author": {"username": "ada"}, "body": "resolved"}]),
        SimpleNamespace(id="open", notes=[{"author": {"username": "ada"}}]),
    ]
    kwargs = {"thread_status": "resolved"} if key == "discussion_threads" else {"since": "2026-01-03"}

    result = getattr(client, report)("ada", **kwargs)

    assert result["total_count"] == 1
    [thread] = result[key]
    assert thread["id"] == "done"
    assert thread["notes_count"] == 2
    assert thread["merge_request"]["iid"] == 12
    if key == "discussion_threads":
        assert thread["first_note"]["body"] == "x" * 300 + "..."
    else:
        assert thread["resolved_at"] == "2026-01-03"
    assert caplog.text.count("results are partial") == 2
    assert "private" not in caplog.text


def test_system_note_resolution_respects_author_and_time_window(client):
    mr = Mock()
    client.gl.projects.get.return_value.mergerequests.list.return_value = [mr]
    notes = [
        SimpleNamespace(system=True, author={"username": "ada"}, created_at=date, body=body)
        for date, body in [("2025", "resolved"), ("2026", "unresolved"), ("2027", "Resolved all threads")]
    ]
    mr.discussions.list.return_value = [SimpleNamespace(id="one", resolved=True, notes=notes)]
    result = client.get_user_resolved_threads("ada", project_id="42", since="2026", until="2027")
    assert result["resolved_threads"][0]["resolved_at"] == "2027"
    assert result["total_count"] == 1
    assert client.get_user_resolved_threads("someone", project_id="42")["total_count"] == 0
    client.gl.projects.list.assert_not_called()


@pytest.mark.parametrize("error", [RuntimeError("bug"), GitlabListError("unavailable", response_code=503)])
def test_activity_does_not_disguise_unexpected_errors_as_empty_results(client, error):
    client.gl.projects.get.return_value.issues.list.side_effect = error
    with pytest.raises(type(error)) as caught:
        client.get_user_issue_comments("ada", project_id="one")
    assert caught.value is error


def test_real_sdk_discussion_reads_embedded_notes_without_requesting_them(client):
    project = gitlab.Gitlab("http://127.0.0.1").projects.get(42, lazy=True)
    mr = project.mergerequests.get(17, lazy=True)
    note = {
        "id": 11,
        "author": {"username": "ada"},
        "body": "Reviewed",
        "resolved": True,
        "resolved_by": {"username": "ada"},
        "resolved_at": "2026-01-03",
    }
    discussion = ProjectMergeRequestDiscussion(mr.discussions, {"id": "done", "notes": [note]})
    project_api = client.gl.projects.get.return_value
    mr_api = project_api.mergerequests.get.return_value
    project_api.mergerequests.list.return_value = [mr_api]
    mr_api.discussions.list.return_value = [discussion]

    threads = client.get_user_discussion_threads("ada", project_id="42")
    assert threads["discussion_threads"][0]["first_note"]["body"] == "Reviewed"
    resolved = client.get_user_resolved_threads("ada", project_id="42")
    assert resolved["resolved_threads"][0]["resolved_at"] == "2026-01-03"
    result = client.get_merge_request_discussions("42", 17)
    assert result["discussions"][0]["notes"][0]["id"] == 11
