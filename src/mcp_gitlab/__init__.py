"""Public package interface for mcp_gitlab."""

from .gitlab_client import GitLabClient, GitLabConfig
from .server import main, server
from .version import __version__

__all__ = ["GitLabClient", "GitLabConfig", "__version__", "main", "server"]
