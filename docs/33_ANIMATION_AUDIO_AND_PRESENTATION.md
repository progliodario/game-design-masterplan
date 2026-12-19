# Animation, Audio and Presentation / Animazioni, audio e presentazione

**Status:** PROPOSED — presentation system and production priorities.

## Principle
Animation and sound communicate state, intention, contact and consequence. They are not merely decorative layers. Gameplay state remains authoritative; animation may present an action but must not silently decide whether it succeeded.

## Animation families
Prioritize locomotion, turns and starts/stops; sit/stand and enter/exit; object use; social gestures; work loops; needs activities; carrying, weather response, fatigue and injury states.

Each action defines start conditions, target/contact point, animation state, root-motion policy, interruption points, success/failure outcome, recovery state and audio cues.

## Audio architecture
Separate dialogue, vocal reactions, character foley, object interaction, interior ambience, outdoor ambience, transport, machinery, weather, nature, UI feedback and optional music.

Use event-driven audio with distance attenuation, occlusion, room acoustics and concurrency limits. Audio must remain intelligible and performant on both target platforms.

## Provenance and mobile scalability
Prefer original recordings and procedural audio. Record source, creator and license for every imported sound. No copyrighted recordings without appropriate rights. Android profiles control voice count, ambience layers, reverb, effects and streaming while preserving critical cues.

## Acceptance tests
- Action outcome and animation state remain synchronized.
- Interrupted animations recover to valid states.
- Indoor/outdoor acoustic transitions are stable.
- Critical audio cues survive concurrency limits.
- Assets have documented provenance.
- Mobile audio load stays within measured budgets.
