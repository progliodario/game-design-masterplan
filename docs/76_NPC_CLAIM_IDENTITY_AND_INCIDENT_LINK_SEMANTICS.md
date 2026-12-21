# NPC claim identity and incident-link semantics / Identità delle affermazioni e collegamento agli incidenti

**Status:** APPROVED bounded design decision under DEC-040; the immutable runtime claim/assertion contract is IMPLEMENTED in `prototype/reference_sim/src/lifesim/claims.py`. It remains non-persistent and does not change event history, NPC behaviour or snapshot schema v28.
**Scope:** define conservative identity and explicit linking semantics needed before claim-relative evidence-dependency analysis.
**Compatibility:** existing event IDs, legal incident IDs and snapshot schema v28 remain unchanged.

## Sintesi normativa in italiano

Questa specifica definisce come distinguere una proposizione (claim), una sua singola formulazione/asserzione, un evento del log e un incidente del mondo. Sono entità collegate, ma non intercambiabili.

- Un **claim** è una proposizione strutturata con soggetto, predicato, valore/oggetto e ambito temporale e spaziale quando rilevanti. La polarità appartiene alla singola asserzione del claim, non all'identità della proposizione.
- Un **claim assertion** è una specifica asserzione del claim, prodotta da una fonte in un contesto e con un proprio evento/provenienza. Più persone possono asserire lo stesso claim senza diventare la stessa fonte.
- Un **event** è un record immutabile del log. Non è automaticamente un claim né un incidente.
- Un **incident** è un'occorrenza del mondo che può essere descritta da più eventi. Un evento comune non dimostra da solo l'identità di un incidente più ampio.
- L'identità di claim deve derivare da campi strutturati e da una versione esplicita della normalizzazione; non da somiglianza testuale, embedding, nomi visualizzati o inferenza NLP implicita.
- Il collegamento tra un evento e un claim o incidente deve essere esplicito, tipizzato e proveniente da una fonte autorizzata. Se manca, il collegamento è unknown, non dedotto.
- Due claim sono equivalenti solo quando coincidono tutti i campi identitari obbligatori dopo normalizzazione versionata. Ambito temporale, luogo, valore/oggetto o qualificatori materiali differenti possono renderli distinti. La polarità resta invece un attributo della singola asserzione e non modifica l'identità del claim.
- La contraddizione richiede lo stesso claim canonico e ambiti compatibili, con asserzioni di polarità incompatibile. Differenze di dettaglio non sono automaticamente contraddizioni.
- L'attuale LegalIncident.incident_id identifica una specifica entità di incidente legale, non una chiave universale per ogni evento, fatto o accadimento. Non va riutilizzata come identità generica.
- Nessuna migrazione schema v28, modifica al comportamento degli NPC, adjudication o punteggio di confidenza è autorizzata.

## 1. Identity layers

Keep these identities distinct:

| Identity | Meaning | What it must not mean |
|---|---|---|
| Event ID | One immutable event-log record | A real-world incident, claim or independent source |
| Claim ID | One normalized proposition within a versioned claim namespace | One report, witness or event |
| Claim assertion ID | One authored/recorded assertion of a claim | A new claim merely because the wording differs |
| Incident ID | One explicitly identified occurrence in the simulated world | A causal root or arbitrary event ID |
| Evidence link ID | One explicit relation from an evidence record to a claim/incident | Proof that the relation is correct or independent |
| Source/account ID | The originator of one account or assertion | The observer, unless explicitly the same actor |

A single event may contain or support multiple claims. A single claim may have many assertions and evidence records. An incident may be represented by several event records. These are one-to-many relations and must not be flattened into a single identifier.

## 2. Canonical claim shape

A future claim record should be a typed proposition, not a free-text string. The minimum conceptual tuple is:

(subject, predicate, object_or_value, temporal_scope, spatial_scope, qualifiers, namespace_version)

- **subject:** stable domain entity ID or an explicitly typed unresolved reference.
- **predicate:** controlled, versioned relation identifier, not arbitrary prose.
- **object/value:** typed entity, scalar, enum or bounded structured value as required by the predicate. It is part of the proposition identity.
- **assertion polarity:** positive, negative or unknown, recorded on each claim assertion and excluded from claim identity. A negative assertion denies the exact canonical proposition; it does not silently replace its object/value with a different value.
- **temporal scope:** explicit instant or interval, with timezone/clock semantics defined by the domain. Do not substitute event timestamp for the claim's full validity interval.
- **spatial scope:** stable location/entity ID or a declared non-spatial marker when the predicate does not require place.
- **qualifiers:** only predicate-declared typed qualifiers that affect meaning.
- **namespace version:** identifies predicate vocabulary and canonicalization rules.

This tuple is a design shape, not yet a runtime DTO. Exact required fields are predicate-specific; the bounded v1 vocabulary and identity fields are fixed by DEC-040 before implementation.

### 2.1 Canonicalization rules

1. Normalize only typed values with explicit domain rules (for example, enum spelling or integer units).
2. Preserve distinctions that change proposition identity: object/value, units, time interval, location, entity identity and material qualifiers. Preserve assertion polarity separately; opposite polarities can be contradictory assertions of the same claim.
3. Do not canonicalize free text by lowercasing, stemming, translation, fuzzy matching or semantic similarity and then claim identity.
4. Do not derive stable entity IDs from display names. Aliases require an explicit, versioned alias registry and a collision policy.
5. Reject malformed typed values. Missing required identity fields produce an unidentifiable claim, not a wildcard that matches everything.
6. Include the canonicalization namespace/version in identity. A future rule change must not silently reinterpret old claim IDs.
7. A deterministic digest may later encode the canonical tuple, but a hash is only an encoding. It does not repair ambiguous or incomplete source fields.

## 3. Claim assertion versus claim identity

An assertion records who or what made a proposition, when it was recorded, the exact evidence/account basis and the acquisition/communication path. It may also record a source-authored wording or bounded structured details.

Two differently worded assertions can map to one claim only through explicit structured mapping. Two identical strings do not prove the same claim if their subject, time, place or material qualifiers differ. Opposite assertion polarities remain attached to separate assertions of the same proposition identity.

Keep at least these relations separate:
- asserts: an account explicitly asserts a claim;
- supports: evidence is explicitly linked as support for a claim;
- refutes: evidence is explicitly linked as counter-evidence;
- qualifies: evidence narrows or contextualizes a claim without necessarily supporting/refuting it;
- mentions: a record refers to a claim without taking a position;
- unknown: the relation cannot be safely determined.

No relation should be inferred solely from co-occurrence, participant membership, shared location or lexical similarity.

## 4. Incident identity and event linkage

An incident is an occurrence with an explicit identity and lifecycle. It can have multiple related events: creation, observation, report, response, consequence or resolution. The event graph may describe the incident without being the incident itself.

A future incident link must state:
- the stable incident ID and its namespace/type;
- the event or assertion being linked;
- the relation type (for example, describes, observes, reports, caused_by, responds_to, resolves);
- the authority/provenance that created the link;
- temporal and spatial compatibility, when required.

Do not infer that two events share an incident merely because they have:
- the same participants, location, cause label or timestamp;
- similar payload text or event kinds;
- a common causal root;
- nearby event sequence numbers;
- matching display names.

Do not infer that two events describe different incidents merely because event IDs, timestamps or payloads differ. Without an explicit link or a domain-specific deterministic rule adopted and documented under DEC-038, incident relation is unknown.

### 4.1 Existing legal incidents

The reference kernel's LegalIncident has an incident_id, a person, target, incident type, severity, witnesses, timestamp and legal status. The legal.incident_created event carries that ID. This is a legitimate domain-specific incident identity for the legal-access subsystem.

It does not establish a general incident abstraction for social interactions, weather, travel, commerce or arbitrary event records. A future general incident model must define its relationship to legal incidents explicitly; it must not alias, repurpose or migrate the current ID by assumption.

## 5. Temporal and spatial scope

- Event timestamp is the time a record was emitted, not automatically the time an asserted condition began, ended or was valid.
- A claim about a changing state (open/closed, price, route status, location) needs a domain-defined validity instant/interval.
- Intervals must define endpoint inclusivity and timezone/clock basis. Overlap, containment and adjacency are distinct relations.
- A missing interval is not an unbounded interval.
- A missing location is not a global location.
- Similar events at one location may be separate occurrences; a continuing incident may span multiple locations or timestamps only if the domain explicitly permits it.
- When temporal or spatial scopes cannot be compared safely, claim equivalence/contradiction and incident linkage remain unknown.

## 6. Contradiction and claim comparison

Use explicit comparison outcomes rather than a Boolean:

- same_claim: canonical identity tuples match exactly under the same namespace version;
- different_claim: a required identity field differs;
- compatible_scope: a separately evaluated relation, not identity;
- contradictory_assertions: same claim identity and compatible scope, but opposite assertion polarity for the same proposition;
- qualifying_or_partial: one assertion adds detail without logical contradiction;
- unknown: incomplete, incomparable or version-mismatched identity.

Examples:
- “The shop is open at 10:00” asserted positively and “the shop is open at 10:00” explicitly denied may be contradictory if subject, predicate, location, time and other qualifiers match.
- “The shop is open at 10:00” and “the shop is open at 18:00” are different claims because their temporal scopes differ; they are not contradictory merely because the predicate is the same.
- “The shop is open” and “the shop is closed” encoded as different state values are different claim identities. A domain-specific exclusivity rule may compare those values as incompatible, but that is not same-claim polarity contradiction and must not be inferred generically.
- “A person entered building A” and “a person entered building B” are different claims unless an explicit higher-level claim relates them.
- Two reports of one access event may be separate assertions of the same claim; this does not make the reports independent.

No majority vote, string matching or source count may settle contradiction.

## 7. Missing, malformed and migrated data

- Old event records without claim IDs remain unlinked; do not backfill guessed claims from free text.
- Old events without explicit general incident IDs remain incident-unknown, even when an event root is known.
- A legal incident ID may be exposed only in the legal domain where its ownership and semantics are validated.
- Unknown entity references, dangling links, cycles in any future link graph and incompatible namespace versions must fail closed: reject malformed structures or return an explicit unknown result.
- Do not silently drop malformed evidence and then report the remaining records as independent.
- Read models must be deterministic, bounded, detached and non-mutating.
- No migration is justified merely to populate optional claim/incident metadata that cannot be recovered from historical evidence.

## 8. Required acceptance tests before implementation

| Scenario | Expected result |
|---|---|
| Same structured proposition, different wording | Same claim only when all canonical fields match |
| Same wording, different subject | Different claims |
| Same subject/predicate, different time interval | Different claims unless the predicate's documented scope semantics explicitly define otherwise |
| Same proposition, opposite assertion polarity | Same claim identity with incompatible assertions; candidate contradiction only if scopes are compatible |
| Same event supports two distinct propositions | Two claim links; event identity remains singular |
| Two events explicitly linked to one incident | Preserve two event IDs and one incident ID |
| Similar events with no incident link | Incident relation unknown |
| Same causal root but no incident link | Do not infer incident identity |
| Two separate event IDs with no incident link | Do not infer different incidents |
| Existing legal incident event | Preserve its domain-specific legal incident ID; do not generalize it |
| Missing claim fields or unresolved aliases | Unidentifiable/unknown; no wildcard matching |
| Different canonicalization versions | Unknown/incomparable until explicit migration/compatibility rules exist |
| Event timestamp differs from claim validity interval | Preserve both meanings; do not substitute one for the other |
| Malformed/dangling/cyclic link | Reject or expose explicit unknown according to the future API contract |

## 9. Implementation boundary and sequencing

DEC-040 selects the first bounded domain: **NPC workplace attendance**. Its v1 proposition is `present_at_workplace(subject_person_id, workplace_building_id)` over an explicit half-open UTC validity interval `[valid_from, valid_until)`. The identity namespace is `npc.workplace_attendance/v1`; subject and workplace are stable existing entity IDs, never display names. The v1 predicate has no free-text qualifiers or alias inference. Missing/unresolved IDs or intervals are unknown/unidentifiable, never wildcards.

Assertion polarity (`positive`, `negative`, `unknown`) belongs to the assertion, not claim identity. Each assertion has its own stable assertion ID, source/account identity where known, recorded-at timestamp, and explicit evidence-event links with typed relation (`asserts`, `supports`, `refutes`, `qualifies`, `mentions`, `unknown`). Event IDs remain event IDs. The domain does not create generic incident IDs; incident linkage remains unknown unless an explicit domain-owned incident entity and link are later introduced.

Implementation sequence:
1. Implement versioned canonical claim identity and strict typed validation for this single predicate.
2. Implement assertion identity and explicit event-to-claim links without mutating historical events.
3. Define observer/acquisition metadata and reconcile it with document 75 before implementing any dependency classifier.
4. Add deterministic read-only projections and adversarial/longitudinal regressions.
5. Preserve schema v28 and existing saves; any migration or behavioral effect is a separate, evidence-backed decision under DEC-038.

No NLP, fuzzy matching, truth adjudication, confidence/reliability score, automatic incident clustering, NPC behaviour change or save-schema migration is included in this bounded increment.

**Current decision:** the bounded workplace-attendance vocabulary and immutable runtime identity contract are APPROVED/IMPLEMENTED under DEC-040 and DEC-041. The runtime contract is deliberately non-persistent: factories validate against the live World and return immutable values without adding events or changing snapshots. Schema v28 and existing saves remain unchanged. A future persistence layer requires a separate compatibility decision and tests.

## 14. Implemented runtime contract

The reference kernel now exposes the following dependency-free values and factories from `lifesim.claims`:

- `WorkplaceAttendanceClaim`: immutable subject person ID, workplace building ID, predicate `present_at_workplace`, namespace `npc.workplace_attendance/v1`, and explicit UTC validity interval `[valid_from, valid_until)`.
- `WorkplaceAttendanceAssertion`: immutable positive/negative/unknown polarity, optional explicit source-account ID, recorded-at UTC timestamp, and one or more typed evidence-event links. Polarity is excluded from claim identity and included in assertion identity.
- `WorkplaceAttendanceEvidenceLink`: stable existing event ID plus one of `asserts`, `supports`, `refutes`, `qualifies`, `mentions` or `unknown`.
- `create_workplace_attendance_claim` and `create_workplace_attendance_assertion`: validate registered person/building references and existing event IDs. They do not derive identity from names, payload text, participants, causal roots or incident IDs.

Claim and assertion IDs are SHA-256 digests over canonical, sorted JSON payloads with distinct versioned namespaces. UTC timestamps are canonicalized to fixed microsecond precision. Evidence-link ordering does not alter assertion identity; repeated event IDs within one assertion are rejected. The same event may be explicitly linked to multiple different claims without merging them.

The factories are pure with respect to the supplied World: they do not append events, mutate memories, store assertions or add snapshot fields. Existing schema-v28 saves therefore round-trip unchanged. This means the current contract validates and identifies assertions but does not yet provide durable assertion storage or a read-model over persisted assertions; that remains a separate future increment. Generic incident identity is intentionally absent.

The full regression set covers canonical identity, all identity fields, UTC and interval boundaries, polarity separation, assertion identity, explicit relation types, unknown/dangling references, source identity, multiple claims per event, DTO detachment and no-mutation/schema compatibility. The dependency classifier and observer/acquisition metadata in document 75 remain PROPOSED.
