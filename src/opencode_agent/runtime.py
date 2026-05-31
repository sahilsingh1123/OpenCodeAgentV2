from __future__ import annotations

from pathlib import Path

from opencode_agent.agents import ExecutorAgent, PlannerAgent, ReviewerAgent, TesterAgent
from opencode_agent.context import ContextEngine
from opencode_agent.events import EventBus
from opencode_agent.hooks.engine import HooksEngine
from opencode_agent.llm import LLMProvider, OllamaProvider
from opencode_agent.memory import MemoryEngine
from opencode_agent.rag import Document, LocalRAGEngine
from opencode_agent.repository import RepositoryIndexer
from opencode_agent.session.store import SessionStore
from opencode_agent.tools.defaults import default_tool_registry
from opencode_agent.tools.registry import ToolRegistry
from opencode_agent.workspace import Workspace


class AgentRuntime:
    def __init__(
        self,
        workspace_root: str | Path,
        provider: LLMProvider | None = None,
        tools: ToolRegistry | None = None,
        state_dir: str | Path | None = None,
    ) -> None:
        self.workspace = Workspace(workspace_root)
        self.state_dir = Path(state_dir or (self.workspace.root / ".opencode")).resolve()
        self.provider = provider or OllamaProvider()
        self.tools = tools or default_tool_registry()
        self.events = EventBus()
        self.hooks = HooksEngine()
        self.rag = LocalRAGEngine()
        self.context = ContextEngine(self.rag)
        self.memory = MemoryEngine(self.state_dir / "memory.sqlite3")
        self.sessions = SessionStore(self.state_dir / "sessions.sqlite3")
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent(self.provider, self.tools, self.events, self.hooks)
        self.reviewer = ReviewerAgent()
        self.tester = TesterAgent()

    def index_repository(self) -> int:
        summaries = RepositoryIndexer(self.workspace).index()
        self.rag.upsert(
            [
                Document(
                    id=summary.file,
                    text="\n".join(
                        [
                            summary.summary,
                            *summary.imports,
                            *[f"{symbol.kind} {symbol.name}" for symbol in summary.classes],
                            *[f"{symbol.kind} {symbol.name}" for symbol in summary.functions],
                        ]
                    ),
                    metadata={"file": summary.file},
                )
                for summary in summaries
            ]
        )
        return len(summaries)

