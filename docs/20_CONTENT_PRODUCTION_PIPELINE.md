# Content Production Pipeline / Pipeline di produzione dei contenuti

**Status:** PROPOSED — repeatable content workflow and quality gates.

## 1. Why a pipeline is necessary

A world of this scale cannot be authored reliably as isolated one-off assets. Every building, NPC, occupation, animation and sound must follow shared standards for naming, data, performance, localization, accessibility and licensing.

## 2. Content categories

- world regions and street modules;
- buildings, rooms and props;
- characters, clothing and appearance variants;
- NPC profiles, schedules and dialogue;
- occupations, tasks and qualifications;
- vehicles and transport infrastructure;
- animation sets and interaction definitions;
- sound effects, ambience and music;
- UI, icons, tutorials and localized text;
- procedural rules and generated variations.

## 3. Standard asset record

Each content item should record:
- stable content ID;
- human-readable name and category;
- source and creator;
- license and attribution requirements;
- import settings and dependencies;
- target platform and LOD policy;
- memory/draw-call/audio budget;
- localization keys;
- validation status;
- version and change history.

Third-party content must not enter a release build until provenance and license are recorded. The default remains original or clearly compatible free assets; no paid asset or service without explicit approval.

## 4. Workflow

1. **Brief:** define purpose, requirements and target systems.
2. **Blockout:** validate scale, navigation and gameplay before detail.
3. **Prototype:** connect the asset to interaction and simulation data.
4. **Review:** check visual quality, accessibility, performance and consistency.
5. **Integrate:** add to the content catalogue and source control.
6. **Test:** run functional, regression and platform checks.
7. **Localize:** provide Italian and English strings and validate layout.
8. **Release:** mark approved version and preserve source files.

## 5. Quality gates

- no missing or duplicate stable IDs;
- no unlicensed or undocumented source assets;
- no hard-coded player-facing strings where localization is required;
- no unresolved critical collision/navigation defects;
- LOD and memory checks pass for target platform;
- interaction prompts have accessible labels;
- animation and audio events are linked to valid definitions;
- content loads and unloads without corrupting persistent state.

## 6. Procedural content workflow

Procedural systems must use:
- explicit input parameters;
- versioned generator rules;
- deterministic seeds where save continuity matters;
- validation constraints;
- authored fallback assets;
- rejection sampling or repair for invalid outputs;
- visual and functional review.

A generated building is not accepted merely because it exists. It must pass room connectivity, navigation, access, lighting, collision and performance checks.

## 7. Localization

All player-facing content uses localization keys. Italian is the initial authoring language for design documentation, while Italian and English are required maintained project languages. Avoid concatenating sentence fragments in ways that break grammar across languages.

## 8. Source control and branching

- keep project files and design data versioned;
- work directly on `main`; do not create task branches, forks or pull requests unless the owner explicitly changes the repository policy;
- make small, descriptive commits;
- never commit generated caches or large derived build folders;
- document how to reproduce builds;
- retain migration notes for data schema changes.

## 9. Automation

Where free local tooling permits, automate:
- schema validation;
- duplicate-ID checks;
- asset/license manifest checks;
- localization key completeness;
- content reference validation;
- save compatibility tests;
- packaging smoke tests;
- performance benchmark capture.

Do not add a paid CI service or cloud dependency without explicit approval.

## 10. Acceptance tests

- every release asset has provenance and license metadata;
- all content references resolve;
- procedural outputs pass deterministic validation;
- localization coverage is complete for release scope;
- platform-specific asset budgets are checked;
- a clean checkout can reproduce the documented build process.


## 11. Versioned provenance manifest — first executable gate

The repository now has an initially empty catalogue at `content/manifest.json` and a versioned shape contract at `content/manifest.schema.json`. The standard-library validator checks stable, case-insensitive unique IDs; exact fields; creator/source/license/attribution metadata; review status; Windows/Android platform labels; and resolvable non-self dependencies. Third-party entries require an absolute HTTP(S) source and a specific license identifier rather than placeholders such as unknown or unverified. The catalogue being empty is intentional and does not imply any asset has been authored, imported or approved. Validation is integrated into repository integrity CI; focused validator regressions run separately from the reference-simulation suite. Provenance validation does not replace review of the actual license text or owner approval for paid/restricted content.
