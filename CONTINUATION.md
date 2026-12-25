# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve. La repository è la memoria durevole; verificare sempre GitHub live, seguire AGENTS.md e ROADMAP_TO_COMPLETION.md.

La repository è l'unica memoria durevole: non affidarti alla cronologia della chat o alle conversazioni precedenti per ricostruire lo stato del progetto.

> Nuova chat: partire da `SESSION_START.md`, `AGENTS.md` e `project-state.json`; usare `NEW_CHAT_PROMPT.md` come prompt evergreen per il contesto completo.

## Handoff operativo corrente — DEC-051

**Regola:** non ripetere ore di analisi, polling o documentazione. Nella stessa sessione scegliere il task gameplay non bloccato e modificare codice/scene/asset. Un solo batch di ricognizione, un batch di implementazione, test mirati, commit; un solo controllo CI quando ha finito. Se CI è ancora queued/running, annotare e continuare, non fare polling. Niente commit solo documentali se il gioco può avanzare. Niente affermazioni di lavoro in background.

**Ultimo batch di produzione implementato:** Luca ora legge schedule e rete route-node/edge dal `read_snapshot` autorevole (una volta per connessione), risolve percorsi shortest-path per modalità consentita, si ancora ai nodi del distretto e segue soltanto `active_journey` del kernel. HUD/cartellino mostrano il prossimo impegno; il salvataggio host non contiene più waypoint fittizi e continua ad accettare i vecchi campi v1 ignorandoli. Smoke Godot exact-SHA in attesa. Il demo schedule `work` non contiene destinazione/arrivo, quindi non viene inventato un tragitto.

**Fix richiesto dallo screenshot Android (commit 0969844):** il pannello status ora ha ancoraggi top-left espliciti e altezza limitata; pad direzionale e azioni sono riportati sopra l'HUD, con hit testing attivo e ancoraggio bottom esplicito; `project.godot` usa stretch aspect `expand` per eliminare le bande laterali da letterbox in landscape ultrawide. Smoke Godot aggiunge controlli su dimensioni pannello, posizione pad, press/release e spostamento reale del CharacterBody3D. CI exact-SHA pending; artefatti orizzontali frammentati nello scenario restano da diagnosticare sul device.

**Evidenza proprietario:** screenshot Android 2026-12-25 con messaggio «Kernel CPython Android collegato.»; prova parziale di avvio e handshake nella sessione mostrata. APK SHA/provenienza, device, save/load, lifecycle, stabilità e input fisico non sono ancora dimostrati.

**Output obbligatorio per ogni sessione:** file di produzione modificati, feature visibile, commit SHA, test effettivamente eseguiti, stato CI noto senza polling e task successivo. Se nessun codice di gioco è stato modificato, spiegare il blocco concreto.

**Ultimo batch gameplay:** Luca ha ora un modello umanoide originale con abiti, volto, capelli e badge da lavoro; AnimationPlayer gestisce idle/walk/run con tracce per braccia e gambe. La camminata si attiva dalla velocità reale prodotta dal viaggio autorevole del kernel. Collisione e routing restano invariati. Smoke Godot exact-SHA pending.

**Ultimo batch visuale:** il clock autorevole del kernel ora controlla illuminazione diurna/notturna, intensità/colore del sole, luce ambientale e quattro lampioni caldi che si accendono al tramonto. Il parco include arbusti low-poly, aiuole fiorite e dissuasori pedonali, tutti visual-only per non alterare collisioni. Smoke esatto ancora pending.

**Ultimo batch gameplay:** divano, cucina, letto e nuova doccia ora modificano cinque bisogni del giocatore; il pasto costa 5 €, il riposo recupera energia, la doccia igiene e il divano svago/socialità. Il clock locale di fallback continua il decadimento quando il kernel non è disponibile; quando collegato, i bisogni avanzano con i minuti autorevoli. Una bacheca nel parco avvia un turno di 30 minuti che paga 40 €, con fatica e fame aggiuntive. HUD mostra portafoglio, bisogni e turni. Salvataggi host v1 conservano bisogni, denaro e stato del turno in campi opzionali, mantenendo i default per i vecchi file. Questi sistemi sono ancora host-side prototipali, non transazioni del kernel. Smoke Godot exact-SHA pending.

**Prossimo task di produzione:** verificare con Godot 4.8 il nuovo ciclo casa/lavoro insieme a HUD, movimento, Luca e giorno/notte; poi collegare lavoro e transazioni a un'identità/comando kernel autorevole, senza duplicare le regole del kernel. Restano aperte acceptance fisica Android e diagnosi delle bande frammentate.

## Stato autorevole — aggiornamento 2026-12-25

## Nuova evidenza del proprietario — screenshot Android (2026-12-25)

Il proprietario ha fornito uno screenshot del gioco in esecuzione su un viewport Android landscape. La HUD mostra letteralmente **«Kernel CPython Android collegato.»** In \`production/godot/scripts/main.gd\` questo messaggio viene emesso soltanto dopo che \`start_android_runtime()\` restituisce \`ok\`, il NPC viene collegato al SimulationBridge e \`refresh_kernel_status()\` termina. Registrare quindi **evidenza parziale di avvio del kernel e handshake iniziale in una sessione Android reale osservata dal proprietario**.

Non sono noti modello/versione del device, SHA sorgente dell'APK, provenienza dell'artefatto, contenuto firmato, ripetibilità, comandi gameplay, salvataggi, lifecycle o stabilità prolungata. Non dichiarare superata l'intera acceptance Android né confondere screenshot con prova di un particolare commit/artefatto CI.

### Debito visivo rilevato nello screenshot

- Fasce orizzontali frammentate attraversano scena e HUD: riprodurre e diagnosticare con logcat e metadata device/GPU/Android/build; confrontare renderer Mobile e Compatibility. Non attribuire la causa senza evidenza.
- HUD quasi illeggibile sul cielo chiaro: introdurre pannello informativo semitrasparente ad alto contrasto, tipografia gerarchica e safe-area responsive.
- Personaggio blu a capsula: placeholder da sostituire con umanoide originale riggato e animato.
- Distretto composto da primitive: trasformarlo in una vertical slice coerente e riconoscibile, con architettura modulare, arredi, vegetazione, illuminazione e wayfinding.
- Verificare orientamento, aspect ratio, touch target e sovrapposizioni su telefoni comuni.

**Prossima priorità:** personaggio umanoide animato; poi distretto art-directed. Il batch HUD mobile è ora implementato e attende smoke exact-SHA. Diagnosi delle bande solo con riproduzione su device. La release 1.0 richiede un salto qualitativo sostanziale.


**Sezione storica superata:** non usare il vecchio task Jetifier come priorità corrente senza ricontrollare il HEAD live. La priorità è lo sviluppo visuale/gameplay descritto nell'handoff operativo sopra. Il task APK/device resta un gate di qualifica, non un motivo per fermare lo sviluppo. Il proprietario vuole che ogni nuova sessione continui autonomamente fino alla release 1.0, aggiorni i documenti qui indicati e non chieda nuovamente istruzioni già registrate.

- HEAD di partenza verificato: \`d77bde87a97f16a2acf69887dc859ef9fb3daf62\`; workflow Godot #57: [run](https://github.com/progliodario/game-design-masterplan/actions/runs/51682587280).
- Nel run #57 Linux gameplay smoke e Windows x86_64 export/lifecycle sono **SUCCESS**; Android Gradle APK export è **FAILURE**.
- Diagnosi: il patcher di \`android_source.zip\` scriveva sequenze backslash letterali invece di vere newline nella proprietà \`android.jetifier.ignorelist\`. Jetifier continuava quindi a trasformare l'AAR Kotlin e falliva con \`IllegalArgumentException: malformed input off 14, length 1\`.
- Fix: usare \`rstrip("\\r\\n") + "\\nandroid.jetifier.ignorelist=LifeSimulationAndroidKernel\\n"\` come stringa Python con veri caratteri CR/LF; regression test per aggiunta, preservazione dei pattern esistenti, idempotenza, rifiuto delle proprietà duplicate e integrità degli altri file nello ZIP. Non disabilitare Jetifier globalmente: escludere soltanto l'AAR nativo che non usa Android Support legacy.
- CPython 3.13.18 arm64 e plugin Godot v2 Kotlin/JNI producono AAR debug/release; gli AAR precedenti sono stati ispezionati e contengono le librerie AArch64 e il runtime/kernel. Questo **non** dimostra che l'APK integrato compili o che CPython si inizializzi sul telefono.
- Non fornire o far installare vecchi APK offline come se fossero il build integrato. Attendere una nuova run Godot sul commit esatto che esporti, firmi e controlli nell'APK \`libpython3.13.so\`, \`liblifesim_android.so\`, CPython stdlib e sorgenti \`simulation_host.py\`/kernel.
- Dopo il packaging: prova su emulator/device, singleton plugin, init CPython, handshake protocollo, clock/person/social, SaveStore round-trip, touch, pausa/ripresa e riavvio processo. Se hardware non è disponibile, preparare harness e registrare il blocco, senza inventare esiti.
- Aggiornare sempre \`project-state.json\`, \`CONTINUATION.md\`, \`SESSION_START.md\` (via \`python scripts/project_snapshot.py --write\`), \`NEW_CHAT_PROMPT.md\`, \`AGENTS.md\`, README e roadmap quando cambia lo stato. Il repository è la memoria durevole per le nuove sessioni.
- La suite reference Python resta maintenance/support: production-first, almeno 70% dello sforzo al gioco reale; batch coerenti, test mirati, build + smoke. Nessuna approvazione interna da chiedere; budget €0; niente prove inventate.

## Stato al 2026-12-24

> Godot workflow #18: **SUCCESS** sullo SHA `bedc1ad5a2fd498726004b117f0955527f3265d9`. Smoke Linux e Windows, GDScript TCP client ↔ Python sidecar, SaveStore round-trip, export Windows x86_64, CPython 3.14.11 bundled e lifecycle sidecar posseduto dal gioco (launch/ready handshake/graceful shutdown) sono passati. Artifact ZIP 47,991,110 byte, ID `17766333255`, scadenza 2027-01-07. [Run #18](https://github.com/progliodario/game-design-masterplan/actions/runs/51583248438).



- Repository progliodario/game-design-masterplan, branch unico main; HEAD verificato `9733c46f1e31bf22674be999f2b59bb28d304d62`, nessuna PR aperta.
- DEC-046: produzione-first, batching ampio, Python reference in maintenance/support; non aggiungere sistemi reference-only.
- DEC-047: Godot 4.8-stable Standard/GDScript PROVISIONALLY SELECTED sotto DEC-038. Decisione reversibile, non una qualification finale né un claim di performance.
- Progetto reale in production/godot/: distretto procedurale, player/camera/collisioni, porta, NPC waypoint, HUD/pausa, save/load prototipo e oggetti domestici interattivi (divano, cucina, letto).
- Workflow .github/workflows/godot-game-smoke.yml: import e gameplay smoke Linux/Windows, export Windows Desktop x86_64, avvio headless dell'eseguibile, checksum nel BUILD-INFO e artifact ZIP.
- Build Windows debug verificata: artifact `LIFE-SIMULATION-WORLD-Windows-x86_64-debug`, 34,847,797 byte, ID `17765514888`, scadenza 2027-01-07. Run #12: https://github.com/progliodario/game-design-masterplan/actions/runs/51580876774.
- Il client Godot StreamPeerTCP e il sidecar Python passano end-to-end su Linux/Windows (clock, nearby, SaveStore, idempotenza); CI avvia il sidecar esternamente. Il gioco non include ancora Python né gestisce il processo sidecar. NPC waypoint e save JSON locale restano scaffolding.
- Fast targeted #61 e CodeQL #494 sono entrambi verdi sullo stesso SHA 9733c46.
- Budget €0; Windows e Android; single-player first; nessuna dipendenza a pagamento.

## Prossimo task non bloccato

1. Bundlare Python embeddable e reference package nel Windows artifact; implementare launch/ready handshake/health/restart/shutdown del sidecar posseduti dal gioco.
2. Collegare NPC e gameplay ai read model person/nearby/activity e ai comandi kernel-backed; sostituire save JSON con slot SaveStore kernel-owned.
3. Preparare export Android debug APK con template ufficiali e SDK; definire il trasporto kernel-host per Android e install/start smoke.
4. Manual playtest Windows quando disponibile un desktop interattivo; rifinire camera, movimento, collisioni e UX.
5. Espandere la vertical slice con bisogni, routine, social/work/economia, tempo autorevole, animazioni/audio.

## Regole

Ogni modifica va committata direttamente su main con expected SHA; nessun branch o PR.
- Commit diretto su main con expected SHA; nessun branch/PR.
- Raggruppare funzionalità compatibili per commit; progressi misurati in gameplay lanciabile, non in conteggi di test.
- Test focalizzati: Godot headless import + smoke per batch produzione; full reference matrix soltanto per cambi reference ad alto rischio/gate/release.
- Non dichiarare una scena o un controller verificato senza aver lanciato davvero il progetto.
- Build Windows attuale: debug non firmata, smoke di processo headless superato; GUI manuale, installazione utente, Android e hardware restano non verificati.
- Non inventare FPS, performance, compatibilità, build o risultati device.


Nuovo batch: F5/F9 ora usa anche SaveStore kernel-owned slot `main` per il mondo simulato; il file locale conserva solo transform player/porta/waypoint host. La smoke chiama le funzioni del gioco e verifica il clock ripristinato. CI pendente.

Android export batch: added arm64 preset, official Godot 4.8 template installer and CI APK export/signature/package verification. The APK is explicitly offline until Android kernel-host transport is implemented; CI result pending.

Android export update: Godot's Android preset validation required ETC2/ASTC texture import. Enabled `rendering/textures/vram_compression/import_etc2_astc` and Android ETC2 export; next CI run will revalidate.

Android export update: Godot required an absolute APK output path (relative paths were resolved under the project root and the folder was missing). Workflow now resolves project_root/apk_directory and exports to an absolute path. CI rerun pending.

Android export update: Godot APK export, zipalign and v2/v3 signing passed. Replaced aapt metadata parsing (it emits a non-fatal manifest attribute error) with apkanalyzer package/version checks and an arm64 library check. CI rerun pending.


## Stato verificato — 2026-12-24

Godot workflow #33 **SUCCESS** sullo SHA `e3c4f27ba4d43c9d05837b371b4aa22f6a89562f`: Linux/Windows gameplay + SimulationBridge smoke; Windows x86_64 export con CPython 3.14.11 e lifecycle sidecar posseduto dal gioco; Android arm64 debug APK export, zipalign, firma v2/v3, package/version e libreria arm64 verificati. Artifact Windows ID `17786547953` (47,997,690 byte); Android ID `17785653154` (54,786,561 byte). Fast targeted #84 e CodeQL #517 success sullo stesso SHA. Android APK è offline: kernel host Android e device smoke non ancora disponibili.

Prossimo lavoro: architettura e implementazione host kernel Android; poi installazione reale e smoke touch/device. Nel gameplay desktop: NPC location/schedule authoritative, autosave e health/restart sidecar.

Nuovo batch: HUD con etichetta persistente per attività/piano/vicini di Luca e orologio kernel; Android mostra esplicitamente che la build corrente è offline fino al trasporto kernel Android. Smoke CI pendente.

HUD smoke fix: removed the last stale boolean argument from `_load_kernel_slot`'s NPC refresh call. Rerun pending.

Nuovo batch: il clock loop tenta ora tre riavvii bounded del sidecar con backoff esponenziale; il Windows packaged smoke verifica stop → restart → read_clock health → stop. CI pendente.


## Stato verificato — 2026-12-24

Godot workflow #37 **SUCCESS** sullo SHA `c74c2afe73ab77cd94d33c230e95a1572c5b429f`: Linux/Windows gameplay + SimulationBridge smoke; Windows export con CPython 3.14.11 e sidecar stop/restart/clock-health/stop; Android arm64 APK esportato, allineato, firmato v2/v3 e verificato per package/version/architettura. Fast targeted #89 e CodeQL #522 success sullo stesso SHA. Artifact Windows ID `17787650207` (47,999,531 byte); Android ID `17787296306` (54,791,504 byte). HUD persistente mostra stato kernel-backed di Luca. Android rimane offline fino al trasporto kernel; device smoke e GUI playtest non sono ancora eseguiti.

Mobile gameplay batch: added hold-to-sprint touch control, explicit right-side drag camera-look guidance, named touch-control nodes and headless input-routing assertions. Fixed stale test cleanup path for host slot-1 save and assert cleanup. CI pending.

Mobile HUD batch #2: responsive viewport scaling, wrapped mobile status/instructions, prompts moved above controls, and held touch actions released on app focus loss. Godot workflow #38 verified the prior mobile sprint/cleanup batch; fast targeted #91 failed only because SESSION_START.md was stale, while Python compilation passed. Regenerated snapshot and new responsive assertions are pending exact-SHA CI.

Responsive HUD correction: Godot workflow #39 caught a `mobile_ui` scope error introduced by a duplicated help-text branch. The flag and viewport size are now declared once at the top of `_build_interface`; revalidation pending.

Next gameplay batch: Luca receives readable 3D name and activity labels above the character; activity text is sourced from kernel person/activity-plan read models and explicitly shows offline status when disconnected. Headless acceptance checks both labels after kernel refresh; CI pending.

Verified gameplay batch: Godot workflow #41 SUCCESS on exact SHA `c0146f62128b231857420032e9782e2ce4bc287d`. Luca's 3D billboard name/activity labels pass kernel-backed smoke; responsive mobile controls/focus-loss release and host-save cleanup also pass. Windows export + packaged CPython/sidecar lifecycle and Android arm64 APK export/sign/package checks passed. Fast targeted #94 and CodeQL #527 passed. Windows artifact `17792648082` (48,002,450 bytes); Android artifact `17793640505` (54,796,787 bytes). Android remains offline pending DEC-048 embedded CPython host.

Next Android task: CI cross-build and stage official CPython 3.13.18 arm64 runtime (NDK 27.3.13750724, API 21), verify libpython/headers/stdlib and required modules, publish a checksummed short-lived artifact. This proves native build/package layout only; GDExtension, Gradle AAR, in-process interpreter and device acceptance remain open.

Android CPython build attempt #1: official source/NDK/dependency setup succeeded, but the driver was called for the Android host before building its native host Python. Corrected the sequence to `configure-build → make-build → pythoninfo-build → configure-host aarch64-linux-android → make-host aarch64-linux-android`; retry pending. No runtime artifact was produced.

Android CPython build attempt #2: source checksum and extraction passed; build stopped before compilation because the workflow changed into the CPython source tree and then resolved the repository script relative to that directory. Corrected to invoke `$GITHUB_WORKSPACE/android/runtime/build-cpython.sh`; retry pending. No runtime artifact.

Android bridge preparation: extracted the allowlisted `BridgeApplication` into `production/godot/tools/simulation_host.py`. Windows sidecar imports the shared module and keeps `loopback-jsonl` as default; embedded Android will select `in-process`. Added unit tests for both transport modes, auth/method allowlist, clock and SaveStore round-trip; CI pending.

Shared host test correction: fast targeted #99 passed compileall and snapshot freshness, then passed transport, authorization and allowlist tests. The SaveStore test incorrectly expected `read_clock` to return a dictionary; the contract returns an ISO-8601 string. Assertion corrected; rerun pending.

Android milestone: CPython 3.13.18 arm64 native build/package gate SUCCESS in workflow #3 on SHA `ce2a8aa65007f414a46d6fceb48a08160db4a11b`. Artifact `17794011132` (80,461,617 bytes), downloaded and inspected: ELF64/AArch64 libpython, headers, stdlib, fcntl/_hashlib/_ssl/zlib, native dependencies and SHA-256 manifest verified. Next: C++ GDExtension + plugin v2 Gradle/AAR and in-process interpreter. Shared-host test #100 failed only because the ISO clock regex was over-escaped; assertion corrected, rerun pending.

Dispatcher consolidation follow-up: the Windows sidecar now imports the exact `BridgeApplication` class and protocol constants from `simulation_host.py`; the duplicated domain dispatcher was removed. Added a regression test asserting class identity between the desktop sidecar and in-process host. Fast targeted validation pending.

Gameplay persistence batch: expanded the Godot headless smoke from a single local slot to two independent host-game slots. It saves distinct player position/yaw, door and NPC waypoint state to slots 1 and 2, mutates the live state, restores and verifies each slot independently, rejects `../outside`, and cleans both files. Existing Windows kernel SaveStore slot round-trip remains in the sidecar smoke. Exact-SHA Godot CI pending.

Shared dispatcher follow-up: fast targeted #102 initially failed on Linux and Windows because the legacy protocol tests load `simulation_sidecar.py` by file path, which does not automatically add its directory to `sys.path`. Fixed by explicitly inserting the tools directory and reference source before importing `simulation_host.py`; rerun pending.

Latest verified gates: fast targeted #105 and CodeQL #538 both passed on exact SHA `c8168ed868db17d21cee238204df7af6402612a3`. Godot workflow #46 on `41e047b` passed Linux headless two-slot gameplay acceptance and Android arm64 APK export; Windows gameplay/SimulationBridge smoke also passed, but the later packaged Windows sidecar bundle failed because `simulation_host.py` was not copied. The Windows staging workflow now copies it; rerun pending.

Android plugin v2 build: Godot 4.8 Kotlin singleton + JNI CPython 3.13.18 scaffold is in `android/godot-plugin`; Gradle workflow now stages the runtime and exact kernel source, compiles `liblifesim_android.so`, assembles the AAR and checks required contents. Plugin AAR build pending; no Android APK handshake yet.

Latest completed game gate: Godot workflow #48 passed all three jobs on exact SHA `02e9059ea67dfd4a096a608bb89475ecfdb7a8d5`: Linux headless gameplay/two-slot save acceptance, Windows packaged CPython 3.14.11 sidecar lifecycle, and Android arm64 offline APK export. Fast targeted #109 passed on exact SHA `8aa2d7bee59fe743d69d1bb74cc67d754e3b29a5`.

Android plugin AAR #5: CPython 3.13.18 arm64 build and runtime/kernel source staging passed; Gradle Kotlin compilation failed because `getActivity()` is nullable. Safe-call/AssetManager availability fix committed. GDScript client/main now route Android through the plugin singleton with a versioned handshake and explicit offline fallback; rerun pending.

Godot workflow #49: Windows gameplay/packaged sidecar lifecycle and Android arm64 APK export passed. Linux headless job failed before smoke because `secrets.token_urlsafe(32)` occasionally begins with `-`, which argparse treats as an option instead of the `--token` value. Workflow now uses hex-only `secrets.token_hex(32)` and the unambiguous `--token=value` form for Linux and Windows; rerun pending.

Gameplay UI batch: added a responsive `NeedsStatus` HUD line for Luca, populated from the authoritative `read_person.needs` dictionary (stable sorted keys, bounded to four values) and an explicit offline fallback. Godot headless smoke now asserts the line is populated after kernel refresh; exact-SHA validation pending.

Needs HUD validation follow-up: Godot workflow #51 failed only at smoke-script parse because the new assertion referenced `hud` outside its function scope. Fixed by resolving `GameHUD` from `game_scene`; rerun pending. Windows and Android export jobs in that run were still in progress.

Android plugin AAR milestone: workflow #6 passed on SHA `cd480f8957314c052427eaf13104e28415a1f91d`. Downloaded AAR artifact `17801079771` (23,981,185 bytes), SHA-256 `2165a58e471dc50f541b9ccbb53e1ef20c625b1cb2c7f934cfa369804741f513`; independent `readelf`/ZIP inspection verified ELF64/AArch64 `libpython3.13.so` and `liblifesim_android.so`, JNI dependency on libpython, Android plugin v2 metadata, CPython stdlib, fcntl/_hashlib/_ssl/zlib, `simulation_host.py` and `lifesim` sources. This is AAR build/package proof only, not interpreter initialization.

Next integration gate: `project.godot` enables the Android export plugin; the Godot Android workflow waits for the CPython plugin AAR built from the exact same commit, downloads debug+release AARs and verifies both native libraries and Python assets are present in the exported APK. Then add emulator/device acceptance for plugin singleton handshake, clock, social command and SaveStore round-trip.

Latest complete desktop/gameplay gate: Godot workflow #52 passed all three jobs on exact SHA `c38f3094b33a8796b1d8e212525d2ebc70ef5888`. Linux headless smoke now asserts the authoritative NPC needs HUD and two-slot save/load; Windows packaged CPython/SimulationBridge lifecycle and Android offline APK export also passed. Fast targeted #113 and CodeQL #546 passed on the same SHA.

Android export integration now enabled in `project.godot`: the Godot Android export job waits for the Android CPython workflow on the exact same commit, downloads debug+release plugin AARs, and checks the signed APK contains `libpython3.13.so`, `liblifesim_android.so`, stdlib and shared kernel source. The Android runtime workflow is also configured to build both variants and stamp app-private asset cache with the source SHA. This same-commit integrated APK gate is pending.

Android runtime workflow #9 succeeded on exact SHA `030c31c719cd5fce8cacd80a05439c387d245c38`. Artifact `17802971909` contains debug+release AARs (47,947,088 bytes total). Independently inspected the debug AAR: SHA-256 `96f83bd2aae805ad8eb809308ea6fcea67bb9b5faa8f4fa170ac11da813353d0`; release AAR SHA-256 `81c0cf5c81e053c824023b60c941929c2ac27f7a07887250a167175b1ac370ad`. Manifest registers Godot plugin v2 singleton; `classes.jar` contains Kotlin plugin classes; native libraries are ELF64/AArch64 (`libpython3.13.so`, `liblifesim_android.so` linked against libpython, SQLite and OpenSSL); CPython stdlib/lib-dynload and exact shared dispatcher/kernel assets are embedded. This is AAR build/package evidence, not runtime execution.

Godot workflow #54 Android job on older source SHA `39742bfa...` failed before export because its wait loop selected a prior failed/cancelled Android runtime run and exited despite the selector being intended to wait for the successful exact-commit build. Fixed the wait loop to inspect only the newest workflow run for the exact `GITHUB_SHA`, and to fail only when that latest run completes unsuccessfully. Triggering a fresh integrated APK build now.

Godot workflow #55 on exact SHA `c42ea261d19b171a952ae75bedd62793ab04790c`: Linux headless gameplay and Windows packaged sidecar/export passed. Android AAR same-commit handoff, Godot export and APK signing/zipalign all ran, but the post-export assertions found no embedded CPython/JNI libraries or Python assets. Root cause confirmed from official Godot 4.8 docs: `EditorExportPlugin._get_android_libraries()` only works when Android preset `gradle_build/use_gradle_build=true`; the preset was false, so Godot used the prebuilt APK template and omitted the AAR. Enabled Gradle export, explicitly set min SDK 24 to match the AAR, and extended `install_android_templates.py` to install/validate the required `android_source.zip` in addition to debug/release APK templates. Exact-SHA retry pending.

Godot workflow #56 on exact SHA `9cd0637133a25d65dac969a0a8df2edaaf7b8415`: Linux headless gameplay and Windows packaged sidecar/export passed. Same-commit debug/release AAR handoff passed and the installer successfully installed `android_source.zip`; Gradle export then failed at `:checkStandardDebugAarMetadata` because Jetifier could not transform `LifeSimulationAndroidKernel-debug.aar` (`IllegalArgumentException: malformed input off 14, length 1`). Godot 4.8's Android template enables Jetifier by default. This AAR contains only Android platform/Godot API references and no legacy Support libraries, so the installer now adds the targeted `android.jetifier.ignorelist=LifeSimulationAndroidKernel` rule while retaining Jetifier for other dependencies. Retry pending.

Regression follow-up: fast targeted validation #125 on commit `fb266b0` confirmed snapshot freshness and the Linux installer test group, but repository integrity rejected the new unnumbered checklist link in root README and Windows rejected replacing `android_source.zip` while the source ZIP handle was open. Removed the root README link (the detailed checklist remains linked from `production/godot/README.md`) and refactored the installer to read entries, close the source ZIP, then replace the archive. Re-run both platforms and the exact-SHA Android Gradle export.
