# Documentation Index

Complete documentation for the Saturn V vs Starship contractor visualization project.

## Quick Start

### [Quick Start Guide](QUICKSTART.md) ⚡
**Start here!** View the visualizations and regenerate maps.

## Technical Documentation

### [Data Generation](DATA_GENERATION.md) 📊
How raw contractor data is parsed, cleaned, and geocoded:
- NASA Appendix E parsing
- Nominatim geocoding pipeline
- Data schema and validation
- Cache mechanism

### [Visualization](VISUALIZATION.md) 🗺️
How interactive maps and statistics are generated:
- Plotly map creation
- **Proportional bubble sizing algorithm**
- Hover tooltip configuration
- HTML export process

### [Project Summary](PROJECT_SUMMARY.md) 📋
Implementation overview and technical stack:
- Complete module inventory
- Test results and validation
- File structure
- Next steps for extension

## Quick Reference

### Data Pipeline
```
Raw NASA text → Parse → CSV → Geocode → Geocoded CSV
```

### Visualization Pipeline
```
Geocoded CSV → Load → Calculate sizes → Create map → Export HTML
```

### Key Algorithms

**Proportional Bubble Sizing**:
```python
size = min_size + (max_size - min_size) * (count - 1) / (max_count - 1)
```

**City Contractor Count**:
```python
df['city_count'] = df.groupby('city_state')['organization'].transform('count')
```

**State Normalization**:
```python
"Calif." → "CA", "N. Y." → "NY"  # 50+ mappings
```

## See Also

- [README.md](../README.md) - User guide and installation
- [QUICKSTART.md](../QUICKSTART.md) - Step-by-step usage
- [PROJECT_SUMMARY.md](../PROJECT_SUMMARY.md) - Implementation overview

