"""
Geocoding service using Nominatim (OpenStreetMap) with rate limiting and caching.
"""
import time
from pathlib import Path
from typing import Optional, List
import csv

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

from .models import ContractorRecord, GeocodingCache


class NominatimGeocoder:
    """
    Geocoding service with rate limiting and caching to convert city/state to lat/lon.
    """
    
    def __init__(self, cache_file: Path, user_agent: str = "saturn-vs-starship-viz", 
                 rate_limit_sec: float = 1.0):
        """
        Initialize the geocoder.
        
        Args:
            cache_file: Path to the geocoding cache file
            user_agent: User agent string for Nominatim API
            rate_limit_sec: Minimum seconds between API calls (Nominatim policy is 1 req/sec)
        """
        self.geolocator = Nominatim(user_agent=user_agent)
        self.cache = GeocodingCache(cache_file)
        self.rate_limit_sec = rate_limit_sec
        self.last_request_time = 0.0
    
    def _wait_for_rate_limit(self):
        """Enforce rate limiting between API calls."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.rate_limit_sec:
            time.sleep(self.rate_limit_sec - elapsed)
        self.last_request_time = time.time()
    
    def geocode(self, city: str, state: str, country: str = "USA") -> Optional[tuple[float, float]]:
        """
        Geocode a city/state to lat/lon coordinates.
        
        Args:
            city: City name
            state: 2-letter state code
            country: Country (default USA)
            
        Returns:
            Tuple of (lat, lon) if successful, None otherwise
        """
        # Check cache first
        cached = self.cache.get(city, state)
        if cached is not None:
            return cached
        
        # Rate limit
        self._wait_for_rate_limit()
        
        # Try geocoding
        query = f"{city}, {state}, {country}"
        try:
            location = self.geolocator.geocode(query, timeout=10)
            if location:
                lat, lon = location.latitude, location.longitude
                self.cache.set(city, state, lat, lon)
                return (lat, lon)
            else:
                # Try without country
                location = self.geolocator.geocode(f"{city}, {state}", timeout=10)
                if location:
                    lat, lon = location.latitude, location.longitude
                    self.cache.set(city, state, lat, lon)
                    return (lat, lon)
                else:
                    self.cache.set(city, state, None, None)
                    return None
        
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            print(f"Geocoding error for {query}: {e}")
            return None
    
    def geocode_records(self, records: List[ContractorRecord], 
                       verbose: bool = True) -> List[ContractorRecord]:
        """
        Geocode a list of ContractorRecord objects.
        
        Args:
            records: List of ContractorRecord objects
            verbose: Print progress messages
            
        Returns:
            List of ContractorRecord objects with lat/lon filled in
        """
        total = len(records)
        geocoded_count = 0
        failed_count = 0
        
        for i, record in enumerate(records, 1):
            if verbose and i % 10 == 0:
                print(f"Geocoding progress: {i}/{total} ({geocoded_count} success, {failed_count} failed)")
            
            # Skip if already geocoded
            if record.lat is not None and record.lon is not None:
                geocoded_count += 1
                continue
            
            # Skip if no city/state
            if not record.city or not record.state:
                failed_count += 1
                continue
            
            # Geocode
            result = self.geocode(record.city, record.state)
            if result:
                record.lat, record.lon = result
                geocoded_count += 1
            else:
                failed_count += 1
                if verbose:
                    print(f"  Failed to geocode: {record.organization} in {record.city}, {record.state}")
        
        if verbose:
            print(f"\nGeocoding complete: {geocoded_count} success, {failed_count} failed out of {total} total")
        
        return records
    
    def geocode_csv(self, input_csv: Path, output_csv: Path, verbose: bool = True):
        """
        Geocode records from a CSV file and save to a new CSV.
        
        Args:
            input_csv: Path to input CSV
            output_csv: Path to output CSV
            verbose: Print progress messages
        """
        # Read records
        records = []
        with open(input_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Handle empty lat/lon fields
                if not row.get('lat') or row.get('lat') == '':
                    row['lat'] = None
                else:
                    row['lat'] = float(row['lat'])
                
                if not row.get('lon') or row.get('lon') == '':
                    row['lon'] = None
                else:
                    row['lon'] = float(row['lon'])
                
                record = ContractorRecord.from_dict(row)
                records.append(record)
        
        if verbose:
            print(f"Loaded {len(records)} records from {input_csv}")
        
        # Geocode
        records = self.geocode_records(records, verbose=verbose)
        
        # Write output
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = [
            "organization", "city", "state", "program", "parent_org",
            "org_type", "contribution", "lat", "lon", "source"
        ]
        
        with open(output_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for record in records:
                writer.writerow(record.to_dict())
        
        if verbose:
            print(f"Saved geocoded records to {output_csv}")

