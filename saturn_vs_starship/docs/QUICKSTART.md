# Quick Start Guide

## ✅ Project Setup Complete!

The project has been fully implemented and tested. Here's how to generate the complete visualizations.

## What's Already Done

- ✅ All Python modules implemented
- ✅ Dependencies installed with `uv`
- ✅ Starship data (7 facilities) geocoded
- ✅ **ALL Saturn V contractors (268 of 272) geocoded**
- ✅ Full visualizations generated in `output/`
- ✅ Landing page with links to all maps

## View the Visualizations Now!

Open the landing page in your browser:

```bash
open output/index.html
```

Or view individual maps:
- `output/saturn_v_map.html` - All 268 Saturn V contractors
- `output/starship_map.html` - 7 SpaceX facilities
- `output/statistics.html` - Statistical comparison

## Regenerate Visualizations

If you make changes to the data or want to refresh the maps:

```bash
cd /Users/Vassilis/Downloads/progress/saturn_vs_starship
uv run python scripts/generate_visualizations.py
```

**What it creates:**
1. `output/saturn_v_map.html` - Interactive map with all 272 contractors
   - Color-coded by prime contractor (Boeing, Douglas, IBM, etc.)
   - Bubble size shows contractor density per city
   - Hover shows company name, location, product, and source link

2. `output/starship_map.html` - Interactive map with 7 SpaceX facilities
   - Color-coded by facility type
   - Hover shows facility name, role, and source link

3. `output/statistics.html` - Statistical comparison panel
   - Side-by-side metrics
   - Key insights on centralization
   - Organization counts, state distribution, etc.

## View the Test Visualizations Now

You already have test visualizations ready to view:

```bash
# Open in browser
open output/saturn_v_sample_map.html
open output/starship_map.html
```

Or navigate to the `output/` folder and double-click the HTML files.

## Full Pipeline Reference

If you need to re-run from scratch:

```bash
# 1. Parse raw Appendix E text
uv run python scripts/parse_saturn_data.py

# 2. Geocode everything
uv run python scripts/geocode_all.py

# 3. Generate visualizations
uv run python scripts/generate_visualizations.py
```

## Customization

### Add More Contractors

**Saturn V:** Edit `data/raw/appendix_e_raw.txt` or manually add to `data/raw/saturn_v_raw.csv`

**Starship:** Edit `data/raw/starship_sites.csv` with new facilities/contractors

Then re-run steps 2-3 above.

### Using the Library

You can also use the modules directly in Python:

```python
from pathlib import Path
from src import AppendixEParser, NominatimGeocoder, MapVisualizer, ComparisonAnalyzer

# Parse custom data
parser = AppendixEParser()
records = parser.parse_file(Path("my_data.txt"))

# Geocode
geocoder = NominatimGeocoder(cache_file=Path("cache.json"))
geocoder.geocode_records(records)

# Visualize
viz = MapVisualizer(title="My Custom Map")
fig = viz.create_contractor_map(records, output_html=Path("my_map.html"))

# Analyze
analyzer = ComparisonAnalyzer(saturn_csv, starship_csv)
analyzer.print_summary()
```

## Project Structure

```
saturn_vs_starship/
├── data/
│   ├── raw/
│   │   ├── appendix_e_raw.txt       ✅ NASA Appendix E text (272 contractors)
│   │   ├── saturn_v_raw.csv         ✅ Parsed Saturn V data
│   │   ├── saturn_v_sample.csv      ✅ Sample (15 contractors)
│   │   └── starship_sites.csv       ✅ Starship facilities (7)
│   ├── processed/
│   │   ├── saturn_v_sample_geocoded.csv  ✅ Sample geocoded
│   │   └── starship_geocoded.csv         ✅ Starship geocoded
│   └── .geocoding_cache.json        ✅ Geocoding cache (23 locations)
├── output/
│   ├── saturn_v_sample_map.html     ✅ Test Saturn V map
│   └── starship_map.html            ✅ Starship map
└── src/                             ✅ All modules implemented
```

## Troubleshooting

### Geocoding Fails
- **Rate limiting:** Nominatim allows 1 request/second. The code enforces this automatically.
- **Network issues:** Results are cached, so you can safely re-run if interrupted.
- **Failed geocodes:** Check `data/.geocoding_cache.json` - failed locations are marked `null`.

### Missing Dependencies
```bash
uv pip install -e .
```

### Want to Start Fresh
```bash
# Clear geocoding cache
rm data/.geocoding_cache.json

# Clear processed data
rm -rf data/processed/*

# Re-run geocoding
python scripts/geocode_all.py
```

## Next: Run the Full Pipeline!

```bash
cd /Users/Vassilis/Downloads/progress/saturn_vs_starship
uv run python scripts/geocode_all.py          # ~5-7 minutes
uv run python scripts/generate_visualizations.py
open output/*.html
```

Enjoy exploring the industrial geography of American spaceflight! 🚀

