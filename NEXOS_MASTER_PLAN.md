NEXOS MASTER PLAN UPDATE — EXECUTION PROTOCOL & VERIFIED STATUS


Purpose


Update the existing NEXOS_MASTER_PLAN.md by integrating the execution rules, complete roadmap, Phase 9 Mobile APK, Gate criteria, and latest verified progress.


This is a plan update only. Do not execute tasks, change code, start services, commit, push, or deploy as part of this update.



1. ARCHITECTURE — LOCKED


The existing architecture is fixed. Do not redesign, replace, fork, duplicate, or introduce parallel systems.




ChatGPT — Command & Supervisor


NEXOS Core — AI Coordinator, GPT/Gemini Routing, Task Planner, Revision Control


GitHub — Central Database for Queue, Tasks, Status, Proposals, Reports, and Audit


Dispatcher


Bridge


Termux Worker — Sandbox, Execute, Test, Report


QA — Accept / Reject / Revision




All future phases must operate within this architecture.



2. MASTER EXECUTION PROTOCOL


This protocol applies to all phases and all future sessions.


2.1 Verify Before Work


Before proceeding with any task:




Retrieve the latest Master Plan and Roadmap from GitHub.


Check branches, commits, Issues, Pull Requests, and available task evidence.


Inspect the actual local Termux state when required.


Identify the last completed task and current blocking issue.


Verify whether the proposed work has already been completed.


Never assume previous progress is valid without evidence when verification is possible.




2.2 Continue From the Last Verified Point




Resume from the latest verified checkpoint.


Do not redo completed work without a clear reason.


Reuse existing scripts, tests, modules, and infrastructure.


Avoid unnecessary dependencies, abstractions, duplicated files, or parallel implementations.


Preserve existing user work, untracked files, backups, logs, artifacts, and local changes.




2.3 Inspect Before Modifying


Before every modification:




Inspect the target file and its current behavior.


Identify the exact change required.


Check for existing implementations.


Determine the smallest safe modification.


Create a backup before editing.


Apply changes only within the approved scope.


Run syntax checks and relevant tests.


Verify the resulting behavior and confirm no unrelated changes.




2.4 Termux Command Protocol


For Termux operations:




Send commands in one batch at a time.


Wait for the user to run the commands and return the complete output.


Analyze the output before issuing the next command batch.


Do not stack multiple unverified command batches.


Prefer read-only inspection first.


Clearly label commands that modify files, create backups, run tests, or affect services.


Never assume a command succeeded without its output.




2.5 Safety and Authorization


The following remain disabled unless explicitly approved at the appropriate Gate:




Autonomous execution


Publishing


Main branch modifications


GitHub write operations


Service activation


Watchdog activation


Deployment


Destructive file operations




Do not execute, publish, commit, push, deploy, or activate services based solely on a plan.


2.6 Testing Protocol




Use offline and mock tests before live integration.


Apply Test-Driven Development where appropriate.


Test safety guards, duplicate prevention, idempotency, timeout handling, recovery, and failure paths.


Preserve test evidence.


Do not mark a Gate as passed based on code inspection alone when runtime evidence is required.




2.7 Completion Evidence


A task can only be marked complete when evidence exists.


Accepted evidence may include:




Command output


Test results


Syntax validation


Hash verification


Runtime behavior


Integration test results


QA decision


Device installation and test results




Never report unverified tasks as completed.



3. MASTER ROADMAP


Phase 1 — Stabilize & Protect


Objective: Make existing NEXOS infrastructure stable, predictable, and safe.


Scope:




Duplicate Bridge and Worker prevention


Process detection


PID and locking safety


Dispatcher control


Polling and retry behavior


Timeouts


Idempotency


Graceful stop and restart


Controller hardening


Safe startup preflight


Recovery behavior




Watchdog remains OFF until the required reliability Gate passes.


Phase 1 Gate




[ ] Bridge duplicate prevention verified


[ ] Worker duplicate prevention verified


[ ] Dispatcher duplicate prevention verified


[ ] Controller startup guards verified


[ ] Existing process detection verified


[ ] Graceful shutdown verified


[ ] Timeout behavior verified


[ ] Restart behavior verified


[ ] No unintended service processes


[ ] Watchdog remains OFF until approved


[ ] Regression tests passed


[ ] Backup verified





Phase 2 — NEXOS Core Integration


Objective: Integrate AI coordination into NEXOS.


Scope:




GPT integration


Gemini integration


Model routing


Task planning


Bounded context


Secret filtering


Timeout handling


Fallback behavior


Error handling




Phase 2 Gate




[ ] GPT routing verified


[ ] Gemini routing verified


[ ] Routing rules verified


[ ] Context limits enforced


[ ] Secret filtering tested


[ ] Timeout handling tested


[ ] Fallback tested


[ ] Offline/mock tests passed


[ ] Integration tests passed





Phase 3 — Task Engine & GitHub Protocol


Objective: Establish a reliable task lifecycle and GitHub-based central task protocol.


Scope:




Task schema


Unique task IDs


Lifecycle transitions


Task assignment


Revision metadata


Reports and evidence


Idempotency


Retry rules


Audit trail




Phase 3 Gate




[ ] Task schema validated


[ ] Unique task IDs verified


[ ] Lifecycle transitions enforced


[ ] Duplicate tasks prevented


[ ] Retry behavior tested


[ ] Reports persisted


[ ] Audit evidence recorded


[ ] GitHub protocol tests passed





Phase 4 — Autonomous Worker


Objective: Enable safe task execution inside a restricted environment.


Scope:




Scoped sandbox or worktree


Restricted file access


Limited edits


Approved test execution


Artifact generation


Proposal-only output


No direct Main writes


No autonomous deployment




Phase 4 Gate




[ ] Sandbox isolation verified


[ ] Path restrictions verified


[ ] Unauthorized access blocked


[ ] Worker edits remain within scope


[ ] Tests executed


[ ] Evidence generated


[ ] Proposal created successfully


[ ] No direct Main modification


[ ] No deployment capability





Phase 5 — QA & Revision System


Objective: Introduce evidence-based acceptance and revision control.


QA decisions:




ACCEPT


REJECT


REVISION




Scope:




Evidence-based evaluation


Revision instructions


Maximum 3 revisions by default


Stop on disagreement


Stop on safety violations


Stop when revision limits are reached




Phase 5 Gate




[ ] ACCEPT tested


[ ] REJECT tested


[ ] REVISION tested


[ ] Revision count enforced


[ ] Maximum revision limit enforced


[ ] QA requires evidence


[ ] Disagreement handling tested


[ ] Safety stop verified





Phase 6 — ChatGPT Gateway


Objective: Establish the supported ChatGPT-to-NEXOS task communication channel.

6.1 NEXUS GPT Connector

Objective:
Provide an authenticated, supported interface for ChatGPT to communicate with the existing NEXOS Gateway/Core and retrieve task and system information. The Connector is an adapter only; it must reuse existing infrastructure.

Architecture:

ChatGPT → NEXUS GPT Connector → Secure Gateway/Core → GitHub Task Protocol → Dispatcher → Bridge → Worker → Report → ChatGPT

Scope:

- Read system health and service status.
- Submit tasks through the existing GitHub Task Protocol.
- Retrieve task state, progress, reports, and approved evidence.
- Return structured results and errors with stable request, session, and task IDs.
- Publish only documented and explicitly allowed API operations.

Architecture constraints:

- Reuse the existing Core, Gateway, task schema, authorization, audit trail, Dispatcher, Bridge, and Worker.
- Do not create a second task engine, independent queue, parallel Worker, or alternate execution path.
- Never expose direct Termux shell, arbitrary command execution, unrestricted filesystem access, or unrestricted service control.
- Preserve the existing approval_required and execution_enabled controls.

Security requirements:

- HTTPS for deployed connections.
- Server-side authentication, authorization, and least-privilege operation allowlists.
- Keep secrets in protected server/device storage; never expose them in prompts, source code, schemas, or logs.
- Validate request schemas, payload sizes, task types, and permitted paths.
- Apply rate limits, timeouts, idempotency, replay protection, and bounded polling.
- Redact secrets and record security-relevant actions in the audit trail.
- Fail closed on authentication, authorization, validation, or dependency failures.
- Do not interrupt or restart existing Bridge or other running services during Connector implementation.

Implementation sequence:

1. Inspect existing Core/Gateway endpoints, task schema, authentication, authorization, and deployment.
2. Document and version the minimal API contract (OpenAPI or supported connector/action schema).
3. Implement only the required read-status, submit-task, get-task, and get-report adapter operations.
4. Run offline/mock tests for authentication, authorization, schema validation, secret redaction, idempotency, rate limits, timeouts, error mapping, and forbidden operations.
5. Deploy to an isolated HTTPS test environment.
6. Connect ChatGPT through a supported connector or GPT Actions after verifying current platform requirements.
7. Verify the complete ChatGPT-to-Core-to-task-to-report round trip.
8. Obtain explicit approval before production activation.

Connector Gate:

[ ] Existing Core/Gateway API and authorization inspected
[ ] Versioned API contract documented
[ ] HTTPS, authentication, and least privilege verified
[ ] Operation allowlist and server-side authorization verified
[ ] No direct shell, arbitrary filesystem, or unrestricted Termux access
[ ] Existing task schema and approval controls enforced
[ ] Task submission, status, and report retrieval verified
[ ] Secret redaction and audit trail verified
[ ] Payload validation, rate limits, timeouts, and idempotency tested
[ ] Offline/mock security and failure tests passed
[ ] Isolated HTTPS deployment verified
[ ] ChatGPT-to-Core-to-task-to-report round trip verified
[ ] Production activation explicitly approved

The Connector is a Phase 6 deliverable and may provide the supported interface for the Phase 9 mobile client. It does not replace or weaken any Phase 9 real-device acceptance criteria.



Required flow:


ChatGPT → Gateway/Core → GitHub Task Protocol → Dispatcher → Bridge → Worker → Report → ChatGPT


Scope:




ChatGPT task submission


Gateway


Task tracking


Task polling


Results delivery


Error reporting


Session/task correlation




Manual copy-paste must not be considered the final automated solution.


Phase 6 Gate




[ ] NEXUS GPT Connector API contract documented

[ ] Connector authentication and authorization verified

[ ] Connector security and offline tests passed

[ ] Connector task/status/report round trip verified

[ ] ChatGPT submission works


[ ] Gateway receives request


[ ] Task is persisted


[ ] Dispatcher routes task


[ ] Bridge detects task


[ ] Worker processes task


[ ] Results return to ChatGPT


[ ] Failure states are reported


[ ] Task correlation verified





Phase 7 — Reliability & Recovery


Objective: Ensure safe recovery and long-running reliability.


Scope:




Health checks


Watchdog (only after prior Gates)


Safe restart


Duplicate prevention


Backoff


Stale task recovery


Pause


Resume


Stop


Service recovery


Failure handling




Phase 7 Gate




[ ] Health checks verified


[ ] Duplicate process prevention


[ ] Recovery tested


[ ] Backoff verified


[ ] Stale task handling verified


[ ] Pause tested


[ ] Resume tested


[ ] Stop tested


[ ] Watchdog behavior tested


[ ] No uncontrolled restart loops





Phase 8 — Full Automation & Acceptance


Objective: Complete the end-to-end autonomous workflow.


Required flow:


ChatGPT → Plan → Task → Poll → Sandbox → Execute → Test → Evidence → QA → Revision or Acceptance → Report


Scope:




Full integration


Failure scenarios


Security scenarios


Recovery scenarios


Duplicate scenarios


End-to-end evidence


Final acceptance




Phase 8 Gate




[ ] End-to-end workflow works


[ ] Task lifecycle works


[ ] Worker isolation works


[ ] Tests execute


[ ] Evidence is collected


[ ] QA decisions work


[ ] Revision loop works


[ ] Acceptance works


[ ] Failure recovery works


[ ] Security checks pass


[ ] No unauthorized publishing


[ ] No uncontrolled execution


[ ] Full E2E acceptance evidence recorded





4. PHASE 9 — NEXOS MOBILE CONTROL PANEL (APK)


Objective


Create a native Android APK that serves as a mobile control panel for the existing NEXOS system.


The APK must connect to the existing verified NEXOS Gateway/Core.


It must NOT replace or redesign the locked architecture.


Architecture


Android APK → Secure Gateway → NEXOS Core → Existing GitHub/Dispatcher/Bridge/Worker Infrastructure


The APK is a user interface and control client only.


Required Features


9.1 AI Chat




Chat interface


Submit tasks


Send instructions


Receive results


View task references


Maintain conversation/session context where supported




9.2 Task Dashboard




Queued tasks


Running tasks


Completed tasks


Failed tasks


Accepted tasks


Rejected tasks


Revision tasks




9.3 System Monitor




Core health


Gateway status


Bridge status


Worker status


Dispatcher status


Watchdog status


Connection health




9.4 Task Controls




Pause


Resume


Stop


Retry where authorized


View task details




Controls must be enforced by the backend and must not bypass existing safety restrictions.


9.5 QA & Approval




View proposals


View evidence


Review test results


Accept


Reject


Request revision




Actions must follow the established approval and QA rules.


9.6 Logs & Reports




Task logs


Execution reports


Test reports


QA reports


Error reports


Audit trail




9.7 Connection & Recovery




Secure authentication


Session handling


Reconnection


Connection status


Background recovery


App-kill recovery


Stale UI recovery


Duplicate command prevention




9.8 Mobile Reliability


The mobile app must not be the only process responsible for keeping tasks alive.


Closing or killing the APK must not unintentionally terminate tasks that are already running on the backend.


Android battery optimization and Termux background restrictions must be considered and tested.


9.9 APK Release




Build APK


Install on actual Android device


Verify permissions


Verify connection


Verify task submission


Verify task tracking


Verify controls


Verify logs


Verify reconnection


Verify recovery after app closure


Record release notes


Produce final APK artifact




Phase 9 Gate — Mobile Acceptance




[ ] APK builds successfully


[ ] APK installs on real device


[ ] Authentication works


[ ] Gateway connection works


[ ] AI Chat works


[ ] Task submission works


[ ] Task dashboard works


[ ] System monitor works


[ ] Logs/reports work


[ ] Pause/resume/stop work


[ ] QA and approvals work


[ ] Reconnection tested


[ ] App-kill recovery tested


[ ] Backend continues tasks independently


[ ] Security tests passed


[ ] Final APK artifact saved


[ ] Release notes produced


[ ] Real-device acceptance evidence recorded





5. CURRENT VERIFIED STATUS — DECEMBER 2026


This section records verified evidence. It must be updated when new evidence is obtained.


Local Repository


Repository: beaszazx01/ai-mobile-starter


Current branch: nexus-dashboard


Current local HEAD:


7472b92e7cbbd30a637e627feb18804526f8e5d9


Local branch reports:


ahead 69 commits compared with origin/nexus-dashboard.


The 69 commits must not be blindly pushed or synchronized.


Verified tracked diff:


Only this tracked file is different from the upstream branch:


nexus-dashboard/latest.json


The difference contains dashboard status and last-task metadata.


Untracked Files — MUST PRESERVE




NEXUS_SYNC_TEST.txt


nexus-reports/worker-inspect.txt


nexus-reports/worker-safe-inspect.txt


nexus-v2-test.py




Do not delete, clean, reset, overwrite, or stage these files without explicit approval.


Existing Test Evidence


The file:


~/nexus-v3/patch-in/TEST-RESULTS.txt


contains a recorded result of:


7 tests passed — OK


Tests include:




Dispatcher issue creation with expected label


Existing issue reconciliation without duplicate creation


Durable marker and safety content


Bad task type rejection


Path traversal and secret path rejection


Unknown execution field rejection


Valid request queueing and duplicate idempotency




This is existing historical evidence, not proof that every current runtime integration is functioning.


Existing Diagnostic Report


nexus-reports/latest.json


Reported checks include:




Worker exists


Worker syntax OK


Agent exists


Agent syntax OK


Report exists


Report syntax OK


Worker calls report


Worker uses stdin/devnull


Worker marks jobs done


Agent has interactive input


Gemini key file exists (redacted)


GitHub report script exists




The report is dated November 29, 2026.


This report must be treated as historical diagnostic evidence, not a fresh runtime test.


Existing Test Placeholder


nexus-v2-test.py contains only:


def hello():
    return "hello"



It is not a meaningful automated test suite.


Local NEXOS Controller


Path:


~/nexus-v3/nexus-control.sh


Current verified SHA256:


9adec6aeed682ff6101091e118640ad054fe80b59a47bd46dc82c5f0d13ef02e


Controller syntax check:


PASS


Start guard:


PASS — starting without NEXOS_ACTIVATE=YES is blocked with exit code 2.


Service status last verified:




Bridge: STOPPED


Worker: STOPPED


Dispatcher: STOPPED


Watchdog: OFF




Services must remain OFF until activation is explicitly approved.


Controller Changes Already Applied Locally




Removed global runtime directory creation on status/help invocation.


Process matching updated to exact resolved-path matching.


Runtime directories created on start.


Startup preflight added to prevent starting into a partially running system.


start_one now blocks when an existing process is detected instead of skipping.


Start activation guard retained.


Syntax verified.


Backup verified.




These changes are local and must not be assumed to exist on GitHub.



6. CURRENT PHASE & GATE TRACKING


Gate status must be evidence-based.




Phase 1 — IN PROGRESS, NOT PASSED


Phase 2 — NOT PASSED


Phase 3 — NOT PASSED


Phase 4 — NOT PASSED


Phase 5 — NOT PASSED


Phase 6 — NOT PASSED


Phase 7 — NOT PASSED


Phase 8 — NOT PASSED


Phase 9 — NOT PASSED




Historical passing tests do not automatically pass an entire Phase.



7. IMMEDIATE NEXT TASK


Continue Phase 1 from the latest verified point.


Priorities:




Review existing Controller hardening changes.


Verify the exact process matching behavior on Termux.


Review the startup preflight and startup failure handling.


Inspect stale PID file behavior.


Add a minimal offline Controller test harness if no reusable test suite exists.


Test:



Status with all services stopped


Start guard


Existing process preflight


Duplicate start rejection


Start failure


Stop behavior


Watchdog guard


PID mismatch


Safe failure behavior






Fix only demonstrated defects.


Run all offline tests.


Review the Phase 1 Gate evidence.


Do not activate live services without approval.




Continue one Termux command batch at a time and wait for the output before issuing the next batch.



8. MASTER PLAN COMPLETION DEFINITION


The NEXOS project is not considered 100% complete merely because code exists.


100% completion requires:




All Phases 1–8 passed with evidence.


End-to-end NEXOS automation verified.


Security and safety controls verified.


Failure and recovery tests passed.


Phase 9 APK built.


APK installed and tested on the actual Android device.


Mobile-to-Gateway integration verified.


Chat, task controls, monitor, logs, QA, and recovery verified.


Final acceptance evidence recorded.


No unresolved critical safety or reliability issues.


Final APK release artifact and release notes produced.




Final status must remain below 100% until every required Gate and final acceptance criterion has passed.



9. RULE FOR FUTURE PLAN UPDATES


Whenever the Master Plan is updated:




Preserve the locked architecture.


Preserve existing phases and Gates.


Do not delete historical evidence.


Update progress only with verified results.


Distinguish completed, pending, blocked, and unverified work.


Do not duplicate completed tasks.


Keep the next action clearly identified.


Keep Phase 9 as the final mobile delivery phase.


Do not declare completion prematurely.




END OF MASTER PLAN UPDATE


