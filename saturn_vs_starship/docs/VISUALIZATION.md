# Visualization Documentation

## Overview

This document explains how the interactive maps and statistics are generated from geocoded contractor data.

## Architecture

The visualization pipeline uses **Plotly** for interactive web-based maps with hover tooltips, zoom, and pan controls.

**Module**: `src/visualizer.py` → `MapVisualizer` class  
**Output**: Standalone HTML files with embedded JavaScript

## Map Generation Process

### Entry Point: `generate_visualizations.py`

**Workflow**:
1. Load geocoded CSV files into memory
2. Create Saturn V contractor map
3. Create Starship facility map
4. Generate statistical comparison HTML
5. Save all outputs to `output/` directory

### Saturn V Map (`saturn_v_map.html`)

**Function**: `MapVisualizer.create_contractor_map()`

**Input**: 268 geocoded Saturn V contractor records  
**Output**: Interactive US map with colored, sized bubbles

**Process**:

1. **Filter valid coordinates**
   ```python
   records_with_coords = [r for r in records if r.lat and r.lon]
   ```

2. **Calculate contractor density per city**
   ```python
   df['city_state'] = df['city'] + ", " + df['state']
   df['city_count'] = df.groupby('city_state')['organization'].transform('count')
   ```
   - Groups contractors by city+state
   - Each contractor gets its city's total count
   - Los Angeles has 32 contractors → each LA record gets `city_count=32`

3. **Calculate proportional marker sizes**
   ```python
   max_count = df['city_count'].max()  # 32 for Los Angeles
   min_size = 8   # pixels for cities with 1 contractor
   max_size = 30  # pixels for Los Angeles (32 contractors)
   
   # Linear scaling formula
   df['marker_size'] = df['city_count'].apply(
       lambda x: min_size + (max_size - min_size) * (x - 1) / (max_count - 1)
   )
   ```
   **Result**: 1 contractor = 8px, 32 contractors = 30px, linear in between

4. **Create base map with Plotly Express**
   ```python
   fig = px.scatter_geo(
       df,
       lat='lat',
       lon='lon',
       scope='usa',
       color='parent_org',  # Color by Boeing, Douglas, IBM, etc.
       title="Saturn V Contractors..."
   )
   ```

5. **Apply custom marker sizes per trace**
   ```python
   for trace in fig.data:
       trace_data = df[df['parent_org'] == trace.name]
       trace.marker.size = trace_data['marker_size'].tolist()
       trace.marker.sizemode = 'diameter'  # Direct pixel sizes
   ```
   - Each prime contractor is a separate trace (for color legend)
   - Manually set sizes for each trace to ensure proportionality

6. **Configure hover tooltips**
   ```python
   hovertemplate=(
       "<b>%{customdata[0]}</b><br>"           # Organization name
       "%{customdata[1]}, %{customdata[2]}<br>" # City, State
       "<b>Prime:</b> %{customdata[3]}<br>"     # Prime contractor
       "<b>Contribution:</b> %{customdata[4]}<br>"
       "<b>Contractors in city:</b> %{customdata[6]}<br>"  # City count
       "<b>Source:</b> ... %{customdata[5]} ..."  # Clickable URL
   )
   ```

7. **Export to HTML**
   ```python
   fig.write_html("output/saturn_v_map.html", include_plotlyjs='cdn')
   ```
   - Standalone file with CDN-hosted Plotly library
   - No server required - open directly in browser

### Starship Map (`starship_map.html`)

**Function**: `MapVisualizer.create_facility_map()`

**Differences from Saturn V map**:
- **Fixed marker size** (25px) - no density calculation needed (only 7 points)
- **Color by `org_type`** instead of `parent_org`
  - "SpaceX facility" (blue)
  - "External contractor" (orange)
  - "Launch pad" (green)
- **Simpler hover tooltip** (no city count)

**Process**: Similar to Saturn V but without proportional sizing logic.

## Bubble Size Proportionality

### Why Manual Sizing?

Plotly's automatic `size_max` parameter uses non-linear scaling:
- Small differences appear exaggerated
- Large differences appear compressed
- Not visually accurate for comparing contractor counts

### Our Solution: Linear Pixel Scaling

```python
size = min_size + (max_size - min_size) * (count - 1) / (max_count - 1)
```

**Example** (Saturn V with max=32 contractors):
- 1 contractor → 8px diameter
- 8 contractors → 15px diameter (7/31 of the way from 8→30)
- 16 contractors → 22px diameter (15/31 of the way)
- 32 contractors → 30px diameter

**Visual Effect**: Bubble size is **directly proportional** to contractor count.

### Implementation Detail

We set marker sizes per-trace after figure creation:
```python
for trace in fig.data:  # One trace per prime contractor (color)
    trace_data = df[df['parent_org'] == trace.name]
    trace.marker.size = trace_data['marker_size'].tolist()
    trace.marker.sizemode = 'diameter'
```

This bypasses Plotly's automatic scaling and uses our calculated pixel values directly.

## Statistics Panel (`statistics.html`)

**Module**: `src/analyzer.py` → `ComparisonAnalyzer`

**Process**:

1. **Load both datasets**
   ```python
   saturn_records = load_csv("saturn_v_geocoded.csv")
   starship_records = load_csv("starship_geocoded.csv")
   ```

2. **Calculate metrics for each program**
   ```python
   stats = {
       "total_organizations": len(set(r.organization for r in records)),
       "unique_states": len(set(r.state for r in records)),
       "unique_cities": len(set(f"{r.city}, {r.state}" for r in records)),
       "state_distribution": Counter(r.state for r in records)
   }
   ```

3. **Generate HTML with CSS styling**
   - Side-by-side cards for Saturn V vs Starship
   - Key metrics: organizations, states, cities
   - Highlight box with centralization insight
   - Calculate ratio: Saturn V orgs / Starship orgs

4. **Export standalone HTML**
   - Embedded CSS for styling
   - No external dependencies

## Map Interaction Features

### User Controls

**Zoom**:
- Mouse wheel / trackpad pinch
- Plotly zoom controls (top right)

**Pan**:
- Click and drag

**Hover**:
- Mouse over any bubble → tooltip appears
- Includes clickable source URL (underlined blue text)

**Legend**:
- Click to hide/show specific prime contractors
- Double-click to isolate one contractor

**Reset**:
- Home icon (top right) returns to default view

### Map Projection

**Type**: Albers USA  
**Scope**: Continental United States + Alaska + Hawaii  
**Benefits**: Equal-area projection preserves relative sizes

## Performance

### File Sizes
- `saturn_v_map.html`: ~220KB (268 data points)
- `starship_map.html`: ~16KB (7 data points)
- `statistics.html`: ~5KB (static HTML/CSS)

### Load Time
- Instant (< 1 second) for all files
- Plotly CDN loads once, caches for subsequent maps

### Rendering
- Client-side JavaScript (no server needed)
- Smooth interaction on modern browsers
- Works offline after initial CDN load

## Customization Options

### Change Color Scheme

Edit `create_contractor_map()`:
```python
fig = px.scatter_geo(
    ...,
    color=color_by,  # Change to 'org_type' or 'state'
    color_discrete_sequence=['#FF6B6B', '#4ECDC4', ...]  # Custom colors
)
```

### Adjust Bubble Sizes

Edit size parameters:
```python
min_size = 8   # Smaller = harder to see single-contractor cities
max_size = 30  # Larger = more prominent for high-count cities
```

### Modify Tooltips

Edit `hovertemplate` string:
```python
hovertemplate=(
    "<b>%{customdata[0]}</b><br>"
    "Custom field: %{customdata[X]}<br>"
    ...
)
```

## Output Format

All visualizations are **standalone HTML files**:
- No installation required
- No server required
- Portable (can be emailed, hosted on GitHub Pages, etc.)
- Accessible (works on desktop/mobile browsers)

## Dependencies

**Python Packages**:
- `plotly>=5.18.0` - Interactive plotting library
- `pandas>=2.0.0` - Data manipulation

**JavaScript Libraries** (loaded via CDN):
- Plotly.js - Embedded in HTML output

## Regeneration

To recreate all visualizations:

```bash
uv run python scripts/generate_visualizations.py
```

**Time**: < 5 seconds (no network calls, pure computation)

Maps will be regenerated in `output/` directory, overwriting existing files.

