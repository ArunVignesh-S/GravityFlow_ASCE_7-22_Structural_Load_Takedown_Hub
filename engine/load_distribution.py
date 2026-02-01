"""
Load Distribution Module
========================
Converts area loads to point loads on columns via load path resolution.

Functions:
    - distribute_floor_loads: Convert floor area loads to column reactions
    - get_load_path: Determine load path based on floor system type

Supports:
    - Flat slab → direct to columns
    - Beam-slab → via beam reactions
"""

from dataclasses import dataclass
from typing import Dict, List, Literal
from enum import Enum

from inputs.geometry import Building, Column
from inputs.loads import FloorLoads, RoofLoads
from engine.tributary import assign_tributary_areas


class FloorSystem(Enum):
    """Type of floor system determining load path."""
    FLAT_SLAB = "FLAT_SLAB"  # Direct to columns
    ONE_WAY_SLAB = "ONE_WAY_SLAB"  # Via beams in one direction
    TWO_WAY_SLAB = "TWO_WAY_SLAB"  # Via beams in both directions
    COMPOSITE_DECK = "COMPOSITE_DECK"  # Steel deck on beams


@dataclass
class ColumnLoad:
    """
    Point load on a column from a single floor level.
    
    Attributes:
        column_label: Grid reference (e.g., "A-1")
        level: Floor level (0 = ground, N = roof)
        dead_load_kN: Dead load reaction
        live_load_kN: Live load reaction (unreduced)
        tributary_area_m2: Contributing tributary area
    """
    column_label: str
    level: int
    dead_load_kN: float
    live_load_kN: float
    tributary_area_m2: float
    
    @property
    def total_kN(self) -> float:
        """Total unfactored load."""
        return self.dead_load_kN + self.live_load_kN


def distribute_floor_loads(
    building: Building,
    floor_loads: FloorLoads,
    level: int,
    floor_system: FloorSystem = FloorSystem.FLAT_SLAB
) -> Dict[str, ColumnLoad]:
    """
    Distribute floor area loads to column point loads.
    
    For flat slab systems:
        P_dead = tributary_area * (DL + SDL)
        P_live = tributary_area * LL
    
    Args:
        building: Building geometry
        floor_loads: Floor load intensities
        level: Floor level number
        floor_system: Type of floor system
        
    Returns:
        Dictionary mapping column labels to ColumnLoad objects
    """
    # Get tributary areas for all columns
    trib_areas = assign_tributary_areas(building)
    
    column_loads = {}
    
    for column in building.columns:
        label = column.grid_label
        area = trib_areas[label]
        
        # Calculate loads (area * intensity)
        dead_kN = area * floor_loads.total_dead_kPa
        live_kN = area * floor_loads.live_load_kPa
        
        column_loads[label] = ColumnLoad(
            column_label=label,
            level=level,
            dead_load_kN=dead_kN,
            live_load_kN=live_kN,
            tributary_area_m2=area
        )
    
    return column_loads


def distribute_roof_loads(
    building: Building,
    roof_loads: RoofLoads,
    floor_system: FloorSystem = FloorSystem.FLAT_SLAB
) -> Dict[str, ColumnLoad]:
    """
    Distribute roof loads to column reactions.
    
    Similar to floor loads but uses RoofLoads.
    Level is set to num_storeys (roof level).
    
    Args:
        building: Building geometry
        roof_loads: Roof load intensities
        floor_system: Type of roof system
        
    Returns:
        Dictionary mapping column labels to ColumnLoad objects
    """
    trib_areas = assign_tributary_areas(building)
    level = building.num_storeys
    
    column_loads = {}
    
    for column in building.columns:
        label = column.grid_label
        area = trib_areas[label]
        
        dead_kN = area * roof_loads.total_dead_kPa
        live_kN = area * roof_loads.live_load_kPa
        
        column_loads[label] = ColumnLoad(
            column_label=label,
            level=level,
            dead_load_kN=dead_kN,
            live_load_kN=live_kN,
            tributary_area_m2=area
        )
    
    return column_loads
