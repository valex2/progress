#!/usr/bin/env python3
"""
Parse raw Appendix E text file into structured CSV format.

Usage:
    python scripts/parse_saturn_data.py
    
This script reads data/raw/appendix_e_raw.txt (which the user must provide)
and outputs data/raw/saturn_v_raw.csv.
"""
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.parser import AppendixEParser


def main():
    """Main parsing function."""
    # Paths
    input_file = project_root / "data" / "raw" / "appendix_e_raw.txt"
    output_file = project_root / "data" / "raw" / "saturn_v_raw.csv"
    
    # Check if input exists
    if not input_file.exists():
        print(f"ERROR: Input file not found: {input_file}")
        print("Please create data/raw/appendix_e_raw.txt with the Appendix E text.")
        sys.exit(1)
    
    print(f"Parsing {input_file}...")
    
    # Parse
    parser = AppendixEParser()
    records = parser.parse_file(input_file)
    
    print(f"Parsed {len(records)} contractor records")
    
    # Export
    parser.export_to_csv(output_file)
    print(f"Saved to {output_file}")
    
    # Print summary
    primes = {}
    for record in records:
        primes[record.parent_org] = primes.get(record.parent_org, 0) + 1
    
    print("\nBreakdown by prime contractor:")
    for prime, count in sorted(primes.items()):
        print(f"  {prime}: {count} subcontractors")


if __name__ == "__main__":
    main()

