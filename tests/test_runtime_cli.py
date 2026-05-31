from pathlib import Path

from opencode_agent.cli.main import main
from opencode_agent.runtime import AgentRuntime


def test_runtime_indexes_repository(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("def run():\n    return 1\n")
    runtime = AgentRuntime(tmp_path)

    assert runtime.index_repository() == 1
    assert runtime.rag.search("run")


def test_cli_plan_outputs_json(tmp_path: Path, capsys) -> None:
    code = main(["--workspace", str(tmp_path), "plan", "build tools"])

    assert code == 0
    assert "Inspect repository" in capsys.readouterr().out

