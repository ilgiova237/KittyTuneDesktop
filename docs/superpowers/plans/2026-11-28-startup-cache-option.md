# Optional startup cache implementation plan

> **For agentic workers:** Use superpowers:executing-plans task by task.

**Goal:** Prove invisible preparation and Linux compatibility before implementing and publishing an opt-in startup acceleration.

**Architecture:** Keep UI and playback unchanged. Generate Java 25 AOT caches in isolated guest workers, store them per user, validate before atomic publication and use automatic production fallback. Final launcher integration is conditional on the spike below.

**Tech stack:** Existing Kotlin/Compose, bundled JVM and native toolchain; Python only for tests.

**Spec:** Parent workspace `outputs/KittyTune-AOT-integration-decision-20261128.md`.

## Global constraints

- Upstream base c5ac8b1, fetched 28 November 2026; official baseline 1.8.0.
- Never close, instrument, update or use accounts from the installed player.
- No visible worker window, media controls, audio, shortcut changes or default-on recording.
- Support read-only Linux images and per-user storage; invalidate after updates.
- Disclose archive size, preparation cost and actual measured improvements.

## Review focus

- Playback starts during preparation: cancel the worker, preserve audio and ready caches.
- Updated JAR/runtime/timestamps: reject stale caches and start normally.
- Read-only image/Nix store: never write to the application directory.
- Cancellation, disk full and concurrent workers: never publish partial caches.
- Non-ASCII paths, unsupported JVM and missing helper: preserve ordinary launch and give clear status.

## Task 1: Conditional feasibility gates

- [ ] Windows: private desktop, CPU-limited job, guest profile; record/create/strictly validate while observing visibility and process ownership.
- [ ] Repeat paired startup measurements using that invisibly generated cache.
- [ ] Linux x64/ARM64: official package, dedicated Xvfb and D-Bus session; record/create/strictly validate.
- [ ] Linux: relocation, read-only image, missing/corrupt/stale caches; preserve raw logs.
- [ ] Stop before production changes if a gate fails; record the failure without weakening the constraint.

## Task 2: Implementation after the gates pass

- [ ] Write and observe failing tests for identity, invalidation, unsupported runtimes, cancellation and atomic publication.
- [ ] Implement isolated platform workers and per-user cache lifecycle; pause/cancel around playback.
- [ ] Integrate loading before JVM start; benchmark absent, disabled, invalid and ready cache states.
- [ ] Add default-off controls and clear status through the existing Performance screen/localization.
- [ ] Run regression suite, platform checks, read-only/update/cancellation tests and repeated startup benchmarks.

## Task 3: Separate PR

- [ ] Review final diff and evidence; include measurements and resource costs.
- [ ] Open a separate PR only when gates and implementation checks pass. Keep PR #156 and the installed player unchanged.
