# Nexos Aethel — Avatar CP08–CP14 Roadmap and Governing Amendment

Date: 2026-12-31 (Asia/Bangkok)  
Status: OWNER-APPROVED ROADMAP / IMPLEMENTATION NOT STARTED  
Scope: SD 2D Avatar presentation and interaction. Extends the original Avatar CP04–CP07 roadmap without replacing previous checkpoints or any core phase gate.

## 1. Purpose and mandatory rules

The locked, owner-approved Canonical Avatar Design V1.0 is the single body of Nexos Aethel. The highest UX priority is natural expression, consistent personality, Thai voice, gaze and context-appropriate response. The Avatar is intended to become the owner's primary interaction surface with the existing Nexos Aethel, not a separate AI.

1. **Design Lock:** preserve the approved reference, identity, appearance, proportions, outfit and colors. Only articulation, animation, gaze, expressions, voice, integration and measurable performance may be improved without a new design approval. A different model/provider must not change the body's identity.
2. **One Mind / One Memory / One Body:** reuse the existing Nexos Core, Persistent Memory, Model Router, Gateway, Bridge, validation, local TTS, Android UI and QA components within their accepted scope. No duplicate brain, persona database, gateway, worker, provider adapter or autonomous execution path. The Core remains responsible for policy, authorization, task lifecycle, memory and actions.
3. **Verified context first:** drive expressions and gestures from validated compact state and approved conversational output. Neutral/offline/unverified fallback on missing, stale, malformed, revoked or replayed observation. Never infer active provider or execution from a demo profile, an advisory route, or the character's expression. Do not speak raw internal status, credentials, task payloads or logs.
4. **Natural, predictable communication:** consistent core personality; context-sensitive but bounded emotion, gaze, movement and Thai prosody; meaningful speech only on actual semantic change or an explicit request. Avoid repeated speech, overlap, uncontrolled animation and indefinite listening. Use local TTS first. Mark approximate lip motion honestly; do not claim phoneme sync without measured timing.
5. **Human control and privacy:** user-initiated voice capture with explicit permission and visible listening state; stop/mute always available. No silent/background microphone recording, unsolicited external audio transfer, automatic memory edits or task execution. Owner can review/correct/delete behavioral preferences using existing memory controls. Requests from Avatar go through the existing approved Core intake and approval gates, never direct shell/provider execution.
6. **Local-first and measured efficiency:** Android/Termux primary, retain lightweight Canvas 2D/Python path and existing frame cap. Reuse accepted components before creating replacements. Rust only for a demonstrated bottleneck after comparable baseline/candidate measurements on the same workload/device. Avoid large voice models, redundant copies, unnecessary IPC and always-on loops. Preserve reduced-motion behavior.
7. **Safety invariants:** Architecture Freeze, Single Worker, approval gates, Zero-Cost, production runtime OFF; no paid inference, unauthorized live calls, activation, deployment, release, merge or auto-modification. OpenRouter is eligible only through the existing qualified adapter, under a new explicit and bounded zero-cost approval per applicable gate, with review before source changes. Approval to plan is not approval for any privileged capability.
8. **Evidence and persistence:** preserve original sources and prior checkpoints; isolated candidates; RED → GREEN → regression for code changes. Record manifests/hashes, acceptance status, test counts, errors, device data, performance method, decisions and next step in the existing evidence/memory flow and Library. Missing or partial evidence is not a PASS. Public GitHub documentation only when explicitly authorized; never use GitHub as runtime store, publish credentials, raw private evidence, source candidates or copyrighted/private assets, or trigger build/release without the separate gate.

## 2. Dependency chain and scope

CP01–CP04: retain historical candidate and physical QA evidence; physical performance acceptance may still be incomplete.
CP05: finish read-only Gateway/Bridge freshness, state binding and local voice candidate regression and device QA.
CP06: existing Android app embedding candidate; lifecycle and permission boundaries.
CP07: verified role observation, conditional on genuine scoped evidence and existing approval contract.
CP08–CP14: approved extension, all NOT_STARTED. A checkpoint can be prepared offline in isolation while a device-only gate is pending, but dependencies cannot be marked passed on that basis.

## 3. Checkpoint work packages and acceptance gates

### CP08 — Canonical rig and asset preparation (proposed breakdown adopted for planning)
- Preserve original reference unchanged. Pin exact asset bytes/SHA-256 before any derived assets; keep original and derived files distinct.
- Reuse the existing motion/Canvas and sprite pipeline. Prepare minimal layers for head/body, eyelids/pupils, mouth shapes, joints and approved accessory motion. No visual redesign. Compare still render against reference and get owner visual acceptance before replacing the previous atlas.
- RED: tests for absent layers, out-of-range transforms, missing/incorrect asset hash, reduced-motion and pause/stop; GREEN: bounded interpolation, reusable asset loading and no extra engine; regression: CP03–CP07 applicable checks.
- Gate: owner confirms fidelity; real-device render smoke test; measured asset size and no regression against earlier motion behavior.

### CP09 — Personality and contextual responses
- Keep one canonical personality and use the existing validated state projection with a presentation-only allowlist. Map approved context (greeting, listening, working, reviewing, unavailable) to gaze, expression, gesture and emotion; never derive authorization from emotion.
- Add bounded smoothing and semantic change detection; keep routing roles as presentation labels only where verified.
- RED: malformed/expired/replayed/spoofed state, unsupported emotion, rapid transitions and repeated state; GREEN: neutral-safe fallback, consistent personality, speech suppression and smooth transitions; regression: CP05 freshness/projection and CP08 motion.
- Gate: owner reviews natural Thai interactions; negative cases fail closed, no independent AI/persona store.

### CP10 — Voice conversation and advanced lip sync
- Reuse local Thai TTS, audio analyser, existing queue/state binding and approved input interface. Use device-local speech recognition only if available and individually permitted; otherwise text/push-to-talk with an explicit unavailable state. Do not add a heavy voice model by default.
- Use natural Thai phrase pauses, pace, warmth and emotion while preserving voice identity. Single speech controller, bounded pending utterance, cancellation, silent mouth on stop, verified audio/phoneme timings when available; otherwise documented RMS approximation.
- RED: repeated/overlapping speech, interrupt/stop, focus loss, permission denied, unavailable local voice, silence and late callbacks; GREEN: single audio output, clean mouth state and no hidden capture; regression: CP09 and local audio tests.
- Gate: owner hears real-device Thai conversation samples, no overlapping speech, valid stop/mute and lip-alignment evidence. Network voice needs separate approval; no false claim of advanced phoneme timing.

### CP11 — Shared memory and behavioral adaptation
- Read only approved, relevant context from the existing Core/Persistent Memory using scoped interfaces; no duplicate database or model. Suggested personalization is limited to owner-approved preferences (e.g. speech pace, interaction style), not authority or identity changes.
- Explicit consent for memory writes through existing policy; owner can review, correct or remove entries; use existing journal/recovery where accepted.
- RED: stale/revoked/forged memory, denied or deleted preference, restart, wrong owner and sensitive/unnecessary data; GREEN: fail-closed retrieval and bounded preference application; regression: existing memory/recovery and CP09–CP10 tests.
- Gate: same memory across the approved text/voice UI, tested persistence and deletion, no hidden writes or new storage authority.

### CP12 — Floating mode and power efficiency
- Reuse existing Android surface/lifecycle. Begin with in-app compact mode; system overlay is conditional on user-granted Android capability and review. Make it explicitly enabled, dismissible, non-obstructing and permission-minimal.
- Pause rendering/audio/listeners on background/close as applicable; throttle idle frames and avoid wake locks/continuous polling. Honor reduced motion and battery saver.
- RED: denied/revoked overlay permission, hidden/background/rotation/resume, audio focus, critical resource state and rapid toggles; GREEN: safe fallback to in-app mode, clean teardown and no new background worker; regression: earlier Android/Canvas/audio tests.
- Gate: on-device multi-app/rotation/DeX as applicable, no unwanted overlays or recording, measured CPU/RAM/battery/thermal behavior and smoothness.

### CP13 — Integration QA and performance optimization
- Recover accepted versions and run full applicable regressions in isolated candidate with existing QA and measurement tools. Measure actual device startup, median and tail frame time/FPS, incremental process/renderer RAM, asset size, CPU, thermal and battery impact under matched conditions (idle, dialogue, foreground/background).
- Preserve the earlier 20 FPS cap as baseline; change only using a documented comparison. Earlier planning targets (HTML under 1 MiB and incremental RAM at most 50 MiB where measurable) are provisional, not observed guarantees; record asset and total artifact size separately. If thermal or RAM data unavailable, mark the specific metric blocked and record why.
- Test offline operation, disconnect/reconnect, stale/replay/spoof, UI lifecycle, no unauthorized network or provider claims, voice and shared memory. Test performance with the exact same workload and settings before/after; if no bottleneck, retain Python/Canvas rather than adding Rust.
- Gate: applicable regressions pass; real-device evidence recorded; performance improvement or non-regression justified; open failures and inaccessible measures explicitly listed, never silently waived.

### CP14 — Whole-body acceptance
- Demonstrate end-to-end owner dialogue via the approved text/voice interface → existing authorized Core → existing scoped memory and verified status → canonical avatar expression/voice. Demonstrate stop, offline/local fallback, permission denial, revocation, recovery and context changes.
- Verify all preceding gates, owner visual/personality/voice acceptance, security, privacy, device lifecycle, measured performance, reproducible artifacts, SHA-256 and rollback.
- Gate: full acceptance only after reviewed evidence and explicit owner acceptance. Any unverified dependency or unresolved safety gate remains HOLD/BLOCKED; do not enable production, merge or release merely because the UI preview works.

## 4. Change control and next action

The owner approved the CP08–CP14 extension and a documentation-only save to Library and GitHub. The original CP04–CP07 plan and governing Local-first amendment remain preserved. The narrow GitHub exception is for sanitized roadmap/rules on the documentation branch; no source push, PR, merge, Actions dispatch or release. No global relaxation of cost, authority, worker or runtime boundaries.

Start from the latest Avatar CP05 offline candidate: recover exact artifact, verify manifest, rerun existing QA where necessary, then device voice/Canvas/bridge checks using the approved scoped read path. Proceed CP06–CP07 and the CP08–CP14 gates in order; use only already accepted reusable capabilities. Record actual progress against each gate. This amendment is a planning checkpoint only; it does not claim implementation or production acceptance.
