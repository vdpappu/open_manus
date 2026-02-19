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

### Phase 1: The CodeAct Core ✅
**Goal:** A terminal-based agent that solves problems by writing and executing Python code in a secure sandbox.

**What you'll learn:**
- The fundamental agent loop (prompt → generate → execute → observe → repeat)
- Why sandboxing matters
- How to maintain execution state across turns

#### Milestone 1.1: The Basic Loop
- Prompt LLM to output Python code blocks
- Execute using LangGraph tool-calling pattern
- Feed stdout/stderr back to LLM

**Done when:** "Calculate the 10th Fibonacci number" → Agent writes code → Prints 55 ✅

#### Milestone 1.2: Docker Sandbox
- Replace `exec()` with Docker Python SDK
- Spin up `python:3.11-slim` container
- Execute code inside container, capture output
- Proper cleanup of containers

**Done when:** "List files in the current directory" shows container's filesystem, not host ✅

#### Milestone 1.3: Persistent State
- Variables persist across turns within a session
- If Turn 1 is `x = 5`, Turn 2 `print(x)` must work
- Handle session lifecycle (start, continue, reset)

**Done when:** Multi-turn conversations work without losing variable state ✅

---

### Phase 2: Essential Tools
**Goal:** Give the agent tools to work on real files and projects, not just run Python snippets.

**What you'll learn:**
- How to add new tools to a LangGraph agent
- Workspace management for persistent file operations
- Writing prompts that encourage reusable code patterns

**Key insight:** Phase 2 transforms the agent from a "Python calculator" into a "coding assistant that works on your project folder."

#### Milestone 2.1: Workspace + File Tools ✅
- Mount local `./workspace` folder to container `/workspace`
- Add `FileRead` tool - read file contents
- Add `FileWrite` tool - create/overwrite files
- Update prompts to encourage reusable code with clear interfaces

**Done when:** "Create a reusable fibonacci function" → agent creates `/workspace/fib.py` with proper function signature, can run it with different arguments ✅

#### Milestone 2.2: Bash Tool ✅
- Add `Bash` tool - execute shell commands inside container
- Commands run in `/workspace` directory
- Capture stdout/stderr

**Done when:** "List files in workspace" → agent uses `ls` command, "Run the fib script with argument 20" → agent uses `python fib.py 20` ✅

#### Milestone 2.3: Control Tools
- Add `Terminate` tool - signal task completion
- Add `AskHuman` tool - request clarification when stuck
- Agent learns when to stop vs continue

**Done when:** Agent completes a task and explicitly signals done with Terminate, asks for help when requirements are unclear

---

### Phase 3: Memory & State Management
**Goal:** Agent can manage multi-step projects and resume after interruption.

**What you'll learn:**
- How agents maintain context over long tasks
- State persistence strategies
- Self-management patterns

#### Milestone 3.1: Conversation Memory ✅
- Add checkpointer for conversation persistence
- Refactor ask_human to native `interrupt()` pattern
- Implement token streaming with `stream_mode=["messages", "updates"]`

**Done when:** Conversation persists within session, interrupt flow works natively

#### Milestone 3.2: Persistent Checkpointing
- Swap MemorySaver → SqliteSaver for disk persistence
- Persist thread_id to file for session resume
- Conversation survives process restart

**Done when:** Kill script mid-conversation, restart, agent resumes exactly where it left off

#### Milestone 3.3: Scratchpad Pattern
- Agent maintains a working document (scratchpad.md) for complex tasks
- Contains: current task, plan, progress, notes, blockers
- Human-readable, agent-writable
- Feeds into Phase 5 planning capabilities

**Done when:** Agent working on "build a calculator app" maintains clear scratchpad showing progress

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

**Tech debt to address:**
- Set explicit `recursion_limit` in `create_react_agent` for loop detection
- Consider `ToolException` for structured error handling and auto-retry
- Message history compression (reduce token usage from tool calls):
  - Option 1: Compress before every write
  - Option 2: Compress after N turns (sliding window)
  - Option 3: On token threshold
  - Option 4: Two-tier storage (hot/cold)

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

### Phase 6: API & Server Layer
**Goal:** Expose agent as a service for multi-user, multi-session deployments.

**What you'll learn:**
- Server architecture for long-running agents
- Session management patterns
- Real-time streaming over WebSockets

**Note:** CLI remains the primary interface through Phase 5. Phase 6 adds API layer on top of existing capabilities.

#### Milestone 6.1: REST API
- FastAPI/Flask wrapper around existing agent functions
- Session management via client-provided `session_id`
- Endpoints: create session, send message, get history

**Done when:** Can interact with agent via `curl` or Postman

#### Milestone 6.2: WebSocket Streaming
- Real-time token streaming over WebSocket
- Progress updates for long-running tasks
- Connection lifecycle management

**Done when:** Web client receives streamed responses in real-time

#### Milestone 6.3: Multi-User Support
- Session isolation per user
- Concurrent session handling
- Basic auth/API key support

**Done when:** Multiple users can have independent conversations simultaneously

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
| Phase 1 | ✅ Complete | All 3 milestones done |
| Phase 2 | ✅ Complete | All 3 milestones done |
| Phase 3 | ✅ Complete | All 3 milestones done |
| Phase 4 | ✅ Complete | All 3 milestones done |
| **Refactoring** | ✅ Complete | All 5 passes done: config, singletons, logging, code standards, architecture (see `progress/refactoring_progress.md`) |
| Phase 5 | Not Started | Planning & Reliability |
| Phase 6 | Not Started | API & Server Layer |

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
