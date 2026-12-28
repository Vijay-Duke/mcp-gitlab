"""
Tool definitions for the MCP GitLab server.

This module contains the list of all tool definitions provided by the server.
It is separated from server.py to improve readability and maintainability.
"""

import mcp.types as types

from . import tool_descriptions as desc
from .constants import (
    DEFAULT_MAX_BODY_LENGTH,
    DEFAULT_PAGE_SIZE,
    MAX_PAGE_SIZE,
    SMALL_PAGE_SIZE,
    TOOL_ADD_ISSUE_COMMENT,
    TOOL_ADD_MR_COMMENT,
    TOOL_APPROVE_MR,
    TOOL_BATCH_OPERATIONS,
    TOOL_CHERRY_PICK_COMMIT,
    TOOL_CLOSE_MR,
    TOOL_COMPARE_REFS,
    TOOL_CREATE_COMMIT,
    TOOL_CREATE_SNIPPET,
    TOOL_DOWNLOAD_JOB_ARTIFACT,
    TOOL_GET_COMMIT,
    TOOL_GET_COMMIT_DIFF,
    TOOL_GET_CURRENT_PROJECT,
    TOOL_GET_CURRENT_USER,
    TOOL_GET_FILE_CONTENT,
    TOOL_GET_GROUP,
    TOOL_GET_ISSUE,
    TOOL_GET_MERGE_REQUEST,
    TOOL_GET_MR_APPROVALS,
    TOOL_GET_MR_CHANGES,
    TOOL_GET_MR_DISCUSSIONS,
    TOOL_GET_MR_NOTES,
    TOOL_GET_MY_PROFILE,
    TOOL_GET_PROJECT,
    TOOL_GET_SNIPPET,
    TOOL_GET_USER,
    TOOL_GET_USER_ACTIVITY_FEED,
    TOOL_GET_USER_CODE_CHANGES_SUMMARY,
    TOOL_GET_USER_COMMITS,
    TOOL_GET_USER_CONTRIBUTIONS_SUMMARY,
    TOOL_GET_USER_DETAILS,
    TOOL_GET_USER_DISCUSSION_THREADS,
    TOOL_GET_USER_ISSUE_COMMENTS,
    TOOL_GET_USER_MERGE_COMMITS,
    TOOL_GET_USER_MR_COMMENTS,
    TOOL_GET_USER_OPEN_ISSUES,
    TOOL_GET_USER_OPEN_MRS,
    TOOL_GET_USER_REPORTED_ISSUES,
    TOOL_GET_USER_RESOLVED_ISSUES,
    TOOL_GET_USER_RESOLVED_THREADS,
    TOOL_GET_USER_REVIEW_REQUESTS,
    TOOL_GET_USER_SNIPPETS,
    TOOL_LIST_BRANCHES,
    TOOL_LIST_COMMITS,
    TOOL_LIST_GROUP_PROJECTS,
    TOOL_LIST_GROUPS,
    TOOL_LIST_ISSUES,
    TOOL_LIST_MRS,
    TOOL_LIST_PIPELINE_JOBS,
    TOOL_LIST_PIPELINES,
    TOOL_LIST_PROJECT_HOOKS,
    TOOL_LIST_PROJECT_JOBS,
    TOOL_LIST_PROJECT_MEMBERS,
    TOOL_LIST_PROJECTS,
    TOOL_LIST_RELEASES,
    TOOL_LIST_REPOSITORY_TREE,
    TOOL_LIST_SNIPPETS,
    TOOL_LIST_TAGS,
    TOOL_LIST_USER_EVENTS,
    TOOL_MERGE_MR,
    TOOL_REBASE_MR,
    TOOL_RESOLVE_DISCUSSION,
    TOOL_SAFE_PREVIEW_COMMIT,
    TOOL_SEARCH_IN_PROJECT,
    TOOL_SEARCH_PROJECTS,
    TOOL_SEARCH_USER,
    TOOL_SMART_DIFF,
    TOOL_SUMMARIZE_ISSUE,
    TOOL_SUMMARIZE_MR,
    TOOL_SUMMARIZE_PIPELINE,
    TOOL_UPDATE_MR,
    TOOL_UPDATE_SNIPPET,
)

_USERNAME_DESCRIPTION = "Username string"
_PROJECT_SCOPE_DESCRIPTION = "Optional project scope filter"
_SORT_DESCRIPTION = "Sort order"

TOOLS: list[types.Tool] = [
    # Project Management
    types.Tool(
        name=TOOL_LIST_PROJECTS,
        description=desc.DESC_LIST_PROJECTS,
        input_schema={
            "type": "object",
            "properties": {
                "owned": {"type": "boolean", "description": desc.DESC_OWNED_PROJECTS, "default": False},
                "search": {"type": "string", "description": desc.DESC_SEARCH_TERM + " for projects"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_PROJECT,
        description=desc.DESC_GET_PROJECT,
        input_schema={
            "type": "object",
            "properties": {"project_id": {"type": "string", "description": desc.DESC_PROJECT_ID_REQUIRED}},
            "required": ["project_id"],
        },
    ),
    types.Tool(
        name=TOOL_GET_CURRENT_PROJECT,
        description=desc.DESC_GET_CURRENT_PROJECT,
        input_schema={"type": "object", "properties": {"path": {"type": "string", "description": desc.DESC_GIT_PATH}}},
    ),
    # Authentication & User Info
    types.Tool(
        name=TOOL_GET_CURRENT_USER,
        description=desc.DESC_GET_CURRENT_USER,
        input_schema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name=TOOL_GET_USER,
        description=desc.DESC_GET_USER,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "integer", "description": desc.DESC_USER_ID},
                "username": {"type": "string", "description": desc.DESC_USERNAME},
            },
        },
    ),
    # Group Management
    types.Tool(
        name=TOOL_LIST_GROUPS,
        description=desc.DESC_LIST_GROUPS,
        input_schema={
            "type": "object",
            "properties": {
                "search": {"type": "string", "description": desc.DESC_SEARCH_TERM + " for groups"},
                "owned": {"type": "boolean", "description": desc.DESC_OWNED_GROUPS, "default": False},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_GROUP,
        description=desc.DESC_GET_GROUP,
        input_schema={
            "type": "object",
            "properties": {
                "group_id": {"type": "string", "description": desc.DESC_GROUP_ID},
                "with_projects": {"type": "boolean", "description": desc.DESC_WITH_PROJECTS, "default": False},
            },
            "required": ["group_id"],
        },
    ),
    types.Tool(
        name=TOOL_LIST_GROUP_PROJECTS,
        description=desc.DESC_LIST_GROUP_PROJECTS,
        input_schema={
            "type": "object",
            "properties": {
                "group_id": {"type": "string", "description": desc.DESC_GROUP_ID},
                "search": {"type": "string", "description": desc.DESC_SEARCH_TERM + " for projects"},
                "include_subgroups": {"type": "boolean", "description": desc.DESC_INCLUDE_SUBGROUPS, "default": False},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["group_id"],
        },
    ),
    # Issues
    types.Tool(
        name=TOOL_LIST_ISSUES,
        description=desc.DESC_LIST_ISSUES,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "state": {
                    "type": "string",
                    "description": desc.DESC_STATE_ISSUE,
                    "enum": ["opened", "closed", "all"],
                    "default": "opened",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_ISSUE,
        description=desc.DESC_GET_ISSUE,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "issue_iid": {"type": "integer", "description": desc.DESC_ISSUE_IID},
            },
            "required": ["issue_iid"],
        },
    ),
    # Merge Requests
    types.Tool(
        name=TOOL_LIST_MRS,
        description=desc.DESC_LIST_MRS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "state": {
                    "type": "string",
                    "description": desc.DESC_STATE_MR,
                    "enum": ["opened", "closed", "merged", "all"],
                    "default": "opened",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_MERGE_REQUEST,
        description=desc.DESC_GET_MR,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
            },
            "required": ["mr_iid"],
        },
    ),
    types.Tool(
        name=TOOL_GET_MR_NOTES,
        description=desc.DESC_GET_MR_NOTES,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": SMALL_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
                "sort": {
                    "type": "string",
                    "description": desc.DESC_SORT_ORDER,
                    "enum": ["asc", "desc"],
                    "default": "asc",
                },
                "order_by": {
                    "type": "string",
                    "description": desc.DESC_ORDER_BY,
                    "enum": ["created_at", "updated_at"],
                    "default": "created_at",
                },
                "max_body_length": {
                    "type": "integer",
                    "description": desc.DESC_MAX_BODY_LENGTH,
                    "default": DEFAULT_MAX_BODY_LENGTH,
                    "minimum": 0,
                },
            },
            "required": ["mr_iid"],
        },
    ),
    # Repository Files
    types.Tool(
        name=TOOL_GET_FILE_CONTENT,
        description=desc.DESC_GET_FILE_CONTENT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "file_path": {"type": "string", "description": desc.DESC_FILE_PATH},
                "ref": {"type": "string", "description": desc.DESC_REF},
            },
            "required": ["file_path"],
        },
    ),
    types.Tool(
        name=TOOL_LIST_REPOSITORY_TREE,
        description=desc.DESC_LIST_TREE,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "path": {"type": "string", "description": desc.DESC_TREE_PATH, "default": ""},
                "ref": {"type": "string", "description": desc.DESC_REF},
                "recursive": {"type": "boolean", "description": desc.DESC_RECURSIVE, "default": False},
            },
        },
    ),
    # Snippets
    types.Tool(
        name=TOOL_LIST_SNIPPETS,
        description=desc.DESC_LIST_SNIPPETS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_SNIPPET,
        description=desc.DESC_GET_SNIPPET,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "snippet_id": {"type": "integer", "description": desc.DESC_SNIPPET_ID},
            },
            "required": ["snippet_id"],
        },
    ),
    types.Tool(
        name=TOOL_CREATE_SNIPPET,
        description=desc.DESC_CREATE_SNIPPET,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "title": {"type": "string", "description": desc.DESC_SNIPPET_TITLE},
                "file_name": {"type": "string", "description": desc.DESC_SNIPPET_FILE_NAME},
                "content": {"type": "string", "description": desc.DESC_SNIPPET_CONTENT},
                "description": {"type": "string", "description": desc.DESC_SNIPPET_DESCRIPTION},
                "visibility": {
                    "type": "string",
                    "description": desc.DESC_SNIPPET_VISIBILITY,
                    "enum": ["private", "internal", "public"],
                    "default": "private",
                },
            },
            "required": ["title", "file_name", "content"],
        },
    ),
    types.Tool(
        name=TOOL_UPDATE_SNIPPET,
        description=desc.DESC_UPDATE_SNIPPET,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "snippet_id": {"type": "integer", "description": desc.DESC_SNIPPET_ID},
                "title": {"type": "string", "description": desc.DESC_SNIPPET_TITLE},
                "file_name": {"type": "string", "description": desc.DESC_SNIPPET_FILE_NAME},
                "content": {"type": "string", "description": desc.DESC_SNIPPET_CONTENT},
                "description": {"type": "string", "description": desc.DESC_SNIPPET_DESCRIPTION},
                "visibility": {
                    "type": "string",
                    "description": desc.DESC_SNIPPET_VISIBILITY,
                    "enum": ["private", "internal", "public"],
                },
            },
            "required": ["snippet_id"],
        },
    ),
    # Commits
    types.Tool(
        name=TOOL_LIST_COMMITS,
        description=desc.DESC_LIST_COMMITS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "ref_name": {"type": "string", "description": desc.DESC_REF.replace("commit SHA", "tag name")},
                "since": {"type": "string", "description": desc.DESC_DATE_SINCE},
                "until": {"type": "string", "description": desc.DESC_DATE_UNTIL},
                "path": {"type": "string", "description": desc.DESC_PATH_FILTER},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_COMMIT,
        description=desc.DESC_GET_COMMIT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "commit_sha": {"type": "string", "description": desc.DESC_COMMIT_SHA},
                "include_stats": {"type": "boolean", "description": desc.DESC_INCLUDE_STATS, "default": False},
            },
            "required": ["commit_sha"],
        },
    ),
    types.Tool(
        name=TOOL_GET_COMMIT_DIFF,
        description=desc.DESC_GET_COMMIT_DIFF,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "commit_sha": {"type": "string", "description": "Commit SHA"},
            },
            "required": ["commit_sha"],
        },
    ),
    # Search
    types.Tool(
        name=TOOL_SEARCH_PROJECTS,
        description=desc.DESC_SEARCH_PROJECTS,
        input_schema={
            "type": "object",
            "properties": {
                "search": {"type": "string", "description": desc.DESC_SEARCH_TERM},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["search"],
        },
    ),
    types.Tool(
        name=TOOL_SEARCH_IN_PROJECT,
        description=desc.DESC_SEARCH_IN_PROJECT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "scope": {
                    "type": "string",
                    "description": desc.DESC_SEARCH_SCOPE,
                    "enum": ["issues", "merge_requests", "milestones", "notes", "wiki_blobs", "commits", "blobs"],
                },
                "search": {"type": "string", "description": desc.DESC_SEARCH_TERM},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["scope", "search"],
        },
    ),
    # Repository Info
    types.Tool(
        name=TOOL_LIST_BRANCHES,
        description=desc.DESC_LIST_BRANCHES,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": "Project ID or path (optional - auto-detects from git)"}
            },
        },
    ),
    types.Tool(
        name=TOOL_LIST_PIPELINES,
        description=desc.DESC_LIST_PIPELINES,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "ref": {"type": "string", "description": desc.DESC_BRANCH_TAG_REF},
            },
        },
    ),
    # User Events
    types.Tool(
        name=TOOL_LIST_USER_EVENTS,
        description=desc.DESC_LIST_USER_EVENTS,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": desc.DESC_USERNAME},
                "action": {
                    "type": "string",
                    "description": desc.DESC_ACTION_FILTER,
                    "enum": [
                        "commented",
                        "pushed",
                        "created",
                        "closed",
                        "opened",
                        "merged",
                        "joined",
                        "left",
                        "destroyed",
                        "expired",
                        "removed",
                        "deleted",
                        "approved",
                        "updated",
                        "uploaded",
                        "downloaded",
                    ],
                },
                "target_type": {
                    "type": "string",
                    "description": desc.DESC_TARGET_TYPE_FILTER,
                    "enum": [
                        "Note",
                        "Issue",
                        "MergeRequest",
                        "Commit",
                        "Project",
                        "Snippet",
                        "User",
                        "WikiPage",
                        "Milestone",
                        "Discussion",
                        "DiffNote",
                    ],
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
                "after": {"type": "string", "description": desc.DESC_DATE_AFTER},
                "before": {"type": "string", "description": desc.DESC_DATE_BEFORE},
            },
            "required": ["username"],
        },
    ),
    # MR Lifecycle Tools
    types.Tool(
        name=TOOL_UPDATE_MR,
        description=desc.DESC_UPDATE_MR,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
                "title": {"type": "string", "description": desc.DESC_TITLE},
                "description": {"type": "string", "description": desc.DESC_DESCRIPTION},
                "assignee_id": {"type": "integer", "description": desc.DESC_ASSIGNEE_ID},
                "assignee_ids": {"type": "array", "items": {"type": "integer"}, "description": desc.DESC_ASSIGNEE_IDS},
                "reviewer_ids": {"type": "array", "items": {"type": "integer"}, "description": desc.DESC_REVIEWER_IDS},
                "labels": {"type": "string", "description": desc.DESC_LABELS},
                "milestone_id": {"type": "integer", "description": desc.DESC_MILESTONE_ID},
                "state_event": {"type": "string", "description": desc.DESC_STATE_EVENT, "enum": ["close", "reopen"]},
                "remove_source_branch": {"type": "boolean", "description": desc.DESC_REMOVE_SOURCE_BRANCH},
                "squash": {"type": "boolean", "description": desc.DESC_SQUASH},
                "discussion_locked": {"type": "boolean", "description": desc.DESC_DISCUSSION_LOCKED},
                "allow_collaboration": {"type": "boolean", "description": desc.DESC_ALLOW_COLLABORATION},
                "target_branch": {"type": "string", "description": desc.DESC_TARGET_BRANCH},
            },
            "required": ["mr_iid"],
        },
    ),
    types.Tool(
        name=TOOL_CLOSE_MR,
        description=desc.DESC_CLOSE_MR,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
            },
            "required": ["mr_iid"],
        },
    ),
    types.Tool(
        name=TOOL_MERGE_MR,
        description=desc.DESC_MERGE_MR,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
                "merge_when_pipeline_succeeds": {
                    "type": "boolean",
                    "description": desc.DESC_MERGE_WHEN_PIPELINE_SUCCEEDS,
                    "default": False,
                },
                "should_remove_source_branch": {"type": "boolean", "description": desc.DESC_REMOVE_SOURCE_BRANCH},
                "merge_commit_message": {"type": "string", "description": desc.DESC_MERGE_COMMIT_MESSAGE},
                "squash_commit_message": {"type": "string", "description": desc.DESC_SQUASH_COMMIT_MESSAGE},
                "squash": {"type": "boolean", "description": desc.DESC_SQUASH},
            },
            "required": ["mr_iid"],
        },
    ),
    # Comment Tools
    types.Tool(
        name=TOOL_ADD_ISSUE_COMMENT,
        description=desc.DESC_ADD_ISSUE_COMMENT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "issue_iid": {"type": "integer", "description": desc.DESC_ISSUE_IID},
                "body": {"type": "string", "description": desc.DESC_COMMENT_BODY},
            },
            "required": ["issue_iid", "body"],
        },
    ),
    types.Tool(
        name=TOOL_ADD_MR_COMMENT,
        description=desc.DESC_ADD_MR_COMMENT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
                "body": {"type": "string", "description": desc.DESC_COMMENT_BODY},
            },
            "required": ["mr_iid", "body"],
        },
    ),
    # Approval Tools
    types.Tool(
        name=TOOL_APPROVE_MR,
        description=desc.DESC_APPROVE_MR,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
            },
            "required": ["mr_iid"],
        },
    ),
    types.Tool(
        name=TOOL_GET_MR_APPROVALS,
        description=desc.DESC_GET_MR_APPROVALS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
            },
            "required": ["mr_iid"],
        },
    ),
    # Repository Tools
    types.Tool(
        name=TOOL_LIST_TAGS,
        description=desc.DESC_LIST_TAGS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "order_by": {
                    "type": "string",
                    "description": desc.DESC_ORDER_BY_TAG,
                    "enum": ["name", "updated", "version", "semver"],
                    "default": "updated",
                },
                "sort": {
                    "type": "string",
                    "description": desc.DESC_SORT_ORDER,
                    "enum": ["asc", "desc"],
                    "default": "desc",
                },
            },
        },
    ),
    types.Tool(
        name=TOOL_CREATE_COMMIT,
        description=desc.DESC_CREATE_COMMIT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "branch": {"type": "string", "description": desc.DESC_BRANCH},
                "commit_message": {"type": "string", "description": desc.DESC_COMMIT_MESSAGE},
                "actions": {
                    "type": "array",
                    "description": desc.DESC_ACTIONS,
                    "items": {
                        "type": "object",
                        "properties": {
                            "action": {"type": "string", "enum": ["create", "update", "delete", "move"]},
                            "file_path": {"type": "string"},
                            "content": {"type": "string"},
                            "previous_path": {"type": "string"},
                            "encoding": {"type": "string", "enum": ["text", "base64"], "default": "text"},
                        },
                        "required": ["action", "file_path"],
                    },
                },
                "author_email": {"type": "string", "description": desc.DESC_AUTHOR_EMAIL},
                "author_name": {"type": "string", "description": desc.DESC_AUTHOR_NAME},
            },
            "required": ["branch", "commit_message", "actions"],
        },
    ),
    types.Tool(
        name=TOOL_COMPARE_REFS,
        description=desc.DESC_COMPARE_REFS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "from_ref": {"type": "string", "description": desc.DESC_FROM_REF},
                "to_ref": {"type": "string", "description": desc.DESC_TO_REF},
                "straight": {"type": "boolean", "description": desc.DESC_STRAIGHT, "default": False},
            },
            "required": ["from_ref", "to_ref"],
        },
    ),
    # Release and Member Tools
    types.Tool(
        name=TOOL_LIST_RELEASES,
        description=desc.DESC_LIST_RELEASES,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "order_by": {
                    "type": "string",
                    "description": desc.DESC_ORDER_BY,
                    "enum": ["released_at", "created_at"],
                    "default": "released_at",
                },
                "sort": {
                    "type": "string",
                    "description": desc.DESC_SORT_ORDER,
                    "enum": ["asc", "desc"],
                    "default": "desc",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_LIST_PROJECT_MEMBERS,
        description=desc.DESC_LIST_PROJECT_MEMBERS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "query": {"type": "string", "description": desc.DESC_QUERY},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_LIST_PROJECT_HOOKS,
        description=desc.DESC_LIST_PROJECT_HOOKS,
        input_schema={
            "type": "object",
            "properties": {"project_id": {"type": "string", "description": desc.DESC_PROJECT_ID}},
        },
    ),
    # MR Advanced Tools
    types.Tool(
        name=TOOL_GET_MR_DISCUSSIONS,
        description=desc.DESC_GET_MR_DISCUSSIONS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["mr_iid"],
        },
    ),
    types.Tool(
        name=TOOL_RESOLVE_DISCUSSION,
        description=desc.DESC_RESOLVE_DISCUSSION,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
                "discussion_id": {"type": "string", "description": desc.DESC_DISCUSSION_ID},
            },
            "required": ["mr_iid", "discussion_id"],
        },
    ),
    types.Tool(
        name=TOOL_GET_MR_CHANGES,
        description=desc.DESC_GET_MR_CHANGES,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
            },
            "required": ["mr_iid"],
        },
    ),
    # MR Operations Tools
    types.Tool(
        name=TOOL_REBASE_MR,
        description=desc.DESC_REBASE_MR,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
            },
            "required": ["mr_iid"],
        },
    ),
    types.Tool(
        name=TOOL_CHERRY_PICK_COMMIT,
        description=desc.DESC_CHERRY_PICK,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "commit_sha": {"type": "string", "description": desc.DESC_COMMIT_SHA},
                "branch": {"type": "string", "description": desc.DESC_BRANCH},
            },
            "required": ["commit_sha", "branch"],
        },
    ),
    # AI Helper Tools
    types.Tool(
        name=TOOL_SUMMARIZE_MR,
        description=desc.DESC_SUMMARIZE_MR,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "mr_iid": {"type": "integer", "description": desc.DESC_MR_IID},
                "max_length": {"type": "integer", "description": desc.DESC_MAX_LENGTH, "default": 500},
            },
            "required": ["mr_iid"],
        },
    ),
    types.Tool(
        name=TOOL_SUMMARIZE_ISSUE,
        description=desc.DESC_SUMMARIZE_ISSUE,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "issue_iid": {"type": "integer", "description": desc.DESC_ISSUE_IID},
                "max_length": {"type": "integer", "description": desc.DESC_MAX_LENGTH, "default": 500},
            },
            "required": ["issue_iid"],
        },
    ),
    types.Tool(
        name=TOOL_SUMMARIZE_PIPELINE,
        description=desc.DESC_SUMMARIZE_PIPELINE,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "pipeline_id": {"type": "integer", "description": desc.DESC_PIPELINE_ID},
                "max_length": {"type": "integer", "description": desc.DESC_MAX_LENGTH, "default": 500},
            },
            "required": ["pipeline_id"],
        },
    ),
    # Advanced Diff Tools
    types.Tool(
        name=TOOL_SMART_DIFF,
        description=desc.DESC_SMART_DIFF,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "from_ref": {"type": "string", "description": desc.DESC_FROM_REF},
                "to_ref": {"type": "string", "description": desc.DESC_TO_REF},
                "context_lines": {"type": "integer", "description": desc.DESC_CONTEXT_LINES, "default": 3},
                "max_file_size": {"type": "integer", "description": desc.DESC_MAX_FILE_SIZE, "default": 50000},
            },
            "required": ["from_ref", "to_ref"],
        },
    ),
    types.Tool(
        name=TOOL_SAFE_PREVIEW_COMMIT,
        description=desc.DESC_SAFE_PREVIEW_COMMIT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "branch": {"type": "string", "description": desc.DESC_BRANCH},
                "commit_message": {"type": "string", "description": desc.DESC_COMMIT_MESSAGE},
                "actions": {
                    "type": "array",
                    "description": desc.DESC_ACTIONS,
                    "items": {
                        "type": "object",
                        "properties": {
                            "action": {"type": "string", "enum": ["create", "update", "delete", "move"]},
                            "file_path": {"type": "string"},
                            "content": {"type": "string"},
                            "previous_path": {"type": "string"},
                            "encoding": {"type": "string", "enum": ["text", "base64"], "default": "text"},
                        },
                        "required": ["action", "file_path"],
                    },
                },
            },
            "required": ["branch", "commit_message", "actions"],
        },
    ),
    # Batch Operations Tool
    types.Tool(
        name=TOOL_BATCH_OPERATIONS,
        description=desc.DESC_BATCH_OPERATIONS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "operations": {
                    "type": "array",
                    "description": desc.DESC_OPERATIONS,
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Operation name for reference"},
                            "tool": {"type": "string", "description": "GitLab tool name to execute"},
                            "arguments": {"type": "object", "description": "Arguments for the tool"},
                        },
                        "required": ["name", "tool", "arguments"],
                    },
                },
                "stop_on_error": {"type": "boolean", "description": desc.DESC_STOP_ON_ERROR, "default": True},
            },
            "required": ["operations"],
        },
    ),
    # Job and Artifact Tools
    types.Tool(
        name=TOOL_LIST_PIPELINE_JOBS,
        description=desc.DESC_LIST_PIPELINE_JOBS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "pipeline_id": {"type": "integer", "description": desc.DESC_PIPELINE_ID},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["pipeline_id"],
        },
    ),
    types.Tool(
        name=TOOL_DOWNLOAD_JOB_ARTIFACT,
        description=desc.DESC_DOWNLOAD_JOB_ARTIFACT,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "job_id": {"type": "integer", "description": desc.DESC_JOB_ID},
                "artifact_path": {"type": "string", "description": desc.DESC_ARTIFACT_PATH},
            },
            "required": ["job_id"],
        },
    ),
    types.Tool(
        name=TOOL_LIST_PROJECT_JOBS,
        description=desc.DESC_LIST_PROJECT_JOBS,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": desc.DESC_PROJECT_ID},
                "scope": {
                    "type": "string",
                    "description": desc.DESC_JOB_SCOPE,
                    "enum": [
                        "created",
                        "pending",
                        "running",
                        "failed",
                        "success",
                        "canceled",
                        "skipped",
                        "waiting_for_resource",
                        "manual",
                    ],
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    # User & Profile Tools
    types.Tool(
        name=TOOL_SEARCH_USER,
        description=desc.DESC_SEARCH_USER,
        input_schema={
            "type": "object",
            "properties": {
                "search": {"type": "string", "description": "Search query (name, username, or email fragment)"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["search"],
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_DETAILS,
        description=desc.DESC_GET_USER_DETAILS,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_MY_PROFILE,
        description=desc.DESC_GET_MY_PROFILE,
        input_schema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name=TOOL_GET_USER_CONTRIBUTIONS_SUMMARY,
        description=desc.DESC_GET_USER_CONTRIBUTIONS_SUMMARY,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "since": {"type": "string", "description": "Start date for analysis (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "End date for analysis (YYYY-MM-DD)"},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_ACTIVITY_FEED,
        description=desc.DESC_GET_USER_ACTIVITY_FEED,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "action": {"type": "string", "description": "Filter by action type"},
                "target_type": {"type": "string", "description": "Filter by target type"},
                "after": {"type": "string", "description": "Events after this date (YYYY-MM-DD)"},
                "before": {"type": "string", "description": "Events before this date (YYYY-MM-DD)"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    # User's Issues & MRs Tools
    types.Tool(
        name=TOOL_GET_USER_OPEN_MRS,
        description=desc.DESC_GET_USER_OPEN_MRS,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "sort": {
                    "type": "string",
                    "description": _SORT_DESCRIPTION,
                    "enum": ["updated", "created", "priority"],
                    "default": "updated",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_REVIEW_REQUESTS,
        description=desc.DESC_GET_USER_REVIEW_REQUESTS,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "priority": {"type": "string", "description": "Filter by priority", "enum": ["high", "medium", "low"]},
                "sort": {
                    "type": "string",
                    "description": _SORT_DESCRIPTION,
                    "enum": ["urgency", "age", "project"],
                    "default": "urgency",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_OPEN_ISSUES,
        description=desc.DESC_GET_USER_OPEN_ISSUES,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "severity": {"type": "string", "description": "Filter by severity level"},
                "sla_status": {
                    "type": "string",
                    "description": "Filter by SLA compliance",
                    "enum": ["at_risk", "overdue", "ok"],
                },
                "sort": {
                    "type": "string",
                    "description": _SORT_DESCRIPTION,
                    "enum": ["priority", "due_date", "updated"],
                    "default": "priority",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_REPORTED_ISSUES,
        description=desc.DESC_GET_USER_REPORTED_ISSUES,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "state": {
                    "type": "string",
                    "description": "Filter by state",
                    "enum": ["opened", "closed", "all"],
                    "default": "opened",
                },
                "since": {"type": "string", "description": "Issues created after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Issues created before date (YYYY-MM-DD)"},
                "sort": {
                    "type": "string",
                    "description": _SORT_DESCRIPTION,
                    "enum": ["created", "updated", "closed"],
                    "default": "created",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_RESOLVED_ISSUES,
        description=desc.DESC_GET_USER_RESOLVED_ISSUES,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "since": {"type": "string", "description": "Resolved after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Resolved before date (YYYY-MM-DD)"},
                "complexity": {"type": "string", "description": "Filter by resolution complexity"},
                "sort": {
                    "type": "string",
                    "description": _SORT_DESCRIPTION,
                    "enum": ["closed", "complexity", "impact"],
                    "default": "closed",
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    # User's Code & Commits Tools
    types.Tool(
        name=TOOL_GET_USER_COMMITS,
        description=desc.DESC_GET_USER_COMMITS,
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Numeric user ID"},
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
                "branch": {"type": "string", "description": "Filter by specific branch"},
                "since": {"type": "string", "description": "Commits after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Commits before date (YYYY-MM-DD)"},
                "include_stats": {"type": "boolean", "description": "Include file change statistics", "default": False},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_MERGE_COMMITS,
        description=desc.DESC_GET_USER_MERGE_COMMITS,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
                "since": {"type": "string", "description": "Commits after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Commits before date (YYYY-MM-DD)"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["username"],
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_CODE_CHANGES_SUMMARY,
        description=desc.DESC_GET_USER_CODE_CHANGES_SUMMARY,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
                "since": {"type": "string", "description": "Commits after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Commits before date (YYYY-MM-DD)"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
            },
            "required": ["username"],
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_SNIPPETS,
        description=desc.DESC_GET_USER_SNIPPETS,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["username"],
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_ISSUE_COMMENTS,
        description=desc.DESC_GET_USER_ISSUE_COMMENTS,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
                "since": {"type": "string", "description": "Comments after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Comments before date (YYYY-MM-DD)"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["username"],
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_MR_COMMENTS,
        description=desc.DESC_GET_USER_MR_COMMENTS,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
                "since": {"type": "string", "description": "Comments after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Comments before date (YYYY-MM-DD)"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["username"],
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_DISCUSSION_THREADS,
        description=desc.DESC_GET_USER_DISCUSSION_THREADS,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
                "thread_status": {
                    "type": "string",
                    "description": "Filter by thread status",
                    "enum": ["resolved", "unresolved"],
                },
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["username"],
        },
    ),
    types.Tool(
        name=TOOL_GET_USER_RESOLVED_THREADS,
        description=desc.DESC_GET_USER_RESOLVED_THREADS,
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": _USERNAME_DESCRIPTION},
                "project_id": {"type": "string", "description": _PROJECT_SCOPE_DESCRIPTION},
                "since": {"type": "string", "description": "Threads resolved after date (YYYY-MM-DD)"},
                "until": {"type": "string", "description": "Threads resolved before date (YYYY-MM-DD)"},
                "per_page": {
                    "type": "integer",
                    "description": desc.DESC_PER_PAGE,
                    "default": DEFAULT_PAGE_SIZE,
                    "minimum": 1,
                    "maximum": MAX_PAGE_SIZE,
                },
                "page": {"type": "integer", "description": desc.DESC_PAGE_NUMBER, "default": 1, "minimum": 1},
            },
            "required": ["username"],
        },
    ),
]
