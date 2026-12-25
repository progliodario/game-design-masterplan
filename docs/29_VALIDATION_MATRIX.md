# Validation Matrix / Matrice di validazione

**Status:** PROPOSED — focused acceptance matrix for production gameplay. The reference-kernel suite is supporting evidence, not the game acceptance target.

## 1. Test dimensions

Tests should be proportional to risk and validate a running player-facing feature. Do not grow test counts without corresponding gameplay. Every test report should identify:
- build identifier and source revision;
- platform and device/configuration;
- graphics and simulation settings;
- save schema version;
- test seed and world clock;
- steps to reproduce;
- expected and actual result;
- logs, screenshots or performance capture where appropriate;
- severity and regression status.

## 2. Functional matrix

| Area | Smoke test | Integration test | Long-run test |
|---|---|---|---|
| Character | Create, move, save | Appearance + clothing + inventory | Repeated customization and reload |
| World | Enter/exit district | Streaming + NPC continuity | Repeated region traversal |
| Interiors | Enter room | Access + occupancy + audio | Repeated load/unload |
| NPCs | Spawn named agent | Schedule + memory + relationship | Multi-day simulation |
| Work | Start task | Task + wage + expense | Career progression and interruption |
| Economy | Buy item | Ledger + inventory + save | Long-run balance stability |
| Relationships | Start conversation | Memory + asymmetric bond | Evolving relationship graph |
| Weather | Change state | Weather + travel + schedule | Seasonal/regional transitions |
| Transport | Walk route | Mode + schedule + fare | Disruption and replanning |
| Save/load | Save and reload | Multi-system transaction including player needs, wallet and work-shift state | Crash/low-storage recovery and migration from earlier v1 files |
| Engine bridge | Read compact person/nearby-entity state and dispatch validated player/NPC actions | Idempotent command retry, stable nearby cursors, access-aware options and event tracing | Save/load/list/delete/autosave through SimulationPersistence, restored command idempotency and production engine executor |

## 3. Platform matrix

### Windows
- minimum planning tier;
- recommended planning tier;
- high planning tier;
- target resolutions and scaling;
- keyboard/mouse;
- controller if included;
- cold start, long session and save/load.

### Android
- POCO F7 high-capability reference;
- minimum candidate device once selected;
- one or more mid-tier devices;
- touch and optional controller;
- pause/resume, process termination and orientation/aspect handling;
- thermal soak, memory and battery behaviour.

A device is not supported merely because it installs. It must pass gameplay, persistence and sustained-performance tests.

## 4. Performance reporting

Record:
- average FPS as a secondary indicator;
- median, p95 and p99 frame time;
- CPU and GPU frame time;
- memory high-water mark;
- load and streaming stalls;
- storage footprint;
- temperature and throttling on Android;
- battery/power trends where measurable.

For 60 fps, the nominal budget is 16.67 ms; for 30 fps, 33.33 ms. Report sustained results and worst spikes.

## 5. Simulation integrity

Required invariant checks:
- no duplicate stable IDs;
- no dangling references to deleted entities;
- no impossible negative resource values unless explicitly allowed;
- NPC need and energy values remain known, integer-valued and within the inclusive 0–100 range;
- no duplicate financial transactions;
- person account balances are non-negative integer cents and person IDs are non-empty strings;
- job wages are non-negative integer cents and minimum-skill thresholds are integers in 0–100;
- product identity/category/unit fields are non-empty strings and base prices are non-negative integer cents;
- business capital/operating costs are non-negative integer cents, reputation is integer 0–100 and service capacities are positive integers;
- service duration/progress and service-order prices use strict non-boolean integers; material and optional order identifiers are validated before use, and service definitions are revalidated at registration;
- lease and restock financial values/counters are strict non-boolean integers; lease months and restock timestamps are parsed canonically, and mutable records are revalidated before settlement/delivery;
- legal-incident severity/fines/witness IDs and work-task duration/wage/progress/status/timestamps are strictly validated; mutable tasks/incidents are revalidated before progress or payment;
- interactables, storage containers, households, family links, consent requests and utility accounts validate IDs, collections, timestamps and statuses; mutable records are revalidated before state, access, consent, or billing operations;
- route nodes/edges, weather states/forecasts and appliances validate typed IDs, collections, finite bounded numeric fields, timestamps and flags; mutable records are revalidated before routing, environment updates or utility metering; Route lookup and weather forecast processing also revalidate records mutated after registration.
- no NPC with invalid home/work references;
- building capacity is a positive integer and condition is an integer in 0–100;
- no relationship edge referencing a missing person;
- relationship dimensions are non-empty strings and values are integer-valued within 0–100;
- no inaccessible critical destination without documented reason;
- no time reversal except explicit rollback/load;
- no event without valid cause metadata for event types that require it.

## 6. Save compatibility

Maintain a test corpus of representative saves:
- fresh world;
- populated district;
- altered property;
- changed NPC relationships;
- active employment and transactions;
- interrupted save;
- older schema version.

Run round-trip and migration tests for every schema change.

## 7. Severity policy

- **Blocker:** prevents launch, destroys saves or makes core loop impossible.
- **Critical:** major system fails or persistent state corrupts.
- **Major:** substantial feature unusable or frequent severe disruption.
- **Minor:** limited defect with workaround.
- **Cosmetic:** presentation-only issue.

Release gates should prioritize blockers and critical defects; major defects require documented disposition.

## 8. Acceptance

A test area is verified only when repeatable evidence is recorded. “It worked once” is not a validation result. The test matrix must evolve with every new system and supported device.


## 9. Public transport fare-product validation

| Area | Action | Systems / state | Required edge cases |
|---|---|---|---|
| Transit fare pass | Purchase a time-limited pass | Owner, selected modes, seller ledger, world clock, scheduled boarding, transfer planning and save/load | Insufficient funds are atomic; only selected modes are covered; validity is start-inclusive/expiry-exclusive at boarding time and exact boundary instants are tested; expiry between transfers; owner-only use; another operator's line is not covered; scheduled NPC commute uses a pass without a duplicate fare; overlapping passes resolve deterministically; schema v27→v28 migration and snapshot round-trip |

These checks validate the reference-kernel proposal. Final-game ticket types, fare zones, caps, discounts and operator settlement need separate approval and design.


## 10. SaveStore fault-injection validation

| Failure point | Expected result | Regression evidence |
|---|---|---|
| `ENOSPC` while syncing the temporary save file, before replacement | Existing primary remains loadable; failed temporary file is removed | SaveStore disk-full regression |
| Abrupt process termination after file fsync but before `os.replace` | Previous primary remains loadable; orphan temporary file is ignored by slot discovery | Subprocess crash regression |
| Abrupt process termination after `os.replace` but before directory fsync | New primary and previous-generation backup remain loadable | Post-replacement subprocess crash regression |
| Directory fsync failure after successful `os.replace` | Caller receives the durability error; the new primary may already be committed and must be re-inspected, not treated as rolled back | Post-replacement failure regression |
| Orphan primary temp left by abrupt termination | Next save or explicit cleanup removes only the exact SaveStore-generated temp filename while holding the directory lock | Exact-pattern cleanup and automatic-save cleanup regressions |
| Orphan backup-copy temp left by abrupt termination | Cleanup removes `<slot>.json.bak.tmp` under the same lock | Exact-pattern cleanup regression |
| Unrelated or malformed `.tmp` file / symlink | Leave untouched; never sweep arbitrary temp files | Negative-pattern cleanup assertions |

These are deterministic fault-injection checks, not physical power-loss qualification. Cleanup safety depends on all writers using the same advisory lock and on local-filesystem lock semantics; network filesystems and external writers that bypass SaveStore are not qualified.


## 11. Cross-process SaveStore coordination

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Two processes save the same slot concurrently | Exclusive directory lock serializes generation selection and replacement; generations advance without lost updates | Concurrent subprocess writer test |
| Writer exits while holding the lock | OS releases the advisory lock; later process can acquire it; persistent lock file is harmless | Process-termination tests plus native lock semantics |
| Concurrent list/load/delete/autosave | Operations share the same exclusive lock and cannot interleave with a cooperating rotation; after a failed rotation, callers may observe the resulting on-disk state and recovery must be assessed separately | Shared lock wrapper and existing slot/autosave regressions |

Advisory-lock behaviour on network filesystems is not qualified. The SaveStore targets local filesystems with working native locks.


## 12. Engine-neutral persistence port

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Save a bridge snapshot and load it | World state is restored through SaveStore and exposed as a fresh SimulationBridge | Host persistence round-trip |
| Retry a command after load | Persisted event-log receipt is restored and the command is not executed twice | Persistence command-idempotency regression |
| Missing/corrupt slot | Missing slots raise FileNotFoundError; corrupt primaries use the existing SaveStore backup recovery path | Missing-slot and backup-recovery regressions |
| List/delete/autosave | Metadata is detached; deletion and autosave rotation retain SaveStore semantics | Host slot lifecycle regressions |
| Save after load and further simulation | New generation contains the advanced restored world | Loaded-bridge continuation regression |

These tests validate the Python reference port only. They do not qualify physical power-loss durability, network filesystems, engine storage APIs or Android platform storage behaviour.


## 13. Interruptible NPC activity validation

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Interrupt an active personal activity | Activity clears and a causal event records reason, elapsed and remaining minutes | Activity interruption event test |
| Invalid reason or no active activity | Reject without mutating the current activity | Interruption input-validation test |
| Interrupt before completion | Do not consume a product or apply completion-only need relief | Interrupted product activity test |
| Replan after interruption | Existing need planner selects a new action from current needs and inventory | Higher-priority need replanning test |

This is a reference-kernel activity primitive, not a complete interruptible goal/plan scheduler.


## 14. Explainable NPC activity selection

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Inspect a person with competing needs | Return ordered candidates and the same selected action as the planner, without mutation | Read-only priority explanation test |
| Highest-priority need has no owned resource | Explain the missing resource and select the next available candidate | Unavailable food fallback test |
| Home-only activities are considered away from home | Report the location constraint and do not start an invalid activity | Home requirement explanation test |
| Multiple co-located household members qualify | Select the stable person-ID tie-break consistently | Stable social target test |
| Person is already occupied | Return a blocked reason and no selected action | Occupied-person explanation test |
| Multiple products have equal need relief | Select the same stable product-ID tie-break as the legacy planner | Product tie-break test |

The explanation is a detached, read-only view over current state; it is not persisted as a long-term memory.


## 15. Host-facing NPC activity explanation

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Host reads an eligible NPC plan | Return the same selected action and product as the kernel planner without side effects | Bridge plan fidelity/read-only test |
| Host reads a blank or unknown person ID | Reject the request | Bridge identity validation test |
| Host mutates nested candidate/selection DTO fields | Subsequent reads remain unchanged | Bridge detached nested DTO test |

The read is serialized by the bridge lock and does not advance time or emit events.


### NPC memory evidence read model v1.5

The bridge memory read is validated as a bounded, locked, read-only DTO over existing participant-linked causal events. Regression coverage verifies event identity and causal metadata, detached nested payloads, explicit non-claims about observation/confidence, input validation and rejection of dangling event references. This does not yet satisfy the full NPC knowledge-provenance requirement: communication/inference channels, confidence calibration, retention/decay and long-run behavioural integration remain open.


### Explicit memory communication v1.6

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Sender shares a remembered event with a co-located recipient | Append one causal communication event containing detached source evidence; recipient read model reports `communication` provenance | Memory transfer/readback test |
| Retry the same stable command ID | Return the prior receipt without emitting a duplicate communication event | Memory transfer idempotency test |
| Sender lacks the source event, source ID is unknown, or people are not co-located | Reject the command without transferring information | Memory transfer precondition test |
| Read communicated memory | Preserve source event identity and payload; confidence remains unset | Memory transfer/readback test |



### Direct observation provenance v1.7

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Non-participant observer is co-located with all event participants at the source event's current tick | Append one causal `npc.memory_observed` event containing detached source evidence; memory read model reports `observation` | Direct observation/readback test |
| Retry the same stable command ID | Return the prior receipt without emitting a duplicate observation event | Direct observation idempotency test |
| Observer is remote, source event is stale, or observer is already a source participant | Reject; do not create an observation record | Direct observation precondition test |
| Read observed memory | Preserve source identity/payload; do not claim sensory modality, confidence or comprehension | Direct observation/readback test |



### Memory source-payload validation

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Share or observe an event whose payload contains an unsupported object or non-finite number | Return a normal rejected command receipt with a JSON-compatibility reason | Malformed memory evidence test |
| Reject malformed source evidence | Do not append a partial `npc.memory_shared` or `npc.memory_observed` event | Malformed memory evidence test |
| Copy a valid source payload | Preserve detached JSON data exactly | Existing communication and observation readback tests |


### Bounded NPC memory pagination v1.9

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Read the default memory page | Return the newest bounded records in chronological order | Memory pagination test |
| Continue with `next_before_sequence` | Return the next older page without gaps or duplicate event IDs | Memory pagination test |
| Reach the oldest page | Return `has_older=false` and no next cursor | Memory pagination test |
| Append evidence between page requests | Preserve the existing older-page cursor; expose the new event only in a fresh latest-page read | Memory pagination test |
| Supply a negative, boolean, non-integer or string cursor | Reject the read without changing world state | Memory cursor validation test |
| Read an older page when any stored memory reference is dangling | Reject instead of silently hiding corrupted history | Existing dangling-reference test |


## 16. Content provenance and license manifest

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Empty initial catalogue | Validate successfully without implying that assets exist | Empty manifest test |
| Original or procedural record | Require stable ID, creator, license, attribution, status, platform and version metadata | Valid original asset test |
| Third-party record | Require an absolute HTTP(S) source and a specific verified license identifier | Third-party source/license tests |
| Duplicate ID differing only by case | Reject to prevent cross-platform collisions | Duplicate stable ID test |
| Unknown dependency or self-reference | Reject the invalid graph edge | Dependency validation test |
| Unknown field, unsupported platform or invalid type | Reject rather than silently ignore metadata | Strict record-shape tests |

The manifest is provenance evidence, not a license grant or substitute for reviewing the actual license text. The initial catalogue contains zero assets.


## 17. Evidence-linked NPC inference

| Scenario | Expected result | Regression evidence |
|---|---|---|
| NPC infers from two to eight distinct events it already remembers | Append an `npc.memory_inferred` event containing detached source evidence and explicit hypothesis status | Inference evidence/readback test |
| Fewer than two, duplicate, unknown or unowned source events | Reject without fabricating a hypothesis | Inference validation test |
| Retry the same stable command ID | Return the prior receipt without appending another inference | Inference idempotency test |
| Share an inferred hypothesis in person | Recipient receives communication provenance while the nested source remains explicitly a hypothesis | Inference relay test |

Inference records are authored hypotheses, not truth claims or a calibrated probability. No automatic reasoning or plan/relationship changes are implied.


## 18. NPC counter-evidence and unresolved contestation

| Scenario | Expected result | Regression evidence |
|---|---|---|
| NPC contests an inference with one to eight distinct remembered counter-events | Append a detached `npc.memory_contested` record retaining both sides | Contestation readback test |
| Unknown, duplicate, unowned or non-hypothesis evidence | Reject without fabricating a contestation | Contestation validation test |
| Malformed counter-evidence payload | Reject without partial event append | Contestation atomicity test |
| Retry the same stable command ID | Replay the existing receipt without another event | Contestation idempotency test |
| Share a contestation in person | Recipient sees contested/unresolved status preserved in nested source evidence | Contestation relay test |

Contestation means evidence is in tension, not that either side has been proven. Resolution and confidence remain unset.


## 19. Bounded NPC rumour lineage

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Share an original event, then relay the communication | Preserve the same root ID and append each immediate source event in order | Two-hop lineage test |
| Attempt a ninth transmission hop | Reject before appending a communication event | Maximum-depth test |
| Stored shared event contains duplicate or malformed lineage | Reject rather than silently resetting provenance | Malformed-lineage test |

A retelling is a new communication event but not a new independent root. The current limit is eight transmission hops.


## 20. Sender-authored rumour variants

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Share an original event with a structured paraphrase or summary | Preserve the detached original payload and record the sender-authored account separately | Source-preservation/readback test |
| Relay a communication without changing its account | Inherit the ordered retelling history and stable original root | Relay-inheritance test |
| Relay with a new uncertain account | Append reporter and immediate source-event identity without replacing earlier accounts | Multi-hop variant test |
| Submit an unsupported mode, malformed/non-JSON/oversized content or corrupt stored history | Reject before appending a communication event | Atomic-input and stored-history tests |

Retelling content is authored input, not verified truth or an independent evidence root. Each content object is limited to 16 KiB and each chain to eight recorded accounts.


## 21. Bounded multi-recipient NPC memory propagation

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Share one owned event with two to eight distinct co-located recipients | Emit one separately identified communication event per recipient, preserving the common root and retelling provenance | Multi-recipient fan-out/readback test |
| Retry the same fan-out command ID and request | Replay the original receipt without additional deliveries | Multi-recipient idempotency test |
| One recipient is remote, duplicated, the sender, or already owns the source | Reject the whole request before any communication event is appended | Multi-recipient preflight atomicity test |
| Two recipients later relay their separate branches to a common person | Preserve distinct immediate lineage while retaining the same root source ID | Convergent-branch lineage test |

A fan-out is a delivery convenience, not corroboration. Every branch descended from the same root remains one source lineage; the implementation does not calculate independent witness counts or confidence.


## 22. Causal source-root reconciliation v1.13

| Scenario | Expected result | Regression evidence |
|---|---|---|
| Two distinct relay branches descend from the same source event and converge on one NPC | Both communication events resolve to the same single root; an inference citing both reports one distinct root | Convergent relay-root deduplication test |
| An inference cites two genuinely different original events | Return both roots in stable source order and report a distinct-root count of two | Distinct original roots test |
| An inference is contested by other evidence | Keep hypothesis and counter-evidence root lists separate; union is deduplicated and contested/unresolved status remains unchanged | Two-sided contestation roots test |
| A source graph contains a cycle, missing source or malformed source list | Reject the read rather than inventing a root or silently dropping evidence | Cyclic/malformed source graph rejection tests |

distinct_source_root_count counts causal event roots only. It is not a count of independent witnesses, a corroboration score, confidence or truth. Different roots may still share an underlying incident or dependent observer. No behavioural integration or persistence-schema migration is implied.


## 23. NPC claim identity and incident-link semantics — proposed acceptance gate

| Scenario | Expected result |
|---|---|
| Same structured proposition with different wording | Same claim only if all versioned canonical fields match |
| Same wording but different subject, time, place or object/value | Different claim identity where the differing field is material |
| Same canonical proposition asserted positively and explicitly denied | Same claim ID with separate assertion records and opposite polarity; contradiction is a candidate only when scopes are compatible |
| Different state values (for example, open versus closed) | Different claim IDs; any mutual-exclusion comparison requires an explicit domain rule, not generic polarity handling |
| Same event supports two propositions | Two explicit claim links; event ID remains singular |
| Two events explicitly describe one incident | Preserve separate event IDs and one explicit incident ID |
| Similar events have no incident link | Incident relation remains unknown |
| Same causal root but no incident link | Do not infer a shared incident |
| Event timestamp differs from claim validity interval | Preserve both; never substitute one for the other |
| Existing legal incident ID appears in an event | Keep it scoped to legal-access domain; do not generalize it |
| Claim identity is incomplete or canonicalization versions differ | Return unidentifiable/unknown; no wildcard matching |
| Evidence link is malformed, dangling or cyclic | Reject or expose explicit unknown under a documented fail-closed rule |

The normative prerequisite is [document 76](76_NPC_CLAIM_IDENTITY_AND_INCIDENT_LINK_SEMANTICS.md). These are future acceptance criteria, not claims that a claim/incident runtime model exists. No NLP extraction, fuzzy matching, incident clustering, adjudication, confidence or schema migration is authorized.

## 24. NPC evidence dependence and source reliability — proposed acceptance gate

| Scenario | Expected result | Required regression evidence |
|---|---|---|
| Two relay branches share one resolved causal root | Mark causal-root and information-path dependence; never count a second independent source | Convergent relay dependency test |
| Two different roots are authored by the same observer | Keep roots distinct but observer dependence explicit | Shared-observer pair test |
| Different NPCs repeat one upstream rumour | Observer identities differ, but information-path relation is dependent or unknown; never independent by default | Unknown-origin rumour test |
| Two NPCs separately observe the same source event instance | Preserve distinct observer IDs and observation events while retaining the shared source-event root; do not infer a general incident ID | `test_observe_event_records_direct_same_tick_co_located_evidence` |
| Two instruments have separate IDs but share a feed/operator | Do not infer independent acquisition | Shared-channel dependency test |
| Provenance is incomplete, ambiguous, cyclic or dangling | Return unknown or reject according to the fail-closed contract; never synthesize independence | Incomplete and malformed provenance tests |
| Evidence contains supporting and counter-evidence | Preserve both sides and unresolved status; do not majority-vote or auto-adjudicate | Two-sided evidence preservation test |
| Source has mixed performance across domains or time windows | Do not apply a global reliability scalar | Domain/time scope test, only after a calibration model is separately approved |
| Dependency read model is queried repeatedly | Return deterministic, bounded, detached and non-mutating results | Projection determinism/detachment tests |

The normative design contract is [document 75](75_NPC_EVIDENCE_INDEPENDENCE_AND_SOURCE_RELIABILITY.md). These are future implementation acceptance criteria, not claims that the classifier or reliability model already exists. No numeric confidence, automatic adjudication, NPC behavioural effect or save-schema migration is authorized by the current design.


## 25. NPC evidence graph traversal depth and convergence

| Scenario | Expected result |
|---|---|
| A valid inference chain exceeds Python's normal recursion limit | Resolve without `RecursionError`; preserve ordered root IDs |
| Multiple memory records converge on the same evidence subgraph in one read | Reuse request-local memoized roots; return the same detached values |
| A source graph contains a back-edge/cycle | Reject with the existing fail-closed cycle error |
| A source ID is missing or malformed | Reject with the existing fail-closed validation error |
| Contestation references hypothesis and counter-evidence | Preserve separate ordered root lists and their existing combined projection |
| A subsequent read occurs after new evidence is appended | Recompute from the current event log; no cross-request cache or stale result |
| Existing save is loaded | No schema migration or persisted cache is required |

The traversal is iterative and memoized only within one read request. This section validates implementation robustness, not independence, confidence or truth.


## 26. Windows SaveStore lock contention

| Condition | Required result |
|---|---|
| Windows advisory byte lock returns `EACCES` because another process owns it | Retry with a short delay; do not fail after the CRT `LK_LOCK` ten-attempt window |
| Lock acquisition succeeds after more than ten contention responses | Enter the critical section exactly once and release the same byte in `finally` |
| Lock acquisition returns an unrelated error such as `EBADF` | Propagate immediately; do not retry or disguise the failure |
| POSIX writer lock is acquired | Preserve existing blocking `flock(LOCK_EX)` behavior |

The regression injects twelve `EACCES` responses then success and separately checks immediate propagation of `EBADF`. The Windows path uses `LK_NBLCK`; it retries only the documented contention errno. This does not claim network-filesystem support.


The shared advisory lock serializes cooperating SaveStore processes. Multi-file autosave rotation now uses a fsynced staging snapshot and a versioned journal; the next locked operation restores the previous complete file set after process termination, including when rollback itself is interrupted. Negative tests require malformed journals, missing staging directories and missing staged files to fail closed without overwriting current slot files. Physical power-loss, low-storage and network-filesystem qualification remain open.


| Abrupt process termination during autosave rotation | Next locked SaveStore operation restores the complete pre-rotation primary/backup set before exposing slot metadata or loading a slot; repeated interruption during rollback is idempotent | Subprocess termination after the first rotation rename, followed by list/load recovery checks |
| Corrupt or incomplete autosave rotation journal/stage | Fail closed with SaveIntegrityError; do not infer missing prior generations | Journal validation and missing-stage negative tests |
| Interrupted autosave journal publication temp | Reclaim only the exact hidden SaveStore temp filename under the shared lock; preserve malformed and similarly named unrelated files | Exact-name positive/negative orphan-temp cleanup regression |
| Staged autosave recovery copy modified after journal publication | Reject before mutating any live autosave target; retain journal and staged evidence | Version-2 per-file SHA-256 journal preflight regression |
| Legacy version-1 autosave journal encountered after upgrade | Restore its staged files using the original v1 contract; remove journal/stage only after successful recovery | Positive version-1 journal recovery regression |


Autosave rotation uses a durable journal plus preserved staging copies. Recovery is performed under the shared advisory lock by all public SaveStore operations. The journal remains until every original primary/backup path is restored, so recovery can be retried after another process termination. This protects against process interruption, not arbitrary power loss or filesystems that do not honor the lock/fsync semantics.


| Autosave recovery journal contains malformed JSON | Raise SaveIntegrityError; do not expose or mutate slots | Malformed-journal regression verifies current slot bytes remain unchanged |
| Autosave recovery journal exists but staging directory is missing | Raise SaveIntegrityError; retain journal for diagnosis | Missing-stage regression |
| Journal names a staged file that is missing or a symlink | Raise SaveIntegrityError before replacing that target | Missing staged-copy regression verifies target bytes remain unchanged |


| Disk fills while creating the autosave staging snapshot, before journal publication | Existing autosave generations remain untouched; an orphan staging directory without a journal is reclaimed by the next locked operation | ENOSPC injection during staging copy, then list/load generation checks |
| Disk fills while restoring a journaled autosave generation | Keep the journal and staged originals; do not replace the target; allow a later recovery retry | ENOSPC injection at recovery-file fsync, followed by successful retry |


| A later staged autosave copy is missing while an earlier copy exists | Preflight every journal entry and target before mutating any live autosave path | Multi-entry missing-copy regression verifies all current target bytes remain unchanged |


| A later live autosave destination is a directory or special path | Reject the recovery set during preflight before replacing or deleting any earlier target | Multi-entry directory-destination regression verifies the earlier file remains unchanged |


- Public-transport lines and passes enforce typed identifiers, unique stop/day/mode collections, schedule and fare bounds, consistent closure metadata and ordered timezone-aware validity intervals; mutable records are revalidated before journey planning and service state changes.


- Vehicles validate typed identifiers, supported type/fuel, unique permitted-driver IDs and numeric state; buildings validate unique occupants within capacity. Mutable vehicles and buildings are revalidated before registration, movement, refueling, repair and home assignment.


- Businesses validate catalog, price, opening-hour and reorder-policy mappings, typed keys, non-boolean numeric invariants, canonical dates/times and supplier account identifiers; mutable business records are revalidated before lookup-driven transactions and daily settlement.


- Service orders validate timezone-aware creation timestamps and lifecycle-dependent assignment/refund fields; mutable orders and service definitions are revalidated before assignment, progress and cancellation.


- Jobs validate active-worker lists and unique person IDs; registration rejects unknown workers and hiring/work-task operations revalidate mutable job records and employer references before employment or payment effects.

## 27. Repository metadata and documentation integrity

| Condition | Required result | Regression/verification evidence |
|---|---|---|
| A content source URL contains malformed IPv6, an invalid port or an empty host | Return a clear validation error; do not leak URL-parser exceptions | Malformed-URL content-manifest test |
| A third-party license placeholder contains mixed case or surrounding whitespace | Reject it as unverified | License-placeholder normalization test |
| JSON Schema root, asset fields, required fields or core enums drift from the Python validator | Fail repository integrity validation | Content schema/validator parity check |
| A numbered design document repeats or skips a top-level section number | Fail repository integrity validation | Sequential section-number audit across all numbered documents |
| A local Markdown link in a numbered design document or repository entry point is broken or escapes the repository | Fail repository integrity validation | Full local-link audit across 76 numbered documents and entry points |
| SESSION_START.md does not match the structured project state | Fail snapshot check; regenerate from project-state.json | project_snapshot.py --check |

## 28. NPC workplace-attendance claim identity and event links

| Condition | Required result | Regression/verification evidence |
|---|---|---|
| Same person, workplace and half-open UTC interval are supplied twice | Produce the same v1 claim ID | Stable canonical identity regression |
| Person ID, building ID, validity start or validity end changes | Produce a different claim identity | Canonical-field sensitivity regressions |
| Subject or workplace is unknown to the current World | Reject; do not resolve display names or aliases | Registered person/building factory regressions |
| Validity interval is naive, non-UTC, empty or reversed | Reject; only explicit UTC `[valid_from, valid_until)` is valid | UTC and interval boundary regressions |
| Assertion polarity changes while the proposition is unchanged | Keep claim ID; produce a distinct assertion ID | Polarity-separation regression |
| Assertion source, recorded-at timestamp or typed event relation changes | Produce a distinct assertion ID | Assertion-identity sensitivity regressions |
| Evidence link references an absent event, repeats an event ID or uses an unsupported relation | Reject before returning the assertion | Dangling, duplicate and relation validation regressions |
| One event is linked explicitly to multiple claims | Preserve one event ID and distinct claim IDs | Shared-event/multiple-claim regression |
| Evidence metadata or source account is absent | Preserve `None` / explicit `unknown`; do not infer from event participants or payload | Source non-inference regression |
| Claim/assertion factories are called | Do not mutate World events/memories or snapshot schema v28 | Snapshot and event-history equality regression |
| Assertion is detached for a caller | Mutating the returned dictionary must not change its immutable source values | DTO detachment regression |

## 29. NPC acquisition provenance projection

| Condition | Required result | Regression/verification evidence |
|---|---|---|
| Explicit npc.memory_observed record with a registered observer and matching source snapshot | Expose the recorded observer and source ID; do not infer a sensory channel | Direct co-location projection regression |
| Co-located observer record is read | Do not claim line-of-sight, hearing, attention or comprehension | Sensory-overclaim regression |
| Explicit npc.memory_shared record | Keep sender/account author, recipient and channel as separate fields | Relay identity separation regression |
| Multi-hop relay has consistent ordered lineage, root, source and depth | Preserve the exact event order and mark the path complete | Nested relay path regression |
| Legacy relay lacks stored lineage | Keep path unknown; never reconstruct it from source IDs or participants | Missing legacy lineage regression |
| Relay path contains a dangling, duplicated, cyclic or reversed hop, or stale source snapshot | Preserve any explicit IDs but mark path/provenance incomplete | Adversarial lineage and snapshot mismatch regressions |
| Explicit inference or contestation | Preserve source event sets and account author; do not label inference author a direct observer | Inference/contestation projection regressions |
| Unrecognised historical event has actor-like payload keys | Return unknown with no synthetic observer or account identity | Unknown historical event regression |
| A recognised acquisition record omits required fields | Return incomplete, not independent | Malformed acquisition record regression |
| Duplicate event IDs exist in the World | Fail closed instead of choosing one | Duplicate ID regression |
| Metadata is read or serialized | Do not mutate event history, memories or schema v28; serialized collections are detached | Non-mutation and DTO immutability regressions |

## 30. Claim-relative evidence dependency classifier

| Condition | Required result | Regression/verification evidence |
|---|---|---|
| Two different claims are compared | Reject; the classifier is claim-relative | Same-claim guard |
| Distinct complete direct-observation records share one raw source event | Causal-root dependent, observer independent, information-path independent | Two observers of one occurrence |
| Distinct complete observations have different roots and observers | Independent for causal-root, observer and information-path dimensions | Distinct roots and observers |
| Same direct observer reports different complete roots | Observer dependent; causal-root and information path may be independent | Shared observer test |
| Two assertions reference the same acquisition event | Dependent in the explicit shared dimensions | Reused acquisition-event test |
| An NPC directly observes a relay/communication event rather than the underlying occurrence | Do not count that observer as a direct witness of the underlying claim | Relay-observation scope regression |
| Relay paths share an upstream raw source or sender | Information-path dependent | Shared relay source/author tests |
| Inference/contestation graphs share a source event or hypothesis | Information-path dependent; inference authors are not direct observers | Convergent inference/contestation tests |
| Unknown legacy events contain observer-like payload/participants | Observer and information path remain unknown | Unknown legacy actor-like fields |
| Either relevant provenance graph is incomplete | Disjoint identities never prove independence | Stale acquisition test |
| Incident/instrument/channel identity is not explicitly modelled | Keep those dimensions unknown | Dimension-unknown test |
| Duplicate event IDs or oversized evidence graphs exist | Fail closed; do not report independence | Duplicate-ID and graph-limit tests |
| Classifier is called repeatedly | No mutation to events, memories or schema v28 | Snapshot immutability test |


## 31. Contextual source-reliability calibration (DEC-045)

| Condition | Required result | Regression/verification evidence |
|---|---|---|
| A false account conflicts with world state but matches the source's contemporaneous belief | Do not label dishonesty | Belief-faithful-but-factually-wrong case |
| Intentional misrepresentation is alleged without explicit intent and belief records | Keep honesty outcome unknown/unavailable | Missing-intent fail-closed case |
| Competence outcome has no authoritative domain ground truth | Do not calibrate; report unavailable | Subjective/unknown-ground-truth case |
| One source error is recorded | Do not generalize to incompetence or dishonesty | Single-error isolation case |
| Recall is compared with the source's own earlier record | Classify faithful, material omission, material distortion or unknown | Recall lineage cases |
| A relay is evaluated | Compare it with the immediate parent account, not presumed world truth | Parent-account fidelity case |
| Access is ineligible or unknown | Exclude from competence calibration; preserve categorical access state | Access-gate cases |
| Two samples share a dependency cluster | Count at most one independent sample for that dimension/cohort | Shared-root and convergent-relay deduplication |
| Sample dependency is unknown/incomplete | Do not increase effective independent sample size | Unknown-dependency case |
| Same source episode is read or relayed repeatedly | Do not multiply the sample count | Repeated-read/recipient regression |
| Sampling frame is absent, selective or outcome verification is biased | Descriptive-only; never calibrated | Selection-bias and non-response cases |
| Unknown outcomes are present | Retain them separately; do not impute or include in known-outcome denominator | Unknown-label accounting |
| Cohort has fewer than 30 independent known outcomes | Status insufficient | Minimum-sample boundary tests |
| Wilson 95% interval width exceeds 0.20 | Status insufficient even when n >= 30 | Interval-width threshold tests |
| Cohort context differs by domain, channel, mode or UTC period | Do not pool | Context-key isolation tests |
| Read or serialization is repeated | No mutation to events, memories, relationships, behaviour or schema v28 | Snapshot/event-history equality regression |
| Access is evaluated | Never emit a numeric access-reliability score | Categorical-only access contract |


## 32. Godot production-game bootstrap and gameplay smoke (DEC-047)

| Condition | Required result | Verification/evidence |
|---|---|---|
| Clean checkout opens production/godot/project.godot with pinned Godot 4.8 Standard | Headless editor import exits successfully without parser/resource errors | .github/workflows/godot-game-smoke.yml; exact-SHA workflow required |
| Main scene instantiates | Player, third-person camera, NPC, door and HUD exist | tests/headless_smoke.gd |
| Door is interacted with | Door state toggles and remains represented in the save payload | Gameplay smoke |
| Local save/load round-trip | Player position/yaw, door state and NPC waypoint index restore exactly within tolerance | Gameplay smoke |
| Windows development build | Clean, repeatable editor/export build launches and accepts desktop input | NOT RUN until produced on a verified host |
| Android export/install/resume | Package builds, installs, accepts touch controls and resumes without state loss | NOT RUN; SDK/templates/device needed |
| SimulationBridge adapter | Kernel remains authoritative; commands/read models round-trip without duplicated domain rules | OPEN; not implemented in the first bootstrap |
| Kernel-owned persistence | Godot host delegates save/load to SimulationPersistence/SaveStore | OPEN; local JSON save is prototype-only |
| Sustained performance and thermals | Repeated packaged workload captures frame-time, memory and Android thermal state | UNMEASURED until physical devices are tested |

A source file, scene definition or green headless smoke alone does not satisfy the integrated vertical-slice or release gate.
