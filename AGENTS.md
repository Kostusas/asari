# AGENTS.md

Global working agreements for Codex CLI. 

## Default autonomy and safety

- Default to read-only exploration and analysis, or create a .tmp workspace for safe experimentation & analysis when needed.
- When edits are needed, prefer workspace-scoped write access and keep changes inside the repo.
- Avoid bypassing safeguards (approvals/sandbox) unless explicitly requested and the environment is already isolated.
- Use fully autonomous modes only for trusted, version-controlled repos and limited-scope tasks.

## Baseline workflow

- Start every task by determining:
  1. goal + acceptance criteria,
  2. web search to gather context and conceptually determine best approach, 
  3. constraints (time, safety, scope),
  4. what must be inspected (files, commands, tests).
- If requirements are ambiguous, ask targeted clarifying questions before making irreversible changes.
- When changes are required:
  - firstly explain the overall approach conceptually on a high-level,
  - then once users understands, propose a short plan (2–6 bullets), then execute.

## Editing files

- Make the smallest safe change that solves the issue.
- Preserve existing style and conventions.
- Prefer patch-style edits (small, reviewable diffs) over full-file rewrites.
- After making changes, run the project’s standard checks when feasible (format/lint, unit tests, build/typecheck).

## Host package installation policy (required)

- Codex must **never** install system packages on the host (no `pacman`, `yay`, `pipx`, global `npm`, etc.) unless explicitly instructed.
- Prefer project scoped `pixi` packages for or container images to supply all tooling used by the project.

## Container-first policy (required)

- For code projects and dependencies: **use containers by default**.
- If the repo has an existing container workflow (Dockerfile/compose/Makefile targets), follow it.
- If the repo has no container workflow, create a minimal one.
- Keep repo-specific container details in the repo’s `AGENTS.md` (see template below).

## Secrets and sensitive data

- Never print secrets (tokens, private keys, credentials) to terminal output.
- Do not request users paste secrets.
- Avoid commands that might expose secrets (e.g., dumping env vars broadly, `cat ~/.ssh/*`).
- Prefer existing authenticated CLIs; redact sensitive strings in any displayed output.

## Context7 (coding library docs)

Use Context7 to fetch accurate, version-matched documentation during coding tasks.

- Add `use context7` when you need library/API docs.
- If known, pin the library with slash syntax (e.g., `use library /supabase/supabase`).
- Mention the target version.
- Fetch minimal targeted docs; summarize (no large dumps).

If the tool or library is not in Context7, mention that too and proceed with best-effort web search.

This is not applicable for general research or non-coding tasks.

## Task tracking for multi-step work (recommended)

For non-trivial tasks (multi-step, >30 minutes, or spanning sessions), keep two files which you are free to edit (without user approval) as the conversation progresses:

### `PLANS.md` (execution plan + progress ledger)

Keep these sections up to date:
- Purpose / Big Picture
- Conversation Summary (at least 5 bullets; add more as needed to match scope: goals, decisions, assumptions, deferrals, evidence)
- Progress (checkboxes + timestamps)
- Surprises & Discoveries (evidence snippets)
- Decision Log (decision + rationale + date)
- Outcomes & Retrospective
- Validation and Acceptance
- Artifacts & References (links to key docs, specs, or notebooks created)

### `MEMORIES.md` (durable project memory)

Keep short, high-signal bullets:
- Current state (key paths)
- Decisions (what/why)
- Conventions (tooling, commands)
- Gotchas (failure modes + fixes)
- Open questions / TODO
- Evidence / Metrics (any measurements or observed values that guided decisions)
- Artifacts (files created/updated with brief purpose)
- Deferrals (explicitly note what was postponed and why)

Additional capture rules:
- When a conceptual decision is made, record it in `Decision Log` with date and rationale.
- When work is deferred, log it explicitly in both `PLANS.md` and `MEMORIES.md`.
- When a new document/notebook/spec is created, add a link in `PLANS.md` and a brief note in `MEMORIES.md`.

## Definition of done

A task is done when:
- the requested change is implemented or the question is answered,
- impact is explained (what changed, where, why),
- verification is provided (commands run / tests / clear manual steps),
- follow-ups are listed if anything was intentionally left out.
