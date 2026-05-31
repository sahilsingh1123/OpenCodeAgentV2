from opencode_agent.context import ContextEngine
from opencode_agent.rag import Document, LocalRAGEngine


def test_rag_returns_relevant_documents() -> None:
    rag = LocalRAGEngine()
    rag.upsert(
        [
            Document("a", "planner creates ordered task steps", {"file": "planner.py"}),
            Document("b", "database migrations and sql storage", {"file": "db.py"}),
        ]
    )

    results = rag.search("task planner")

    assert results[0].document.id == "a"


def test_context_engine_respects_budget() -> None:
    rag = LocalRAGEngine()
    rag.upsert([Document("a", "alpha " * 100, {"file": "a.py"})])

    items = ContextEngine(rag, token_budget=10).build("alpha", [])

    assert sum(item.tokens for item in items) <= 10

