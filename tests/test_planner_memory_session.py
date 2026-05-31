from pathlib import Path

from opencode_agent.agents import PlannerAgent
from opencode_agent.memory import MemoryEngine
from opencode_agent.session.store import SessionStore


def test_planner_creates_ordered_steps() -> None:
    plan = PlannerAgent().plan("fix failing tests")
    assert plan[0].step == 1
    assert any("failure" in step.action.lower() for step in plan)


def test_memory_engine_persists_value(tmp_path: Path) -> None:
    engine = MemoryEngine(tmp_path / "memory.sqlite3")
    engine.set("project", "style", "async-first")

    assert engine.get("project", "style").value == "async-first"  # type: ignore[union-attr]


def test_session_store_appends_events(tmp_path: Path) -> None:
    store = SessionStore(tmp_path / "sessions.sqlite3")
    store.append("s1", "tool_called", {"tool": "read_file"})

    events = store.list_events("s1")

    assert events[0].payload == {"tool": "read_file"}

