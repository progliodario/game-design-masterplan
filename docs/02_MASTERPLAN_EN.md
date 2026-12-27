# Masterplan — English

**Status:** the vision and accepted Q01–Q40 baseline are established; implementation status and verification evidence are tracked separately.  
**Last updated:** 19 December 2026.  
**Title:** provisional; not selected.

## 1. Vision

Create a huge, modern, realistic open-world life simulator inspired by Earth. The player builds their own life, chooses personal goals and priorities, changes direction at any time, and interacts with a credible world that keeps evolving without requiring the player's presence.

The broad reference is the freedom of an open-world sandbox such as GTA, but the central experience is not a fixed crime story or mandatory main quest. It is the simulation of a life: living, working, studying, travelling, forming relationships, starting a family, earning and spending money, owning property, exploring, and undertaking both lawful and unlawful activities while facing coherent consequences.

There is no universal objective imposed by the game. The player decides what success, enjoyment, a good life, or simply spending time means.

## 2. Design pillars

1. **Freedom of action:** systems should support many meaningful actions, not just predefined dialogue choices.
2. **Causality:** outcomes must emerge from understandable causes, even when the player lacks complete information.
3. **Persistent world:** time, places, institutions, the economy and inhabitants continue to exist beyond the player's view.
4. **Autonomous NPCs:** relevant inhabitants have identities, needs, goals, relationships, routines, resources, memories and reactions.
5. **Consequences without sermons:** no universal morality score or didactic judgment. The world responds through coherent physical, social, economic and legal systems.
6. **Functional realism:** detail should make the simulation convincing, not make every activity tedious.
7. **Scalable quality:** high fidelity on PC, with graphics and simulation tiers for Android.
8. **Extensible systems:** new occupations, activities, regions, behaviours and interactions should be addable without rewriting the simulation core.

## 3. What “almost infinite choices” means

A finite software product cannot literally contain an infinite number of actions or model every real-world detail. The practical target is a very large possibility space built from:
- independent but interconnected systems;
- contextual interactions with people, objects and places;
- player-created goals;
- NPC initiative and memory;
- persistent, cascading consequences;
- customization and, if viable, mod support;
- modular content and controlled procedural generation.

Players should be able to attempt actions that are not presented as specific missions. The simulation evaluates whether an attempt is physically, socially and technically possible and produces a coherent response.

## 4. Setting and world

### Era and identity
- Contemporary era and modern setting.
- Realistic visual and behavioural tone.
- Earth-inspired variety: cities, suburbs, towns, countryside, coasts, mountains, industrial zones and natural environments.
- Exact geography and the use of real cities remain undecided.

### Scale and continuity
The final world should be very large, seamless in the player's experience and freely explorable. Seamlessness does not mean keeping every building, person and simulation loaded in memory. It requires streaming, persistent state and simulation levels of detail.

Production begins with one dense, complete region that can expand into additional regions. The intended final scope may include many different areas, but a fully detailed planet will not be built before core systems are validated.

### Interiors and access
Important buildings should have explorable interiors. Public spaces follow their opening hours and rules. Private property can be entered with permission or through unlawful means. Access, ownership, locks, alarms, witnesses, evidence, liability and reactions are coherent game systems. Being able to attempt an action does not guarantee success.

### Environment
A day/night cycle and dynamic Earth-inspired weather are core goals. Rain, snow, wind, fog, storms and local weather variation are planned. Seasons and extreme weather are proposed but their depth and frequency remain open. The environment should affect visibility, comfort, mobility, activities and NPC behaviour.

## 5. Player character and life choices

The protagonist is fully customizable within technical limits. At minimum, customization should cover appearance, build, face, hair, voice, clothing and other visual details. The exact editor scope remains open.

The protagonist does not have a predefined class or career. Occupation, education, relationships, home, family, reputation, daily activities, wealth and goals follow player choices.

Progression is systemic: abilities and opportunities arise from practice, education, experience, resources, relationships and the character's circumstances—not only abstract experience points.

## 6. NPCs and society

NPCs must not be static background props. Relevant inhabitants should have individual identities, needs, priorities, occupation, schedules, homes, relationships, family ties, selective memory, resources, income and expenses, and short- and long-term goals.

The world should keep functioning at a distance. To control CPU and memory costs, simulation uses tiers: full detail nearby, simplified routines within the region, scheduled or statistical updates at a distance, and aggregate events outside the active region. When an NPC returns, their state is reconstructed without losing causal continuity.

## 7. Life systems

The modular system map includes needs, sleep, hygiene, health, injuries, care, skills, education, qualifications, work, self-employment, careers, unemployment, money, banking, payments, debt, prices, property, rent, relationships, conflict, dating, cohabitation, marriage, family, phone and internet, media, private and public transport, property access, reputation, liability, justice, local economy, businesses, institutions, recreation, sport, hobbies, tourism, weather, environment and animals.

This is a system map, not a promise that every feature ships in the first release. Each feature must be specified, prototyped, tested and integrated incrementally.

## 8. Freedom, law and consequences

The game should not arbitrarily block a choice merely because it is controversial or illegal. It must distinguish physical possibility, permission, risk, social norms and law.

For example, entering private property may be lawful, forbidden or possible with permission. An unlawful entry may lead to alarms, witnesses, evidence, reports, investigation, loss of trust or judicial consequences. The system simulates the world; it does not lecture the player.

There is no universal good/evil meter. Reputation is contextual: different people, groups and institutions may have different information and opinions.

## 9. Adult themes and sensuality

The intended tone is mature. Sensuality and intimate relationships should have a meaningful presence, greater than in a neutral everyday-life simulation; the exact level remains undecided.

Content should be consistent with adult characters, consent, privacy, relationship outcomes and the rules of the world. The simulation should avoid moralizing. Sexual content is limited to adults and consensual interactions. Sexual crimes may be handled respectfully as non-eroticized incidents with consequences, not through explicit sexual depictions. Nudity and the degree of intimacy detail remain open decisions.

## 10. Presentation, controls and audio

The preference is realistic 3D at high definition, with multiple selectable camera views, contextual animations, detailed environments and objects, realistic sound effects and immersive ambient audio. Windows and Android controls must be designed separately. Touch, mouse/keyboard and controller support need to be evaluated.

Graphics must scale. A universal 1080p/60 fps guarantee cannot be made for every Android device without a defined reference device. The target becomes 1080p/60 fps on defined reference hardware, with lower profiles for less capable devices.

## 11. Platforms, modes and costs

Windows and Android are the initial priorities. The first release is single-player. Multiplayer is a future possibility, not part of the initial scope. Internal systems should not make future networking impossible, but multiplayer complexity should not be paid for during the first phase.

The spending target is zero euros: use free tools, original or compatible licensed assets and local/offline services. No paid asset, service or subscription is authorized; do not create an approval gate or spend money. Zero spending does not mean zero resources: existing hardware, development time, storage and real-device testing remain necessary.

## 12. Saving and persistence

The game needs periodic autosaves, multiple manual save slots, robust persistence for the world, protagonist, important NPCs and economic systems, backups and save-format versioning. Crashes or updates must not corrupt the only save. Autosave frequency, permadeath and rollback policy remain open.

## 13. Initial technology proposal

**Godot 4.8-stable Standard/GDScript** was provisionally selected under DEC-047 for the Windows/Android production bootstrap. Unreal Engine 5.9 remains a comparison candidate. This is not final performance qualification: comparative benchmarks, target-device evidence and large-world scalability remain open. See `PROJECT_COMPASS.md` and `ROADMAP_TO_COMPLETION.md`.

Simulation must be separated from rendering. Distant NPCs cannot all run full animation and high-fidelity AI. Systems should be modular and data-driven, supported by profiling and automated tests.

## 14. Development roadmap

The canonical, ordered execution path is [ROADMAP_TO_COMPLETION.md](../ROADMAP_TO_COMPLETION.md). Progress is outcome-first:

1. Turn the existing player loop into understandable gameplay: contextual social choices/relationships, complete inventory/storage UX, a coherent day and onboarding.
2. Qualify persistence, recovery, migration and idempotency before scaling.
3. Complete the dense-district vertical slice as an integrated end-to-end proof.
4. Expand that experience into a connected region with multiple neighborhoods, an urban core, residential/peripheral areas and reachable natural/rural space.
5. Deepen selected life paths: careers, education, relationships/family/care, housing/economy, mobility and consequences.
6. Alpha/content lock, beta, Windows/Android acceptance and regional release 1.0.

The vertical slice is not the final product. Release 1.0 must not be reduced to one district, and no arbitrary area, population or profession counts are promised before profiling. Q01–Q40 remain the accepted baseline; every omission must be explicitly DEFERRED or REJECTED with rationale. Advancement means a player-visible and verifiable outcome, not a growing list of systems or documents.

No delivery date is promised until hardware, production capacity and content scale are known.

## 15. Quality bar

“Perfect” is treated as a quality ambition, not an impossible guarantee. Quality is measured through stability, save integrity, causal consistency, NPC autonomy, meaningful freedom, target-hardware performance, animation and audio quality, accessibility, localization and regression testing.

## 16. Open decisions

These are **measurable unknowns to resolve through prototypes, data and profiling**, not owner-approval gates for internal decisions delegated under DEC-038:

- Minimum/recommended Windows hardware and Android device/GPU profiles: define through real target testing.
- Exact region size, building density, population and NPC LOD distribution: derive from travel times, streaming, frame time and memory measurements.
- Time acceleration and need cadence: tune for meaningful choice without punitive routine grinding.
- Autosave cadence/retention, number of slots and recovery policy: close after fault injection and lifecycle tests.
- Frame-time p50/p95/p99, memory, storage, thermals and battery limits: define per named hardware profile.
- Character creator scope, deep-career count, institutions and release content: choose around complete life paths and trace Q01–Q40; explicitly DEFER/REJECT exclusions.
- Art direction, animation, audio, accessibility, localization and adult-content scope: define through the slice and content lock, retaining adult-only participation and explicit, specific, current and revocable consent.

The delegated agent chooses internal parameters when evidence is sufficient, records assumptions and uncertainty, and never invents results. Missing hardware or external access leaves only the corresponding physical acceptance OPEN; independent work continues.

## 17. Owner-approved clarifications — questionnaire Q01–Q40

The owner accepted all default proposals in questionnaire Q01–Q40, with the additional specifications below. Accepted proposals form the design baseline; quantitative values that require prototypes or hardware measurements remain measurable targets rather than invented numbers.

### Expanded relationship model (Q15)
The relationship system must go far beyond the obvious categories. It should represent acquaintances, friendships, close friendships, casual connections, romantic relationships, consensually non-exclusive or open relationships, platonic, professional, family, neighbour, collaborative, rival, mentorship, caregiving and online bonds. Relationships may be asymmetric, overlap, change over time and have different boundaries and expectations. No single relationship model is imposed as the universal norm. Intimate interactions require adult characters and consent.

### Family diversity without judgment (Q16)
The family system must support a broad range of family structures without presenting a traditional family as superior or other structures as inferior, and without moralizing. Examples include single people, couples, single parents, blended families, extended and multigenerational families, adoptive families, families with multiple parental figures, chosen families and care networks. Choosing not to have children or not to form a family must also be a complete option, not a penalty. Birth, growth, kinship, guardianship, adoption, cohabitation, separation, succession and caregiving are systems to develop coherently and incrementally.

### Extremely broad profession catalogue (Q18)
Do not limit the game to a small list of occupations. The long-term goal is a catalogue far larger than an initial brainstorm: hundreds of roles and specializations, organized by sectors, qualifications, career paths and simulation tiers. Candidate sectors include agriculture, animal husbandry, fishing, forestry, extraction, manufacturing, crafts, construction, maintenance, energy, water, waste, transport, logistics, retail, food service, hospitality, tourism, healthcare, care work, research, science, education, culture, arts, entertainment, sports, media, IT, telecommunications, finance, administration, law, security, emergency services, public services, domestic services, consulting, entrepreneurship and self-employment. Each sector may include specializations, progression, employee work, self-employment, casual work and business ownership. Some jobs will be deeply simulated and others more abstract, but the catalogue must remain extensible rather than a closed list.

### Sensuality, privacy and public spaces (Q29)
Privacy must not be a moral rule imposed on every expression of sensuality or affection. The game may represent consensual adult affection and intimacy in both private and public spaces when the context and world rules allow it. Social reactions, local norms, venue rules and legal consequences should be simulated contextually and without moralizing; there should be no automatic narrative censorship that forces every expression to be private. Consent and adulthood remain fundamental conditions for sexual content.

### Android reference device (Q34)
The owner's personal test device is the **Xiaomi POCO F7**. Official Italian/global specifications list Snapdragon 8s Gen 4, Adreno 825 GPU, 12 GB LPDDR5X RAM, UFS 4.1 storage (256 or 512 GB variants), and a 2772×1280 display up to 120 Hz. This becomes the first Android reference device for profiling, thermal tests, touch input, memory, resolution and frame pacing. It does not automatically guarantee 1080p/60 fps: performance must be measured using a repeatable benchmark scene and sustained sessions. The owner's exact storage variant can be confirmed if needed.

### All remaining proposals
The default proposals Q01–Q14, Q17, Q19–Q28, Q30–Q33 and Q35–Q40 are accepted as the baseline. The Windows reference PC configuration for Q33 is still required. The POCO F7 is the Android reference for Q34. Quantitative values (world size, NPC counts, time acceleration, save-slot count, memory budgets and frame-time budgets) will be set through prototypes and measurements, not arbitrary guesses.
