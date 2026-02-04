# Open Manus

Manus-like AI agent built with LangGraph. Learning project with production-quality patterns.

## Mindset

**Startup approach:** Build fast, harden later - but don't create structural debt that's expensive to fix.

- Move quickly, don't obsess over perfection
- But keep functions small and modules decoupled (structural stuff is expensive to refactor)
- Add abstractions when you feel the pain, not before
- Goal: code that can be productionalized later without major rewrites

## Key Files

| File | Purpose |
|------|---------|
| `DECISIONS.md` | Tech stack, architecture decisions |
| `open_manus_plan.md` | 6-phase plan, **current status table** |
| `docs/phase_N_plan.md` | Phase implementation details |
| `progress/phase_N_progress.md` | Phase progress, blockers, learnings |

## Tech Stack

LangGraph, AWS Bedrock (Claude), uv, docker-py, structlog, Pydantic Settings, pytest, ruff

## Commands

```bash
uv sync                      # Install dependencies
uv run open_manus            # Run agent
uv run pytest                # Run tests
uv run ruff check .          # Lint
uv run ruff format .         # Format
```

## Testing

```bash
uv run pytest                        # All tests
uv run pytest tests/unit -v          # Unit only (fast, free)
uv run pytest tests/integration -v   # Integration (slow, $)
uv run pytest -m "not slow"          # Skip slow tests
```

Markers: `@pytest.mark.unit`, `@pytest.mark.integration`, `@pytest.mark.slow`

## Project Structure

Evolves with phases. Don't create folders until needed.

**Principle:** Add structure when you feel the pain of not having it.

## Code Standards

- **Single responsibility** - Function does one thing; name describes it
- **Return early** - Guard clauses over deep nesting
- **Fail fast** - Validate inputs early, specific exceptions
- **Rule of 3** - Third duplication → extract
- **Type everything** - All signatures typed, including `-> None`
- **No bare `except:`** - Always specify exception type
- **Let tooling enforce** - ruff for style, mypy for types
- **YAGNI** - Don't build until needed
- **Delete dead code** - Git remembers; no commented-out code or unused functions
- **Small functions** - One screen (~30 lines max); if longer, split it

## Principles

- Build first, abstract later
- Config never hardcoded
- Every LLM call through wrapper (cost tracking, retries)
- Test alongside code

## Avoid

- Over-engineering for current milestone
- Skipping phases
- Premature abstractions
- HTTP/API layer (CLI-first)

## Session Workflow

1. Check `open_manus_plan.md` → Current Status table
2. Check `progress/phase_N_progress.md` → Detailed state
3. Run tests to verify nothing broken
4. Work on current milestone
5. Update progress when done

## Claude Code Best Practices

**Read and follow:** @.claude/claude-code-best-practices.md

This file contains guidelines for effective Claude Code sessions. Key behaviors:
- Nudge user (suggestively, not demandingly) when best practices are being skipped
- Assess task complexity and suggest Plan Mode for complex work
- Request verification criteria for non-trivial features
- Suggest `/clear` after repeated failed corrections or when switching tasks
- Let user be the ultimate decision-maker - these are suggestions, not requirements