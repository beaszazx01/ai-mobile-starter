# Nexos Aethel development instructions

[NEXOS_MASTER_PLAN.md](NEXOS_MASTER_PLAN.md) is the canonical project authority.
These instructions are subordinate to it and grant no authorization. Consult
[NEXOS_AUTOMATION_EXECUTION_PLAN.md](NEXOS_AUTOMATION_EXECUTION_PLAN.md) for the
automation sequence and its approval boundaries.

## Roles

- ChatGPT is the Supervisor, Architect, Planner, and Reviewer.
- Codex is the Developer, Debugger, and Tester. Codex is an external
  development tool outside the Nexos runtime.
- GitHub is the source code repository, task board, and record of QA evidence.
- Termux on Android is the local workspace, build environment, and runtime.

## Development workflow

- Inspect the branch, commit, working tree, relevant plans, and existing
  implementation before editing. Reuse verified evidence and confirm that it
  applies to the revision under review.
- Preserve the existing architecture and user changes, including untracked
  files, backups, and logs. Reuse the existing task protocol, queue, Gateway,
  Dispatcher, Bridge, and Worker. Obtain approval before renaming legacy
  identifiers.
- Back up existing files before editing, as required by the Master Plan.
  Apply TDD and make the smallest change that satisfies the approved task.
  Run targeted offline tests first, then the relevant regression suite.
  Record the revision, commands, results, and any skipped checks.

## Approval and safety

- Work within the explicitly approved scope and preserve every mandatory
  safety gate. Keep `approval_required=true`, `execution_enabled=false`,
  and `publishing_enabled=false`. Runtime lifecycle changes require separate
  explicit approval at the applicable gate.
- Keep additional cost at zero. Do not use paid APIs, metered services, or
  credits, or activate billing. Verify cost and eligibility before invoking
  an external service. Stop if eligibility or cost cannot be verified.
- Keep credentials, tokens, and private keys out of source code and QA
  evidence.
- Do not commit, push, publish, merge, or deploy without explicit approval.
  Follow the GitHub write channel and operational procedures specified by
  the Master Plan and governing execution plan.
