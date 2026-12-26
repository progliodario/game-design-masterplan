# Roadmap / Piano di sviluppo generale

**Status:** high-level map. The binding execution order and gate evidence live in [ROADMAP_TO_COMPLETION.md](../ROADMAP_TO_COMPLETION.md). This document summarizes the product phases; it must not override the accepted scope in [PROJECT_COMPASS.md](../PROJECT_COMPASS.md).

## 1. Phase 0 — Product definition

Visione, risposte Q01–Q40, requisiti, decision log e principi di simulazione sono registrati. I dettagli approvati non vanno richiesti nuovamente; lo stato dell'implementazione resta distinto.

## 2. Phase 1 — Production foundation and gameplay prototype

Godot 4.8 Standard/GDScript è selezionato provvisoriamente con DEC-047. È presente un progetto 3D reale con distretto, controller, camera, interazioni, HUD, NPC e un primo percorso SimulationBridge. Il prototype deve superare import, gameplay smoke e packaging sullo SHA corrente prima di essere esteso.

## 3. Phase 2 — Integrated vertical slice

Integrare in un unico mondo il player autorevole, NPC autonomi, luoghi/interiori, lavoro, acquisti, inventario, bisogni, relazioni, tempo/meteo, trasporto e salvataggi. La slice prova il loop del simulatore, non rappresenta il contenuto finale.

## 4. Phase 3 — System and content expansion

Aumentare gradualmente professioni, servizi, famiglie, relazioni, proprietà, veicoli, trasporti, salute, istituzioni, attività, quartieri e regioni. La profondità è distribuita secondo uso e budget prestazionale; non tutto richiede un agente ad alta fedeltà sempre attivo.

## 5. Phase 4 — World scale and simulation scalability

Implementare streaming regionale, procedural content validato, population LOD, persistenza degli stati scaricati e strumenti di authoring/diagnostica. Le regioni devono mantenere identità e continuità dopo unload/reload.

## 6. Phase 5 — Release 1.0 qualification

Chiudere scope e matrice requisiti, build Windows/Android, acceptance fisica, prestazioni, stabilità, accessibilità, localizzazione, licenze, migrazioni e recovery. Prestazioni e compatibilità vengono dichiarate solo per hardware effettivamente misurato.

**Nota:** la vertical slice non sostituisce la visione finale e le sue esclusioni non diventano automaticamente esclusioni permanenti della release 1.0.
