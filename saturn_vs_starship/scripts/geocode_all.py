#!/usr/bin/env python3
"""
Geocode all contractor/facility records using Nominatim.

Usage:
    python scripts/geocode_all.py
    
This script geocodes:
1. data/raw/saturn_v_raw.csv -> data/processed/saturn_v_geocoded.csv
2. data/raw/starship_sites.csv -> data/processed/starship_geocoded.csv

Results are cached in data/.geocoding_cache.json to avoid redundant API calls.
"""
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.geocoder import NominatimGeocoder


def main():
    """Main geocoding function."""
    # Paths
    cache_file = project_root / "data" / ".geocoding_cache.json"
    
    saturn_input = project_root / "data" / "raw" / "saturn_v_raw.csv"
    saturn_output = project_root / "data" / "processed" / "saturn_v_geocoded.csv"
    
    starship_input = project_root / "data" / "raw" / "starship_sites.csv"
    starship_output = project_root / "data" / "processed" / "starship_geocoded.csv"
    
    # Check inputs
    if not saturn_input.exists():
        print(f"ERROR: Saturn V data not found: {saturn_input}")
        print("Please run scripts/parse_saturn_data.py first.")
        sys.exit(1)
    
    if not starship_input.exists():
        print(f"ERROR: Starship data not found: {starship_input}")
        print("This file should have been created during setup.")
        sys.exit(1)
    
    # Initialize geocoder
    print("Initializing geocoder with Nominatim (OpenStreetMap)...")
    print("Note: Rate limited to 1 request/second per Nominatim usage policy.\n")
    geocoder = NominatimGeocoder(cache_file=cache_file, rate_limit_sec=1.0)
    
    # Geocode Saturn V data
    print("="*70)
    print("Geocoding Saturn V contractors...")
    print("="*70)
    geocoder.geocode_csv(saturn_input, saturn_output, verbose=True)
    
    print("\n" + "="*70)
    print("Geocoding Starship facilities...")
    print("="*70)
    geocoder.geocode_csv(starship_input, starship_output, verbose=True)
    
    print("\n" + "="*70)
    print("Geocoding complete!")
    print("="*70)
    print(f"\nOutputs:")
    print(f"  - {saturn_output}")
    print(f"  - {starship_output}")
    print(f"\nCache saved to: {cache_file}")


if __name__ == "__main__":
    main()

