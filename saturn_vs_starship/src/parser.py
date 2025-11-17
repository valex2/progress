"""
Parser for NASA's Appendix E (Saturn V Contractors) text format.
"""
import re
from pathlib import Path
from typing import List
import csv

from .models import ContractorRecord, normalize_state


APPENDIX_E_SOURCE = "https://history.nasa.gov/SP-4206/app-e.html"

# Prime contractor section headers
PRIME_HEADERS = {
    "Boeing Major Subcontractors": "Boeing",
    "Douglas Major Subcontractors": "Douglas",
    "IBM Major Subcontractors": "IBM",
    "North American Space Division Major Subcontractors": "North American Space Division",
    "North American Rocketdyne Major Subcontractors": "North American Rocketdyne",
}


class AppendixEParser:
    """
    Parser for converting Appendix E raw text into structured ContractorRecord objects.
    """
    
    def __init__(self, source_url: str = APPENDIX_E_SOURCE):
        """
        Initialize the parser.
        
        Args:
            source_url: URL to the source document
        """
        self.source_url = source_url
        self.records: List[ContractorRecord] = []
    
    @staticmethod
    def _normalize_whitespace(text: str) -> str:
        """Normalize whitespace in text."""
        return re.sub(r"\s+", " ", text).strip()
    
    @staticmethod
    def _parse_location(location: str) -> tuple[str, str]:
        """
        Parse location string into (city, state_code).
        
        Args:
            location: Location string like "Jackson, Mich." or "Los Angeles, Calif."
            
        Returns:
            Tuple of (city, state_code)
        """
        location = AppendixEParser._normalize_whitespace(location)
        if not location:
            return "", ""
        
        # Handle multi-location entries (e.g., "Bedford, Ohio Philadelphia, Pa.")
        # Take the first one
        if "," in location:
            parts = location.rsplit(",", 1)
            city = parts[0].strip()
            state_raw = parts[1].strip() if len(parts) > 1 else ""
            
            # Sometimes city contains another location, split on multiple spaces
            if "  " in city:
                city = city.split("  ")[0].strip()
            
            try:
                state = normalize_state(state_raw)
                return city, state
            except ValueError:
                # If state normalization fails, return empty
                return city, ""
        
        return location, ""
    
    @staticmethod
    def _split_line_columns(line: str) -> tuple[str, str, str]:
        """
        Split a line into (subcontractor, location, product) columns.
        
        Args:
            line: Raw line from Appendix E
            
        Returns:
            Tuple of (subcontractor, location, product)
        """
        # Prefer tabs if present
        if "\t" in line:
            parts = [p.strip() for p in line.split("\t") if p.strip()]
        else:
            # Split on 2+ spaces as column divider
            parts = [p.strip() for p in re.split(r"\s{2,}", line) if p.strip()]
        
        if len(parts) >= 3:
            return parts[0], parts[1], parts[2]
        elif len(parts) == 2:
            return parts[0], parts[1], ""
        elif len(parts) == 1:
            return parts[0], "", ""
        else:
            return "", "", ""
    
    def parse_file(self, file_path: Path) -> List[ContractorRecord]:
        """
        Parse an Appendix E text file.
        
        Args:
            file_path: Path to the raw text file
            
        Returns:
            List of ContractorRecord objects
        """
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        return self.parse_text(text)
    
    def parse_text(self, text: str) -> List[ContractorRecord]:
        """
        Parse Appendix E text content.
        
        Args:
            text: Raw text content
            
        Returns:
            List of ContractorRecord objects
        """
        lines = text.splitlines()
        self.records = []
        
        current_prime = None
        current_subcontractor = None
        current_city = ""
        current_state = ""
        current_product = ""
        
        def flush_current():
            """Flush current record to the list."""
            nonlocal current_subcontractor, current_city, current_state, current_product
            
            if current_subcontractor and (current_product or current_city):
                try:
                    record = ContractorRecord(
                        organization=current_subcontractor,
                        city=current_city,
                        state=current_state,
                        program="Saturn V",
                        parent_org=current_prime or "",
                        org_type="Subcontractor",
                        contribution=current_product,
                        source=self.source_url,
                    )
                    self.records.append(record)
                except ValueError:
                    # Skip records with validation errors (e.g., bad state codes)
                    pass
            
            current_city = ""
            current_state = ""
            current_product = ""
        
        for raw_line in lines:
            line = raw_line.strip()
            if not line:
                continue
            
            # Detect prime contractor section headers
            if line in PRIME_HEADERS:
                flush_current()
                current_prime = PRIME_HEADERS[line]
                current_subcontractor = None
                continue
            
            # Skip header lines
            if "Subcontractor" in line and "Location" in line and "Product" in line:
                continue
            
            # Skip if we're not in a prime section
            if current_prime is None:
                continue
            
            # Split into columns
            col1, col2, col3 = self._split_line_columns(raw_line)
            
            # New subcontractor row
            if col1 and (current_subcontractor is None or col1.strip()):
                flush_current()
                
                current_subcontractor = self._normalize_whitespace(col1)
                
                if col2:
                    city, state = self._parse_location(col2)
                    current_city = city
                    current_state = state
                else:
                    current_city = ""
                    current_state = ""
                
                current_product = self._normalize_whitespace(col3) if col3 else ""
            
            else:
                # Continuation line
                continuation = self._normalize_whitespace(col1 or col2 or col3)
                
                if not continuation:
                    continue
                
                # Check if it's a new location
                if "," in continuation:
                    city, state = self._parse_location(continuation)
                    if state:  # Valid location
                        flush_current()
                        current_city = city
                        current_state = state
                        current_product = ""
                    else:
                        # Continuation of product
                        if current_product:
                            current_product = current_product + " " + continuation
                        else:
                            current_product = continuation
                else:
                    # Continuation of product
                    if current_product:
                        current_product = current_product + " " + continuation
                    else:
                        current_product = continuation
        
        # Flush the last record
        flush_current()
        
        return self.records
    
    def export_to_csv(self, output_path: Path):
        """
        Export parsed records to CSV.
        
        Args:
            output_path: Path to output CSV file
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        fieldnames = [
            "organization", "city", "state", "program", "parent_org", 
            "org_type", "contribution", "lat", "lon", "source"
        ]
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for record in self.records:
                writer.writerow(record.to_dict())

