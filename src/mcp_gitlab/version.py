"""Version utilities for mcp-gitlab."""

from importlib.metadata import PackageNotFoundError, version


def get_version() -> str:
    """Read the distribution version, including when running from a wheel."""
    try:
        return version("mcp-gitlab")
    except PackageNotFoundError:
        return "0.1.0"


__version__ = get_version()
