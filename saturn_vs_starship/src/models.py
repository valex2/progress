"""
Core data models and utilities for the Saturn V vs Starship visualization project.
"""
from dataclasses import dataclass, field
from typing import Optional
import json
from pathlib import Path


# State abbreviation mapping
STATE_ABBREVIATIONS = {
    "Ala.": "AL", "Alabama": "AL",
    "Ariz.": "AZ", "Arizona": "AZ",
    "Calif.": "CA", "California": "CA", "Calit.": "CA",  # Calit is a typo variant
    "Conn.": "CT", "Connecticut": "CT",
    "D. C.": "DC", "DC": "DC",
    "Fla.": "FL", "Florida": "FL",
    "Ga.": "GA", "Georgia": "GA",
    "Ill.": "IL", "Illinois": "IL",
    "Ind.": "IN", "Indiana": "IN",
    "Iowa": "IA",
    "Kan.": "KS", "Kansas": "KS",
    "Ky.": "KY", "Kentucky": "KY",
    "La.": "LA", "Louisiana": "LA",
    "Md.": "MD", "Maryland": "MD",
    "Mass.": "MA", "Massachusetts": "MA",
    "Mich.": "MI", "Michigan": "MI",
    "Minn.": "MN", "Minnesota": "MN",
    "Mo.": "MO", "Missouri": "MO",
    "Nebr.": "NE", "Nebraska": "NE",
    "N. J.": "NJ", "New Jersey": "NJ",
    "N. M.": "NM", "New Mexico": "NM",
    "N. Y.": "NY", "New York": "NY",
    "Nev.": "NV", "Nevada": "NV",
    "Ohio": "OH",
    "Okla.": "OK", "Oklahoma": "OK",
    "Ore.": "OR", "Oregon": "OR",
    "Pa.": "PA", "Pennsylvania": "PA",
    "R. I.": "RI", "Rhode Island": "RI",
    "S. C.": "SC", "South Carolina": "SC",
    "Tenn.": "TN", "Tennessee": "TN",
    "Tex.": "TX", "Texas": "TX",
    "Utah": "UT",
    "Vt.": "VT", "Vermont": "VT",
    "Va.": "VA", "Virginia": "VA",
    "Wash.": "WA", "Washington": "WA",
    "W. Va.": "WV", "West Virginia": "WV",
    "Wis.": "WI", "Wisconsin": "WI",
}


@dataclass
class ContractorRecord:
    """
    Unified data model for both Saturn V subcontractors and Starship facilities.
    
    Attributes:
        organization: Company or facility name
        city: City name
        state: 2-letter state code
        program: "Saturn V" or "Starship"
        parent_org: Prime contractor (Boeing, Douglas, IBM, etc.) or "SpaceX"
        org_type: Type of organization (Subcontractor, SpaceX facility, etc.)
        contribution: Description of what was built/provided
        lat: Latitude (optional until geocoded)
        lon: Longitude (optional until geocoded)
        source: URL to source documentation
    """
    organization: str
    city: str
    state: str
    program: str
    parent_org: str
    org_type: str
    contribution: str
    source: str
    lat: Optional[float] = None
    lon: Optional[float] = None
    
    def __post_init__(self):
        """Validate the record after initialization."""
        if self.program not in ["Saturn V", "Starship"]:
            raise ValueError(f"Program must be 'Saturn V' or 'Starship', got: {self.program}")
        
        if len(self.state) != 2:
            raise ValueError(f"State must be 2-letter code, got: {self.state}")
    
    def to_dict(self) -> dict:
        """Convert to dictionary for CSV export."""
        return {
            "organization": self.organization,
            "city": self.city,
            "state": self.state,
            "program": self.program,
            "parent_org": self.parent_org,
            "org_type": self.org_type,
            "contribution": self.contribution,
            "lat": self.lat,
            "lon": self.lon,
            "source": self.source,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "ContractorRecord":
        """Create a ContractorRecord from a dictionary."""
        return cls(
            organization=data["organization"],
            city=data["city"],
            state=data["state"],
            program=data["program"],
            parent_org=data["parent_org"],
            org_type=data["org_type"],
            contribution=data["contribution"],
            source=data["source"],
            lat=data.get("lat"),
            lon=data.get("lon"),
        )


class GeocodingCache:
    """
    Simple file-based cache for geocoding results to avoid redundant API calls.
    """
    
    def __init__(self, cache_file: Path):
        """
        Initialize the geocoding cache.
        
        Args:
            cache_file: Path to the JSON cache file
        """
        self.cache_file = cache_file
        self._cache = self._load()
    
    def _load(self) -> dict:
        """Load cache from file if it exists."""
        if self.cache_file.exists():
            with open(self.cache_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save(self):
        """Save cache to file."""
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cache_file, 'w') as f:
            json.dump(self._cache, f, indent=2)
    
    def get(self, city: str, state: str) -> Optional[tuple[float, float]]:
        """
        Get cached coordinates for a city/state pair.
        
        Args:
            city: City name
            state: 2-letter state code
            
        Returns:
            Tuple of (lat, lon) if found, None otherwise
        """
        key = f"{city}, {state}"
        if key in self._cache:
            result = self._cache[key]
            if result is not None:
                return (result["lat"], result["lon"])
        return None
    
    def set(self, city: str, state: str, lat: Optional[float], lon: Optional[float]):
        """
        Cache coordinates for a city/state pair.
        
        Args:
            city: City name
            state: 2-letter state code
            lat: Latitude (None if geocoding failed)
            lon: Longitude (None if geocoding failed)
        """
        key = f"{city}, {state}"
        if lat is not None and lon is not None:
            self._cache[key] = {"lat": lat, "lon": lon}
        else:
            self._cache[key] = None
        self._save()


def normalize_state(state_str: str) -> str:
    """
    Normalize a state string to a 2-letter code.
    
    Args:
        state_str: State name or abbreviation
        
    Returns:
        2-letter state code
        
    Raises:
        ValueError: If state cannot be normalized
    """
    state_str = state_str.strip()
    
    # Already a 2-letter code
    if len(state_str) == 2 and state_str.isupper():
        return state_str
    
    # Look up in mapping
    if state_str in STATE_ABBREVIATIONS:
        return STATE_ABBREVIATIONS[state_str]
    
    # Try case-insensitive lookup
    for key, value in STATE_ABBREVIATIONS.items():
        if key.lower() == state_str.lower():
            return value
    
    raise ValueError(f"Cannot normalize state: {state_str}")

