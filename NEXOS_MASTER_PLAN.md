# NEXOS Autonomous System — Master Plan

**Status:** Locked architecture / phased implementation plan  
**Repository:** `beaszazx01/ai-mobile-starter`  
**Branch context:** `nexus-dashboard` (GitHub write access currently blocked)  
**Execution and publishing:** Disabled by default

## 1. Objective
Build a reliable autonomous workflow that accepts a task from ChatGPT, plans and coordinates it through NEXOS Core, stores task state and evidence in GitHub, dispatches work through the Bridge to a Termux Worker, runs bounded tests and QA, and returns a verified report. The goal is to restore a supported ChatGPT-to-Termux task channel without manual copy/paste.

## 2. Locked Architecture
Do not redesign, replace, fork, or add parallel queues, bridges, workers, or architectures without explicit user approval.

1. **ChatGPT — Command & Supervisor:** command intake, analysis, planning, QA, and reporting.
2. **NEXOS Core:** AI Coordinator, GPT/Gemini routing, Task Planner, Revision Control.
3. **GitHub — Central Database:** Queue, Tasks, Status, Proposals, Reports, Audit History.
4. **Dispatcher:** task control and assignment.
5. **Bridge:** communication channel between control plane and worker.
6. **Termux Worker:** sandboxed execution, tests, and evidence reporting.
7. **QA — Accept / Reject / Revision:** evidence-based review, bounded revisions, and stop conditions.

## 3. Safety and Operating Rules
- Inspect read-only before changing anything.
- Preserve all data, backups, logs, artifacts, Git history, untracked files, and existing Legacy/V2 systems.
- Never expose API keys, tokens, `.env` contents, or secrets in reports.
- No destructive `git reset`, `git clean`, force-push, deployment, or main-branch write without explicit approval.
- Keep `execution_enabled=false`, `publishing_enabled=false`, and direct AI GitHub writes disabled until explicitly approved.
- Watchdog stays OFF until duplicate Bridge/Worker launch causes are identified and Phase 1 gate passes.
- No claims of execution, tests, commits, gates, or completion without verifiable evidence.
- Avoid repeated manual command-copy steps; commands are fallback only while restoring the supported channel.

## 4. Phased Roadmap and Gates

### Phase 1 — Stabilize & Protect
Investigate duplicate Bridge/Worker launch root causes, PID and lock handling, Dispatcher behavior, polling/retry/timeouts, idempotency, and safe stop/start. Keep Watchdog off until the gate passes.
**Gate:** duplicate launches are explained and controlled; process/lock lifecycle, stop/start, retry, timeout, and idempotency behavior are inspected and tested safely; evidence is recorded.

### Phase 2 — NEXOS Core Integration
Integrate GPT/Gemini routing, bounded context, secret filtering, timeouts, and fallback behavior. Reuse the existing queue and worker; do not create duplicates.
**Gate:** routing and fallback tests pass; sensitive data is filtered; timeouts are bounded and documented.

### Phase 3 — Task Engine & GitHub Protocol
Define task schema, unique IDs, lifecycle/status transitions, assignment, revision metadata, reports/evidence, idempotency, retries, and audit trail.
**Gate:** lifecycle and duplicate-submission behavior are tested; records remain auditable.

### Phase 4 — Autonomous Worker
Run tasks in a scoped sandbox/worktree, apply limited edits, execute approved tests, and produce proposals. No direct main-branch writes or deployments.
**Gate:** sandbox boundaries and task scope are enforced; output is reviewable; changes are proposals only.

### Phase 5 — QA & Revision
QA evaluates evidence and returns ACCEPT, REJECT, or REVISION. Default maximum is three revision attempts. Stop when limits are reached or reviewers disagree on a risky change.
**Gate:** decisions are evidence-backed; revision limits and halt conditions are enforced.

### Phase 6 — ChatGPT Gateway
Establish a supported channel for ChatGPT task submission, Termux polling, and results returned to ChatGPT. Manual copy/paste is not the target workflow.
**Gate:** a test task can be submitted and its verified result returned end-to-end through the supported channel.

### Phase 7 — Reliability & Recovery
After Phase 1 passes, implement health checks and Watchdog as approved, safe restart, duplicate prevention, backoff, stale-task recovery, and pause/resume/stop.
**Gate:** fault and recovery scenarios pass without duplicate work or unsafe execution.

### Phase 8 — Full Automation & Acceptance
Run full end-to-end acceptance: ChatGPT → plan → task → poll → sandbox worker → tests → evidence → QA → revision/accept → report. Include failure, security, and recovery controls.
**Gate:** all required end-to-end, failure, security, and recovery scenarios pass with evidence; all safety controls remain enforced.

## 5. Task Lifecycle (Target Protocol)
Suggested lifecycle states, subject to implementation review: `QUEUED` → `PLANNED` → `ASSIGNED` → `RUNNING` → `TESTING` → `QA` → `ACCEPTED` / `REJECTED` / `REVISION`. Tasks may also enter safe `PAUSED`, `FAILED`, or `CANCELLED` states. Enforce unique task IDs, valid transitions, bounded retries, revision limits, and audit history.

## 6. Evidence and Reporting
Every task report should include, where applicable:
- Task ID and concise objective
- Current status and timestamps
- Assigned component/worker
- Scope of files or actions
- Test commands and outcomes (only actually executed)
- Evidence/log/artifact references, with secrets redacted
- QA decision and rationale
- Revision count and stop-condition result
- Errors, recovery actions, and unresolved issues

A status snapshot is historical until refreshed and verified; reported `ONLINE` status alone does not prove a live service.

## 7. Milestone Targets
Progress targets are planning markers only—not verified completion percentages:
- Phase 1: 25%
- Phase 2: 40%
- Phase 3: 55%
- Phase 4: 70%
- Phase 5: 80%
- Phase 6: 90%
- Phase 7: 95%
- Phase 8: 100%

## 8. Current Known Constraints / Snapshot
- GitHub repository is readable, but connector writes returned HTTP 403 `Resource not accessible by integration`; the plan was not uploaded and no commit was created by that failed attempt.
- ChatGPT does not currently have a verified Termux shell/remote-command channel.
- Existing reports and process snapshots are historical and must not be treated as live state.
- Preserve existing V2/Legacy components, local changes, untracked files, backups, logs, and artifacts during any future work.

## 9. Immediate Next Actions (Read-Only First)
1. Refresh current repo and Termux state safely; establish what is actually running and what files/changes exist.
2. Trace and document duplicate Bridge/Worker launch paths and PID/lock handling.
3. Review Dispatcher polling/retry/timeout/idempotency and safe stop/start behavior.
4. Produce Phase 1 findings and evidence; do not enable Watchdog before the Phase 1 gate is approved.
5. Continue phases sequentially, with evidence and explicit gates; do not skip ahead.

## 10. Definition of Complete
The system is complete only when Phase 8 end-to-end acceptance passes, the supported ChatGPT-to-Termux channel is verified, tasks execute within approved sandbox limits, tests and QA decisions are evidence-backed, revisions and recovery are bounded, audit history is intact, and safety controls are verified. No completion claim without recorded proof.

## 11. Phase 1–5: ทำ Core, Worker, Task Engine, Sandbox และ QA ให้เสถียร
Phase 6: ทำ Gateway ให้ ChatGPT และ NEXOS ติดต่อกันได้ถาวร
Phase 7: Recovery, Reconnect, Health Monitoring
Phase 8: ทดสอบ Full E2E จนครบ Acceptance
Mobile APK: สร้างแอป Android เป็น Control Panel เชื่อมกับ Gateway ที่ผ่านการทดสอบแล้ว
ทดสอบ APK กับระบบจริง และสร้างไฟล์ APK สำหรับติดตั้ง
เพิ่มแผนการนี้เข้า master plan
9. Immediate Next Actions (Read-Only First)
1. Refresh current repo and Termux state safely; establish what is actually running and what files/changes exist.
2. Trace and document duplicate Bridge/Worker launch paths and PID/lock handling.
3. Review Dispatcher polling/retry/timeout/idempotency and safe stop/start behavior.
4. Produce Phase 1 findings and evidence; do not enable Watchdog before the Phase 1 gate is approved.
5. Continue phases sequentially, with evidence and explicit gates; do not skip ahead.
10. Definition of Complete
The system is complete only when Phase 8 end-to-end acceptance passes, the supported ChatGPT-to-Termux channel is verified, tasks execute within approved sandbox limits, tests and QA decisions are evidence-backed, revisions and recovery are bounded, audit history is intact, and safety controls are verified. No completion claim without recorded proof.