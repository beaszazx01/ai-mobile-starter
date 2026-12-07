# Nexos Aethel — Fast-Track Development Plan
Date: 2026-12-08

## Objective
Build a zero-cost AI-agent workflow that receives tasks,
delegates coding, edits multiple files, runs tests, reviews diffs,
and reports results through GitHub. Minimize manual copy/paste
between ChatGPT and Termux.

## Core Capabilities
1. Agent coding and task delegation.
2. Inline completion through existing supported editors.
3. Multi-file editing with isolated workspaces.
4. Diff review before accepting changes.
5. Agent dashboard for queues, status, tests, and reports.

Out of scope: building a new IDE or developing native IDE integrations/extensions.

## Three-Phase Plan

### Phase 1 — Security and Stability
- Fix the three confirmed symlink issues:
  Nexus I/O lock, Dispatcher output directories, predictable temp file.
- Add regression tests before source fixes.
- Verify atomic writes, race protection, result relay, path safety,
  and safety gates.
- Run full regression and close Phase 1 only after all acceptance criteria pass.
- Current status: IN PROGRESS / NOT PASSED.

### Phase 2 — GitHub, Termux, and Agent Automation
- Use GitHub as the task board and shared record.
- Build one safe Termux command for status, task retrieval,
  tests, and report submission.
- Reduce manual copy/paste to initial setup and approval points.
- Add Agent Adapter and routing for Antigravity, Gemini, Groq,
  or local tools only when compatibility and zero-cost use are verified.
- Support isolated multi-file workspaces.

### Phase 3 — Review and Dashboard
- Display task queues, agent status, diffs, tests, and reports.
- Run tests automatically after edits.
- Return failed work for correction.
- Require approval before commit/push.
- Verify the complete workflow and recovery behavior.

## Fast-Track Method
- Check GitHub and local worktree before significant changes.
- Read only relevant files.
- Batch independent tasks and isolate concurrent workspaces.
- Test confirmed defects first; targeted tests before full regression.
- Avoid duplicate infrastructure and unrelated changes.
- Never stage unrelated files.

## Mandatory Zero-Cost Rules
- Additional cost budget: THB 0.
- Use only services confirmed free without paid fallback or metered billing.
- Unknown cost or eligibility: DENY.
- Free quota exhausted: STOP; never switch to paid services.
- No paid API, paid extension, paid hosting, or paid plugin.

## Mandatory Safety Gates
- execution_enabled=false
- approval_required=true
- publishing_enabled=false
- Do not activate Worker, Dispatcher, Bridge, Watchdog,
  Gateway, or production services without separate approval.
- No commit/push without explicit approval.
- Never use git add -A.
- Never delete or overwrite existing modified, untracked,
  or backup files without approval.

## Completion Target
A user submits a task once. Nexos routes it to an eligible agent,
performs authorized edits and tests, records diffs and results in GitHub,
and presents the work for GPT review and user approval.
The complete workflow must remain zero-cost and fail-closed.
