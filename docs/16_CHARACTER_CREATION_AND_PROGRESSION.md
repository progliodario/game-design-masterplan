# Character Creation and Progression / Creazione e progressione del personaggio

**Status:** PROPOSED — detailed design baseline for prototyping.  
**Principle:** the player creates a person, not a predefined class or a fixed story role.

## 1. Design goals / Obiettivi

- Extensive visual and identity customization without tying appearance to ability or morality.
- No mandatory origin, career, family structure or life goal.
- Skills grow through practice, study, instruction and relevant experience.
- Strengths and limitations create choices, not hard locks on ordinary life paths.
- Character data persists independently from the current body/animation actor.

## 2. Creation flow / Flusso di creazione

Suggested stages:
1. Body and silhouette.
2. Face and distinctive features.
3. Hair, facial hair and grooming.
4. Voice and speech presentation.
5. Name and optional biography.
6. Starting circumstances, if the final design includes them.
7. Clothing and accessories.
8. Accessibility and control preferences.

The player should be able to revisit cosmetic choices later through plausible in-world services or settings. Any non-cosmetic change must clearly communicate cost and consequences.

## 3. Appearance model / Modello estetico

Customization categories:
- body proportions within supported rig limits;
- face shape and feature sliders;
- skin appearance, freckles, scars and other non-sensitive visual details;
- hairstyles, hair colour and facial hair;
- eye appearance;
- voice set, pitch range and delivery style;
- posture and selected idle style;
- clothing layers, footwear and accessories;
- saved outfits and context-based outfit presets.

Use modular meshes/material parameters where possible. Avoid a combinatorial explosion of bespoke assets: define compatibility rules, clipping tests, LODs and material budgets.

## 4. Identity and background

A character may have optional background fields such as languages, education history, prior work experience and starting contacts. These should enrich play, not lock the player into a single biography. Background choices, if offered, must be editable where plausible and must not prescribe personality, morality or relationships.

The project still needs an owner decision on whether the game begins with a fully self-created adult, a selectable age range, or a more extended life-stage start. No default is silently locked here.

## 5. Attributes and needs

Avoid one universal “power level”. Use separate attributes only when they produce distinct gameplay:
- physical capacity and coordination;
- stamina and recovery;
- attention and perception;
- learning aptitude, if useful and carefully balanced;
- social communication capacities;
- stress response and emotional regulation as simulation variables, not moral labels.

Attributes should be interpretable, bounded and testable. They should not become hidden gates that make ordinary activities impossible without a high stat.

Needs may include sleep, hunger, thirst, hygiene, comfort, social contact and stress. Their severity, update cadence and optional automation must be tuned to avoid chore overload. The player should be able to configure selected simulation burdens where accessibility or pacing requires it.

## 6. Skill architecture

Skills are data-driven definitions with:
- identifier and category;
- prerequisite knowledge or qualification;
- practice activities;
- training sources;
- proficiency bands;
- decay policy, if any;
- performance modifiers;
- links to jobs and interactions.

Candidate categories include communication, languages, cooking, repair, construction, driving, first aid, computing, administration, arts, sport, research, negotiation and business management. The catalogue must expand by sector and specialization.

Skill progression should reward meaningful use and learning, not repetitive exploit loops. Training can include courses, mentors, books, practice, supervised work and formal certification.

## 7. Progression and life paths

No single progression ladder defines success. Possible paths include:
- stable employment;
- specialist career;
- independent work;
- business ownership;
- education and research;
- creative or sporting pursuits;
- family and caregiving;
- community participation;
- travel and exploration;
- low-income or minimalist living;
- combinations and changes between these paths.

A player may pause, leave, retrain or change direction. Prior experience can transfer partially to new fields without making every career interchangeable.

## 8. Clothing and context

Clothing is functional and expressive:
- weather and temperature suitability;
- workplace or venue requirements;
- comfort and mobility;
- social presentation;
- durability, fit and maintenance;
- outfit ownership and storage.

Do not turn clothing into a universal morality mechanic. Contextual rules belong to venues, workplaces and local social systems.

## 9. Accessibility and UX

- Sliders should have numeric or resettable values where useful.
- Support presets plus detailed customization.
- Provide camera rotation, zoom and lighting previews.
- Provide text labels and clear feedback, not colour-only indicators.
- Avoid forcing players through long creation screens without preview or save/resume.
- Store appearance presets separately from a save slot where technically feasible.

## 10. Acceptance tests

- Every saved character can be reconstructed after save/load.
- Cosmetic changes do not silently alter unrelated skills or relationships.
- Clothing combinations pass clipping and LOD validation.
- Skill gains are attributable to an activity, course or event.
- No mandatory career/background choice blocks the core game loop.
- Touch and mouse controls can complete character creation.
- Character customization remains within measured memory and rendering budgets.
