# Social Interaction and Dialogue / Interazioni sociali e dialoghi

**Status:** PROPOSED — conversation and social action framework.

## Design
A conversation considers participants, context, knowledge, time, location, relationship history, boundaries and current goals. Dialogue options present possible actions; they are not the underlying social simulation itself.

## Conversation phases
1. Establish contact and availability.
2. Select a topic or social intent.
3. Exchange information or perform a social action.
4. Evaluate response using context and participant state.
5. Record salient memories and knowledge changes.
6. Update relationship dimensions where justified.
7. End, pause or continue.

## Topic and knowledge
Topics can be personal, practical, occupational, local, cultural or event-related. An NPC can have no knowledge, partial knowledge, direct experience or hearsay. Each claim retains source/provenance and confidence.

## Social intents
Greeting, getting acquainted, asking for information, sharing news, requesting or offering help, negotiating, joking, apologizing, appreciating, disagreeing, setting a boundary and ending a conversation.

Intimacy-related interactions require adult participants, explicit current consent and respect for refusal. Relationship status alone never implies consent.

## Offline authoring
Start with authored dialogue fragments and structured variables, localization keys, reusable topic/action templates and fallback lines. Avoid mandatory paid cloud language-model services.

## Memory and accessibility
Only salient exchanges need durable memories. A character should remember commitments, important disclosures, conflict, help and relevant events, not every line. Provide subtitles, speaker labels, adjustable text size and clear exit controls.

## Acceptance tests
- Conversation availability respects distance, time and participant state.
- NPCs do not reference information they could not know.
- Relationship changes are tied to meaningful events.
- Player can decline or end interaction.
- Localized text fits UI constraints.


## Implemented interaction subset

The reference kernel now resolves a first deterministic set of social actions: greet, small talk, compliment, offer help, argue, apologize, ask a favor, invite and decline. In-person actions require co-location; phone and online channels work remotely. Acceptance for some actions depends on the target's trust toward the actor. Relationship changes are directional, and positive/negative outcomes adjust social and stress needs. This is a systems prototype, not authored branching dialogue or a complete social AI.
