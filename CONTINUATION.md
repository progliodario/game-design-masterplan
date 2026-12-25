# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve e sostituibile, non cronologia. La repository è la memoria durevole: non affidarti alla cronologia della chat o alle conversazioni precedenti.

**Avvio nuova chat:** `SESSION_START.md` → `PROJECT_COMPASS.md` → `AGENTS.md` → `project-state.json`; controlla poi GitHub live. Il prompt evergreen è `NEW_CHAT_PROMPT.md`. Non rileggere l'intera repository o tutti i 76 documenti numerati.

## Direzione invariabile

Costruire il grande simulatore di vita 3D open world descritto in `PROJECT_COMPASS.md`. La vertical slice è una prova intermedia, non il prodotto finale. La release 1.0 deve realizzare una parte sostanziale e coerente della visione: non restringere silenziosamente requisiti o libertà di gioco.

## Stato di ripresa corrente

- Motore provvisorio: Godot 4.8 Standard/GDScript (DEC-047); target Windows + Android; single-player/offline first; €0.
- Prototipo 3D esistente: distretto/casa/interazioni, player umanoide e animazioni di base, camera/movement/touch, HUD, clock/day-night, Luca con schedule/route kernel-backed, ciclo bisogni/casa/lavoro ancora host-side.
- Limite architetturale maggiore: il protagonista Godot non è ancora una Persona autorevole del kernel. Identità, needs, wallet/ledger, work task, inventory, relazioni e save del player devono essere unificati senza duplicare la simulazione.
- Correzione d'indentazione delle tre chiamate `_add_interactable_box` applicata in `main.gd::_build_house()`. Godot workflow #77 sullo SHA `6dfbd5b382d59624b9166a2284a30583eff10b21`: editor import Linux e Windows completato; i gameplay smoke desktop sono stati cancellati dal meccanismo concurrency dopo un push successivo; APK export Android fallito perché Gradle non ha risolto `org.jetbrains.kotlin.android:2.1.21`. CPython runtime/plugin AAR #32 è invece riuscito sullo stesso SHA. Fast targeted #159 è passato su Ubuntu e Windows sullo SHA corrente `14bf5341d7181c257b017eae0f13c81cb9d2170e`; CodeQL #592 è in esecuzione. Non dichiarare gameplay smoke, APK export o device acceptance pass.
- Full reference matrix #641 ha superato tutti i 576 test (10/10 job, Ubuntu 576 pass; Windows 575 pass + 1 skip intenzionale) e CodeQL #588 ha completato Python + Actions sullo stesso SHA `06467f6c869883b4018d4b8add541b8ae9a9a1e6`. Fast targeted validation #155 è passata su entrambi gli OS sullo stesso SHA.
- Il player needs/wallet/turno locale non è kernel-authoritative. Non costruire sopra questa duplicazione.

## Prossimo task

1. Risolvere la risoluzione Gradle del plugin Kotlin 2.1.21 nell'export Godot Android; il CPython AAR build #32 passa, ma l'APK #77 no. Confrontare il Gradle project generato da Godot con `android/godot-plugin` e adottare una soluzione riproducibile, gratuita e supportata.
2. Ottenere gameplay smoke Godot headless Linux/Windows e Windows export sullo stesso SHA, evitando cancellazioni da concurrency; poi ripetere APK export.
3. Integrare un'identità Person kernel-authoritative per il protagonista, con read/command path per posizione, needs, wallet/ledger, lavoro e save/load via SimulationPersistence.

## Limiti aperti

Android device acceptance, runtime init/handshake/clock/person/social/SaveStore/touch/lifecycle, bande grafiche frammentate non diagnosticate, GUI playtest Windows, profiling/termiche, streaming/LOD, asset pipeline e qualità audio/animazioni. Un APK export non dimostra runtime sul device. Non attribuire cause ai difetti grafici senza riproduzione.

## Regole di sessione

Un batch di ricognizione live, un batch di implementazione produzione, test mirati, un commit e un solo controllo CI sensato. Nessun polling ripetuto e nessuna affermazione di lavoro in background. Le modifiche si committano direttamente su main con expected SHA. Reportare output, SHA, test/job reali e prossimo task. Aggiorna `project-state.json`; rigenera `SESSION_START.md` con `python scripts/project_snapshot.py --write`.
