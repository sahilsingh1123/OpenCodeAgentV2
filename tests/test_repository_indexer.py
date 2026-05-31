from pathlib import Path

from opencode_agent.repository import RepositoryIndexer
from opencode_agent.workspace import Workspace


def test_python_indexer_extracts_symbols(tmp_path: Path) -> None:
    path = tmp_path / "app.py"
    path.write_text("import os\n\nclass Service:\n    pass\n\ndef run():\n    return os.getcwd()\n")

    summary = RepositoryIndexer(Workspace(tmp_path)).summarize_file(path)

    assert summary.file == "app.py"
    assert [item.name for item in summary.classes] == ["Service"]
    assert [item.name for item in summary.functions] == ["run"]
    assert summary.imports == ["import os"]


def test_typescript_indexer_extracts_symbols(tmp_path: Path) -> None:
    path = tmp_path / "app.ts"
    path.write_text("import x from 'x'\nclass Client {}\nconst build = () => x\n")

    summary = RepositoryIndexer(Workspace(tmp_path)).summarize_file(path)

    assert [item.name for item in summary.classes] == ["Client"]
    assert [item.name for item in summary.functions] == ["build"]

