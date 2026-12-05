# NEXOS Device Control — Shizuku Integration

Status: PROPOSED — NOT IMPLEMENTED
Priority: After Zero-Cost and Safety Core verification
Target: Android application in ai-mobile-starter

## 1. Objective

Build NEXOS as an Android device-control assistant using Shizuku.
GPT acts as supervisor and planner. The Android application validates
requests, obtains user approval, executes allowlisted operations, and
returns auditable results.

Shizuku is a privilege bridge, not an AI provider, task scheduler,
unrestricted shell, or replacement for Android security boundaries.

## 2. Non-Negotiable Policies

1. Zero-Cost Enforcement has the highest priority.
2. Unknown or unverified cost, billing, licensing, quota, or terms means DENY.
3. No live API or paid service may be used to test whether it is free.
4. AI must never execute arbitrary shell commands.
5. Only explicitly implemented and allowlisted operations may run.
6. User approval is required for every system-changing operation.
7. Approval cannot override Zero-Cost Enforcement or Android permissions.
8. No Root escalation, permission bypass, or hidden background control.
9. Secrets must never be stored in the APK, logs, or task reports.
10. Every operation must produce an audit record.

## 3. Architecture

GPT Supervisor
    |
    v
NEXOS Task and Policy Engine
    |
    v
Android Device Control Module
    |
    v
Shizuku API / UserService
    |
    v
Android System
    |
    v
Result Validation and Audit Log
    |
    v
NEXOS Task Board / GitHub

The Android application is the enforcement point for local device
permissions and user approval. A remote task or AI response alone
must never authorize a device-changing operation.

## 4. Permission Levels

### L1 — Read-only

Examples:
- Inspect Android version and device capabilities.
- Inspect permitted package metadata.
- Check Shizuku service and permission status.
- Read system information explicitly allowed by Android.

Approval:
- No per-operation approval for a predefined read-only allowlist.
- Sensitive data access remains prohibited unless separately authorized.

### L2 — Controlled System Changes

Examples:
- Change specifically supported system settings.
- Enable or disable explicitly allowlisted components.
- Manage supported application settings.

Approval:
- Require explicit approval for each operation.
- Display target, requested change, and expected impact before execution.

### L3 — Advanced Operations

Examples:
- Uninstall an application.
- Change high-impact system configuration.
- Perform operations that are difficult to reverse.

Approval:
- Require explicit one-time approval.
- Show the exact target and consequences.
- Require a separate confirmation for destructive actions.
- Reject unsupported or irreversible operations.

## 5. Command Model

Commands must use structured operation identifiers and validated
parameters, not arbitrary shell text.

Each operation definition must specify:
- Operation identifier
- Permission level
- Allowed parameter schema
- Target validation rules
- Required Android permission
- Required Shizuku permission
- Approval requirement
- Expected side effects
- Rollback or recovery information, when available
- Test cases

Unknown operation identifiers or parameters must be rejected.

## 6. Approval Flow

1. GPT proposes a structured task.
2. NEXOS validates the operation against its local allowlist.
3. NEXOS checks Zero-Cost policy and Android permissions.
4. NEXOS displays the exact action and its impact.
5. The user explicitly approves or rejects the operation.
6. NEXOS revalidates the request immediately before execution.
7. Shizuku executes only the approved operation.
8. NEXOS validates the result and writes an audit record.

Approval must be bound to the exact operation and parameters.
Changing the target or parameters invalidates the approval.

## 7. Audit Log

Record:
- Task ID
- Operation identifier
- Permission level
- Target identifier, with sensitive data minimized
- Approval decision and timestamp
- Shizuku availability and permission result
- Execution result
- Error category
- Before/after state when safe and available

Never record passwords, API keys, authentication tokens, or
unnecessary personal data.

## 8. Failure Behavior

Fail closed when:
- Shizuku is unavailable or permission is revoked.
- Android denies the requested operation.
- The operation is not allowlisted.
- Approval is missing, expired, or does not match the request.
- Cost or licensing evidence is unknown.
- Parameters fail validation.
- Execution result cannot be verified.

No automatic retry for destructive or state-changing operations.

## 9. Implementation Phases

### Phase A — Design and Compatibility
- Inspect the existing Android application.
- Verify Android SDK and minimum supported version.
- Review official Shizuku API documentation and license.
- Verify dependency cost and terms before adding dependencies.
- Do not change existing project files in this phase.

### Phase B — Read-only Inspector
- Integrate Shizuku connection status.
- Check permission and service availability.
- Implement a small read-only allowlist.
- Add offline unit tests and failure tests.

### Phase C — Approval Engine
- Implement structured operation requests.
- Bind approval to exact operation parameters.
- Add expiration, rejection, and audit behavior.
- Test forged, missing, stale, and modified approvals.

### Phase D — Controlled Operations
- Add one operation at a time.
- Require explicit approval.
- Validate preconditions and postconditions.
- Add recovery behavior where possible.

### Phase E — Advanced Operations
- Add only after L1 and L2 pass all tests.
- Require one-time confirmation for each high-impact action.
- Keep destructive operations disabled by default.

## 10. Acceptance Criteria

- No arbitrary AI-generated shell command can execute.
- Unknown operations are rejected.
- Missing or mismatched approval is rejected.
- Shizuku permission loss causes safe failure.
- Zero-Cost policy cannot be overridden.
- No provider or network call is required for local device control.
- Tests run offline with mocks.
- Audit records contain no secrets.
- Android app remains usable when Shizuku is unavailable.
- Existing NEXOS worker, gateway, and task data remain untouched.

## 11. Current Restrictions

This document is a proposal only.

Do not start Shizuku services, execute device-control commands,
add external dependencies, modify Android application code,
or activate NEXOS workers as part of this documentation task.

Implementation requires a separate reviewed patch and explicit approval.
