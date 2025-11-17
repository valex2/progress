"""
Statistical analysis and comparison of Saturn V vs Starship contractor data.
"""
from pathlib import Path
from typing import List, Dict
import csv

import pandas as pd
import plotly.graph_objects as go

from .models import ContractorRecord


class ComparisonAnalyzer:
    """
    Analyzes and compares contractor data between Saturn V and Starship programs.
    """
    
    def __init__(self, saturn_csv: Path, starship_csv: Path):
        """
        Initialize the analyzer with data files.
        
        Args:
            saturn_csv: Path to Saturn V geocoded CSV
            starship_csv: Path to Starship geocoded CSV
        """
        self.saturn_records = self._load_csv(saturn_csv)
        self.starship_records = self._load_csv(starship_csv)
    
    @staticmethod
    def _load_csv(csv_path: Path) -> List[ContractorRecord]:
        """Load records from CSV."""
        records = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Handle empty lat/lon
                if row.get('lat'):
                    row['lat'] = float(row['lat'])
                else:
                    row['lat'] = None
                
                if row.get('lon'):
                    row['lon'] = float(row['lon'])
                else:
                    row['lon'] = None
                
                records.append(ContractorRecord.from_dict(row))
        return records
    
    def calculate_statistics(self) -> Dict[str, Dict]:
        """
        Calculate comparison statistics.
        
        Returns:
            Dictionary with statistics for both programs
        """
        stats = {
            "Saturn V": self._calculate_program_stats(self.saturn_records),
            "Starship": self._calculate_program_stats(self.starship_records),
        }
        return stats
    
    @staticmethod
    def _calculate_program_stats(records: List[ContractorRecord]) -> Dict:
        """Calculate statistics for a single program."""
        # Filter records with valid coordinates
        valid_records = [r for r in records if r.lat is not None and r.lon is not None]
        
        states = set(r.state for r in valid_records)
        cities = set(f"{r.city}, {r.state}" for r in valid_records)
        organizations = set(r.organization for r in valid_records)
        parent_orgs = set(r.parent_org for r in valid_records if r.parent_org)
        
        # State distribution
        state_counts = {}
        for r in valid_records:
            state_counts[r.state] = state_counts.get(r.state, 0) + 1
        
        return {
            "total_organizations": len(organizations),
            "total_locations": len(valid_records),
            "unique_states": len(states),
            "unique_cities": len(cities),
            "parent_organizations": len(parent_orgs),
            "state_distribution": state_counts,
        }
    
    def generate_statistics_html(self, output_path: Path):
        """
        Generate an HTML summary statistics panel.
        
        Args:
            output_path: Path to save HTML file
        """
        stats = self.calculate_statistics()
        
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Saturn V vs Starship - Statistics</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 40px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            text-align: center;
            color: #2c3e50;
            margin-bottom: 40px;
        }
        .comparison-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }
        .program-card {
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .program-title {
            font-size: 24px;
            font-weight: bold;
            margin-bottom: 20px;
            color: #34495e;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        .stat-row {
            display: flex;
            justify-content: space-between;
            padding: 12px 0;
            border-bottom: 1px solid #ecf0f1;
        }
        .stat-label {
            font-weight: 600;
            color: #555;
        }
        .stat-value {
            font-size: 20px;
            font-weight: bold;
            color: #2980b9;
        }
        .highlight {
            background-color: #fff3cd;
            padding: 20px;
            border-radius: 8px;
            margin-top: 30px;
            border-left: 4px solid #ffc107;
        }
        .highlight h2 {
            margin-top: 0;
            color: #856404;
        }
        .highlight p {
            color: #856404;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <h1>Saturn V vs Starship: Contractor Network Comparison</h1>
    
    <div class="comparison-container">
        <div class="program-card">
            <div class="program-title">Saturn V (1960s)</div>
"""
        
        # Saturn V stats
        saturn_stats = stats["Saturn V"]
        html += f"""
            <div class="stat-row">
                <span class="stat-label">Total Organizations:</span>
                <span class="stat-value">{saturn_stats['total_organizations']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">Total Locations:</span>
                <span class="stat-value">{saturn_stats['total_locations']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">States Involved:</span>
                <span class="stat-value">{saturn_stats['unique_states']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">Cities Involved:</span>
                <span class="stat-value">{saturn_stats['unique_cities']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">Prime Contractors:</span>
                <span class="stat-value">{saturn_stats['parent_organizations']}</span>
            </div>
        </div>
        
        <div class="program-card">
            <div class="program-title">Starship (2020s)</div>
"""
        
        # Starship stats
        starship_stats = stats["Starship"]
        html += f"""
            <div class="stat-row">
                <span class="stat-label">Total Organizations:</span>
                <span class="stat-value">{starship_stats['total_organizations']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">Total Locations:</span>
                <span class="stat-value">{starship_stats['total_locations']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">States Involved:</span>
                <span class="stat-value">{starship_stats['unique_states']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">Cities Involved:</span>
                <span class="stat-value">{starship_stats['unique_cities']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">Prime Contractors:</span>
                <span class="stat-value">{starship_stats['parent_organizations']}</span>
            </div>
        </div>
    </div>
    
    <div class="highlight">
        <h2>Key Insight: Centralization</h2>
        <p>
            <strong>Saturn V</strong> employed a <strong>distributed industrial base</strong> with hundreds of 
            specialized subcontractors across {saturn_stats['unique_states']} states, managed by 
            {saturn_stats['parent_organizations']} prime contractors. This reflected NASA's approach of 
            spreading work across the aerospace industry and multiple political constituencies.
        </p>
        <p>
            <strong>Starship</strong> represents a <strong>highly centralized model</strong> with just 
            {starship_stats['total_organizations']} major facilities/contractors across 
            {starship_stats['unique_states']} states, all under SpaceX's vertical integration strategy. 
            This reflects modern private spaceflight's emphasis on in-house production and rapid iteration.
        </p>
        <p>
            <strong>Ratio:</strong> Saturn V had approximately 
            <strong>{saturn_stats['total_organizations'] / starship_stats['total_organizations']:.1f}x</strong> 
            more organizations involved, spread across 
            <strong>{saturn_stats['unique_states'] / starship_stats['unique_states']:.1f}x</strong> 
            more states.
        </p>
    </div>
    
</body>
</html>
"""
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"Saved statistics to {output_path}")
    
    def print_summary(self):
        """Print a text summary of the comparison."""
        stats = self.calculate_statistics()
        
        print("\n" + "="*70)
        print("SATURN V vs STARSHIP - CONTRACTOR NETWORK COMPARISON")
        print("="*70)
        
        for program in ["Saturn V", "Starship"]:
            print(f"\n{program}:")
            print(f"  Total Organizations:    {stats[program]['total_organizations']}")
            print(f"  Total Locations:        {stats[program]['total_locations']}")
            print(f"  Unique States:          {stats[program]['unique_states']}")
            print(f"  Unique Cities:          {stats[program]['unique_cities']}")
            print(f"  Parent Organizations:   {stats[program]['parent_organizations']}")
        
        print("\n" + "="*70)
        ratio = stats["Saturn V"]["total_organizations"] / stats["Starship"]["total_organizations"]
        print(f"Saturn V had {ratio:.1f}x more organizations involved than Starship")
        print("="*70 + "\n")

