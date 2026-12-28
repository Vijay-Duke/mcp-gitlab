"""Exercise the real handler/client boundary without a GitLab connection."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from mcp_gitlab.gitlab_client import GitLabClient
from mcp_gitlab import tool_handlers as handlers


@pytest.fixture
def client_and_project():
    client = GitLabClient.__new__(GitLabClient)
    client.gl = Mock()
    return client, client.gl.projects.get.return_value


def test_tags_forward_sorting(client_and_project):
    client, project = client_and_project
    project.tags.list.return_value = []
    args = {"project_id": "42", "order_by": "name", "sort": "asc"}
    assert handlers.handle_get_tags(client, args) == []
    project.tags.list.assert_called_once_with(get_all=False, per_page=50, order_by="name", sort="asc")


def test_release_page_and_sort(client_and_project):
    client, project = client_and_project
    project.releases.list.return_value = [
        SimpleNamespace(
            author={"id": 7, "username": "developer", "name": "Developer"},
            commit={"id": "abcd", "short_id": "ab"},
            assets={"links": [{"name": "manual"}]},
        )
    ]
    args = {"project_id": "42", "page": 2, "per_page": 5, "sort": "asc"}
    release = handlers.handle_list_releases(client, args)[0]
    assert release["author"]["username"] == "developer"
    assert release["commit"]["short_id"] == "ab"
    assert release["assets"] == {"links": [{"name": "manual"}], "sources": []}
    project.releases.list.assert_called_once_with(
        get_all=False, per_page=5, page=2, order_by="released_at", sort="asc"
    )


def test_discussion_page_keeps_note_data(client_and_project):
    client, project = client_and_project
    mr = project.mergerequests.get.return_value
    mr.discussions.list.return_value = [
        SimpleNamespace(id="abc", notes=[{"id": 5, "body": "Review", "author": {"username": "tester"}}])
    ]
    args = {"project_id": "42", "mr_iid": 12, "page": 2, "per_page": 5}
    result = handlers.handle_get_merge_request_discussions(client, args)
    mr.discussions.list.assert_called_once_with(get_all=False, per_page=5, page=2)
    note = result["discussions"][0]["notes"][0]
    assert note["body"] == "Review"
    assert note["author"]["username"] == "tester"


def test_auto_merge_is_not_reported_as_completed(client_and_project):
    client, project = client_and_project
    mr = project.mergerequests.get.return_value
    mr.merge.return_value = {"state": "opened", "merge_when_pipeline_succeeds": True}
    options = {
        "merge_when_pipeline_succeeds": True,
        "squash": True,
        "squash_commit_message": "Combine commits",
        "merge_commit_message": "Reviewed",
        "should_remove_source_branch": False,
    }
    result = handlers.handle_merge_merge_request(client, {"project_id": "42", "mr_iid": 7, **options})
    mr.merge.assert_called_once_with(**options)
    assert result["state"] == "opened"
    assert "merged successfully" not in result["message"]


def test_pipeline_counts_include_jobs_beyond_detail_limit(client_and_project):
    client, project = client_and_project
    pipeline = project.pipelines.get.return_value
    pipeline.jobs.list.return_value = [
        SimpleNamespace(stage="build", status="success") for _ in range(20)
    ] + [SimpleNamespace(stage="deploy", status="failed")]
    result = handlers.handle_summarize_pipeline(client, {"project_id": "42", "pipeline_id": 10, "max_length": 25})
    assert result["jobs_summary"] == {"passed": 20, "failed": 1, "total": 21, "running": 0}
    assert len(result["jobs"]) == 20
    assert "deploy" in result["stages"]
    assert 0 < len(result["summary"]) <= 25
