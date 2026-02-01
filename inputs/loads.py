"""
Loads Module
============
Defines load data structures for dead, live, and superimposed dead loads.

Classes:
    - FloorLoads: Typical floor loads (DL, LL, SDL)
    - RoofLoads: Roof-specific loads
    - LoadCase: Named load combination with factors

Units: kPa for area loads, kN for point/line loads
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class FloorLoads:
    """
    Typical floor load definitions.
    
    Attributes:
        dead_load_kPa: Self-weight of slab + structure (kPa)
        live_load_kPa: Code-specified live load (kPa)
        superimposed_dead_kPa: Finishes, partitions, MEP (kPa)
        
    Common values (ASCE 7-22):
        - Office: LL = 2.4 kPa (50 psf)
        - Residential: LL = 1.9 kPa (40 psf)
        - Retail: LL = 4.8 kPa (100 psf)
    """
    dead_load_kPa: float
    live_load_kPa: float
    superimposed_dead_kPa: float = 0.0
    
    @property
    def total_dead_kPa(self) -> float:
        """Total dead load (self-weight + SDL)."""
        return self.dead_load_kPa + self.superimposed_dead_kPa
    
    @property
    def total_gravity_kPa(self) -> float:
        """Total gravity load (DL + LL)."""
        return self.total_dead_kPa + self.live_load_kPa


@dataclass
class RoofLoads:
    """
    Roof-specific load definitions.
    
    Attributes:
        dead_load_kPa: Roof structure + waterproofing (kPa)
        live_load_kPa: Roof live load per ASCE 7-22 (kPa)
        
    Common values (ASCE 7-22 Table 4.3-1):
        - Ordinary flat roof: LL = 0.96 kPa (20 psf)
        - Roof with access: LL = 2.9 kPa (60 psf)
    """
    dead_load_kPa: float
    live_load_kPa: float = 0.96  # Default: 20 psf
    superimposed_dead_kPa: float = 0.0
    
    @property
    def total_dead_kPa(self) -> float:
        """Total dead load."""
        return self.dead_load_kPa + self.superimposed_dead_kPa
    
    @property
    def total_gravity_kPa(self) -> float:
        """Total gravity load."""
        return self.total_dead_kPa + self.live_load_kPa


@dataclass
class LoadCase:
    """
    Named load combination with factors.
    
    Attributes:
        name: Load case identifier (e.g., "1.4D", "1.2D+1.6L")
        factors: Dictionary of load factors by type
        
    Example:
        LoadCase("1.2D+1.6L", {"dead": 1.2, "live": 1.6})
    """
    name: str
    factors: Dict[str, float]
    
    def get_factor(self, load_type: str) -> float:
        """Get load factor, defaulting to 0.0 if not specified."""
        return self.factors.get(load_type, 0.0)


# Standard ASCE 7-22 Load Combinations for strength design
ASCE_LOAD_COMBINATIONS = [
    LoadCase("1.4D", {"dead": 1.4}),
    LoadCase("1.2D+1.6L", {"dead": 1.2, "live": 1.6}),
    LoadCase("1.2D+1.0L", {"dead": 1.2, "live": 1.0}),
]
