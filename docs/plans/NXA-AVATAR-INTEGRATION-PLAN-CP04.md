# Nexos Aethel — SD Avatar Integration Roadmap (CP04–CP07)

Updated: 31 December 2026

## Goal
Integrate the approved original 2D SD avatar with Nexos Aethel on Android, using the existing read-only system, local-first operation and zero-cost development. Keep the avatar branch separate from the core development line. This document is a public roadmap, not a release or runtime activation.

## Current baseline
- Core CP48-R6: host offline candidate passed its reported core and bridge tests.
- CP49-R3: partial offline candidate; full integration acceptance remains pending.
- Avatar CP03: approved design retained; reported host QA 29/29; offline HTML approximately 473 KiB, 20 FPS cap. Physical mobile QA and verified live provider observation remain pending.
- Runtime OFF. No new worker or paid AI API.

## Architecture
Existing Nexos Core → existing approved read-only status interface → validated avatar-state projection → local Android WebView / Canvas 2D → animation and local audio.

Use the existing integration and validation components rather than introducing a new Gateway or Worker. Do not treat a routing recommendation as an active AI identity. If status or provider information cannot be verified, render the local/neutral state. Keep credentials, internal logs and task content outside the avatar UI.

## CP04 — Mobile QA
- Test the existing CP03 HTML and local test audio on Android, including offline operation, blinking, mouth movement, expressions, five demo profiles and gestures.
- Test pause/resume, audio stopping, rotation, local Thai TTS availability and screen responsiveness.
- Measure startup, frame timing, memory and thermal behavior on a real device where accessible; retain the actual methodology and results. The proposed HTML size target is below 1 MiB; measurable RAM target is an incremental target only, not an established result.
- Preserve the approved art and the original checkpoint. Do not mark physical QA complete without device evidence.

## CP05 — Read-only integration candidate
- Reuse the existing approved read-only interface and adapter.
- Validate state before applying it, bound payload size and use only allowlisted presentation values.
- Test valid and invalid inputs, missing or stale status, disconnection and unsupported data.
- Keep demo profiles separate from verified active-provider observations.
- Regression-test CP03 behavior. Use isolated fixtures first; device connection requires the applicable approval.

## CP06 — Android app embedding candidate
- Reuse the app's existing UI and bundle approved local assets.
- Use validated one-way status updates; do not provide the avatar authority to execute tasks or dispatch AI requests.
- Limit unnecessary resource access and pause rendering/audio when inactive.
- Test Android navigation, lifecycle, offline behavior and performance. Merge or distribute only after the applicable review and approval.

## CP07 — Verified multi-AI interaction (conditional)
- One SD body with five profiles for the local assistant, supervisor, planning, technical, and QA roles.
- Switch presentation only when approved status evidence verifies the actual active role. Use a neutral fallback when unavailable.
- Add optional device-local TTS after user initiation; existing file-based audio synchronizes mouth movement by sound level.
- Live provider connection and true role switching remain conditional on verified integration, zero-cost authority and approval. No automatic execution or self-modification.

## Engineering and acceptance
- Python: reuse lightweight validation and state projection; use Termux as the primary device development environment.
- Rust: only optimize demonstrated bottlenecks with measured benefit; avoid unnecessary dependencies and duplicate rendering engines.
- Canvas 2D: maintain the approved lightweight design and frame cap; pause rendering when hidden.
- For code changes, use RED → GREEN → regression, record test evidence and benchmark measurements without overstating results.
- Library retains the complete private plan and internal evidence. This branch holds public documentation only; it is not a deployment branch.

## Next action
CP04 physical Android QA. CP05–CP07 are planned, not accepted or deployed.

Constraints: local-first, zero-cost, single worker, read-only integration, approval gates, production runtime OFF. No core checkpoint changes, no automatic build, merge, APK distribution, or live inference from this documentation update.
