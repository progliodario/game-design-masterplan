

## Arrival-aware NPC schedules / Orari NPC con arrivo e spostamento

Schedules may use `arrival_time`, `destination_id`, optional `travel_mode`, `activity` and optional `work_task_id`. The kernel computes a departure time from the current route's estimated duration. It records journey start, advances the journey one simulated minute at a time, and changes the NPC's location only on arrival. A work task linked to the schedule starts automatically on arrival only if it belongs to that NPC and is already accepted or preparing.

If the route does not exist, the departure window was missed, the NPC has no location, or the NPC is already occupied by a personal activity, another journey or an active vehicle, the schedule is recorded as missed with a reason such as `person_already_occupied`. Scheduled foot/bike/car journeys and scheduled public-transport journeys apply the same occupancy rule. Active journeys survive snapshot round-trips. The simulation clock advances only through the normal world tick; scheduled travel does not recursively advance time.

Limitations: route durations are fixed, no traffic/weather disruption or mid-journey rerouting is modeled, and arrival deadlines that require departure on the previous calendar day are not yet supported. Schema v4 persists active journeys and migrates schema v2/v3 snapshots.

## Italiano — Orari NPC con arrivo e spostamento

Gli orari possono specificare `arrival_time`, `destination_id`, `travel_mode` facoltativo, `activity` e `work_task_id` facoltativo. Il kernel calcola l'ora di partenza usando la durata stimata del percorso. Registra l'inizio del viaggio, lo avanza di un minuto simulato alla volta e aggiorna la posizione dell'NPC soltanto all'arrivo. Un incarico collegato all'orario parte automaticamente all'arrivo soltanto se appartiene a quell'NPC ed è già stato accettato o preparato.

Se il percorso non esiste, la finestra di partenza è stata persa, l'NPC non ha una posizione oppure un altro viaggio impedisce l'impegno, l'orario viene registrato come mancato con una motivazione. I viaggi in corso sopravvivono ai salvataggi JSON. Il tempo del mondo avanza soltanto tramite il normale aggiornamento temporale: gli spostamenti programmati non fanno avanzare ricorsivamente l'orologio.

Limiti: le durate dei percorsi sono fisse; traffico, interruzioni meteo, ricalcolo dinamico e deviazioni non sono ancora simulati. Non sono ancora supportati gli arrivi che richiedono di partire dal giorno precedente. Lo schema v4 salva i viaggi in corso e migra gli snapshot v2/v3.
