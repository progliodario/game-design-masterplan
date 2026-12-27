# Roadmap / Piano di sviluppo generale

**Status:** high-level map. The binding execution order and gate evidence live in [ROADMAP_TO_COMPLETION.md](../ROADMAP_TO_COMPLETION.md). This document summarizes the product phases; it must not override the accepted scope in [PROJECT_COMPASS.md](../PROJECT_COMPASS.md).

## 1. Phase 0 — Product definition

Visione, risposte Q01–Q40, requisiti, decision log e principi di simulazione sono registrati. I dettagli approvati non vanno richiesti nuovamente; lo stato dell'implementazione resta distinto.

## 2. Phase 1 — Production foundation and gameplay prototype

Godot 4.8 Standard/GDScript è selezionato provvisoriamente con DEC-047. Il prototipo 3D integra player Person e needs kernel-authoritative, wallet/ledger, Market, WorkTask/payroll, inventario/dispensa single/bulk, pasti da dispensa e saluto sociale kernel-backed. Godot #163 e CPython Android #118 hanno verificato smoke Linux, export Windows packaged e APK Android sul gameplay SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7. Questo è un prototipo funzionante, non una vertical slice; acceptance fisica e profiling restano aperti.

## 3. Phase 2 — Integrated vertical slice

Integrare in un unico mondo il player autorevole, NPC autonomi, luoghi/interiori, lavoro, acquisti, inventario, bisogni, relazioni, tempo/meteo, trasporto e salvataggi. La slice prova il loop del simulatore, non rappresenta il contenuto finale.

## 4. Phase 3 — System and content expansion

Aumentare gradualmente professioni, servizi, famiglie, relazioni, proprietà, veicoli, trasporti, salute, istituzioni, attività, quartieri e regioni. La profondità è distribuita secondo uso e budget prestazionale; non tutto richiede un agente ad alta fedeltà sempre attivo.

## 5. Phase 4 — World scale and simulation scalability

Espandere a una regione 1.0 con più quartieri collegati: core urbano, aree residenziali/periferiche e ambiente naturale/rurale raggiungibile. Implementare streaming regionale, procedural content validato, population LOD, persistenza degli stati scaricati e strumenti di authoring/diagnostica. Le regioni devono mantenere identità e continuità dopo unload/reload; scala e densità sono fissate da misure, non da numeri arbitrari.

## 6. Phase 5 — Release 1.0 qualification

Chiudere scope regionale e matrice Q01–Q40; ogni requisito 1.0 deve risultare INCLUDED, DEFERRED o REJECTED con motivazione. Verificare build Windows/Android, install/upgrade, acceptance fisica, prestazioni, stabilità, accessibilità, localizzazione, licenze, migrazioni e recovery. Prestazioni e compatibilità vengono dichiarate solo per hardware effettivamente misurato.

**Nota:** la vertical slice non sostituisce la visione finale e le sue esclusioni non diventano automaticamente esclusioni permanenti della release 1.0.


Release 1.0 is a connected, explorable region and a complete offline single-player life-simulation experience; the district slice is an intermediate proof. See the canonical roadmap for its gate-by-gate acceptance contract.
