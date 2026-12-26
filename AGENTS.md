# Agent instructions — LIFE SIMULATION WORLD

These instructions apply to every automated assistant, coding agent and human contributor working from this repository.

## Mandatory fast start

Before planning or editing, read only:
1. SESSION_START.md — generated compact state and next task
2. PROJECT_COMPASS.md — product vision, scope boundaries and repository map
3. This AGENTS.md — permanent execution, safety and verification rules
4. project-state.json — concise machine-readable status and evidence

Do not read every numbered document, the full README or the historical handoff. After one live GitHub reconciliation, follow ROADMAP_TO_COMPLETION.md and the first unfinished, unblocked task. Open CONTINUATION.md only for a concrete task-specific handoff gap. Read a decision, requirement, architecture, specification, implementation or test file only when the selected task depends on it. PROJECT_COMPASS.md is the orientation layer; it does not replace code/tests as implementation evidence.

The repository is the durable project memory. Do not rely on chat history being available.

## Product context and repository navigation

- The approved end-state is the large, modern, realistic 3D open-world life simulator described in `PROJECT_COMPASS.md`, `docs/01_MASTERPLAN_IT.md` and the accepted Q01–Q40 baseline. Do not let the current compact prototype redefine that vision.
- `PROJECT_COMPASS.md` distinguishes final vision, vertical slice and release 1.0 and maps every major source. It is the only broad orientation document needed in a new chat; the 76 numbered documents are task-specific references, not a mandatory reading list.
- `SESSION_START.md` is generated from `project-state.json`. Never hand-edit it without updating `scripts/project_snapshot.py` or structured state; use the generator and its `--check` mode.
- The current exact blocker/next task belongs in `project-state.json` and the short top section of `CONTINUATION.md`. Do not append another chronological dump.

## Execution order through release

- `PROJECT_COMPASS.md` is the product/scope compass; `ROADMAP_TO_COMPLETION.md` is the canonical ordered path from the current prototype to release 1.0. A vertical slice is an intermediate proof, never the final product. Follow phase dependencies and exit criteria; apply DEC-038 to every internal decision.
- At each session, choose the earliest unfinished task. When a design, semantic or technical choice is open, decide autonomously, document the rationale and proceed; do not wait for owner approval.
- If a physical device, external evidence, credentials or other real-world resource is missing, record the limitation and continue the highest-priority independent task instead of stopping or inventing an answer.
- Treat every new chat as a continuation of the same project. Do not ask the owner to repeat information already in the repository. Do not leave a session with only suggestions when an authorized, testable implementation task is available.
- Keep one coherent work package per commit; do not jump to later production phases before their prerequisite technical evidence is available.

## Repository workflow

- The only working branch is main.
- Commit directly to main.
- Do not create branches, draft branches, forks for task work, or pull requests unless the owner explicitly changes this instruction.
- Before work, inspect the live default branch, HEAD SHA, branch list, open PRs, working tree if using a checkout, and recent CI runs. Batch independent read-only GitHub checks in parallel; avoid re-fetching files already read in this session.
- Never delete tags or rewrite commit history as part of routine cleanup.
- Do not leave temporary cleanup workflows, credentials, generated binaries, caches or unreviewed artifacts in the repository.
- Make small, coherent commits with descriptive messages.

## Decision authority and standing delegation

- docs/06_DECISION_LOG.md is the canonical record of project decisions; DEC-038 records the owner's standing delegation.
- The owner has explicitly delegated autonomous decision authority. Do not ask for further approval for internal technical, architectural, engine, creative, bounded semantic, scope, prioritization, implementation or release-readiness decisions that serve the approved project goals.
- The agent must make the best defensible choice, implement it, and record rationale, alternatives, trade-offs, risks, reversibility and evidence in the decision log. It may adopt, reject or supersede PROPOSED decisions and close design gates under DEC-038; never leave work idle merely because an earlier document requested owner approval.
- Preserve OPEN, PROPOSED, APPROVED, IMPLEMENTED and VERIFIED as distinct evidence/status labels. Record delegated decisions as APPROVED under DEC-038, with attribution to the delegation rather than pretending the owner personally selected the technical option.
- Unreal Engine 5.9 remains a candidate until benchmark evidence supports a decision; the agent may select the best engine autonomously when the available evidence is sufficient, and may make a provisional choice with explicit limitations when physical benchmarks are unavailable.
- Initial product priorities are Windows and Android; single-player first. Maintain the approved high-level product goals and safety constraints.
- Keep requirements and design documentation aligned in Italian and English.

## Hardware, cost and privacy constraints

- Do not use the owner's personal computer specifications to define game requirements or performance tiers. Define generic Windows minimum/recommended profiles independently.
- The project target is zero spending. Paid assets, tools, services, plugins, APIs and subscriptions are not authorized: do not spend money and do not pause to request approval; choose a zero-cost alternative or document the genuine limitation.
- Do not commit credentials, tokens, private keys, personal data or device-identifying data.
- Do not invent physical-device benchmark results, FPS, thermal measurements, build artifacts or test outcomes.

## Permanent production-first development mode

The owner requires substantially faster progress in larger coherent batches, with the majority of implementation effort spent on the actual playable game. This policy applies in every session and overrides older wording that prioritizes expanding the Python reference simulation, documentation or tests ahead of production gameplay.

- **Primary deliverable:** a real production-engine project and an increasingly playable Windows/Android game. The Python reference simulation is a supporting specification/test oracle only. Do not add reference-kernel systems or reference-only features unless a concrete production-game task is blocked by a missing rule or demonstrated defect.
- **Immediate sequence:** (1) make a defensible provisional engine choice autonomously from current official toolchain, licensing, platform and project evidence; physical device benchmarks qualify/refine the choice but do not indefinitely block a reversible prototype; (2) create the real engine project and reproducible development builds; (3) deliver a compact playable district with a controllable character, camera, collision, one interactable, one NPC and save/load; (4) expand into the integrated vertical slice; (5) scale content and simulation only after the slice works.
- **Batch work:** group several compatible player-facing features per session/commit (for example controller + camera + interaction + HUD, or NPC spawn + schedule + navigation + dialogue). Prefer complete vertical increments over isolated infrastructure changes.
- **Effort allocation:** target at least 70% of engineering effort at production-engine code, gameplay integration, content and playable builds until the first vertical slice exists. This is a prioritization target, not a fabricated time metric.
- **No test inflation:** tests are a safety net, not the product. Add focused acceptance/regression tests for meaningful behaviour and bugs. Do not add tests solely to increase counts or build elaborate harnesses without a demonstrated risk. Do not run the full Python reference suite for ordinary game-engine changes.
- **Verification:** docs/config-only: snapshot/integrity; localized code: compile and focused tests; engine/gameplay batch: build affected target plus relevant smoke/acceptance tests; full reference matrix and CodeQL at meaningful high-risk reference gates or release. Device/performance/thermal claims require real-device evidence.
- **No false progress:** a Python test, design document, placeholder scene, editor screenshot or successful desktop build is not by itself a playable vertical slice. Report exactly what can be launched, controlled, interacted with, saved and reloaded.
- **Unavailable toolchain/hardware:** implement independent production-side work that can be built/tested; provide exact setup/build commands and keep only genuinely device-dependent gates open. Do not expand reference-only infrastructure as a substitute.
- **Session completion:** leave a concrete game-facing artifact or explain the specific external blocker, update the next production task, and continue from that exact point next session. Foreground playable-game progress, not test counts.

## Engineering rules

- The Python reference simulation is supporting design/logic evidence only. Keep it stable and use it to support production work; production gameplay has priority over further reference-kernel expansion.
- Read existing implementation and tests before changing behavior.
- Add focused regression tests for bugs and acceptance tests for meaningful player-facing behaviour; avoid test-count growth without corresponding gameplay value.
- Preserve save compatibility; schema/envelope changes need migration and recovery analysis.
- Keep simulation state authoritative and presentation/engine adapters separate unless an approved architecture decision says otherwise.
- Prefer deterministic, reproducible tests and local/offline workflows.
- Update relevant requirements, design docs, backlog, validation matrix and test report whenever implementation status changes.
- Avoid claiming a feature is complete merely because its design document exists.

## Risk-based verification policy — DEC-044

The owner explicitly prefers more implementation progress without repeating the full test matrix after every small change. Apply this policy in every session:

- **Tier 0 — documentation/content/configuration-only:** run `python scripts/project_snapshot.py --check` when state or the generated snapshot changes, and `python scripts/validate_project_integrity.py` for documents, links, manifests, workflow or state changes. Do not rerun runtime unit suites for prose-only edits.
- **Tier 1 — localized implementation/test change:** compile the changed Python sources and run the affected test class or module. Use `python scripts/run_targeted_tests.py --base BASE_SHA --head HEAD_SHA` to select the affected reference test groups deterministically. Test-only changes run their corresponding group.
- **Tier 2 — high-risk/cross-cutting change:** run the complete reference suite and full Windows/Ubuntu × CPython 3.11–3.15 matrix for changes to simulation kernel, engine bridge, SaveStore/persistence, claims/provenance/dependency, event semantics, schema/migrations, security boundaries, test selection, project validators or CI workflows. Run this once per coherent work package, not after every edit within the package.
- **Tier 3 — release/migration boundary:** run the full matrix, all repository validators, migration/recovery tests, deterministic smoke tests, security analysis and the relevant device qualification. Never replace physical-device evidence with simulated results.

Batch compatible low-risk edits before invoking broad verification. Do not accumulate several unrelated high-risk changes without targeted feedback. A predicted pass is not a test result: always run the verification appropriate to the tier and record precisely what ran.

The push-time **Fast targeted validation** workflow protects repository and Python-reference changes; it is not a substitute for building and launching the production game. Engine/gameplay commits must run the relevant production build and focused smoke checks. The full 10-job Python reference matrix runs only for relevant high-risk reference changes, meaningful gates, weekly and by manual dispatch. CodeQL remains push-triggered and scheduled.

## Required verification

From repository root:

    python scripts/project_snapshot.py --check
    python scripts/validate_project_integrity.py
    python -m unittest discover -s scripts/tests -v

For a changed source/test set, run:

    python scripts/run_targeted_tests.py --base BASE_SHA --head HEAD_SHA

For a high-risk reference-kernel milestone or release boundary, run the complete reference suite:

    cd prototype/reference_sim
    PYTHONPATH=src python -m unittest discover -s tests -v

The full reference matrix covers ubuntu-latest and windows-latest on CPython 3.11–3.15. Its workflow compiles all Python sources, runs repository-integrity checks, executes the complete suite and smoke-tests the deterministic district. CodeQL covers Python and GitHub Actions. Any platform-specific skip must be explained and intentional. Verify the exact final commit SHA for every required gate; a previous full-suite baseline does not certify a later high-risk source change.

## Automation policy

- Keep `.github/workflows/reference-simulation-tests.yml` and `.github/workflows/codeql.yml` least-privileged, bounded by timeouts and concurrency-aware.
- Preserve the CI matrix across Windows and Ubuntu and all supported CPython minor lines recorded in `project-state.json`.
- Do not enable automatic dependency-update PR workflows: the repository owner requires direct commits to `main` and no work branches or PRs. Pin checkout and setup-python actions to verified full commit SHAs; follow the CodeQL maintainers’ recommendation to use the maintained `v4` major tag. Refresh pins deliberately and verify CI/CodeQL on the resulting `main` commit.
- Keep CodeQL scheduled and triggered by pushes to `main`, same-repository pull requests, and manual dispatch; do not broaden write permissions to fork-originated PRs.
- Do not report a security-alert count or zero vulnerabilities from workflow success alone; distinguish scan completion from findings review.

## Handoff quality

At the end of each substantial work session:
- update the active phase, blocked gates and next unblocked task in project-state.json; update CONTINUATION.md only when the current handoff materially changes; regenerate SESSION_START.md from project-state.json;
- ensure all links and status counters remain valid;
- verify there is still only main and no unintended open PR;
- leave exact test/CI evidence and unresolved limitations in repository files;
- do not make the next assistant reconstruct state from commit archaeology or chat history.


## Android APK and new-session handoff — mandatory

- The owner expects every new session to continue autonomously toward release 1.0. Repository files are the only durable memory: read \`SESSION_START.md\`, this file and \`project-state.json\`, then live-check HEAD and exact-SHA workflow jobs. Do not ask the owner to repeat the project goal or the already delegated autonomy.
- For Android, distinguish three separate gates: (1) CPython/JNI AAR build, (2) signed integrated APK containing the AAR's native libraries and Python/kernel assets, and (3) interpreter/plugin runtime on a real device. Never describe gate 1 as gate 2 or gate 2 as gate 3.
- Do not tell the owner to install an older offline APK as the integrated game. Give an installable artifact only after the current same-commit Android workflow succeeds and verify its artifact belongs to that exact SHA.
- The current Android export uses Godot 4.8 Gradle templates. The template installer patches only \`android.jetifier.ignorelist=LifeSimulationAndroidKernel\`; preserve Jetifier for other dependencies. Python strings must contain actual CR/LF characters, not literal backslash sequences. Tests must cover insertion, existing patterns, idempotency, duplicate-property rejection and ZIP preservation.
- After APK packaging passes, prioritize emulator/device acceptance for plugin singleton registration, CPython initialization, protocol handshake, clock/person/social and SaveStore round-trips, touch controls and Android lifecycle. No physical-device result may be inferred from CI.
- Update \`project-state.json\`, \`CONTINUATION.md\`, \`SESSION_START.md\`, \`NEW_CHAT_PROMPT.md\`, this file and the Godot README when Android gates or next actions change. Keep the latest state at the top of CONTINUATION and keep older chronology clearly historical.


## Session execution protocol — DEC-051 (mandatory)

The owner has explicitly reported that sessions have spent too long inspecting, polling, planning and documenting while making too little actual game progress. This protocol overrides conflicting older process wording.

**Default unit of work: one production-game implementation batch per user request/session.** Do not turn a continuation request into another status-reporting exercise.

1. **One compact reconnaissance pass.** Read the three fast-start files, then make one batched live check of HEAD, branches/PRs and recent relevant workflows. Reuse results already obtained in the current session. Do not fetch the same file/job/log twice unless a new result or failure makes it necessary.
2. **Choose and build immediately.** Select the highest-value unblocked player-facing task from the roadmap. Inspect only the relevant scene/script/assets/tests. Start editing production files in the same work cycle; do not produce a long analysis, speculative design plan, or documentation-only commit when an implementation task is available.
3. **Batch by playable outcome.** Prefer one coherent increment spanning the required scene, script, assets and interaction rather than many tiny commits. Aim for at least 70% of work in production gameplay/content/builds until the vertical slice is real.
4. **Bound tool and CI overhead.** No repeated status polling loops. Trigger the relevant workflow once, inspect its jobs once when completed or after a meaningful wait, and if it is still queued/running, record that fact and move on; never sit waiting or poll repeatedly in the same response. Do not repeatedly query old run IDs or download logs unless diagnosing a new failure. Never wait for scheduled CI to continue independent implementation.
5. **Test only the changed risk surface.** Run the smallest useful compile/import/scene smoke/acceptance check. Run broader suites only for cross-cutting/high-risk changes or release gates. Do not run full Python reference suites for ordinary Godot presentation/gameplay work.
6. **Documentation is supporting work.** Update state/handoff/snapshot only when implementation or a real blocker changes. Do not create commits whose only purpose is restating known plans, duplicating old chronology, or refreshing documents without a material state change. Keep the current handoff short and replace obsolete status rather than appending another long timeline.
7. **No fake autonomy or waiting.** Tools run only while a session is actively executing; do not imply that work continues in the background after a reply. Complete a useful bounded batch before replying. If an external device is needed, mark only that proof blocked and implement the best independent production task now.
8. **Every response must report output, not effort.** State concrete production files/features changed, the commit, the exact tests actually run and their outcomes, and the next implementation task. If no production code changed, state the specific external/tool blocker plainly; do not disguise planning or documentation as gameplay progress.

A useful session ends with a changed playable artifact or a precise, evidence-backed external blocker plus an independent production task already advanced. A queue of CI runs is not progress by itself.
