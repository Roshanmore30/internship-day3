# Day 3 - External Data Connector

## Source
OpenStreetMap (OSM) - Overpass API
- Licence: ODbL, Attribution: © OpenStreetMap contributors
- No API key required

## What it does
Fetch real places by city + category:
- `fetch("Pune", "cafe", 3)` -> 3 Pune cafes
- `fetch("Goa", "hospital", 2)` -> 2 Goa hospitals

Each record has: `source_id` (OSM id), `lat`, `lon`, `tags`, `attribution`

## Fixtures (Permitted)
- `data/fixtures/pune_cafe.json` - Fixture A: 3 Pune records
- `data/fixtures/goa_hospital.json` - Fixture B: 2 Goa records
Used when live API gives 429 / timeout, so demo never uses fake data.

## Failure Handling
- 429 / 5xx -> wait 5 sec, 1 retry only, then use fixture
- Timeout (10 sec) -> use fixture, no crash
- No invented records

## Run
```powershell
python connectors/osm.py

# Day 3 - External Data Connector

## Source
OpenStreetMap (OSM) - Overpass API
- Licence: ODbL, Attribution: © OpenStreetMap contributors
- No API key required

## What it does
Fetch real places by city + category:
- `fetch("Pune", "cafe", 3)` -> 3 Pune cafes
- `fetch("Goa", "hospital", 2)` -> 2 Goa hospitals

Each record has: `source_id` (OSM id), `lat`, `lon`, `tags`, `attribution`

## Fixtures (Permitted)
- `data/fixtures/pune_cafe.json` - Fixture A: 3 Pune records
- `data/fixtures/goa_hospital.json` - Fixture B: 2 Goa records
Used when live API gives 429 / timeout, so demo never uses fake data.

## Failure Handling
- 429 / 5xx -> wait 5 sec, 1 retry only, then use fixture
- Timeout (10 sec) -> use fixture, no crash
- No invented records

## Run
```powershell
python connectors/osm.py



**2. Create `notes.md`**

```markdown
# Day 3 Notes - Evidence

## What I learned
- OSM Overpass API needs Overpass QL query, not REST
- 429 = Too Many Requests, server busy, must wait and retry once
- Live counts vary - today OSM gave 429, so fixture used

## Evidence - Real Run