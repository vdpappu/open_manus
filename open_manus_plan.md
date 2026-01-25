# Open Manus: Building an Agentic System from First Principles

## Project Overview

**Goal:** Build a Manus-like AI agent from scratch, learning the fundamentals of agentic systems through incremental development.

**Philosophy:** Learn by building. Each phase adds complexity only after the previous phase is solid. No vibe-coding - understand *why* each piece exists before moving on.

**End State:** A functional agent that can execute code, browse the web, manage files, plan multi-step tasks, and self-correct. More importantly: deep understanding of how to build production-grade agentic applications.

---

## Why This Approach?

### The Learning Path

We start with **CodeAct** (pure code execution) rather than tool-calling because:
1. It's conceptually simpler - one interface to understand
2. You learn the core agent loop without abstraction overhead
3. You'll feel *why* tools become necessary when you add them later

Then we progressively add:
- **Structured tools** → Understand why tools exist (efficiency, safety, control)
- **Memory & state** → Understand why persistence matters
- **Browser & vision** → Understand external world interaction
- **Planning & reliability** → Understand what makes agents actually useful

### Alignment with OpenManus/Manus

By the end of all phases, this project will have functional parity with OpenManus:

| OpenManus Component | Our Phase | Purpose |
|---------------------|-----------|---------|
| PythonExecute | Phase 1 | Core code execution |
| Bash tool | Phase 2 | Shell commands |
| StrReplaceEditor | Phase 2 | File editing |
| Terminate | Phase 2 | Signal completion |
| AskHuman | Phase 2 | Human-in-the-loop |
| BrowserUseTool | Phase 4 | Web interaction |
| Planning tool | Phase 5 | Task decomposition |
| Stuck detection | Phase 5 | Loop breaking |
| Memory/history | Phase 3 | Context management |

**Key difference:** OpenManus uses tool-calling from day 1. We start with CodeAct, then refactor into tool architecture in Phase 2. This teaches *why* the architecture exists.

---

## Phase Breakdown

### Phase 1: The CodeAct Core
**Goal:** A terminal-based agent that solves problems by writing and executing Python code in a secure sandbox.

**What you'll learn:**
- The fundamental agent loop (prompt → generate → execute → observe → repeat)
- Why sandboxing matters
- How to maintain execution state across turns
- Cost tracking from day 1

#### Milestone 1.1: The Basic Loop
- Prompt LLM to output Python code blocks
- Parse code from response (regex or markdown parsing)
- Execute using `exec()` with basic safety (timeout, restricted globals)
- Feed stdout/stderr back to LLM
- **No function calling** - pure code generation

**Done when:** "Calculate the 10th Fibonacci number" → Agent writes code → Prints 55

#### Milestone 1.2: Cost Tracking
- Wrap LLM API calls to track input/output tokens
- Calculate and display cost per request and cumulative total
- Log all API calls for debugging

**Done when:** Every response shows `[Cost: $0.04 | Total: $1.20]`

#### Milestone 1.3: Docker Sandbox
- Replace `exec()` with Docker Python SDK
- Spin up `python:3.11-slim` container
- Execute code inside container, capture output
- Proper cleanup of containers

**Done when:** "List files in the current directory" shows container's filesystem, not host

#### Milestone 1.4: Persistent State
- Variables persist across turns within a session
- If Turn 1 is `x = 5`, Turn 2 `print(x)` must work
- Handle session lifecycle (start, continue, reset)

**Done when:** Multi-turn conversations work without losing variable state

---

### Phase 2: The Tool Layer
**Goal:** Refactor CodeAct into a tool-calling architecture, add essential tools.

**What you'll learn:**
- Why structured tools are useful (efficiency, safety, auditability)
- How to design tool interfaces
- The think → act → observe pattern

#### Milestone 2.1: Tool Architecture
- Define base `Tool` class/interface
- Implement tool registry
- Refactor code execution as `PythonExecute` tool
- LLM now selects tools via function calling

**Done when:** Same functionality as Phase 1, but via tool-calling interface

#### Milestone 2.2: Essential Tools
Add these tools:
- `Bash` - Execute shell commands
- `FileRead` / `FileWrite` - File operations
- `StrReplaceEditor` - Edit files by string replacement
- `Terminate` - Signal task completion
- `AskHuman` - Request human input when stuck

**Done when:** Agent can create, read, edit files and run shell commands via tools

#### Milestone 2.3: Workspace & Persistence
- Mount local volume to Docker container (`/workspace`)
- Agent can read/write files that persist on host
- Workspace becomes the "project folder"

**Done when:** "Create a Hello World HTML file" → `index.html` appears in local workspace folder

---

### Phase 3: Memory & State Management
**Goal:** Agent can manage multi-step projects and resume after interruption.

**What you'll learn:**
- How agents maintain context over long tasks
- State persistence strategies
- Self-management patterns

#### Milestone 3.1: Conversation Memory
- Store conversation history
- Implement context window management (truncation, summarization)
- Handle long-running conversations without losing important context

**Done when:** Agent remembers what it did 20 turns ago (or has summarized it)

#### Milestone 3.2: Task State File
- Agent maintains `task_state.json` in workspace
- Tracks: current task, completed steps, pending steps, blockers
- Agent reads state file at start of each session

**Done when:** Kill script mid-task, restart, agent resumes exactly where it left off

#### Milestone 3.3: The Todo Pattern
- Agent maintains `todo.md` for complex tasks
- Before each action: read todo, decide next step
- After each action: update todo with progress
- Human-readable progress tracking

**Done when:** Agent working on "build a calculator app" maintains clear todo showing progress

---

### Phase 4: Browser & External World
**Goal:** Agent can interact with the web - the key Manus capability.

**What you'll learn:**
- Browser automation patterns
- Multimodal agents (vision + action)
- Handling the messy real world (popups, dynamic content, failures)

#### Milestone 4.1: Headless Browsing (Read-Only)
- Add Playwright to Docker container
- `Browser` tool for navigation and content extraction
- Agent writes code to scrape/read web pages

**Done when:** "Summarize the top post on Hacker News" → Agent navigates, extracts, summarizes

#### Milestone 4.2: Browser Interaction
- Click, type, scroll actions via Playwright
- Handle common obstacles (cookie banners, popups)
- DOM-based selectors for reliable interaction

**Done when:** "Search Google for 'Python tutorials' and list the first 5 results"

#### Milestone 4.3: Vision Integration
- Screenshot capture of browser state
- Feed screenshots to vision model for understanding
- Fallback when DOM selectors fail

**Done when:** Agent can navigate a site it's never seen by looking at screenshots

---

### Phase 5: Planning & Reliability
**Goal:** Agent can decompose complex tasks, handle failures gracefully, and work autonomously.

**What you'll learn:**
- Task decomposition strategies
- Error recovery patterns
- What makes agents production-ready

#### Milestone 5.1: Task Decomposition
- `Planning` tool that breaks complex tasks into subtasks
- Agent creates plan before execution
- Plans saved to `plan.md` for visibility

**Done when:** "Build a weather dashboard" → Agent creates multi-step plan, executes sequentially

#### Milestone 5.2: Loop Breaker
- Detect repetitive failures (same error 3+ times)
- Detect infinite loops (no progress over N turns)
- Force "stop and ask human" interrupt

**Done when:** Intentionally break something, agent tries 3 times, then asks for help

#### Milestone 5.3: Self-Correction
- Agent reviews its own output for errors
- Automatic retry with different approach on failure
- Learn from mistakes within a session

**Done when:** Agent makes a mistake, catches it, fixes it without human intervention

#### Milestone 5.4: Multi-Step Project Execution
- Combine all capabilities: plan, execute, persist, recover
- Handle projects spanning multiple sessions
- Clean handoff between sessions via state files

**Done when:** "Build me a personal portfolio site" works across multiple sessions with interruptions

---

## Project Structure

```
open_manus/
├── open_manus_plan.md          # This file - high-level plan
├── docs/
│   ├── phase_1_plan.md         # Detailed Phase 1 implementation plan
│   ├── phase_2_plan.md         # Detailed Phase 2 implementation plan
│   └── ...
├── progress/
│   ├── phase_1_progress.md     # Progress tracking for Phase 1
│   └── ...
├── src/
│   ├── agent/                  # Core agent implementation
│   ├── tools/                  # Tool implementations
│   ├── sandbox/                # Docker sandbox code
│   └── ...
├── workspace/                  # Agent's working directory (mounted to container)
└── tests/                      # Test cases for each milestone
```

---

## Progress Tracking

Each phase will have:
1. **Detailed plan** (`docs/phase_N_plan.md`) - Implementation specifics, created before starting
2. **Progress log** (`progress/phase_N_progress.md`) - What's done, what's blocked, learnings
3. **Tests** - Verification that milestones are actually complete

### Current Status

| Phase | Status | Notes |
|-------|--------|-------|
| Phase 1 | In Progress | Milestone 1.1 |
| Phase 2 | Not Started | - |
| Phase 3 | Not Started | - |
| Phase 4 | Not Started | - |
| Phase 5 | Not Started | - |

---

## For Future Agents

When picking up this project:

1. **Read this file first** - Understand the overall vision and where we are
2. **Check progress files** - See what's been done and what's next
3. **Read the phase plan** - Get implementation details for current phase
4. **Run existing tests** - Verify nothing is broken before making changes
5. **Update progress** - Log what you did and any learnings

### Key Principles
- **Don't skip phases** - Each builds on the previous
- **Don't over-engineer** - Build what's needed for the current milestone
- **Test before moving on** - "Done when" criteria must actually pass
- **Document learnings** - Future agents (and future you) will thank you

---

## References

- [OpenManus GitHub](https://github.com/FoundationAgents/OpenManus) - Open source Manus implementation
- [CodeAct Paper](https://arxiv.org/abs/2402.01030) - Research behind code-based agents
- [MetaGPT](https://github.com/geekan/MetaGPT) - Multi-agent framework for reference
