"""
Interactive map visualization using Plotly.
"""
from pathlib import Path
from typing import List
import csv

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .models import ContractorRecord


class MapVisualizer:
    """
    Creates interactive Plotly maps for contractor/facility data.
    """
    
    def __init__(self, title: str = "Contractor Map"):
        """
        Initialize the visualizer.
        
        Args:
            title: Title for the map
        """
        self.title = title
    
    @staticmethod
    def load_records_from_csv(csv_path: Path) -> List[ContractorRecord]:
        """
        Load ContractorRecord objects from CSV.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            List of ContractorRecord objects
        """
        records = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Handle empty lat/lon
                if row.get('lat') and row.get('lat') != '':
                    row['lat'] = float(row['lat'])
                else:
                    row['lat'] = None
                
                if row.get('lon') and row.get('lon') != '':
                    row['lon'] = float(row['lon'])
                else:
                    row['lon'] = None
                
                records.append(ContractorRecord.from_dict(row))
        return records
    
    def create_contractor_map(self, records: List[ContractorRecord], 
                             color_by: str = "parent_org",
                             size_by_density: bool = True,
                             output_html: Path = None) -> go.Figure:
        """
        Create an interactive map for contractor records.
        
        Args:
            records: List of ContractorRecord objects
            color_by: Field to color by ("parent_org" or "org_type")
            size_by_density: If True, size bubbles by contractor density per city
            output_html: If provided, save the map to this HTML file
            
        Returns:
            Plotly Figure object
        """
        # Filter out records without coordinates
        records_with_coords = [r for r in records if r.lat is not None and r.lon is not None]
        
        if not records_with_coords:
            raise ValueError("No records with valid coordinates found")
        
        # Convert to DataFrame
        data = [r.to_dict() for r in records_with_coords]
        df = pd.DataFrame(data)
        
        # Add city count for sizing
        if size_by_density:
            df['city_state'] = df['city'] + ", " + df['state']
            df['city_count'] = df.groupby('city_state')['organization'].transform('count')
        else:
            df['city_count'] = 1
        
        # Calculate marker sizes manually for perfect linear proportionality
        # Scale so largest city = 30px, smallest visible = 8px
        max_count = df['city_count'].max()
        min_size = 8
        max_size = 30
        
        # Linear scaling: size is DIRECTLY proportional to contractor count
        # Formula ensures: 1 contractor = min_size, max contractors = max_size
        df['marker_size'] = df['city_count'].apply(
            lambda x: min_size + (max_size - min_size) * (x - 1) / max(1, (max_count - 1))
        )
        
        # Create figure using px.scatter_geo for easy color handling
        fig = px.scatter_geo(
            df,
            lat='lat',
            lon='lon',
            scope='usa',
            color=color_by,
            title=self.title,
            labels={color_by: color_by.replace('_', ' ').title()},
        )
        
        # Manually set exact marker sizes for each trace
        # This ensures perfect linear proportionality
        for trace_idx, trace in enumerate(fig.data):
            # Get the data for this specific trace (prime contractor)
            trace_data = df[df[color_by] == trace.name]
            
            # Set marker properties
            trace.marker.size = trace_data['marker_size'].tolist()
            trace.marker.opacity = 0.85
            trace.marker.line = dict(width=1, color='white')
            trace.marker.sizemode = 'diameter'  # Direct pixel sizes
            
            # Set custom data for hover tooltips
            trace.customdata = trace_data[[
                'organization', 'city', 'state', 'parent_org', 
                'contribution', 'source', 'city_count'
            ]].values
            
            trace.hovertemplate = (
                "<b>%{customdata[0]}</b><br>"
                "%{customdata[1]}, %{customdata[2]}<br>"
                "<b>Prime:</b> %{customdata[3]}<br>"
                "<b>Contribution:</b> %{customdata[4]}<br>"
                "<b>Contractors in city:</b> %{customdata[6]}<br>"
                "<b>Source:</b> <span style='text-decoration:underline; color:#1f77b4;'>"
                "%{customdata[5]}</span><extra></extra>"
            )
        
        fig.update_layout(
            margin=dict(l=0, r=0, t=60, b=0),
            legend_title_text=color_by.replace('_', ' ').title(),
        )
        
        # Save if requested
        if output_html:
            output_html.parent.mkdir(parents=True, exist_ok=True)
            fig.write_html(str(output_html), include_plotlyjs='cdn')
            print(f"Saved map to {output_html}")
        
        return fig
    
    def create_facility_map(self, records: List[ContractorRecord],
                           output_html: Path = None) -> go.Figure:
        """
        Create an interactive map for SpaceX facilities (simpler version).
        
        Args:
            records: List of ContractorRecord objects
            output_html: If provided, save the map to this HTML file
            
        Returns:
            Plotly Figure object
        """
        # Filter out records without coordinates
        records_with_coords = [r for r in records if r.lat is not None and r.lon is not None]
        
        if not records_with_coords:
            raise ValueError("No records with valid coordinates found")
        
        # Convert to DataFrame
        data = [r.to_dict() for r in records_with_coords]
        df = pd.DataFrame(data)
        
        # Create figure
        fig = px.scatter_geo(
            df,
            lat='lat',
            lon='lon',
            scope='usa',
            color='org_type',
            hover_name='organization',
            title=self.title,
            labels={'org_type': 'Site Type'},
        )
        
        # Custom hover template
        fig.update_traces(
            marker=dict(
                size=25,  # Increased from 12 for better visibility
                opacity=0.9,
                line=dict(width=2, color='white')
            ),
            customdata=df[[
                'organization', 'city', 'state', 'org_type',
                'contribution', 'source'
            ]].values,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "%{customdata[1]}, %{customdata[2]}<br>"
                "<b>Type:</b> %{customdata[3]}<br>"
                "<b>Role:</b> %{customdata[4]}<br>"
                "<b>Source:</b> <span style='text-decoration:underline; color:#1f77b4;'>"
                "%{customdata[5]}</span><extra></extra>"
            ),
        )
        
        fig.update_layout(
            margin=dict(l=0, r=0, t=60, b=0),
            legend_title_text='Site Type',
        )
        
        # Save if requested
        if output_html:
            output_html.parent.mkdir(parents=True, exist_ok=True)
            fig.write_html(str(output_html), include_plotlyjs='cdn')
            print(f"Saved map to {output_html}")
        
        return fig
    
    @staticmethod
    def create_comparison_maps(saturn_csv: Path, starship_csv: Path,
                              output_dir: Path) -> tuple[go.Figure, go.Figure]:
        """
        Create both Saturn V and Starship maps.
        
        Args:
            saturn_csv: Path to Saturn V geocoded CSV
            starship_csv: Path to Starship geocoded CSV
            output_dir: Directory to save HTML outputs
            
        Returns:
            Tuple of (saturn_fig, starship_fig)
        """
        # Saturn V map
        saturn_viz = MapVisualizer(
            title="Saturn V – Major Subcontractors Across the United States<br>"
                  "<sup>Data: NASA SP-4206, Appendix E</sup>"
        )
        saturn_records = MapVisualizer.load_records_from_csv(saturn_csv)
        saturn_fig = saturn_viz.create_contractor_map(
            saturn_records,
            color_by='parent_org',
            size_by_density=True,
            output_html=output_dir / 'saturn_v_map.html'
        )
        
        # Starship map
        starship_viz = MapVisualizer(
            title="SpaceX Starship – Major Facilities & Known Contractors<br>"
                  "<sup>Publicly identifiable sites only; supply chain is largely in-house/opaque</sup>"
        )
        starship_records = MapVisualizer.load_records_from_csv(starship_csv)
        starship_fig = starship_viz.create_facility_map(
            starship_records,
            output_html=output_dir / 'starship_map.html'
        )
        
        return saturn_fig, starship_fig

