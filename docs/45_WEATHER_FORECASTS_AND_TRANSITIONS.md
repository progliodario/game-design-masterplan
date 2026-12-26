# Weather Forecasts and Scheduled Transitions / Previsioni meteo e transizioni programmate

## English

The world can now schedule a future weather state for a region. A forecast contains a region, a timezone-aware effective timestamp and the target WeatherState. Forecasts are ordered chronologically and applied by the ordinary world clock, one minute at a time. At the effective time, the weather state is replaced and a causal weather-change event is emitted.

The forecast queue is persisted in JSON snapshots. A world saved before a forecast becomes active will apply that forecast after loading and advancing to its effective time. Duplicate region/timestamp entries and past or timezone-naive timestamps are rejected.

This is a deterministic transition scheduler, not a meteorological forecasting engine. It does not derive weather from atmospheric physics, geography, season, pressure systems or real forecasts. Weather transitions are authored by simulation systems or scenario data.

Schema v6 stores the forecast queue and migrates older schema v2-v5 snapshots.

## Italiano

Il mondo può programmare in anticipo una nuova condizione meteo per una regione. Ogni previsione contiene la regione, un istante di attivazione con fuso orario e lo stato meteo da applicare. Le previsioni vengono ordinate cronologicamente e attivate dal normale orologio del mondo, un minuto simulato alla volta. All'istante previsto, lo stato meteo viene sostituito e viene registrato un evento causale.

La coda delle previsioni viene salvata negli snapshot JSON. Se il mondo viene salvato prima dell'attivazione, la previsione viene applicata dopo il caricamento, quando l'orologio raggiunge l'istante stabilito. Sono rifiutati gli eventi duplicati per la stessa regione e lo stesso istante, gli orari passati e quelli privi di fuso orario.

È un sistema deterministico di transizioni programmate, non un motore meteorologico. Non ricava il meteo dalla fisica atmosferica, dalla geografia, dalle stagioni, dalla pressione o da previsioni reali. Le transizioni vengono predisposte dai sistemi di simulazione o dai dati dello scenario.

Lo schema v6 salva la coda delle previsioni e migra i vecchi snapshot v2-v5.


Implementation note: the weather forecast queue is now persisted in schema v6 and is advanced by the simulation clock. The current automated suite verifies exact-time activation and snapshot restoration.


The sample district includes an authored demonstration forecast: clear conditions at world initialization transition to rain at the scheduled afternoon time. This demonstrates the system's lifecycle; it is not an autonomous climate simulation.
