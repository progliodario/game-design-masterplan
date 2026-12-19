# Weather and Route Conditions / Meteo e condizioni dei percorsi

## Scope
The reference kernel supports regional weather state with condition, temperature, precipitation intensity, wind speed and visibility. Route nodes belong to a region. The route planner applies a deterministic travel-time multiplier using weather at the edge's endpoint regions and the requested transport mode.

## Effects
- Rain, snow, storms and fog apply different base penalties.
- Precipitation intensity, wind, visibility and extreme temperatures add bounded penalties.
- Bicycle travel is more sensitive to rain, snow and wind than walking; cars are more sensitive to poor visibility.
- The planner uses weather-adjusted edge costs in shortest-time pathfinding, so a different route may become optimal.
- Weather state is included in JSON snapshots. Schema v5 migrates v2-v4 snapshots.

## Limits
Weather is currently supplied as regional state updates. There is no autonomous climate/front forecast generator, seasonal climate model, local microclimate, road flooding, ice accumulation, snow clearing, shelter exposure, or dynamic weather change during a single edge traversal. The multipliers are prototype tuning values, not validated real-world transport models.

## Italiano
Il kernel supporta condizioni meteo regionali: condizione, temperatura, intensità delle precipitazioni, vento e visibilità. Ogni nodo stradale appartiene a una regione. Il pianificatore applica un moltiplicatore deterministico ai tempi di percorrenza, considerando il meteo alle estremità del tratto e il mezzo utilizzato.

Pioggia, neve, temporali e nebbia hanno effetti differenti. Intensità delle precipitazioni, vento, visibilità e temperature estreme aggiungono penalità limitate. La bicicletta è più sensibile a pioggia, neve e vento rispetto agli spostamenti a piedi; l'auto risente maggiormente della scarsa visibilità. Il meteo modifica i costi usati dal percorso più veloce e può quindi cambiare il tragitto ottimale.

I dati meteo sono salvati negli snapshot JSON; lo schema v5 migra i salvataggi v2-v4.

Limiti: per ora il meteo viene impostato tramite aggiornamenti espliciti. Non esiste ancora un generatore autonomo di fronti o previsioni, né un modello climatico stagionale, microclimi, allagamenti, ghiaccio, sgombero neve, ripari o cambiamenti meteo durante un singolo tratto. I moltiplicatori sono valori provvisori del prototipo, non modelli di trasporto convalidati.
