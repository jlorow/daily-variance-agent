# Daily Variance Agent — Docs Directory

This directory is organized for both humans and LLMs to plan and build from.

## Structure

```
/docs
  README.md                  <- you are here
  features/
    <feature>/
      README.md               <- what this feature is, why it exists, which epics realize it
      <epic>/
        epic-spec.md           <- epic-level scope, UX, and acceptance criteria
        epic-images/            <- reference design snapshots for this epic, if any
        <story>/
          story-spec.md         <- one implementable increment of the epic
  pm-notes/
    PRD/                        <- the full source Product Requirements Document
    tech-stack/                 <- the locked technical stack decision doc
```

## How to use this directory (for LLMs and humans)

- **Features** are user-visible capabilities or business outcomes.
- **Epics** are the major deliverables/flows that realize a feature.
- **Stories** are the smallest implementable increments that complete an epic's
  acceptance criteria. Each story-spec references the PRD functional requirement
  it implements (e.g. "F1", "F3") — the *full detail* for that requirement lives
  in `pm-notes/PRD/`, not duplicated here. When a story references a PRD section,
  read that section before implementing.
- **Non-functional requirements** (latency, security, reliability, scalability)
  are attached directly to the story/epic they apply to, not scattered separately.

## Reference images

Each epic has an `epic-images/` folder for reference designs (screens, product-designer
snapshots, etc.). **These may or may not be present** — check before assuming there's
nothing to look at. Per project decision, individual stories do **not** carry their own
image folders.

**If epic-images are present:** an LLM building an implementation plan for that epic
should look at them first, then explicitly ask the user for their thoughts on how the
feature should function before proceeding — don't assume the image tells the whole story.

**If epic-images are empty (as they currently are):** proceed from the epic-spec and
PRD alone, and note to the user that no reference designs were available for this epic.

## Where the detail actually lives

- Full product requirements, personas, demo script, risks, and open questions: `pm-notes/PRD/`
- Locked technical stack, dependency versions, and operational constraints (MCP token
  refresh, ClickHouse idle timeout, query guardrails, etc.): `pm-notes/tech-stack/`
- This features tree intentionally stays lightweight — it deconstructs the PRD into
  buildable epics/stories, it does not restate the PRD.
