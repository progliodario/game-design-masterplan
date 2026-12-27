# Masterplan — Italiano

**Stato:** visione e baseline Q01–Q40 accettate; le implementazioni sono tracciate separatamente da requisiti e prove.  
**Ultimo aggiornamento:** 19 dicembre 2026.  
**Titolo:** provvisorio, non deciso.

## 1. Visione del gioco

Realizzare un enorme simulatore di vita open world, ambientato nell'epoca attuale e in un mondo moderno ispirato alla Terra. Il giocatore deve poter costruire una vita propria, scegliere liberamente obiettivi e priorità, cambiare continuamente direzione e interagire con un ambiente credibile che continua a evolversi anche senza la sua presenza.

Il riferimento generale è la libertà di un sandbox open world come GTA, ma l'obiettivo è spostare il centro dell'esperienza dalla trama criminale o da una missione principale alla simulazione di una vita: abitare, lavorare, studiare, viaggiare, costruire relazioni, creare una famiglia, guadagnare, spendere, possedere beni, esplorare, intraprendere attività lecite o illecite e affrontare le conseguenze delle proprie azioni.

Non esiste un obiettivo universale imposto dal gioco. Il giocatore decide cosa significhi per lui avere successo, divertirsi, vivere bene o semplicemente passare il tempo.

## 2. Principi di design

1. **Libertà d'azione:** ogni sistema deve offrire più possibilità reali, non soltanto un elenco di risposte predefinite.
2. **Causalità:** le conseguenze devono derivare da cause comprensibili, anche quando il giocatore non conosce tutte le informazioni.
3. **Mondo persistente:** tempo, attività, luoghi, economia, istituzioni e abitanti non devono esistere soltanto quando il giocatore li guarda.
4. **NPC autonomi:** ogni abitante rilevante possiede identità, bisogni, obiettivi, relazioni, routine, risorse, ricordi e reazioni.
5. **Conseguenze senza prediche:** niente punteggio morale universale o giudizi didascalici. Il mondo reagisce con conseguenze fisiche, sociali, economiche e legali coerenti.
6. **Realismo funzionale:** i dettagli servono a rendere la simulazione credibile e interessante, non a rendere ogni attività lenta o noiosa.
7. **Qualità scalabile:** alta fedeltà su PC, livelli grafici e di simulazione adattabili ad Android.
8. **Sistema estendibile:** nuove professioni, attività, regioni, comportamenti e interazioni devono poter essere aggiunti senza riscrivere il nucleo del gioco.

## 3. Che cosa significa “possibilità quasi infinite”

Non promettiamo un numero letteralmente infinito di azioni. Un software finito ha regole, contenuti e risorse finite. L'obiettivo concreto è ottenere un grande spazio di possibilità combinando:
- sistemi indipendenti ma interconnessi;
- interazioni contestuali con oggetti, luoghi e persone;
- obiettivi creati dal giocatore;
- NPC con iniziativa e memoria;
- conseguenze persistenti e concatenate;
- strumenti di personalizzazione e, se sostenibile, supporto alle mod;
- contenuti modulari e generazione procedurale controllata.

Il giocatore deve poter provare azioni non previste come missioni specifiche; il motore valuta se siano fisicamente, socialmente e tecnicamente possibili e produce una risposta coerente.

## 4. Ambientazione e mondo

### 4.1 Epoca e identità
- Epoca contemporanea.
- Ambientazione moderna.
- Tono visivo e comportamentale realistico.
- Mondo ispirato alla Terra, con varietà di città, periferie, paesi, campagne, coste, montagne, aree industriali e ambienti naturali.
- Il nome, la geografia precisa e l'eventuale uso di città reali restano da decidere.

### 4.2 Scala e continuità
Il mondo finale dovrà essere molto grande, continuo dal punto di vista dell'esperienza e liberamente esplorabile. La continuità non significa tenere ogni edificio, persona e simulazione sempre caricati in memoria: si useranno streaming, salvataggio dello stato e livelli di dettaglio.

La produzione partirà da una regione densa e completa, espandibile in altre regioni. Il progetto finale può includere molte aree diverse, ma non si costruirà un intero pianeta dettagliato prima di aver validato i sistemi fondamentali.

### 4.3 Interni e accessibilità
- Gli edifici importanti devono avere interni esplorabili.
- Gli spazi pubblici sono accessibili secondo gli orari e le regole del luogo.
- Le abitazioni e gli spazi privati possono essere accessibili se il giocatore ottiene il permesso o riesce a entrarvi in modo illecito.
- Accesso, proprietà, serrature, allarmi, testimoni, prove, responsabilità e reazioni devono essere sistemi di gioco coerenti.
- La possibilità di tentare un'azione non garantisce il successo.

### 4.4 Ambiente
- Ciclo giorno/notte.
- Meteo dinamico con condizioni ispirate alla Terra.
- Pioggia, neve, vento, nebbia, temporali e variazioni locali.
- Stagioni e fenomeni estremi sono proposti, ma la loro profondità e frequenza sono ancora da definire.
- L'ambiente deve incidere su visibilità, comfort, mobilità, attività e comportamento degli abitanti.

## 5. Personaggio e libertà di vita

Il protagonista sarà completamente personalizzabile, nei limiti tecnici definiti in produzione. La personalizzazione dovrà includere almeno aspetto, corporatura, volto, capelli, voce, abbigliamento e altri dettagli estetici. Le dimensioni esatte del creatore di personaggi restano aperte.

La vita del protagonista non sarà una classe o una carriera prestabilita. Professione, istruzione, relazioni, abitazione, famiglia, reputazione, attività quotidiane, patrimonio e obiettivi dipenderanno dalle scelte del giocatore.

La progressione sarà sistemica: capacità e opportunità derivano da pratica, istruzione, esperienza, risorse, relazioni e condizioni del personaggio, non solo da punti esperienza astratti.

## 6. NPC e società

Gli NPC non devono apparire come comparse ferme in attesa del giocatore. Devono avere:
- identità e caratteristiche individuali;
- bisogni e priorità;
- occupazione, orari e impegni;
- abitazione e luoghi frequentati;
- relazioni, conoscenze e legami familiari;
- memoria selettiva degli eventi;
- risorse, reddito e spese coerenti con il livello di simulazione;
- reazioni a eventi, ambiente, reputazione e azioni del giocatore;
- obiettivi a breve e lungo termine.

Il mondo deve continuare a funzionare anche a distanza. Per farlo senza consumare risorse in modo insostenibile, la simulazione userà più livelli:
- **vicino:** personaggi completi, animazioni, percezione e interazione dettagliate;
- **zona:** routine e decisioni semplificate ma coerenti;
- **lontano:** aggiornamenti a intervalli, agenda e modelli statistici;
- **fuori regione:** eventi e cambiamenti aggregati, con stato persistente.

Quando un NPC torna vicino al giocatore, il suo stato viene ricostruito senza perdere la continuità narrativa e causale.

## 7. Sistemi di vita da realizzare

Il progetto mira a una simulazione ampia e modulare. I sistemi candidati comprendono:
- bisogni, sonno, fame, sete, igiene e comfort;
- salute, infortuni, cure e recupero;
- abilità, apprendimento, istruzione e qualifiche;
- lavoro, attività autonome, carriera e disoccupazione;
- denaro, conti, pagamenti, debiti, prezzi, risparmi e patrimonio;
- acquisto, affitto, proprietà, gestione e personalizzazione di immobili;
- relazioni, amicizie, conflitti, appuntamenti, convivenza, matrimonio e famiglia;
- comunicazione, telefono, internet, media e servizi;
- mobilità a piedi, mezzi privati e trasporto pubblico;
- proprietà, regole di accesso, reputazione, responsabilità e giustizia;
- economia locale, imprese, servizi e istituzioni;
- attività ricreative, sport, hobby, cultura e turismo;
- meteo, ambiente, animali e cicli naturali.

Questa è una mappa di sistemi, non la promessa che ogni funzione sarà presente al primo rilascio. Ogni sistema sarà specificato, prototipato, testato e aggiunto in modo incrementale.

## 8. Libertà, legge e conseguenze

Il gioco non deve bloccare arbitrariamente una scelta soltanto perché è socialmente controversa o illegale. Il mondo deve distinguere tra possibilità fisica, permesso, rischio, norma sociale e legge.

Esempio: entrare in una proprietà privata può essere lecito, vietato o ottenibile con un permesso. Un ingresso illecito può generare allarme, testimoni, prove, denuncia, indagine, perdita di fiducia o conseguenze giudiziarie. Il sistema non deve giudicare il giocatore: deve simulare il mondo.

Non si userà una barra “buono/cattivo” come sostituto della simulazione. La reputazione sarà contestuale: individui, gruppi e istituzioni possono avere informazioni e giudizi diversi.

## 9. Contenuti adulti e sensualità

Il tono previsto è adulto. La sensualità e le relazioni intime avranno una presenza significativa, maggiore rispetto a una simulazione neutra della vita quotidiana, secondo dettagli ancora da definire.

La rappresentazione dovrà essere coerente con personaggi adulti, consenso, privacy, conseguenze relazionali e regole del mondo. La simulazione non userà prediche morali; allo stesso tempo, i contenuti sessuali saranno limitati a personaggi adulti e a interazioni consensuali. Eventuali reati sessuali potranno essere trattati solo con rispetto, come eventi non erotizzati e con conseguenze, senza rappresentazioni sessuali esplicite. Il livello di nudità e il grado di esplicitazione delle scene intime restano aperti.

## 10. Presentazione, controlli e audio

- Preferenza per 3D realistico ad alta definizione.
- Selezione tra più visuali e possibilità di cambiare visuale durante il gioco.
- Animazioni numerose e contestuali per le azioni.
- Ambienti, oggetti, abiti, veicoli e personaggi molto dettagliati.
- Effetti sonori realistici e audio ambientale immersivo.
- Controlli adatti a Windows e Android.
- Supporto per più metodi di input da valutare: touch, mouse/tastiera e controller.

La qualità grafica dovrà essere adattiva. Non si può garantire 1080p e 60 fps su ogni dispositivo Android senza conoscere il dispositivo di riferimento. Il requisito diventa: obiettivo 1080p/60 fps su hardware di riferimento definito, con profili inferiori per dispositivi meno potenti.

## 11. Piattaforme, modalità e costi

- Prima priorità: Windows e Android.
- Giocatore singolo iniziale.
- Possibilità futura di multiplayer, da non implementare nella prima fase.
- Architettura interna che non renda impossibile una futura rete, senza pagare oggi il costo di un multiplayer.
- Obiettivo di spesa: zero euro.
- Preferire strumenti gratuiti, asset originali o con licenze compatibili, servizi locali/offline e niente abbonamenti obbligatori.
- Nessun acquisto o servizio a pagamento senza consenso esplicito.

Zero euro di spesa non significa zero risorse: servono hardware già disponibile, tempo di sviluppo, spazio di archiviazione e test su dispositivi reali. Il progetto non deve nascondere questi vincoli.

## 12. Salvataggi e continuità

- Salvataggi automatici periodici.
- Più slot di salvataggio manuale.
- Salvataggio robusto dello stato del mondo, del protagonista, degli NPC importanti e dei sistemi economici.
- Backup e versionamento del formato dei salvataggi.
- Interruzioni, crash e aggiornamenti non devono corrompere il file principale.
- Frequenza degli autosave e gestione di permadeath, copie e rollback da definire.

## 13. Tecnologia: proposta iniziale

**Godot 4.8-stable Standard/GDScript** è stato selezionato provvisoriamente con DEC-047 per avviare la produzione Windows/Android. Unreal Engine 5.9 resta alternativa di confronto. La selezione non è qualifica prestazionale finale: benchmark comparativi, device e sostenibilità del grande mondo restano da misurare. Vedere `PROJECT_COMPASS.md` e `ROADMAP_TO_COMPLETION.md`.

La simulazione sarà separata dal rendering. Gli NPC lontani non verranno simulati tutti con animazioni e AI ad alta fedeltà; useranno modelli di stato a basso costo. I sistemi saranno data-driven e modulari, con strumenti di profiling e test automatici.

La proposta è documentata in [Technical Architecture](07_TECHNICAL_ARCHITECTURE.md).

## 14. Roadmap di sviluppo

La roadmap canonica e ordinata è [ROADMAP_TO_COMPLETION.md](../ROADMAP_TO_COMPLETION.md). La progressione è outcome-first:

1. Rendere il loop player già avviato realmente giocabile: scelte sociali/relazioni, inventario/storage completo, giornata coerente e onboarding.
2. Qualificare persistenza, recovery, migrazioni e idempotenza prima di scalare.
3. Chiudere la vertical slice in un quartiere denso come prova end-to-end intermedia.
4. Espandere la stessa esperienza a una regione con più quartieri collegati, core urbano, aree residenziali/periferiche e zona naturale/rurale.
5. Approfondire i percorsi di vita (carriere selezionate, studio, relazioni/famiglia/cura, abitazione/economia, mobilità e conseguenze).
6. Alpha/content lock, beta, acceptance Windows/Android e release 1.0 regionale.

La vertical slice non è il gioco finale. La 1.0 non deve ridursi a un solo quartiere e non promette superfici, popolazioni o cataloghi numerici senza profiling. Q01–Q40 restano baseline: ogni esclusione deve essere tracciata come DEFERRED/REJECTED con motivazione. Il criterio di avanzamento è sempre un outcome percepibile e verificabile, non il numero di sistemi o documenti aggiunti.
## 15. Criteri di qualità

“Perfetto” viene trattato come obiettivo di qualità, non come garanzia impossibile. Il gioco dovrà essere verificato per:
- stabilità e assenza di perdita dei salvataggi;
- coerenza causale della simulazione;
- comportamento autonomo degli NPC;
- libertà d'azione e risposte coerenti;
- prestazioni su dispositivi di riferimento;
- qualità delle animazioni e dell'audio;
- accessibilità e controlli;
- documentazione italiana e inglese;
- regressioni dopo ogni aggiornamento.

## 16. Decisioni ancora necessarie

Queste sono **questioni misurabili da risolvere con prototipi, dati o profiling**, non approvazioni da richiedere al proprietario per decisioni interne coperte da DEC-038:

- Hardware minimo/raccomandato Windows e device/GPU Android: definire con test e disponibilità di device reali.
- Dimensioni esatte della regione, densità di edifici, popolazione e NPC per LOD: derivare da tempi di viaggio, streaming, frame-time e memoria.
- Rapporto di accelerazione del tempo e ritmo dei bisogni: misurare la qualità del loop e l'assenza di grind punitivo.
- Frequenza/retention autosave, numero di slot, costi e politica di recovery: chiudere dopo fault injection e test lifecycle.
- Budget frame-time p50/p95/p99, memoria, storage, termiche e batteria: definire per profilo hardware identificato, non in astratto.
- Ampiezza effettiva del creator, profondità delle carriere, istituzioni e contenuti 1.0: scegliere sulla base dei percorsi di vita che risultano completi e dei requisiti Q01–Q40; dichiarare DEFERRED/REJECTED ogni esclusione.
- Specifica artistica, animazioni, audio, accessibilità, localizzazione e livello dei contenuti adulti: concretizzare attraverso vertical slice e content lock, mantenendo adultità e consenso esplicito, specifico, attuale e revocabile.

Il delegato decide autonomamente i parametri interni quando le prove sono sufficienti; registra ipotesi e incertezze e non inventa risultati. Hardware o risorse esterne mancanti lasciano OPEN solo la relativa acceptance fisica, non bloccano lavoro indipendente.
## 17. Precisazioni approvate dal proprietario — questionario Q01–Q40

Il proprietario ha accettato tutte le proposte del questionario Q01–Q40, con le precisazioni aggiuntive seguenti. Le proposte accettate diventano la baseline di design; i parametri quantitativi che richiedono prototipi o hardware restano misurabili e non si inventano.

### Relazioni: ampiezza estesa (Q15)
Il sistema relazionale deve andare oltre le categorie più ovvie. Deve poter rappresentare conoscenze, amicizie, amicizie profonde, rapporti occasionali, relazioni romantiche, relazioni non esclusive o consensualmente aperte, legami platonici, professionali, familiari, di vicinato, collaborazione, rivalità, mentorship, assistenza e legami online. Le relazioni possono essere asimmetriche, cambiare nel tempo, sovrapporsi e avere confini e aspettative differenti. Nessun singolo modello relazionale è imposto come norma universale. Le interazioni intime richiedono personaggi adulti e consenso.

### Famiglie: pluralità completa e non giudicante (Q16)
Il sistema familiare deve supportare una pluralità di strutture, senza presentare la famiglia tradizionale come superiore o le altre come inferiori, e senza moralismi. Esempi di strutture da poter rappresentare: persona sola, coppia, genitore single, famiglie ricomposte, famiglie estese e multigenerazionali, famiglie adottive, famiglie con più figure genitoriali, famiglie scelte e reti di cura. Anche la scelta di non avere figli o di non formare una famiglia deve essere una possibilità completa, non una penalità. Nascita, crescita, parentela, affidamento, adozione, convivenza, separazioni, successioni e cura sono sistemi da sviluppare in modo coerente e progressivo.

### Professioni: catalogo estremamente ampio (Q18)
Non fissare un piccolo catalogo di professioni. L'obiettivo è un repertorio molto più ampio di quello che verrebbe spontaneamente in mente durante una prima progettazione: centinaia di ruoli e specializzazioni nel lungo periodo, organizzati per settori, qualifiche, percorsi e livelli di simulazione. Aree candidate: agricoltura, allevamento, pesca, silvicoltura, estrazione, manifattura, artigianato, edilizia, manutenzione, energia, acqua, rifiuti, trasporti, logistica, commercio, ristorazione, ospitalità, turismo, sanità, assistenza, ricerca, scienza, istruzione, cultura, arte, spettacolo, sport, media, informatica, telecomunicazioni, finanza, amministrazione, diritto, sicurezza, protezione civile, servizi pubblici, servizi domestici, consulenza, imprenditoria e lavoro autonomo. Ogni settore deve poter contenere specializzazioni, progressioni, lavoro dipendente, autonomo, occasionale e gestione d'impresa. Alcune professioni saranno simulate in profondità e altre con modelli più astratti, ma il catalogo dovrà essere estendibile e non limitato da una lista chiusa.

### Sensualità, privacy e spazi pubblici (Q29)
La privacy non deve essere una regola morale imposta a ogni manifestazione di sensualità o affetto. Il gioco può rappresentare manifestazioni consensuali tra adulti sia in spazi privati sia in spazi pubblici, quando il contesto e le regole del mondo lo consentono. Reazioni sociali, norme locali, regole dei luoghi e conseguenze legali devono essere simulate in modo contestuale e non moralistico; non deve esistere una censura narrativa automatica che obblighi ogni manifestazione a essere privata. Il consenso e la maggiore età restano condizioni fondamentali per i contenuti sessuali.

### Dispositivo Android di riferimento (Q34)
Il dispositivo personale indicato per i test è **Xiaomi POCO F7**. Le specifiche ufficiali italiane/globali riportano Snapdragon 8s Gen 4, GPU Adreno 825, 12 GB LPDDR5X, archiviazione UFS 4.1 (tagli da 256 o 512 GB), display 2772×1280 fino a 120 Hz. Questo diventa il primo dispositivo Android di riferimento per profiling, test termici, input touch, memoria, risoluzione e frame pacing. Non costituisce una garanzia automatica di 1080p/60 fps: il risultato va misurato con una scena di benchmark ripetibile e sessioni prolungate. Il modello di storage effettivo del dispositivo del proprietario resta da confermare se necessario.

### Tutte le altre proposte
Le proposte Q01–Q14, Q17, Q19–Q28 e Q30–Q33, Q35–Q40 sono accettate come baseline. Per Q33 resta da fornire la configurazione del PC Windows di riferimento. Per Q34 il POCO F7 è il riferimento Android. I parametri quantitativi (dimensione del mondo, numero di NPC, accelerazione del tempo, numero di slot, budget di memoria e frame-time) saranno definiti attraverso prototipi e misurazioni, non con numeri arbitrari.
