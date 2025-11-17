# Saturn V vs Starship: Contractor Network Visualization

An interactive visualization comparing the distributed contractor network of NASA's Saturn V program (1960s) with the centralized production model of SpaceX's Starship program (2020s).

[![View Visualizations](https://img.shields.io/badge/View-Interactive_Maps-blue?style=for-the-badge)](output/index.html)

## Overview

This project demonstrates a fundamental shift in aerospace manufacturing:

| Program | Organizations | States | Model |
|---------|--------------|--------|-------|
| **Saturn V** (1960s) | 268 contractors | 26 states | Distributed network |
| **Starship** (2020s) | 7 facilities | 3 states | Vertical integration |

**Key Insight**: Saturn V spread work across the entire US industrial base for political support; Starship centralizes production for engineering efficiency and rapid iteration.

## 🚀 Quick Start

**View the visualizations now** (already generated):

```bash
open output/index.html
```

Or view the [Quick Start Guide](docs/QUICKSTART.md) for full instructions.

## Features

- 🗺️ **Interactive Maps**: Hover over each contractor/facility to see details and source links
- 📊 **Statistical Analysis**: Compare total organizations, geographic spread, and centralization metrics
- 💾 **Geocoding Cache**: Efficient data processing with cached location lookups
- 🔧 **Extensible Design**: Object-oriented architecture for easy expansion

## Project Structure

```
saturn_vs_starship/
├── data/
│   ├── raw/                          # Input data files
│   │   ├── appendix_e_raw.txt        # NASA Appendix E text (user provides)
│   │   └── starship_sites.csv        # Starter Starship facility data
│   ├── processed/                    # Geocoded output data
│   │   ├── saturn_v_geocoded.csv
│   │   └── starship_geocoded.csv
│   └── .geocoding_cache.json         # Geocoding cache
├── src/                              # Core library modules
│   ├── models.py                     # Data models
│   ├── parser.py                     # Appendix E parser
│   ├── geocoder.py                   # Nominatim geocoding service
│   ├── visualizer.py                 # Plotly map generator
│   └── analyzer.py                   # Statistical comparison
├── scripts/                          # Pipeline scripts
│   ├── parse_saturn_data.py          # Parse raw Appendix E
│   ├── geocode_all.py                # Geocode all records
│   └── generate_visualizations.py    # Generate maps & statistics
└── output/                           # Generated HTML visualizations
    ├── saturn_v_map.html
    ├── starship_map.html
    └── statistics.html
```

## Installation & Usage

See the [Quick Start Guide](docs/QUICKSTART.md) for viewing the visualizations.

For full installation and development setup, see the [Technical Documentation](docs/).

## Documentation

- **[Quick Start Guide](docs/QUICKSTART.md)** - View maps and regenerate visualizations
- **[Data Generation](docs/DATA_GENERATION.md)** - How contractor data is parsed and geocoded
- **[Visualization](docs/VISUALIZATION.md)** - How interactive maps are generated
- **[Project Summary](docs/PROJECT_SUMMARY.md)** - Implementation details and architecture

## Data Sources

**Saturn V** ([NASA SP-4206 Appendix E](https://history.nasa.gov/SP-4206/app-e.html))  
268 major subcontractors across 5 prime contractors

**Starship** (SpaceX public information, NASA reports, news)  
7 known major facilities (supply chain largely internal/opaque)

## Key Insights

The visualization reveals:

1. **Geographic Distribution**: Saturn V contractors spanned 20+ states; Starship facilities concentrate in 3-4 states (CA, TX, FL)

2. **Industrial Specialization**: Saturn V leveraged specialized firms (e.g., Eagle-Picher for batteries, Thiokol for retrorockets); Starship brings most capabilities in-house

3. **Political Economy**: Saturn V's distributed network reflected NASA's need to build political support across constituencies; SpaceX optimizes for engineering efficiency

4. **Supply Chain Model**: Saturn V = hub-and-spoke with prime integrators; Starship = vertical integration with minimal external dependencies

## License

This project is provided for educational and research purposes.

**Data Sources**:
- Saturn V data: Public domain (NASA)
- Starship data: Compiled from public sources

## Contributing

Contributions welcome! Please:

1. Add source URLs for any new contractor/facility data
2. Follow the existing code style
3. Update tests if adding new features

## Acknowledgments

- NASA History Office for publishing *Stages to Saturn*
- OpenStreetMap/Nominatim for geocoding services
- Plotly team for interactive visualization library

---

**Questions?** Open an issue or submit a pull request!

