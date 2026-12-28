"""Exercise the real handler/client boundary without a GitLab connection."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from mcp_gitlab import tool_handlers as handlers
from mcp_gitlab.gitlab_client import GitLabClient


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
    project.releases.list.assert_called_once_with(get_all=False, per_page=5, page=2, order_by="released_at", sort="asc")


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
    pipeline.jobs.list.return_value = [SimpleNamespace(stage="build", status="success") for _ in range(20)] + [
        SimpleNamespace(stage="deploy", status="failed")
    ]
    result = handlers.handle_summarize_pipeline(client, {"project_id": "42", "pipeline_id": 10, "max_length": 25})
    assert result["jobs_summary"] == {"passed": 20, "failed": 1, "total": 21, "running": 0}
    assert len(result["jobs"]) == 20
    assert "deploy" in result["stages"]
    assert 0 < len(result["summary"]) <= 25


def test_tag_and_pipeline_embedded_metadata(client_and_project):
    client, project = client_and_project
    project.tags.list.return_value = [
        SimpleNamespace(name="v1", commit={"id": "abc"}, release=SimpleNamespace(tag_name="v1")),
        SimpleNamespace(name="v2", commit=SimpleNamespace(id="def")),
    ]
    first, second = client.get_tags("42")
    assert first["commit"]["id"] == "abc"
    assert first["release"]["tag_name"] == "v1"
    assert second["commit"]["id"] == "def"
    assert second["release"] is None

    pipeline = project.pipelines.get.return_value
    pipeline.user = {"username": "ada", "name": "Ada"}
    pipeline.jobs.list.return_value = [SimpleNamespace(status=state) for state in ("pending", "running", "skipped")]
    summary = client.summarize_pipeline("42", 1)
    assert summary["user"] == pipeline.user
    assert summary["jobs_summary"] == {"total": 3, "passed": 0, "failed": 0, "running": 2}


def test_contributions_keep_action_target_pairs_separate(client_and_project):
    client, _ = client_and_project
    user = client.gl.users.get.return_value
    user.events.list.return_value = [
        SimpleNamespace(action_name="created", target_type="Issue"),
        SimpleNamespace(action_name="created", target_type="MergeRequest"),
        SimpleNamespace(action_name="created", target_type="MergeRequest"),
        SimpleNamespace(action_name="closed", target_type="MergeRequest"),
        SimpleNamespace(action_name="pushed"),
    ]
    summary = client.get_user_contributions_summary(user_id="1", since="2026-01-01", until="2026-02-01")
    user.events.list.assert_called_once_with(get_all=False, per_page=100, after="2026-01-01", before="2026-02-01")
    assert summary["contributions"] == {
        "commits": {"count": 1},
        "issues": {"created": 1, "closed": 0},
        "merge_requests": {"created": 2, "merged": 0},
    }
    assert summary["activity_summary"]["total_events"] == 5


def test_preview_checks_all_paths_before_reading_the_project(client_and_project):
    from gitlab.exceptions import GitlabGetError

    client, project = client_and_project
    actions = [{"action": "create", "file_path": "new"}, {"action": "delete", "file_path": "old"}]
    assert not client.safe_preview_commit("42", "main", "msg", [*actions, {"action": "create"}])["valid"]
    client.gl.projects.get.assert_not_called()

    project.files.get.side_effect = [GitlabGetError(response_code=404), GitlabGetError(response_code=404)]
    preview = client.safe_preview_commit("42", "main", "msg", actions)
    assert [item["valid"] for item in preview["preview_results"]] == [True, False]
    assert not preview["valid"]

    project.files.get.side_effect = GitlabGetError("private details", response_code=403)
    denied = client.safe_preview_commit("42", "main", "msg", actions[:1])
    assert not denied["valid"]
    assert "private details" not in str(denied)
    project.commits.create.assert_not_called()
