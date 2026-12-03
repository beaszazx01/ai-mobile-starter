# NEXOS AI Architecture
## Hybrid / Free / Specialist

**Document status:** Proposed architecture
**Project:** NEXOS
**Integration rule:** Extend the existing NEXOS architecture. Do not replace or duplicate its task infrastructure.

---

## 1. Vision and objectives

Build NEXOS AI as a hybrid, multi-provider specialist system that prioritizes free-to-use model access, task-specific intelligence, reliability, and extensibility.

The system should:

- Select an appropriate AI provider and model for each task.
- Use specialist roles instead of treating every request as a generic chat.
- Fall back to another available provider when a provider is unavailable or rate-limited.
- Preserve project context and useful knowledge across tasks.
- Support future plugins and extensions without redesigning NEXOS Core.
- Avoid automatic paid API usage.
- Keep execution and publishing under explicit approval controls.

### Important limitations

Free model services may impose changing quotas, rate limits, model restrictions, or availability limits. No architecture can guarantee unlimited free cloud inference or guarantee that small free models will match the reasoning quality of leading commercial models.

Hybrid routing improves availability and task matching; it does not automatically make every model equally capable.

---

## 2. Locked system architecture

NEXOS AI is an extension of the existing NEXOS system.

Existing responsibilities remain:

| Component | Responsibility |
|---|---|
| GPT Supervisor | Planning, task assignment, review, and final decisions |
| NEXOS Core | Coordination, AI routing, task planning, and revision control |
| GitHub | Central task board, project records, reports, and history |
| Dispatcher | Validated task intake and dispatch |
| Bridge | Existing GitHub task synchronization |
| Termux Worker | Existing controlled task processing |
| QA | Accept, reject, or request revision |
| Android App | User interface and control client for the existing Gateway/Core |

The existing task protocol, Gateway, Dispatcher, Bridge, Worker, and QA flow remain the source of truth for task execution.

AI Router and Specialist roles must not create a second task engine, queue, dispatcher, or worker system.

### Request flow

1. User submits a request through the existing NEXOS interface.
2. NEXOS Core classifies the request.
3. AI Router selects a suitable provider and specialist.
4. Specialist produces an answer, plan, analysis, or bounded proposal.
5. Important work may be sent for independent review.
6. Results return through the existing NEXOS task and reporting flow.
7. GPT Supervisor or the authorized user makes the final decision.

---

## 3. Hybrid Free AI provider layer

Initial provider candidates:

| Provider | Intended role | Integration condition |
|---|---|---|
| Google Gemini | General reasoning, planning, analysis, coding | Use currently available free-tier models and quotas |
| Groq | Fast inference and specialist workloads | Use models and limits available to the account |
| OpenRouter | Access to eligible free models from multiple providers | Filter for models explicitly available without payment |
| Cloudflare Workers AI | Additional inference and fallback | Use within the applicable free allocation |
| Local AI | Optional offline or privacy-oriented fallback | Enable only when compatible hardware and model resources are available |

Provider availability, model identifiers, free allocations, and terms must be checked during implementation rather than hard-coded as permanent facts.

### Provider policy

- Free-only mode is the default.
- Paid models and paid endpoints must not be selected automatically.
- A provider must be marked unavailable when its free allocation is exhausted.
- API keys must never be embedded in the Android APK, source code, GitHub commits, or logs.
- Provider credentials must be stored outside public project files.
- Provider-specific errors must not expose secrets.

---

## 4. AI Router

AI Router is a model-selection and reliability layer inside NEXOS Core.

### Responsibilities

1. Classify the request and estimate its complexity.
2. Identify the required specialist capability.
3. Filter providers by free-only policy and current availability.
4. Select a model based on capability, latency, context limits, and reliability.
5. Apply timeout and bounded retry policies.
6. Switch to an eligible fallback when appropriate.
7. Record model usage, failures, and quota observations.
8. Return a normalized response to NEXOS Core.

### Routing controls

- Provider health status
- Model capability registry
- Free-tier eligibility
- Quota and rate-limit tracking
- Request timeout
- Bounded retry with backoff
- Circuit breaker
- Fallback priority
- Response validation
- Usage and error logs

Routing must not repeatedly retry a provider that has been rate-limited or declared unavailable.

Fallback must obey the same free-only policy. If no eligible provider is available, return a clear unavailable status instead of silently using a paid endpoint.

---

## 5. Specialist system

Specialists are logical roles coordinated by NEXOS Core. They are not independent task engines.

| Specialist | Main responsibility |
|---|---|
| Planner | Break requests into goals, tasks, dependencies, and acceptance criteria |
| Programmer | Analyze code and propose bounded code changes |
| Researcher | Gather, compare, and summarize evidence |
| Architect | Design system structure and integration boundaries |
| Reviewer | Review proposals, diffs, and technical decisions |
| QA | Design tests, verify results, and identify regressions |
| NEXOS Supervisor | Coordinate specialists and enforce project rules |

### Specialist workflow

- Route simple requests to one suitable specialist.
- Use multiple specialists only when the task benefits from independent review.
- Use Reviewer and QA for important code or architecture changes.
- Preserve task context and acceptance criteria.
- Return disagreements and uncertainty to the Supervisor.
- Do not treat an AI-generated result as verified until the required tests pass.

### Cost and quota efficiency

- Avoid calling every provider for every request.
- Use the smallest eligible model that can reasonably perform the task.
- Escalate to a stronger eligible model only when necessary.
- Reserve multi-model review for high-impact decisions.
- Cache reusable research and project context when safe.

---

## 6. Memory and knowledge

Memory is divided into three logical areas.

### 6.1 Conversation Memory

Stores relevant conversational context, decisions, and user-approved preferences needed to continue work.

### 6.2 Project Memory

Stores durable project information, including:

- Locked architecture
- Current phase and progress
- Design decisions
- Known constraints
- Pending work
- Test and acceptance results

GitHub remains the durable project record.

### 6.3 Knowledge Base

Stores reusable technical references, documentation, provider information, and verified solutions.

### Memory rules

- Separate verified facts from proposals and assumptions.
- Record source and update time where practical.
- Avoid storing API keys, passwords, and sensitive credentials.
- Do not overwrite historical evidence without preserving its history.
- Retrieve only context relevant to the current task.

---

## 7. Plugin and extension architecture

NEXOS should support future extensions without changing its core task protocol.

Initial extension categories:

- AI Provider
- Specialist
- Tool
- Knowledge Source
- User Interface
- Workflow Integration

### Plugin manifest

Each plugin should declare:

- Unique plugin ID
- Name and description
- Version
- Compatibility requirements
- Extension type
- Required permissions
- Configuration schema
- Entry point
- Dependencies

### Security requirements

- Explicit permission declarations
- Least-privilege access
- Version and compatibility checks
- Plugin enable/disable controls
- Input validation
- Audit logging
- No unrestricted shell execution
- No unrestricted filesystem access
- No automatic credential sharing

A plugin must not bypass Gateway authentication, task validation, approval controls, or QA.

---

## 8. Android application integration

The Android application is the user-facing control client for the existing NEXOS Gateway/Core.

Planned capabilities:

- AI Chat interface
- Model and specialist selection
- Provider availability indicators
- Plugin management
- Project and conversation context
- Task submission and status
- Approval and QA controls
- Reports and logs
- Connection and recovery status

The application must not duplicate the Dispatcher or Worker.

All privileged operations must pass through the existing authenticated Gateway and task protocol.

Provider secrets must not be stored as plaintext in the APK or exposed to the client.

---

## 9. Safety and approval policy

The initial configuration remains:

- `execution_enabled=false`
- `publishing_enabled=false`
- `approval_required=true`

Additional rules:

1. AI may analyze and prepare proposals without permission to execute them.
2. Code changes must use the existing authorized task workflow.
3. No arbitrary shell commands from AI output.
4. No unrestricted filesystem access.
5. No production activation without explicit approval.
6. No automatic commit, push, merge, or deployment.
7. No paid API usage without explicit configuration and approval.
8. Secrets must be excluded from source, APK, reports, and logs.
9. QA evidence is required before accepting implementation work.

These controls may only be changed through an explicitly authorized project decision.

---

## 10. Development roadmap

### Phase A — Architecture and inventory

- Inspect the existing NEXOS Core and Gateway.
- Identify integration points and current data structures.
- Inventory available provider credentials and free-tier eligibility without exposing secrets.
- Define normalized provider and model interfaces.
- Record compatibility constraints.

**Acceptance:** Architecture and integration boundaries documented; existing NEXOS workflow remains unchanged.

### Phase B — AI Router foundation

- Implement provider registry.
- Implement model capability metadata.
- Add free-only eligibility checks.
- Add routing, timeout, retry, and fallback logic.
- Add quota and provider health tracking.
- Create offline/mock tests.

**Acceptance:** Router selects eligible providers correctly and never falls back to a paid endpoint.

### Phase C — Specialist and memory foundation

- Implement specialist role definitions.
- Add task classification and specialist selection.
- Add bounded multi-model review.
- Define Conversation Memory, Project Memory, and Knowledge Base interfaces.
- Add validation and regression tests.

**Acceptance:** Specialists operate through NEXOS Core without creating a duplicate task system.

### Phase D — Gateway integration

- Connect AI Router to the existing Gateway/Core.
- Preserve authentication and task validation.
- Normalize task and result formats.
- Verify status and report retrieval.
- Test failures and recovery using mock or isolated environments.

**Acceptance:** AI requests and results use the existing NEXOS architecture and pass security tests.

### Phase E — Plugin and extension framework

- Define plugin manifest and compatibility rules.
- Implement permission validation.
- Add extension discovery and lifecycle controls.
- Test invalid, incompatible, and unauthorized plugins.

**Acceptance:** Extensions can be managed without bypassing core security controls.

### Phase F — Android integration and acceptance

- Integrate chat and specialist controls.
- Add provider and plugin management UI.
- Connect task status, reports, and approval screens.
- Build and install the APK.
- Verify Gateway connectivity, recovery, and end-to-end workflows.

**Acceptance:** Android app operates as a secure control client for the existing NEXOS Core.

---

## 11. Testing strategy

Testing must proceed from isolated to integrated environments.

### Unit tests

- Provider eligibility
- Model selection
- Quota exhaustion
- Timeout and retry
- Circuit breaker
- Fallback selection
- Specialist routing
- Plugin permission checks
- Memory validation

### Integration tests

- Router to provider adapters
- Specialist coordination
- Gateway authentication
- Existing task protocol
- Status and report retrieval
- Android client connectivity

### Safety tests

- Paid endpoint rejection in free-only mode
- Missing or invalid credentials
- Unauthorized plugin access
- Invalid task payload
- Execution and publishing flags remain disabled
- Secrets absent from generated artifacts and logs

### Acceptance rule

No phase is complete based on code presence alone. Required tests and evidence must pass, and unresolved blockers must be recorded.

---

## 12. Immediate next actions

1. Preserve the existing NEXOS architecture and inspect current source interfaces.
2. Confirm the provider adapters and free-tier availability.
3. Define the normalized provider interface and routing policy.
4. Build the Router using offline/mock tests first.
5. Add specialist roles and memory interfaces.
6. Integrate through the existing NEXOS Core and Gateway.
7. Add plugin support only after the core routing flow is stable.
8. Integrate the Android client after the backend interfaces are verified.

**Current status:** PROPOSED — implementation and acceptance gates have not yet passed.

**Completion rule:** Do not report the NEXOS AI architecture as implemented or complete until the relevant tests and integration evidence are verified.
