# NEXOS Master Plan — Reusable Architecture & Historical Assets

Status: Supporting planning document
Target: Review and selectively incorporate into the canonical NEXOS Master Plan.
Rule: This document does not authorize activation, deployment, merging, or destructive changes.

## 1. Locked Architecture

The following responsibilities and boundaries are the NEXOS reference architecture.

1. ChatGPT — Supervisor and Reviewer
   - Reads GitHub state and verified evidence.
   - Analyzes, plans, assigns scoped tasks, and reviews results.
   - Does not directly write repository files through GitHub APIs.
   - Uses Termux as the standard GitHub write channel.

2. NEXOS Core
   - Coordinates AI providers and task planning.
   - Owns routing, task policy, and revision control.
   - Must not introduce a parallel task engine.

3. GitHub — Central Task Board and Record
   - Stores plans, issues, task instructions, status, reports, tests, and history.
   - Acts as the shared source of truth.
   - Changes are made through Termux Git operations.

4. Dispatcher
   - Routes eligible tasks according to the approved task schema and policy.
   - Must not bypass approval or execution gates.

5. Bridge
   - Synchronizes GitHub task information with the local NEXOS environment.
   - Must use the canonical task format and existing audit trail.

6. Termux Worker
   - Performs scoped work in the approved local workspace.
   - Runs tests and reports evidence.
   - Must not execute unrestricted shell commands or publish changes without authorization.

7. QA
   - Reviews diffs, test results, and evidence.
   - Records ACCEPT, REJECT, or REVISION.
   - A phase or gate cannot pass without its required evidence.

### Mandatory operating rules

- Check GitHub and local state before continuing work.
- Resume from verified checkpoints; do not repeat completed work without reason.
- Inspect before editing and back up before modifying existing files.
- Prefer the smallest change that satisfies the requirement.
- Preserve untracked files, backups, logs, and local changes.
- Run offline or mock tests before live integration tests.
- Keep execution disabled and approval required unless a specific gate is approved.
- No unapproved Worker, Dispatcher, or Watchdog activation.
- No unapproved Bridge restart, deployment, merge, or destructive cleanup.
- Never commit secrets, tokens, API keys, or credential files.

## 2. Existing Assets to Reuse After Verification

Reuse existing components where they meet the locked architecture. Do not create replacements before inspecting the current implementation.

| Asset | Intended reuse | Required verification |
|---|---|---|
| `nexus-v3/github_bridge.py` | GitHub synchronization | Identity, polling, task schema, retries, audit, safe failure |
| NEXOS Worker V3 | Scoped task execution | Queue compatibility, approval checks, sandbox boundaries, reporting |
| Existing Dispatcher | Task routing | Eligibility rules, duplicate prevention, approval enforcement |
| `nexus-control.sh` | Service lifecycle and operator controls | Start/stop guards, rollback, PID identity, backup behavior |
| Function Registry | Reusable function definitions | Stable identifiers, permissions, documentation, recovery |
| GitHub reporting scripts | Publish task and diagnostic reports | Secret redaction, accurate status, failure handling |
| Backup and restore scripts | Recovery capability | Backup integrity and tested restoration |
| Offline test suite | Regression and safety validation | Reproducible results and coverage of failure paths |
| Android project and APK workflow | Existing mobile build capability | Build reproducibility, workflow permissions, artifact validation |

### Reuse conditions

- Confirm the current file and implementation before relying on historical descriptions.
- Confirm compatibility with the canonical task schema.
- Preserve existing interfaces unless an approved change requires otherwise.
- Record file paths, hashes, test commands, and results as evidence.
- Mark unverified components as NOT VERIFIED rather than assuming they work.

## 3. Excluded from the Active Architecture

The following items must not be integrated into the active system unless a future approved design explicitly changes this decision.

- The standalone Gateway JSONL queue at `~/.config/nexus/inbox.jsonl`.
- A second task engine, parallel queue, duplicate Worker, duplicate Bridge, or alternate execution path.
- Unrestricted shell execution or unrestricted filesystem/service control.
- Automatic activation of services before the relevant Gate and explicit approval.
- Stale PID files, old dashboard snapshots, and historical PASS results used as proof of current health.
- Blind branch synchronization, force-push, reset, clean, or destructive cleanup.

Exclusion means do not integrate these into the active architecture. It does not authorize deleting source files, logs, backups, prototypes, or historical evidence.

The Gateway prototype may remain archived for reference. Any future Gateway work must act only as an adapter to the canonical NEXOS task flow and must not introduce another queue or execution engine.

## 4. Phase Mapping

- Phase 1 — Verify lifecycle safety, process identity, startup preflight, rollback, stop behavior, and offline tests. Keep unresolved live-service and remote-publication requirements blocked.
- Phase 2 — Reuse and verify the canonical task schema, queue handling, and task lifecycle.
- Phase 3 — Verify Bridge synchronization, error handling, audit, and recovery.
- Phase 4 — Verify Worker sandboxing, approval enforcement, tests, and reporting.
- Phase 5 — Verify QA, evidence capture, and controlled revision flow.
- Phase 6 — Integrate external access only through the existing Core/Bridge/Dispatcher/Worker architecture, with security and approval gates.
- Phase 9 — Reuse verified reporting, observability, backup, and recovery assets.

Phases 7 and 8 must follow the canonical Master Plan. This supporting document does not redefine them.

## 5. Historical Evidence — Not Current Status

Historical reports have described:
- Bridge running while Worker and Dispatcher were stopped and Watchdog was off.
- Phase 1 offline checks with 14 PASS, 0 FAIL, and 4 BLOCKED.
- A dashboard snapshot with `last_sync` set to `Not synced`.

These are historical observations only. Recheck current Termux and GitHub state before making operational decisions.

The four previously reported Phase 1 blockers were:
1. Live Bridge crash/restart recovery.
2. Real-service Controller rollback after startup failure.
3. Full operational restore from production backup.
4. Remote publication of Function Registry and Master Plan updates.

Do not mark Phase 1 complete until every required gate has current, reproducible evidence.

## 6. Next Safe Actions

1. Audit existing assets read-only and compare local files with GitHub.
2. Re-run offline tests and preserve their complete output.
3. Verify task schema compatibility across Bridge, Dispatcher, and Worker.
4. Record unresolved blockers explicitly.
5. Update the canonical Master Plan only after findings are verified and reviewed.

No service activation, deployment, merge, or production integration is authorized by this document.
