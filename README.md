# OpenCodeAgent

OpenCodeAgent is a local-first, modular AI coding agent platform. It is designed
around replaceable subsystems: LLM providers, tools, repository indexing,
context assembly, memory, sessions, planning, execution, review, testing,
permissions, hooks, and future multi-agent orchestration.

This repository currently implements all requested phases as an integrated
foundation:

- Async LLM provider abstraction with Ollama support
- Structured tool framework with file, search, terminal, git, testing, and repository tools
- Workspace sandboxing and path validation
- Repository indexing for Python, JavaScript, and TypeScript
- Lightweight local RAG with optional ChromaDB adapter hook
- Context ranking, token budgeting, and compaction
- SQLite memory and append-oriented session storage
- `OPENCODE.md` manifest loading and composable skills
- Planner, executor, reviewer, and tester agent interfaces
- Worktree, editing, permissions, security, hooks, event bus, MCP registry
- FastAPI app factory and `opencode` CLI
- Focused tests for the core production contracts

## Quick Start

```bash
python3 -m pytest
PYTHONPATH=src python3 -m opencode_agent.cli.main plan "add a new API endpoint"
PYTHONPATH=src python3 -m opencode_agent.cli.main index
```

For local model execution, run Ollama separately and point the provider at its
local endpoint. No cloud dependency is required.
