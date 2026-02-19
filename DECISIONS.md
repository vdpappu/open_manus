# Open Manus: Key Decisions

> Reference document for architectural and technical decisions. Revisit before major changes.

---

## Project Philosophy

| Principle | Description |
|-----------|-------------|
| **Learn by building** | Start coding early, refactor when pain points emerge |
| **Production quality, not perfection** | Good patterns without over-engineering |
| **Incremental complexity** | Each phase builds on solid foundations |
| **Tools are first-class** | Agent's value comes from what it can do |

---

## Tech Stack

### Core Framework

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Agent Framework | **LangGraph** | State machines, cycles, built-in checkpointing |
| LLM Provider | **Claude (via AWS Bedrock)** | Strong code generation, managed access |
| LLM Access | **AWS Bedrock** | Enterprise-ready, no API key management |
| LangChain Integration | **langchain-aws** | Bedrock integration for LangGraph |
| Package Manager | **uv** | Fast, modern, handles venvs + deps |

### Code Execution & Sandbox

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Container Management | **docker-py** | Python SDK for programmatic container control |
| Base Image | **python:3.11-slim** | Lightweight, sufficient for agent tasks |

### Browser Automation (Phase 4)

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Browser Control | **Playwright** | Async, modern, reliable selectors |
| Alternative | **browser-use** | Evaluate later - designed for LLM agents |

### State & Persistence

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Checkpoints | **LangGraph SQLite Checkpointer** | Built-in, handles conversation state |
| Task State | **JSON files in workspace** | Human-readable, simple |

### Observability & Quality

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Tracing | **LangSmith** | Trace agent runs, debug LLM calls |
| Logging | **structlog** | Structured JSON logs, queryable |
| Config | **Pydantic Settings** | Type-safe, env var support |
| CLI Output | **rich** | Nice terminal formatting |

### Development Tools

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Testing | **pytest + pytest-asyncio** | Standard, async support |
| Linting | **ruff** | Fast, replaces flake8/black/isort |
| Type Checking | **mypy** or **pyright** | Catch errors early |
| CI | **GitHub Actions** | Standard, free for public repos |

---

## Architecture Decision

### Style: Agent-First Layered Architecture

**Inspired by swopilot_core, adapted for CLI agent tool.**

#### What We Took from swopilot_core
- `core/` pattern for config, logging, observability
- `services/` for wrapping external dependencies
- Pydantic Settings for configuration
- structlog for structured logging

#### What We Skipped
- `api/` - no HTTP layer needed (CLI-first)
- JWT/auth middleware - not applicable
- MCP abstraction - building tools directly

#### What's Unique to Open Manus
- `tools/` - first-class module (central to agent's purpose)
- `sandbox/` - Docker execution (unique capability)
- `cli/` - entry point for terminal interaction

### Layer Responsibilities

| Layer | Purpose |
|-------|---------|
| **cli/** | User interaction, session management |
| **agent/** | LangGraph graph, nodes, state schema |
| **tools/** | Tool implementations (self-contained) |
| **sandbox/** | Docker container lifecycle, code execution |
| **services/** | LLM client with cost tracking, retries |
| **core/** | Config, logging - cross-cutting concerns |

---

## Architecture Principles

1. **Dependencies point inward** - core doesn't depend on outer layers
2. **LangGraph is the heart** - everything else serves the agent graph
3. **Tools are self-contained** - each tool module has its own tests
4. **Config never hardcoded** - even in Phase 1
5. **Every LLM call through wrapper** - for logging, cost tracking, retries

---

## Session Management Architecture

### Current (CLI - Phases 1-5)

| Aspect | Implementation |
|--------|----------------|
| Session ID | Auto-generated UUID, persisted to `workspace/.thread_id` |
| Checkpointing | SqliteSaver at `workspace/.checkpoints.db` |
| Resume | Auto-loads last session on startup |
| New Session | `/clear` command creates new thread_id |

**Design rationale:** Single-user CLI, auto-resume is convenient. User can start fresh with `/clear`.

### Future (API - Phase 6)

| Aspect | Implementation |
|--------|----------------|
| Session ID | Client-provided or server-generated |
| Checkpointing | PostgreSQL or Redis for production scale |
| Resume | Client sends `session_id` to fetch existing session |
| New Session | Omit `session_id` in request |

**Pattern:** Client negotiates session. Server fetches from persistent checkpointer or creates new.

### Why This Matters

The current architecture is API-ready:
- `create_agent()` returns graph - usable by CLI or API
- `stream_agent()` decoupled from input source
- Thread ID + SqliteSaver provides foundation for session management

Phase 6 wraps existing functions with HTTP/WebSocket layer without major refactoring.

---

## What We Explicitly Avoided

| Anti-pattern | Why |
|--------------|-----|
| Clean/Hexagonal Architecture | Overkill for learning project, adds boilerplate |
| Full swopilot clone | Carries HTTP/API overhead we don't need |
| Flat structure | Won't scale through 5 phases |
| Premature abstraction | Build first, abstract when patterns emerge |
| Perfect upfront design | Learn by building, refactor with understanding |

---

## Reference Projects

| Project | What to Learn |
|---------|---------------|
| **swopilot_core** | Production patterns, config structure, LangGraph usage |
| **forecast** | Clean architecture example (if needed later) |
| **OpenManus** | Feature parity target, tool implementations |

---

## Decision Log

| Date | Decision | Context |
|------|----------|---------|
| 2025-01-21 | Use LangGraph over raw CodeAct | Want production patterns, not reinventing agent loop |
| 2025-01-21 | Use uv as package manager | Fast, modern |
| 2025-01-21 | Layered over hexagonal architecture | Fast development, less boilerplate |
| 2025-01-21 | structlog over loguru | Better structured logging for production |
| 2025-01-21 | Start building, stop planning | Diminishing returns on upfront design |
| 2025-01-21 | Use AWS Bedrock for LLM access | Enterprise-ready, uses langchain-aws |
| 2025-01-21 | Use LangGraph tool-calling for code execution | Cleaner than manual parsing, production pattern |
| 2025-01-21 | Add safety in Phase 1.2 (Docker), not earlier | Keep 1.1 simple |
| 2025-01-21 | Use rich for CLI from start | Good UX without overhead |
| 2025-01-22 | Use cross-region inference profile for Bedrock | Model ID: `us.anthropic.claude-sonnet-4-5-20250929-v1:0` |
| 2025-01-22 | Use pytest markers for test flexibility | `unit`, `integration`, `slow` markers |
| 2025-01-26 | Manual HITL now, native LangGraph HITL in Phase 3 | `ask_human` uses message interception; refactor to `interrupt()` + checkpointer in Phase 3 |
| 2025-01-26 | Use `agent.stream()` for real-time tool feedback | Shows tool calls as they happen instead of blocking spinner |
| 2025-01-27 | Swap MemorySaver → SqliteSaver for persistent checkpointing | Conversation survives process restart |
| 2025-01-27 | Persist thread_id to file for session resume | `workspace/.thread_id` enables auto-resume on startup |
| 2025-01-27 | Add Phase 6 for API layer | Keep CLI-first through Phase 5, add API/WebSocket layer in Phase 6 |
| 2025-01-31 | Migrate to `langchain.agents.create_agent` | Deprecated `create_react_agent` replaced with new API + `@dynamic_prompt` middleware |
| 2025-01-31 | Raw Playwright over browser-use library | Learn fundamentals first; browser-use abstracts too much for learning goals |
| 2025-01-31 | Environments vs Tools mental model | Bash/Python/Browser are "environments" (stateful, general-purpose); purpose-built tools are simpler adapters |
| 2025-02-03 | **Revised:** browser-use over raw Playwright | Goal is building Manus-like system, not learning Playwright. browser-use handles the tedious parts (DOM extraction, selectors, popups) so we can focus on agent integration |
| 2025-02-03 | Sub-agent pattern for browser | browser_use tool delegates to browser-use's Agent, which uses AWS Bedrock Claude |
| 2026-02-19 | Layered package restructuring | Flat files → core/agent/tools/sandbox/services/cli packages per architecture spec |
| 2026-02-19 | Factory functions over unified LLM class | agent.py uses ChatBedrock, browser.py uses ChatAWSBedrock — different libraries, so factory fns not a wrapper class |
| 2026-02-19 | `tools/_state.py` for shared tool state | Avoids circular imports when splitting tools into separate files; mutable state lives in `_state` module |
| 2026-02-19 | `__init__.py` re-exports for backward compat | Package `__init__.py` files re-export public symbols so `from open_manus.agent import create_agent` still works |

---

## Next Action

**Phase 5: Planning & Reliability**

Refactoring is complete. The codebase is now structured per the architecture spec above (core/, agent/, tools/, sandbox/, services/, cli/), with 63 tests, mypy --strict, and ruff clean.

See: `progress/refactoring_progress.md` for refactoring summary.
