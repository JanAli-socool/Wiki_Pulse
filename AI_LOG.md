# AI Usage Log

This document tracks AI tool usage during the WikiPulse implementation.

## Example 1: Project Scaffolding & Architecture Design

**Prompt**: "Design a clean MVP implementation plan for WikiPulse using Vertical Slice + Hexagonal Architecture with TDD. Include acceptance criteria, ASCII diagrams, and a JSON task backlog with sequential/parallel execution tracks."

**What I kept**: The overall architectural approach (hexagonal + vertical slices), the port/adapter pattern, the three vertical slices (Edit, Stats, AI), and the hybrid vandalism detection strategy.

**What I changed**: Simplified the stats engine to use in-memory deque buckets instead of Redis for MVP. Reduced the number of vertical slices from 5 to 3. Made the task backlog more granular with clear dependencies.

**What I rejected**: Initial suggestion to use Django instead of FastAPI (FastAPI is better for WebSockets and async). Rejected event sourcing for edit history - too complex for MVP.

---

## Example 2: Domain Models & Pydantic Validation

**Prompt**: "Create Pydantic models for EditEvent, VandalismVerdict, PulseSummary with proper validation for the Wikimedia SSE event format."

**What I kept**: The EditEvent.from_raw_event() factory method, the Wiki enum with from_domain() helper, LengthChange with deletion_ratio property, and the VerdictType enum.

**What I changed**: Added RevisionInfo model separately. Made timestamp parsing handle both ISO strings and Unix timestamps. Added is_anonymous property to User.

**What I rejected**: Using dataclasses instead of Pydantic (Pydantic gives validation + serialization for free). Rejected putting all models in one giant file - split into models.py and vandalism_heuristics.py.

---

## Example 3: Vandalism Detection - Hybrid Approach

**Prompt**: "Implement vandalism detection that uses heuristics first, then falls back to LLM for ambiguous cases. Heuristics: mass deletion, profanity, repetitive chars, single char edits, bot usernames, URL spam."

**What I kept**: The confidence threshold system (high=0.8 -> auto-flag, low=0.3 -> clean, middle -> LLM). The heuristic flag names. The caching by revision_id.

**What I changed**: Made the thresholds configurable via constructor. Added URL spam detection. Separated heuristics into pure functions for testability.

**What I rejected**: Sending every edit to LLM (too expensive/slow). Using a separate ML model (not available). The initial AI suggestion to use regex for everything - some checks are simpler with string methods.

---

## Example 4: AI Was Wrong - Stats Engine Thread Safety

**Prompt**: "Make the StatsEngine thread-safe for concurrent access from the stream reader and WebSocket broadcaster."

**What happened**: The AI suggested using `asyncio.Lock` everywhere, but the StatsEngine is called from both async (stream) and sync (REST endpoints) contexts. Async locks don't work in sync code.

**How I fixed it**: Used `threading.RLock` instead, which works in both contexts. The stats engine is now truly thread-safe regardless of calling context.

**Lesson**: AI often assumes pure async context. Always verify threading model when mixing sync/async code.

---

## Example 5: End-to-End Integration Repair

**Prompt**: "Finish the Playwright integration test for the full stream -> WebSocket -> frontend pipeline and fix whatever prevents it from passing."

**What I kept**: The planned Playwright test location (`e2e/tests/full_pipeline.test.ts`) and the use of `sample_events.jsonl` as the stream source.

**What I changed**: Built an isolated local SSE fixture server, configured separate E2E ports, and validated the real edit and stats WebSocket frames instead of mocking the transport. Fixed backend service registration, WebSocket close handling, stats frame shapes, REST proxy paths, and the disconnected wiki filter.

**What I rejected**: Pointing tests at the public Wikimedia stream (nondeterministic and network-dependent). Mocking the WebSocket in the browser test would not have exercised the backend pipeline.

**Where the AI was wrong**: The initial "completed" E2E task had no test files, and the existing frontend suite did not build. The E2E test exposed contract mismatches that unit tests missed, including stats objects versus tuples and in-memory services that were never registered with the REST routes.

---

## Tasks Done Without AI

- Manual testing of the full pipeline with sample_events.jsonl
- Docker Compose service configuration and networking
- CSS/Tailwind styling adjustments for the dashboard layout
- README.md writing (architecture decisions, future work)
- Debugging WebSocket connection issues in local development
- Configuring pytest/vitest with proper mocks and test structure