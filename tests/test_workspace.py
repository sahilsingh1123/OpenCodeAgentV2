from pathlib import Path

import pytest

from opencode_agent.workspace import Workspace, WorkspaceError


def test_safe_path_allows_workspace_file(tmp_path: Path) -> None:
    workspace = Workspace(tmp_path)
    assert workspace.safe_path("a.txt") == tmp_path / "a.txt"


def test_safe_path_blocks_escape(tmp_path: Path) -> None:
    workspace = Workspace(tmp_path)
    with pytest.raises(WorkspaceError):
        workspace.safe_path("../outside.txt")

