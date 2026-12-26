# NPC Evidence Independence and Source Reliability / Indipendenza delle prove e attendibilità delle fonti

**Status:** DEC-043 dependency classification is VERIFIED by the 542-test full matrix CI #630 and CodeQL #452 on exact SHA `16bd11c3fb7aec704a5505971ddeb8bb41341cc8`. Contextual source-reliability calibration design is APPROVED under DEC-045; the read-only runtime module and 24 regressions are VERIFIED by full matrix CI #635 and CodeQL #465 on exact SHA `0c27720ae58099f250400fa07a403a51d2bba09b`. Persistence and behavioural integration remain unimplemented.  
**Scope:** conservative epistemic bookkeeping over existing event-backed NPC memory. This document does not implement a truth engine, statistical inference, confidence score or behavioural effect.


## Sintesi normativa in italiano

Questo documento definisce una base progettuale prudente per distinguere prove dipendenti, indipendenti e non classificabili nella memoria degli NPC. Non implementa ancora il classificatore.

- **Tre esiti distinti:** dipendente, indipendente, sconosciuto. L'assenza di informazioni non equivale mai a indipendenza.
- **Dimensioni separate:** radice causale, osservatore, percorso informativo, incidente e strumento/canale. Non esiste un unico indicatore globale di indipendenza.
- **Identità distinte:** evento, radice, racconto, osservatore, incidente, trasmissione e affermazione non devono essere confusi.
- **Incidenti comuni:** due persone possono osservare autonomamente lo stesso incidente. Le osservazioni possono essere indipendenti pur riferendosi allo stesso fatto.
- **Voci e passaparola:** racconti derivati dalla stessa fonte restano dipendenti anche se cambiano persone, parole o numero di passaggi.
- **Attendibilità contestuale:** onestà, competenza, qualità del ricordo, possibilità di accesso all'informazione e fedeltà della comunicazione sono dimensioni differenti. Nessun punteggio universale è autorizzato.
- **Nessuna verità automatica:** niente maggioranza, somma dei racconti, conteggio delle radici o aggiornamento automatico della fiducia. Le contraddizioni restano aperte finché una regola separata e approvata non consente una valutazione.
- **Compatibilità:** il primo passo implementativo deve essere una proiezione deterministica, limitata, scollegata e non mutante sui dati esistenti. Non è richiesta una migrazione dei salvataggi v28.
- **Stato runtime:** claim/assertion DEC-040/041, provenance DEC-042 e classificatore dimensionale DEC-043 sono implementati come proiezioni read-only; il nuovo classificatore è in attesa della verifica sullo SHA corrente. Affidabilità numerica, confidenza, adjudication e conseguenze comportamentali non sono implementate né approvate.


## 1. Purpose

NPCs must distinguish what they directly experienced, what another person told them, what they inferred and what remains disputed. Causal source-root reconciliation (SimulationBridge v1.13) prevents convergent retellings of one root event from being counted repeatedly. It does not prove that two different roots are independent.

This contract defines the next safe step: represent known dependencies between evidence records and source identities, while preserving unknown whenever the available history cannot establish independence. More messages must never become automatic proof.

## 2. Epistemic invariants

1. **Evidence is not truth.** An event record proves only that the simulation recorded that event or account.
2. **Provenance is not perception.** Participation, co-location, delivery and reading are distinct facts. No one implies comprehension, attention or accurate recall.
3. **A root is not an independent witness.** Different root event IDs may share an observer, author, incident, instrument, upstream report or other cause.
4. **A retelling is not a new observation.** Paraphrase, summary, uncertainty wording and relay depth do not create independent support.
5. **Unknown is a first-class result.** Missing dependency metadata must never be treated as independence.
6. **Contradiction is preserved.** Conflicting accounts remain visible; no majority vote or automatic truth adjudication is permitted.
7. **Reliability is contextual.** A source's performance on one claim domain, channel or period does not establish universal honesty or competence.
8. **No silent behavioural effects.** This bookkeeping does not change relationships, schedules, plans, dialogue or actions until a separately specified and tested policy exists.

## 3. Separate identity dimensions

Do not collapse these identities into one source ID:

- **Event identity:** one immutable event-log record.
- **Root identity:** the earliest causal event resolved by existing lineage rules.
- **Account identity:** one authored statement or retelling, tied to its author and immediate basis.
- **Observer identity:** the person or system that claims direct observation.
- **Incident identity:** the real in-world occurrence being described; it may be absent or unresolved.
- **Transmission identity:** one communication event and its bounded lineage.
- **Claim identity:** a normalized, versioned structured proposition; its canonical fields and assertion-polarity boundary are defined by [document 76](76_NPC_CLAIM_IDENTITY_AND_INCIDENT_LINK_SEMANTICS.md).
- **Dependency identity:** a known shared upstream cause or information path; it is not a substitute for an explicit claim or incident link.

Two accounts may have different event IDs and different roots but still share an observer or incident. Two observers may independently observe the same incident; that can be independent observation while remaining evidence about one common incident. Independence must therefore be evaluated relative to a claim and a dependence dimension, not as one global Boolean. The current reference kernel has no separate stable incident identity: a shared source event ID identifies the same event instance only. It must not be silently promoted to an incident ID or used to merge distinct event records.

## 4. Dependency relation

Use a three-valued relation for each pair of evidence items and each declared dimension:

- **dependent:** a concrete shared cause or information path is established.
- **independent:** the relevant observation or acquisition paths are affirmatively distinct under the rules in §5.
- **unknown:** evidence is insufficient, metadata is absent, identity is ambiguous, or the dimension does not apply.

Never infer independent merely because IDs differ, timestamps differ, people differ, or stories use different wording.

The minimum dependency dimensions are:

| Dimension | dependent example | independent requires | Otherwise |
|---|---|---|---|
| causal_root | Same resolved source root | Distinct roots with complete lineage for the claim | unknown |
| observer | Same observer authored both direct accounts | Distinct identified observers with separately recorded observations | unknown |
| information_path | One account derives from the other or from a shared relay | Distinct acquisition paths with no known common upstream account | unknown |
| incident | Both refer to the same incident | Distinct incident identities when the claim is about separate occurrences | unknown |
| instrument_or_channel | Same recording, sensor, intermediary or single report | Distinct independently acquired channels, where channel independence is relevant | unknown |

A common incident does not automatically make two independent witnesses dependent: it means the reports are correlated with respect to the incident outcome, but their observation paths may be independent. Preserve both facts. Likewise, separate witnesses who all heard one speaker are independent observers of the speaker's statement, but not independent sources for the truth of the underlying claim.

## 5. Conservative independence rules

A pair may be marked independent for a specific claim and dimension only when all required positive facts are recorded:

1. Both evidence records are valid and resolve to their complete available provenance.
2. Their relevant source/observer identities are distinct and unambiguous.
3. Neither account cites, copies, relays, summarizes or derives from the other.
4. No known common upstream source, shared recording, intermediary or coordinated account explains both.
5. The observation/acquisition mode is suitable for the claim being evaluated.
6. The time and incident scope are compatible with the independence statement.
7. No malformed, cyclic, dangling or truncated lineage is present.

If any requirement is unmet, return unknown, unless a concrete shared dependency proves dependent.

Direct observation must remain tied to the existing conservative observation contract. Co-location at a simulation tick is not enough to assert line of sight, hearing, attention, sensory ability or comprehension. A future richer perception system must provide its own explicit observation evidence.

## 6. Common-incident and shared-observer handling

Examples:

- Two NPCs independently witness one public event: distinct observer paths, same underlying occurrence only when that occurrence has an independently established incident identity. They may be independent observers while referring to the same incident; that does not make them two independent incident occurrences. A shared source-event ID alone proves only that both observations refer to the same event-log record, not that a general incident ID exists.
- One NPC tells three friends, who separately retell it: all descendants share an information path and remain dependent on the original account.
- Two NPCs repeat a rumour from an unknown third party: their observer IDs differ, but information-path independence is unknown.
- Two cameras record one incident: different instruments do not establish independence if they share a feed, clock failure, operator or corrupted source. Missing facts remain unknown.
- Two witnesses independently report different details of one incident: retain each claim separately; do not collapse them into one vote or assume contradiction.
- Two reports concern similar but not provably identical incidents: incident relation is unknown, not same or different.

## 7. Source reliability: design boundary

Reliability must not be a single permanent scalar attached to a person. A future reliability record, if approved for implementation, must be scoped by:

- source identity and source type;
- claim domain (for example, route condition, schedule, price or personal recollection);
- acquisition channel and observation mode;
- relevant time window and evidence population;
- sample size and known selection bias;
- calibration method and uncertainty interval;
- version of the method and provenance of every training/evaluation outcome.

Keep distinct at least:

- **honesty:** whether a source intentionally misrepresents what it believes;
- **competence:** whether a source can observe or interpret this domain accurately;
- **recall quality:** whether memory changes or omits details over time;
- **access:** whether the source could plausibly know the fact;
- **communication fidelity:** whether a relay preserves the original account.

Do not infer dishonesty from an incorrect claim. Do not infer incompetence from one error. Do not infer reliability from status, wealth, occupation, relationship, personality stereotype or social popularity. A source may be accurate in one domain and poor in another.

The original DEC-043 contract did not authorize numeric reliability or confidence values. DEC-045 now approves only the narrow, context-scoped calibration estimates and uncertainty gates defined in sections 16–17. It does not authorize a universal reputation score, per-claim truth/confidence, cross-domain pooling, priors, automatic decay, adjudication or behavioural effects.

## 8. Aggregation and unresolved outcomes

Do not sum or multiply evidence weights as if all accounts were independent. Do not use majority vote, root count, source count or repetition count as a confidence score.

A future claim assessment must return an explicit state such as:

- supported: evidence satisfies a separately approved rule;
- contested: material supporting and counter-evidence both exist;
- insufficient: evidence does not meet the rule;
- unknown: dependency, provenance or claim identity cannot be resolved.

Until an approved assessment policy exists, v1.13's existing hypothesis and contestation states remain unchanged. distinct_source_root_count remains provenance metadata only.

## 9. Data and compatibility constraints

The first implementation should be a read-only derived projection over existing event records and lineage metadata. Prefer deterministic, bounded, detached DTOs. Do not add a save-schema migration merely to cache values that can be derived.

If future evidence requires persistent incident, observer or account identifiers, first define stable identity, ownership, lifecycle, migration, deletion and recovery semantics. Do not infer identifiers from display names or free text. Reject malformed, dangling and cyclic references fail-closed. Preserve old records as unknown when required metadata is absent.

Never expose private NPC information through debug/read APIs beyond the existing authorization boundary. Do not store player-identifying data or external personal data.

## 10. Suggested read-model shape (not yet an API commitment)

Illustrative fields: claim_id, evidence_event_id, root_event_ids, observer_ids, incident_ids, dependency.causal_root, dependency.observer, dependency.information_path, dependency.incident, dependency.instrument_or_channel and epistemic_status. This is illustrative only: IDs and fields must be validated against real domain semantics before becoming a public contract. Missing optional fields must not be synthesized as distinct identities.

## 11. Acceptance criteria for a future implementation

- Same-root relay branches are dependent for causal-root and information-path dimensions.
- Different roots from one observer are not treated as independent observers.
- Different observers repeating one upstream account are dependent for information path.
- Different observers with separate direct-observation records can be independent observers when all required provenance is present.
- Two independent observations of one incident retain a shared incident identity without being collapsed into one observer.
- Unknown third-party origin yields unknown, never independent.
- Distinct instruments with a shared feed or operator are not automatically independent.
- Inference and contestation preserve separate hypothesis-side and counter-evidence provenance.
- A claim with unresolved dependence remains unresolved; no confidence or truth verdict is fabricated.
- Invalid, dangling, cyclic and incomplete lineage is rejected or marked unknown according to a documented fail-closed rule.
- Reads are deterministic, bounded, detached and non-mutating.
- Existing schema v28 saves load unchanged; no migration is introduced unless separately justified and tested.
- No relationship, plan, schedule, dialogue or NPC action changes as a side effect.
- Tests cover pairwise dependencies, convergent relays, common incidents, shared observers, incomplete metadata, malformed graphs and longitudinal replay.

## 12. Work sequencing

1. Implement and test the DEC-040/041 claim identity, assertion identity and explicit event-link contract — IMPLEMENTED.
2. Define explicit observer/acquisition metadata without retroactively inventing observations — IMPLEMENTED as a detached read-only projection under DEC-042.
3. Implement a bounded, read-only dependency classifier with three-valued results — IMPLEMENTED in `lifesim.dependencies`; 24 regression cases added. Verify the 540-test source on the exact commit before promotion to VERIFIED.
4. Pairwise and graph-level regressions cover shared observers, common roots, relay authors, convergent inference/contestation and incomplete graphs; extend longitudinal coverage only where new semantics require it.
5. DEC-045 has approved the domain-scoped contextual source-reliability design in sections 16–17; implement its read-only, evidence-backed calibration projection and adversarial tests as a separate increment.
6. Only after calibration tests, consider any separate confidence/retention policy; explainable NPC planning integration remains separately gated.

**Current decision:** DEC-040/041 claim identity, DEC-042 acquisition provenance and DEC-043 claim-relative dependency classification are implemented as bounded read-only projections and VERIFIED by CI #630 / CodeQL #452 on exact SHA `16bd11c3fb7aec704a5505971ddeb8bb41341cc8`. DEC-045 approves a separate contextual calibration contract; its runtime projection is the next task. Independence remains dimension-specific and fail-closed. No truth adjudication, universal score, per-claim confidence or behavioural integration is authorized.


## 13. Claim and incident identity prerequisite

The detailed prerequisite contract is [document 76](76_NPC_CLAIM_IDENTITY_AND_INCIDENT_LINK_SEMANTICS.md). DEC-040 now bounds the workplace-attendance claim and assertion identity. Those acquisition metadata prerequisites are now implemented and tested; the claim-relative dependency classifier is the next bounded task. Event IDs and causal roots are not incident IDs; free-text similarity is not claim identity; event timestamps are not automatically claim validity intervals; and the existing legal incident identifier remains scoped to the legal-access domain. Missing links remain unknown. The DEC-040 claim/assertion identity prerequisite is now implemented as immutable, versioned values with explicit typed evidence-event links. The acquisition metadata projection is implemented; dependency classification remains pending. No migration, claim extraction NLP, adjudication or behavioural integration is included.

## 14. Implemented read-only acquisition metadata projection

The reference kernel now exposes EvidenceAcquisitionMetadata from lifesim.provenance through read_evidence_acquisition_metadata(world, acquisition_event_id). It returns frozen, detached values and does not append events, alter memories, change NPC behaviour, persist a new record or modify snapshot schema v28.

The projection recognises only explicit npc.memory_observed, npc.memory_shared, npc.memory_inferred and npc.memory_contested records. It keeps observer_person_id, account_author_person_id, recipient_person_id, channel_id and source_event_ids separate. A co-located observation exposes the explicitly recorded observer and source reference, but no sensory channel, line-of-sight, hearing, attention or comprehension claim. A relay exposes its explicit sender, recipient and channel; its ordered lineage is accepted only when every stored hop, root, source reference, depth and copied source snapshot validates. Inference and contestation expose their explicit multi-source event sets and account author; they are not misrepresented as direct observation or a single linear relay path.

Two statuses are explicit: overall provenance (complete, incomplete, unknown) and relay path (complete, incomplete, unknown, not_applicable). Missing legacy lineage remains unknown; dangling, stale, duplicated or cyclic/reversed paths are incomplete. Unknown event kinds remain unknown even if generic payloads happen to contain fields such as observer_id or sender_id. No observer, account, channel, incident or information path is invented from participant lists, names, timestamps or text.

The 17 regression cases cover direct co-location without sensory overclaim, account-author/recipient separation, ordered multi-hop relay lineage, missing and dangling legacy paths, invalid/cyclic hop links, explicit inference and contestation sources, stale evidence snapshots, unknown historical records, duplicate IDs, detached DTOs and snapshot/event-history non-mutation. This is a provenance projection only; it does not yet classify evidence as dependent, independent or unknown, and it does not judge truth or reliability.

## 15. Implemented claim-relative dependency classifier (DEC-043)

The reference kernel exports `EvidenceDependencyAssessment` and `classify_claim_evidence_dependency(world, left_assertion, right_assertion)`. It compares only two assertions of the same canonical workplace-attendance claim and returns separate three-valued dimensions: `causal_root`, `observer`, `information_path`, `incident` and `instrument_or_channel`. No overall independence score is provided.

A shared explicit root, observer, acquisition event, relay author or source-account ID establishes dependency only in the relevant dimension. Distinct causal roots or observers establish independence only when the corresponding projections are complete. Information paths are dependent when they share an acquisition event, an upstream relay author, an explicit source-account ID or an explicit source event on a relay/inference/contestation path. Direct observation of the same source occurrence keeps the occurrence in the causal-root dimension, not the information-path dimension: two distinct observers can be independent observers and independent acquisition paths while reporting the same occurrence.

Inference authors and relay authors are not silently classified as direct observers. Unknown legacy records do not gain observer identity from participants or actor-like payload keys. Incident and instrument/channel remain unknown because the current event model has no authoritative identifiers for those dimensions. Missing, stale, dangling, cyclic, duplicated or over-limit graphs fail closed; a concrete shared identity may still prove dependency, but disjoint identities never prove independence when the relevant graph is incomplete.

The implementation builds one event-ID index per comparison, bounds traversal to 32 levels, 256 unique event nodes and 64 assertion links, and is read-only. An NPC observing a recorded relay event is not treated as an observer of the underlying occurrence; only explicit observation of a non-acquisition source event contributes to the claim's direct-observer dimension. It does not mutate events, memories or schema v28, and it does not adjudicate truth, calibrate reliability/confidence or change behaviour. Twenty-two deterministic tests cover dimensional differences, shared/distinct roots, observers, relays, source accounts, inference/contestation convergence, unknown history, incomplete provenance, same-claim enforcement, duplicate IDs, graph bounds and non-mutation. The current 542-test source inventory is VERIFIED by full matrix CI #630 and CodeQL #452 on exact SHA `16bd11c3fb7aec704a5505971ddeb8bb41341cc8` (10/10 CI jobs successful). Reliability calibration remains the next separate design task; no numeric score, truth adjudication or behavioural effect is implied.


## 16. DEC-045 contextual source-reliability calibration v1

**Decision:** APPROVED under DEC-045. This is a separate, narrow calibration layer over explicit source/evidence records. It does not modify DEC-043 dependency results and does not infer the truth of an individual claim.

The five dimensions must remain distinct:

| Dimension | What is evaluated | Valid positive/negative evidence | What must never be inferred |
|---|---|---|---|
| Honesty | Whether an authored account faithfully represents the source's contemporaneous belief | belief_faithful requires an explicit belief snapshot at authorship; deliberate_misrepresentation requires explicit evidence of intent to mislead and a conflicting belief snapshot | A factually false statement, mistake, omission or contradiction alone is not dishonesty |
| Competence | Accuracy in a named claim domain and acquisition mode | correct / incorrect only when authoritative domain-specific ground truth exists and access is eligible | One error does not establish incompetence; social status, occupation or popularity are not competence evidence |
| Recall quality | Fidelity when the source later recalls its own recorded experience/account | faithful, material_omission or material_distortion by comparison with the source's own earlier immutable record | A changed recollection does not prove deception or general unreliability |
| Access | Whether the source had a valid opportunity or permission to know the fact | Categorical eligible, ineligible or unknown, supported by explicit observation, receipt or access records | Access is not a probability or reliability score; absence of evidence is not proof of no access |
| Communication fidelity | Whether a relay preserves the immediate parent account | preserved, materially_altered or materially_omitted, compared with the immediate parent account using structured claim elements | A faithful relay does not make the original account true; an altered relay does not prove malicious intent |

Honesty estimates are unavailable whenever contemporaneous belief and explicit intent evidence are absent. Competence estimates are unavailable for subjective domains or when no authoritative outcome exists. Recall and communication fidelity require a resolvable prior record/parent account. Access is always a categorical eligibility gate and is never included in the calibrated-rate dimensions.

### Context key and sample unit

Every calibration cohort is keyed by the exact source identity, dimension, versioned claim namespace/domain, acquisition channel and mode, and a fixed UTC observation period. No person-wide or cross-domain reputation is produced. Cohorts for different channels, modalities, claim domains, source types or time windows are not pooled.

A sample is one explicitly identified source episode for one dimension. Repeated reads, repeated retellings of one root, multiple recipients of one account and repeated assertions about the same underlying episode do not create extra independent samples. Use DEC-043 only to identify dimension-specific dependence and avoid double counting: dependent records belong to one sample cluster; unknown dependency never proves independence and cannot increase the effective independent sample count. Independence is a sample-eligibility property, not evidence that the source is accurate or honest.

### Outcome and sampling requirements

- Every included outcome must have a stable sample ID, source identity, dimension, context key, event/claim references, UTC time, explicit outcome label, outcome-method version and a resolvable evidence basis.
- Competence outcomes require an authoritative simulation fact or deterministic domain rule independent of the source account being evaluated. A vote, repetition count or agreement among NPCs is not ground truth.
- Honesty outcomes require the contemporaneous source-belief record; intentional misrepresentation additionally requires explicit intent evidence. If either is absent, record unknown.
- Recall outcomes compare the later recall with the source's own prior record. Communication-fidelity outcomes compare the relay with its immediate parent, not with a presumed true world state.
- Access eligibility must be evaluated before a competence outcome is admitted. Ineligible excludes that competence sample; unknown remains unknown.
- The sampling frame and selection method must be declared before evaluation. Record inclusion method/probability, eligible population, non-response and unknown outcomes. Sampling only complaints, disputes or discovered errors is biased and can yield descriptive counts only, never a calibrated estimate.
- Unknown outcomes are retained in the report but excluded from the known-outcome denominator. They are never imputed as success or failure.

### Calibration and uncertainty

For a binary success/failure view of a dimension, let x be explicitly verified successes and n the independent known outcomes. Use the two-sided 95% Wilson score interval, with z = 1.96, and no prior. For p = x/n, compute the Wilson lower and upper bounds:

```text
denominator = 1 + z*z/n
centre = (p + z*z/(2*n)) / denominator
margin = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / denominator
lower = centre - margin
upper = centre + margin
```

A cohort is calibrated only when its sampling frame is valid, n >= 30, and the full Wilson interval width is at most 0.20. Otherwise report insufficient with counts and interval. A biased or undocumented sampling frame is descriptive_only; absent ground truth or required provenance is unavailable. Do not pool cohorts to reach the minimum. The interval describes the source's observed performance in that exact context; it is not the probability that a particular claim is true.

No exponential decay or automatic time weighting is applied. Use fixed, versioned UTC periods and retain older cohort results separately so that changes over time remain inspectable rather than silently overwriting history. No Bayesian prior, cross-source borrowing or cross-domain shrinkage is used in v1.

### Output and hard limits

The first runtime implementation must be a deterministic, bounded, detached, read-only calibration projection. It must expose dimension, context key, outcome counts, independent sample count, unknown count, selection/coverage status, interval, calibration status and method version. It must not:
- collapse dimensions into one scalar or sort/rank NPCs by reliability;
- update assertion truth, confidence, beliefs, relationships, schedules, plans, dialogue or actions;
- infer honesty from factual error or competence from a single failure;
- use dependency as a truth signal or treat dependent retellings as independent samples;
- add persistence, change snapshot schema v28 or rewrite historical events.

A future behaviour/confidence policy, persistence schema, sampling-data lifecycle or broader perception/intent model requires a separate decision and its own tests.

## 17. DEC-045 implementation acceptance sequence

1. Add immutable typed calibration sample and cohort DTOs with strict IDs, UTC windows, explicit dimension/context keys and detached serialization.
2. Implement dimension-specific outcome validation; reject unsupported or ungrounded labels without mutating source events.
3. Implement dependency-cluster deduplication and fail closed on unknown/incomplete sample lineage.
4. Implement Wilson interval calculations with exact edge-case tests (n=0, x=0, x=n, invalid counts, boundary widths) and the n >= 30 / width gate.
5. Reject biased/undeclared sampling frames from calibrated status while retaining descriptive counts and unknown outcomes.
6. Verify that no cross-domain/channel/time pooling or decay occurs.
7. Prove that read/serialize operations do not mutate world events, memories, relationships, behaviours or schema v28.
8. Keep honesty unavailable without contemporaneous belief and explicit intent evidence; keep access categorical and non-scored.
9. Add longitudinal and adversarial regressions for shared roots, dependent relay branches, unknown dependencies, repeated reads and selection bias.

The runtime implementation is present in prototype/reference_sim/src/lifesim/reliability.py with 24 focused regressions. Full matrix CI #635 and CodeQL #465 both succeeded on exact SHA `0c27720ae58099f250400fa07a403a51d2bba09b`. The implementation is read-only, adds no persistence and leaves schema v28 and NPC behaviour unchanged.
