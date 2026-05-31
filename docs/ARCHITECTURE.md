# OpenCodeAgent Architecture

OpenCodeAgent is organized as replaceable subsystems around a deliberately
simple agent loop:

```text
Think -> Act -> Observe -> Reflect -> Repeat
```

The competitive surface is the harness around the model: repository indexing,
context ranking, memory, permissions, tool execution, hooks, sessions, and
observability.

## Subsystems

- `llm`: Provider interface, Ollama implementation, streaming, tool calls, retries, timeouts, structured responses.
- `tools`: Universal async tool contract and registry with file, search, terminal, git, test, and repo tools.
- `workspace`: Workspace discovery, safe path resolution, and future worktree isolation.
- `repository`: AST and regex-based indexer for Python, JavaScript, and TypeScript.
- `rag`: Local lexical RAG engine with a stable interface for future ChromaDB backing.
- `context`: Relevance ranking, token budgeting, and compaction.
- `memory`: SQLite project/session memory.
- `session`: Append-oriented SQLite event log for resumable sessions.
- `manifest`: Loads `OPENCODE.md` and compatible guidance files.
- `skills`: Composable skill loader.
- `agents`: Planner, executor, reviewer, and tester agents.
- `permissions` and `security`: Modes, command classification, and approval boundaries.
- `hooks` and `events`: Extensibility and observability.
- `mcp`: Model Context Protocol style external tool registration.
- `server` and `cli`: FastAPI and command-line interfaces.

## Tradeoffs

The current implementation uses a lightweight lexical RAG engine by default to
avoid mandatory native dependencies. The interface is intentionally narrow so a
ChromaDB implementation can replace it without changing context assembly.

Command permissions are conservative. `ask` mode requires approval for shell
commands, `auto` permits low and medium risk commands, and `full_auto` permits
all commands after classification.

## Folder Structure

```text
src/opencode_agent/
  agents/
  cli/
  context/
  editing/
  events/
  hooks/
  llm/
  manifest/
  mcp/
  memory/
  observability/
  permissions/
  rag/
  repository/
  security/
  server/
  session/
  skills/
  tools/
  workspace/
```

