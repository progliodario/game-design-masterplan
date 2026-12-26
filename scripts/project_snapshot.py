#!/usr/bin/env python3
"""Generate or validate the compact, repository-backed session start sheet.

Usage from repository root:
    python scripts/project_snapshot.py
    python scripts/project_snapshot.py --write
    python scripts/project_snapshot.py --check

The snapshot deliberately contains no self-referential current commit SHA. Live
GitHub state must still be checked at the start of every session.
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = ROOT / "project-state.json"
OUTPUT_PATH = ROOT / "SESSION_START.md"
TEST_MODULES = {
    "kernel": "prototype/reference_sim/tests/test_kernel.py",
    "save-store": "prototype/reference_sim/tests/test_save_store.py",
    "scenario": "prototype/reference_sim/tests/test_scenarios.py",
}


def test_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    for category, relative in TEST_MODULES.items():
        path = ROOT / relative
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative)
        counts[category] = sum(
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_")
            for node in ast.walk(tree)
        )
    discovered = {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "prototype/reference_sim/tests").glob("test_*.py")
    }
    if discovered != set(TEST_MODULES.values()):
        raise ValueError(
            "Test module registry changed; update TEST_MODULES deliberately: "
            f"{sorted(discovered)}"
        )
    return counts


def make_snapshot() -> str:
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    counts = test_counts()
    total = sum(counts.values())
    evidence = state["verified_reference_tests"]
    if evidence.get("total") != total or evidence.get("modules") != counts:
        raise ValueError(
            f"project-state test inventory is stale: state={evidence.get('modules')}, "
            f"actual={counts}, total={total}"
        )
    ci = evidence["latest_verified_run"]
    verified_total = ci.get("test_total", total)
    if (
        not isinstance(verified_total, int)
        or isinstance(verified_total, bool)
        or not 1 <= verified_total <= total
    ):
        raise ValueError("project-state verified test total is invalid")
    if evidence.get("ubuntu", {}).get("passed") != verified_total:
        raise ValueError("project-state Ubuntu result does not match its verified run")
    windows = evidence.get("windows", {})
    if windows.get("passed") != verified_total - 1 or windows.get("skipped") != 1:
        raise ValueError("project-state Windows result must retain its one intentional skip")

    security = state["automation"]["security_analysis"]["last_verified_run"]
    project = state["project"]
    current = state["current_status"]
    engine = current["engine"]
    priorities = state.get("next_priorities", [])
    implemented = state.get("implemented_reference_systems", [])
    incomplete = state.get("not_yet_complete", [])

    lines = [
        "# SESSION START — LIFE SIMULATION WORLD",
        "",
        "> Brief operativo compatto generato da `python scripts/project_snapshot.py --write`. "
        "La repository è la memoria durevole; prima di modificare controllare comunque GitHub live.",
        "",
        "## Identità e vincoli non negoziabili",
        "",
        f"- Repository: [`{project['repository']}`](https://github.com/{project['repository']}); "
        f"branch predefinito: `{project['default_branch']}`.",
        f"- Politica branch: `{project['branch_policy']}`; PR: `{project['pull_request_policy']}`.",
        f"- Motore: **{engine['status']}**; {engine['leading_candidate']} è **{engine['candidate_status']}**.",
        f"- Piattaforme: {', '.join(current['platforms'])}; multiplayer: {current['multiplayer']}.",
        f"- Budget obiettivo: **€{current['spending_target_eur']}**; dipendenze a pagamento non autorizzate.",
        "- Il proprietario ha delegato con DEC-038 le decisioni interne all'agente: scegliere, motivare, registrare, implementare e verificare senza chiedere ulteriori approvazioni.",
        "- Non spendere denaro, introdurre dipendenze a pagamento o inventare prove fisiche; store publication e azioni legali/account restano esterne.",
        "- Il prototipo Python è evidenza della simulazione indipendente dal motore, non il gioco 3D né un benchmark di piattaforma.",
        "- Modalità permanente DEC-046: production-first; almeno il 70% dello sforzo al gioco reale finché esiste la vertical slice.",
        "- Non ampliare il reference kernel salvo blocchi gameplay concreti; batch di feature giocabili, test mirati e build smoke.",
        "- La scelta motore può essere PROVISIONAL e reversibile; benchmark fisici qualificano ma non bloccano il bootstrap.",
        "- Visione finale, confini vertical slice/release 1.0 e mappa repository: `PROJECT_COMPASS.md`; non rileggere i 76 documenti a ogni chat.",
        "",
        "## Ultima baseline tecnica verificata",
        "",
        f"- Inventario suite attuale: **{total}** ({counts['kernel']} kernel, {counts['save-store']} SaveStore, "
        f"{counts['scenario']} scenari).",
        f"- Ultima suite CI registrata: **{verified_total} test** sul commit `{ci['evidence_commit']}`.",
        f"- Ubuntu: {evidence['ubuntu']['passed']} superati; Windows: {windows['passed']} superati, "
        f"{windows['skipped']} skip intenzionale per filesystem case-insensitive.",
        f"- Python: {evidence['python']}.",
        f"- CI: [run #{ci['run_number']}]({ci['url']}) — {ci['conclusion']}; "
        f"SHA verificato `{ci['evidence_commit']}`.",
        f"- CodeQL: [run #{security['run_number']}]({security['url']}) — {security['conclusion']}; "
        f"SHA `{security['evidence_commit']}` (analisi completata non significa triage degli alert).",
        "- Queste sono le ultime baseline registrate, non una prova sul HEAD live odierno. "
        "Per dichiarare verificato il commit corrente, confrontare lo SHA del run con l'HEAD live.",
        "",
        "## Sistemi implementati — solo orientamento",
        "",
    ]
    lines.extend(f"- {item}" for item in implemented)
    lines += ["", "## Ancora incompleto", ""]
    lines.extend(f"- {item}" for item in incomplete)
    lines += ["", "## Prossime priorità", ""]
    lines.extend(f"{index}. {item}" for index, item in enumerate(priorities, 1))
    lines += [
        "",
        "## Ripresa rapida",
        "",
        "1. Leggere questo file, `PROJECT_COMPASS.md`, `AGENTS.md` e `project-state.json`.",
        "2. Controllare su GitHub repository/branch predefinito/HEAD, branch, PR aperte e ultime CI e CodeQL.",
        "3. Dopo le verifiche live, seguire `ROADMAP_TO_COMPLETION.md` e iniziare dal primo task non completato.",
        "4. Aprire `CONTINUATION.md` solo se manca un dettaglio concreto; leggere decisioni, requisiti, specifiche, backlog, codice e test soltanto per il task scelto.",
        "5. DEC-038 elimina gli owner gate interni; se mancano hardware, accesso o prove fisiche, registrare il limite e proseguire con il task indipendente.",
        "6. Completare un batch di gameplay coerente; verificare con build/smoke e test mirati. Usare la suite reference completa soltanto per gate reference ad alto rischio.",
        "7. Committare direttamente su main con expected SHA e verificare CI e CodeQL sullo SHA esatto.",
        "8. Aggiornare `project-state.json` e `CONTINUATION.md` quando cambia il prossimo task; rigenerare questo file con `python scripts/project_snapshot.py --write`.",
        "9. Lasciare sempre il prossimo task non bloccato, senza ricostruire lo stato dalla cronologia della chat.",
        "",
        "## Mappa delle fonti autorevoli",
        "",
        "- Visione, scope e mappa rapida del progetto: `PROJECT_COMPASS.md`.",
        "- Regole permanenti: `AGENTS.md`.",
        "- Stato strutturato, vincoli, prove e priorità: `project-state.json`.",
        "- Decisioni e stato proposta/approvazione: `docs/06_DECISION_LOG.md`.",
        "- Requisiti e baseline proprietario: `docs/05_REQUIREMENTS.md`, `docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md`.",
        "- Architettura e prove motore: `docs/07_TECHNICAL_ARCHITECTURE.md`, `docs/34_ENGINE_EVALUATION_AND_TECHNICAL_SPIKES.md`, `docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md`, `docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md`.",
        "- Task e validazione: `docs/28_IMPLEMENTATION_BACKLOG.md`, `docs/29_VALIDATION_MATRIX.md`.",
        "- Codice/test prototipo: `prototype/reference_sim/`; report: `docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md`.",
        "- Ordine vincolante delle fasi e gate fino alla release 1.0: `ROADMAP_TO_COMPLETION.md`.",
        "- Handoff breve: `CONTINUATION.md`; archivio storico non operativo: `CONTINUATION_HISTORY.md`; prompt evergreen: `NEW_CHAT_PROMPT.md`.",
        "",
        "## Verifica in base al rischio",
        "",
        "Modifiche documentali/configurazione:",
        "",
        "```bash",
        "python scripts/project_snapshot.py --check",
        "python scripts/validate_project_integrity.py",
        "```",
        "",
        "Modifiche localizzate al reference: usare `python scripts/run_targeted_tests.py --base BASE_SHA --head HEAD_SHA`.",
        "Modifiche engine/gameplay: compilare il target interessato ed eseguire smoke/acceptance gameplay.",
        "Suite reference completa soltanto per cambi reference ad alto rischio, gate significativi o release:",
        "",
        "```bash",
        "cd prototype/reference_sim",
        "PYTHONPATH=src python -m unittest discover -s tests -v",
        "python run_demo.py",
        "```",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="write SESSION_START.md")
    mode.add_argument("--check", action="store_true", help="fail if SESSION_START.md is stale")
    args = parser.parse_args()
    try:
        snapshot = make_snapshot()
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        print(f"SESSION SNAPSHOT ERROR: {exc}", file=sys.stderr)
        return 1

    if args.write:
        OUTPUT_PATH.write_text(snapshot, encoding="utf-8", newline="\n")
        print(f"Updated {OUTPUT_PATH.relative_to(ROOT)}")
    elif args.check:
        if not OUTPUT_PATH.is_file() or OUTPUT_PATH.read_text(encoding="utf-8") != snapshot:
            print("SESSION_START.md is stale; run python scripts/project_snapshot.py --write", file=sys.stderr)
            return 1
        print("Session start snapshot OK")
    else:
        sys.stdout.write(snapshot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
