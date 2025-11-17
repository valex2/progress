#!/usr/bin/env python3
"""
Generate all visualizations: interactive maps and statistics panel.

Usage:
    python scripts/generate_visualizations.py
    
This script generates:
1. output/saturn_v_map.html - Interactive Saturn V contractor map
2. output/starship_map.html - Interactive Starship facility map
3. output/statistics.html - Statistical comparison panel

Requires geocoded data in data/processed/.
"""
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.visualizer import MapVisualizer
from src.analyzer import ComparisonAnalyzer


def main():
    """Main visualization generation function."""
    # Paths
    saturn_csv = project_root / "data" / "processed" / "saturn_v_geocoded.csv"
    starship_csv = project_root / "data" / "processed" / "starship_geocoded.csv"
    output_dir = project_root / "output"
    
    # Check inputs
    if not saturn_csv.exists():
        print(f"ERROR: Saturn V geocoded data not found: {saturn_csv}")
        print("Please run scripts/geocode_all.py first.")
        sys.exit(1)
    
    if not starship_csv.exists():
        print(f"ERROR: Starship geocoded data not found: {starship_csv}")
        print("Please run scripts/geocode_all.py first.")
        sys.exit(1)
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("="*70)
    print("Generating Interactive Maps")
    print("="*70 + "\n")
    
    # Generate maps
    print("Creating Saturn V contractor map...")
    saturn_fig, starship_fig = MapVisualizer.create_comparison_maps(
        saturn_csv=saturn_csv,
        starship_csv=starship_csv,
        output_dir=output_dir
    )
    
    print("\n" + "="*70)
    print("Generating Statistics Panel")
    print("="*70 + "\n")
    
    # Generate statistics
    analyzer = ComparisonAnalyzer(saturn_csv, starship_csv)
    analyzer.print_summary()
    
    stats_output = output_dir / "statistics.html"
    analyzer.generate_statistics_html(stats_output)
    
    print("\n" + "="*70)
    print("All visualizations generated successfully!")
    print("="*70)
    print(f"\nOutputs in {output_dir}:")
    print(f"  - saturn_v_map.html      (Interactive Saturn V contractor map)")
    print(f"  - starship_map.html      (Interactive Starship facility map)")
    print(f"  - statistics.html        (Statistical comparison panel)")
    print("\nOpen these HTML files in your web browser to explore the visualizations.")


if __name__ == "__main__":
    main()

