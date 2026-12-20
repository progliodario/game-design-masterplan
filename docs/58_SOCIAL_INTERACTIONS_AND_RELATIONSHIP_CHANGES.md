# Social Interactions and Relationship Changes / Interazioni sociali e relazioni

## Scope
The reference kernel supports a deterministic set of interpersonal actions that update directional relationship dimensions and personal social/stress needs.

## Actions
- Greet
- Small talk
- Compliment
- Offer help
- Argue
- Apologize
- Ask a favor
- Invite
- Decline

## Channels and context
In-person interactions require both participants to share the same non-null location. Phone and online interactions can occur remotely. Some actions use the target's trust toward the actor as an acceptance threshold, so the response is not inferred solely from the actor's feelings.

## Directional consequences
Actor-to-target and target-to-actor relationship values are updated separately. Trust, familiarity, affection and respect can therefore be asymmetric. Positive interactions can reduce social pressure; arguments can increase stress and reduce trust/affection. Every resolved interaction creates a causal event and is added to both participants' memories.

## Limits
There is no full dialogue tree, natural-language conversation model, personality-driven response generator, long-term social planning, relationship exclusivity model, consent negotiation, romance progression, family relationship graph, cultural variation or voice acting. The action outcomes and thresholds are deterministic prototype tuning values. Sexual/romantic interactions are not part of this implementation.

## Acceptance criteria
- In-person interactions require co-location.
- Phone/online interactions work remotely.
- Acceptance thresholds use the target's reciprocal trust value.
- Relationship dimensions remain directional.
- Positive and negative outcomes affect social/stress needs as specified.
- Both participants receive the causal event in their memory.
- The demo district can build familiarity through a conversation.


The prototype has a separate consent request flow for non-explicit affection. It requires both participants to be adults, allows the recipient to accept or decline, permits either participant to withdraw, and expires after 30 simulated minutes. This consent mechanism does not automatically create a romance label.
