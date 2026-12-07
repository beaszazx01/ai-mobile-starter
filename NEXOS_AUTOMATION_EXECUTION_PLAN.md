# Nexos Aethel — Automation Execution Plan

- Document type: Subordinate execution plan
- Status: PLANNING
- Created: 2026-12-07
- Repository: beaszazx01/ai-mobile-starter
- Target branch: nexus-dashboard

## 1. Authority and Scope

NEXOS_MASTER_PLAN.md remains the canonical project roadmap and takes precedence over this document.

This document records the implementation sequence and safety boundaries for the automation work. It does not replace, override, or independently change any Master Plan phase, gate, approval requirement, or verified status.

Do not execute, publish, commit, push, deploy, or activate services based solely on a plan. Each operational action must satisfy the existing authorization and safety requirements.

## 2. Current Verified Project Direction

Priority 0 — Direct ChatGPT to NEXOS Gateway — is the immediate project priority and is tracked in GitHub Issue #7.

Verified:
- Authenticated Gateway intake returned HTTP 202.
- The accepted task was present in the canonical Dispatcher Outbox.
- Unauthenticated intake returned HTTP 401.
- Task intake is verified, but direct ChatGPT invocation is not verified.

Not yet verified:
- Direct ChatGPT-to-Gateway invocation without user-mediated Termux commands.
- Autonomous Worker execution and Bridge routing.
- Status and report retrieval through the integration.
- Complete ChatGPT-to-task-to-report round trip.
- Production activation.

Phase 1 remains IN PROGRESS / NOT PASSED. Its outstanding live-service evidence must not be treated as passed.

## 3. Operating Model

- ChatGPT: supervisor, planner, task author, reviewer, and acceptance assessor.
- GitHub: canonical task board, source history, implementation records, test evidence, and reports.
- Existing NEXOS Gateway and canonical task protocol: integration entry point.
- Existing Dispatcher, Bridge, and Worker: retain their established responsibilities.
- Termux: controlled implementation and test environment.

Do not create a parallel task queue, task engine, Dispatcher, Bridge, or Worker to implement Priority 0.

ChatGPT must not be represented as continuously operating in the background. It acts when the user or supported ChatGPT integration invokes it.

## 4. Mandatory Safety Constraints

### 4.1 Zero-Cost Enforcement

Zero-Cost Enforcement is permanent and system-wide.

- Permitted cost is exactly zero.
- Verify pricing, account eligibility, quota, usage limits, terms, and billing status before any external service invocation.
- Unknown, stale, ambiguous, or unverifiable cost means DENY.
- Never make a trial request to discover whether a service is free.
- Never use paid, metered, credit-based, subscription-based, or card-backed billing services.
- Credentials do not prove free entitlement.
- Stop when free quota is exhausted. Do not bypass limits or fall back to a cost-uncertain provider.
- No approval, configuration, agent, or emergency process can override this policy.
- Record preflight decisions without exposing secrets.

### 4.2 Execution and Publishing

- Preserve execution_enabled=false and approval_required=true unless a separately authorized change is made under the governing project controls.
- Preserve publishing_enabled=false where currently required.
- Do not enable arbitrary shell execution or unrestricted filesystem access.
- Do not merge, deploy, or activate production services as part of documentation or planning.
- Do not change live service lifecycle state without the required explicit approval.
- Never include credentials, tokens, private keys, or unredacted secrets in GitHub artifacts.

### 4.3 Isolation and Fail-Closed Behavior

- Prefer offline tests and isolated temporary workspaces.
- Restrict file operations to explicitly allowed paths.
- Reject malformed tasks, unknown task types, unsafe paths, symlinks escaping the workspace, and untrusted shell commands.
- Use bounded timeouts and retries, idempotency, duplicate-task protection, and auditable state transitions.
- Stop safely on unexpected writes, secret exposure, resource exhaustion, duplicate workers, branch drift, test failures, or uncertain cost.
- Do not perform live restore or real-service rollback tests without the required separate approval.

## 5. Implementation Sequence

### Stage 0 — Baseline and Preflight

1. Read the latest Master Plan and GitHub Issue #7.
2. Verify repository, branch, commit, and working-tree state.
3. Inspect the existing Gateway, authentication, canonical task schema, Dispatcher, Bridge, Worker, and report retrieval paths.
4. Identify supported ChatGPT integration methods and account requirements.
5. Verify zero-cost eligibility before using any external service.
6. Record findings and blockers before changing implementation.

Exit condition: architecture, integration method, cost eligibility, and safety boundaries are documented. No production activation.

### Stage 1 — Minimal ChatGPT Integration Contract

1. Define the smallest contract needed for task submission, status lookup, and report retrieval.
2. Reuse the existing Gateway and canonical task protocol.
3. Preserve authentication and authorization boundaries.
4. Validate task schema, request identity, idempotency, and secret redaction.
5. Reject arbitrary shell and unrestricted filesystem requests.

Exit condition: contract and security tests pass offline or in an approved isolated environment.

### Stage 2 — Read-Only and Intake Verification

1. Verify supported integration configuration without enabling task execution.
2. Test authentication and authorization.
3. Test task submission and Request ID handling.
4. Test status and report retrieval.
5. Test invalid input, duplicate requests, unauthorized requests, and failure responses.

Exit condition: integration can safely submit and inspect tasks while execution remains disabled.

### Stage 3 — Isolated End-to-End Test

1. Use a dedicated test task and isolated environment.
2. Verify the complete request, queue, status, and report path.
3. Verify idempotency and duplicate-request handling.
4. Verify redaction and audit records.
5. Verify failure handling and safe shutdown.
6. Record exact evidence, test results, and limitations.

Exit condition: isolated end-to-end acceptance evidence is complete. This does not authorize production activation.

### Stage 4 — Controlled Execution Pilot

This stage requires a separate readiness review and the applicable explicit authorization.

1. Use only the existing Worker and canonical task protocol.
2. Restrict task types and filesystem access through allowlists.
3. Keep work isolated from production files.
4. Run offline tests first.
5. Produce a reviewable diff, test summary, and redacted logs.
6. Keep automatic publishing, merging, deployment, and live service changes disabled unless separately authorized.

Exit condition: pilot safety, isolation, reliability, and recovery behavior are demonstrated.

### Stage 5 — Review and Acceptance

1. ChatGPT reviews GitHub task records, diffs, test evidence, and reports.
2. Reject incomplete or unverifiable results.
3. Return failed work for correction with a bounded scope.
4. Record acceptance evidence and unresolved blockers.
5. Update the Master Plan only when new evidence justifies a status change.

Exit condition: acceptance criteria are met and all required approvals are independently satisfied.

## 6. Phase 1 Relationship

Priority 0 remains the immediate priority according to the current Master Plan.

After Priority 0 is unblocked or completed, resume Phase 1 completion. Do not mark Phase 1 passed based on historical reports or isolated tests alone.

Outstanding evidence includes:
- Bridge crash/restart recovery.
- Controller rollback against real services.
- Fresh reconciliation of Bridge, Worker, Dispatcher, and Watchdog state.
- Remaining Phase 1 reliability gates.

Watchdog remains OFF until its required reliability Gate passes. Do not disturb live services merely to obtain evidence.

## 7. Acceptance Criteria

The automation integration is not accepted until evidence demonstrates:

- Supported ChatGPT integration method and account requirements are verified.
- Zero-cost preflight is enforced before external invocation.
- Authentication and authorization work as intended.
- Invalid and unauthorized requests are rejected.
- Canonical task schema and existing Gateway are reused.
- Task submission returns and preserves the correct Request ID.
- Status and report retrieval work through the same supported integration.
- Duplicate requests are handled idempotently.
- Secrets are redacted from reports and logs.
- Arbitrary shell and unrestricted filesystem access are rejected.
- Failures, timeouts, and shutdown are handled safely.
- Isolated end-to-end tests pass.
- No production activation or deployment occurs without separate authorization.
- Master Plan phase statuses remain evidence-based.

## 8. Explicit Exclusions

Unless separately added to the Master Plan and properly authorized, this plan does not authorize:

- Paid or cost-uncertain providers, APIs, models, hosting, compute, or storage.
- A parallel queue, Dispatcher, Bridge, or Worker.
- Arbitrary remote shell execution.
- Unrestricted filesystem access.
- Production deployment or service activation.
- Live restore, real-service rollback, or destructive recovery tests.
- Automatic commits, pushes, merges, or releases by the Worker.
- Device control or Shizuku operations.
- Android APK release or installation.
- Changing any Master Plan gate or declaring a phase complete.

## 9. Stop Conditions

Stop the affected operation immediately if:
- Zero-cost eligibility cannot be verified.
- A possible charge or billing exposure is detected.
- Credentials or secrets may be exposed.
- A task is malformed, unauthorized, or outside the allowlist.
- A file operation escapes the isolated workspace.
- Unexpected production state changes occur.
- Duplicate execution or unsafe process state is detected.
- Tests fail or evidence is incomplete.
- Repository or remote branch state differs unexpectedly.

Record the reason and preserve diagnostic evidence without secrets. Do not bypass the stop condition with retries or fallback services.

## 10. Current Status

- Priority 0: immediate priority; intake partially verified; full integration NOT VERIFIED.
- Phase 1: IN PROGRESS / NOT PASSED.
- Phases 2–9: NOT PASSED.
- Production activation: NOT APPROVED by this document.
- This document: planning record only; implementation and acceptance remain separate activities.

Update this document only when supported by new evidence. The Master Plan remains authoritative.
