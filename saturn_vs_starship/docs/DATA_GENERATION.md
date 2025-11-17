# Data Generation Documentation

## Overview

This document describes how the Saturn V and Starship contractor datasets were generated from raw sources into geocoded CSV files suitable for visualization.

## Data Sources

### Saturn V (272 contractors)
- **Source**: NASA SP-4206 *Stages to Saturn*, Appendix E
- **URL**: https://history.nasa.gov/SP-4206/app-e.html
- **Format**: Raw text tables with columns: Subcontractor | Location | Product
- **Coverage**: Major subcontractors for 5 prime contractors (Boeing, Douglas, IBM, North American Space Division, North American Rocketdyne)

### Starship (7 facilities)
- **Sources**: SpaceX official site, NASA facility reports, news articles
- **Format**: Manually curated CSV with source URLs
- **Coverage**: Publicly identifiable SpaceX facilities and external contractors

## Pipeline: Raw Data → Geocoded CSV

### Step 1: Parse Raw Text (`parse_saturn_data.py`)

**Input**: `data/raw/appendix_e_raw.txt`  
**Output**: `data/raw/saturn_v_raw.csv`  
**Module**: `src/parser.py` → `AppendixEParser`

**Process**:
1. Read raw NASA text file line-by-line
2. Detect prime contractor section headers (e.g., "Boeing Major Subcontractors")
3. Split data lines into columns using tabs or multiple spaces
4. Parse location strings (e.g., "Jackson, Mich." → city="Jackson", state="MI")
5. Handle multi-line entries and continuation lines
6. Normalize state abbreviations using `STATE_ABBREVIATIONS` mapping
7. Create `ContractorRecord` objects with unified schema
8. Export to CSV with columns: organization, city, state, program, parent_org, org_type, contribution, source

**Key Challenges**:
- Inconsistent formatting in original NASA text
- Multi-location entries (e.g., "Bedford, Ohio Philadelphia, Pa.")
- State abbreviation variants ("Calif." vs "CA")
- Continuation lines for long product descriptions

**Result**: 272 structured Saturn V contractor records

### Step 2: Geocode Locations (`geocode_all.py`)

**Input**: `data/raw/saturn_v_raw.csv`, `data/raw/starship_sites.csv`  
**Output**: `data/processed/saturn_v_geocoded.csv`, `data/processed/starship_geocoded.csv`  
**Module**: `src/geocoder.py` → `NominatimGeocoder`

**Process**:
1. Load records from CSV
2. For each unique (city, state) pair:
   - Check cache first (`data/.geocoding_cache.json`)
   - If not cached, query Nominatim API: `"City, ST, USA"`
   - Rate limit: 1 request/second (Nominatim policy compliance)
   - Parse response for latitude/longitude
   - Cache result (success or failure)
3. Update records with lat/lon coordinates
4. Export to processed CSV with populated lat/lon columns

**Geocoding Service**: Nominatim (OpenStreetMap)  
**Rate Limiting**: 1 req/sec enforced with `time.sleep()`  
**Caching**: JSON file persists results to avoid redundant API calls  
**Success Rate**: ~100% for US cities in dataset

**Result**: 
- 268 Saturn V records with valid coordinates (4 failed geocoding)
- 7 Starship records with valid coordinates

## Data Schema

All records follow a unified schema for easy comparison:

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `organization` | string | Company or facility name | "Aeroquip Corp." |
| `city` | string | City name | "Jackson" |
| `state` | string | 2-letter state code | "MI" |
| `program` | string | "Saturn V" or "Starship" | "Saturn V" |
| `parent_org` | string | Prime contractor or "SpaceX" | "Boeing" |
| `org_type` | string | Organization type | "Subcontractor" |
| `contribution` | string | What was built/provided | "Couplings, pneumatic hoses" |
| `lat` | float | Latitude | 42.2416 |
| `lon` | float | Longitude | -84.4256 |
| `source` | string | Documentation URL | "https://history.nasa.gov/..." |

## State Normalization

The parser converts various state formats to 2-letter codes:

```python
"Calif." → "CA"
"Mich." → "MI"
"N. Y." → "NY"
"L. I., N. Y." → "NY"
# ... 50+ mappings
```

Mapping defined in `src/models.py` → `STATE_ABBREVIATIONS`

## Cache Format

Geocoding cache (`data/.geocoding_cache.json`):

```json
{
  "Jackson, MI": {"lat": 42.2416466, "lon": -84.425589},
  "Dallas, TX": {"lat": 32.7762719, "lon": -96.7968559},
  "Failed City, ZZ": null
}
```

**Benefits**:
- Instant re-runs without API calls
- Persists across sessions
- Failed geocodes cached to avoid retrying

## Quality Metrics

### Saturn V Dataset
- **Total contractors**: 272 parsed
- **Successfully geocoded**: 268 (98.5%)
- **Failed geocoding**: 4 (missing/invalid locations)
- **Unique states**: 26
- **Unique cities**: 131
- **Prime contractors**: 5

### Starship Dataset
- **Total facilities**: 7 manually curated
- **Successfully geocoded**: 7 (100%)
- **Unique states**: 3
- **Unique cities**: 5
- **Parent orgs**: 2 (SpaceX, External)

## Reproducibility

To regenerate the entire dataset from scratch:

```bash
# 1. Parse raw NASA text
uv run python scripts/parse_saturn_data.py

# 2. Geocode all locations (~5-7 minutes)
rm data/.geocoding_cache.json  # Optional: clear cache
uv run python scripts/geocode_all.py
```

Output files will be identical (except geocoding may have slight coordinate variations due to OSM database updates).

## Data Validation

Each `ContractorRecord` is validated on creation:
- `program` must be "Saturn V" or "Starship"
- `state` must be exactly 2 characters
- `lat`/`lon` must be valid floats or None

Invalid records are skipped during parsing with a warning.

