# Documentation Structure

## Root Documentation

**[README.md](../README.md)** - Main entry point
- Project overview and quick comparison table
- Quick start: `open output/index.html`
- Links to all documentation in `/docs`
- Key insights and acknowledgments

## `/docs` Folder - Complete Documentation

### User Documentation

**[QUICKSTART.md](../docs/QUICKSTART.md)** ⚡
- **Start here to view visualizations**
- Status: All data geocoded, maps generated
- Commands to regenerate if needed
- What each output file contains

### Technical Documentation

**[DATA_GENERATION.md](../docs/DATA_GENERATION.md)** 📊
- Raw data sources (NASA Appendix E, SpaceX public info)
- Parsing pipeline for Appendix E text
- Geocoding process with Nominatim
- Data schema and validation
- Cache mechanism
- Reproducibility instructions

**[VISUALIZATION.md](../docs/VISUALIZATION.md)** 🗺️
- Plotly map generation workflow
- **Bubble sizing proportionality algorithm** (critical!)
- Hover tooltip customization
- Performance metrics
- How to customize colors/sizes

**[PROJECT_SUMMARY.md](../docs/PROJECT_SUMMARY.md)** 📋
- Complete implementation overview
- All modules and their purposes
- Test results and validation
- File inventory (~2,200 lines of code)
- Technical stack (uv, Plotly, Pandas, Nominatim)

**[README.md](../docs/README.md)** 📑
- Index of all documentation
- Quick reference for data pipeline and algorithms

## Organization Benefits

✅ **Clean root** - README is now a concise entry point  
✅ **Consolidated docs** - All guides in one `/docs` folder  
✅ **Clear hierarchy** - Quick start → Technical details → Implementation  
✅ **Easy navigation** - Each doc links to related docs  
✅ **Up to date** - Reflects current state (all data geocoded, maps generated)

## Quick Navigation

Need to... | Go to...
-----------|----------
**View the maps** | `open output/index.html` or [QUICKSTART.md](../docs/QUICKSTART.md)
**Understand the data** | [DATA_GENERATION.md](../docs/DATA_GENERATION.md)
**Understand the plots** | [VISUALIZATION.md](../docs/VISUALIZATION.md)
**See implementation details** | [PROJECT_SUMMARY.md](../docs/PROJECT_SUMMARY.md)
**Start developing** | [README.md](../README.md) → Technical Documentation section

