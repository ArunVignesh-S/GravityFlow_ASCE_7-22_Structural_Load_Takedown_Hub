"""
Accumulation Engine
===================
Storey-wise axial load accumulation with ASCE 7-22 live load reduction.

Functions:
    - accumulate_column_loads: Build axial force envelope for all columns
    - get_axial_at_level: Query axial load at specific level

The accumulation logic: Axial[n] = Axial[n+1] + TributaryLoad[n]
"""

from dataclasses import dataclass
from typing import Dict, List

from inputs.geometry import Building
from inputs.loads import FloorLoads, RoofLoads
from inputs.codes import get_live_load_reduction, get_k_ll, get_cumulative_influence_area, m2_to_ft2
from engine.tributary import assign_tributary_areas


@dataclass
class AxialLoad:
    """
    Axial load at a column for a specific level.
    
    Attributes:
        dead_kN: Cumulative dead load
        live_unreduced_kN: Cumulative live load (no reduction)
        live_reduced_kN: Cumulative live load (with ASCE 7-22 reduction)
        level: Floor level (0 = foundation, N = roof)
        floors_supported: Number of floors supported at this level
    """
    dead_kN: float
    live_unreduced_kN: float
    live_reduced_kN: float
    level: int
    floors_supported: int
    
    @property
    def total_unreduced_kN(self) -> float:
        """Total unfactored load (no LL reduction)."""
        return self.dead_kN + self.live_unreduced_kN
    
    @property
    def total_reduced_kN(self) -> float:
        """Total unfactored load (with LL reduction)."""
        return self.dead_kN + self.live_reduced_kN


@dataclass
class ColumnAxialEnvelope:
    """
    Complete axial load envelope for a single column.
    
    Attributes:
        column_label: Grid reference
        tributary_area_m2: Tributary area per floor
        loads_by_level: Dictionary of AxialLoad by level (0 = foundation)
    """
    column_label: str
    tributary_area_m2: float
    loads_by_level: Dict[int, AxialLoad]
    
    @property
    def max_axial_kN(self) -> float:
        """Maximum axial load (at foundation, level 0)."""
        if 0 in self.loads_by_level:
            return self.loads_by_level[0].total_reduced_kN
        return 0.0
    
    def get_load_at_level(self, level: int) -> AxialLoad:
        """Get axial load at specific level."""
        return self.loads_by_level.get(level, AxialLoad(0, 0, 0, level, 0))


def accumulate_column_loads(
    building: Building,
    floor_loads: FloorLoads,
    roof_loads: RoofLoads
) -> Dict[str, ColumnAxialEnvelope]:
    """
    Calculate cumulative axial loads for all columns from roof to foundation.
    
    Process:
        1. Start at roof level (top)
        2. Add roof loads
        3. Move down each floor, accumulating loads
        4. Apply ASCE 7-22 live load reduction at each level
        5. End at foundation level (0)
    
    Args:
        building: Building geometry
        floor_loads: Typical floor loads
        roof_loads: Roof loads
        
    Returns:
        Dictionary mapping column labels to ColumnAxialEnvelope objects
    """
    # Get tributary areas
    trib_areas = assign_tributary_areas(building)
    
    # Initialize result structure
    envelopes: Dict[str, ColumnAxialEnvelope] = {}
    
    for column in building.columns:
        label = column.grid_label
        trib_area = trib_areas[label]
        
        envelopes[label] = ColumnAxialEnvelope(
            column_label=label,
            tributary_area_m2=trib_area,
            loads_by_level={}
        )
    
    # Accumulate from roof down
    num_storeys = building.num_storeys
    
    for column in building.columns:
        label = column.grid_label
        trib_area = trib_areas[label]
        
        # K_LL for columns = 4
        K_LL = get_k_ll("interior_column")
        
        # Running totals
        cumulative_dead = 0.0
        cumulative_live_unreduced = 0.0
        
        # Start at roof level and work down
        # Floor levels: num_storeys down to 1
        # Level 0 is foundation (supports all above, adds nothing new)
        for level in range(num_storeys, -1, -1):
            if level > 0:
                # This level has a deck (roof or floor)
                if level == num_storeys:
                    # Roof level
                    floor_dead = trib_area * roof_loads.total_dead_kPa
                    floor_live = trib_area * roof_loads.live_load_kPa
                else:
                    # Typical floor
                    floor_dead = trib_area * floor_loads.total_dead_kPa
                    floor_live = trib_area * floor_loads.live_load_kPa
                
                # Accumulate deck loads
                cumulative_dead += floor_dead
                cumulative_live_unreduced += floor_live
            
            # Number of floors supported (excluding roof for reduction area calculation ideally, 
            # but ASCE allows total area. We count floors 1 to num_storeys-1 as reducible)
            floors_supported = num_storeys - level # Number of floors above this level
            
            # Calculate reduced live load using cumulative influence area
            # We only reduce the accumulated floor live load. Roof LL is separate.
            # However, simpler logic for v1: Reduce the total cumulative based on total area.
            # ASCE 4.7.1: AT is tributary area supported.
            cumulative_trib_area = trib_area * floors_supported if floors_supported > 0 else 0
            
            # Apply ASCE 7-22 reduction
            reduced_live_kPa = get_live_load_reduction(
                A_T_m2=cumulative_trib_area,
                L_o_kPa=floor_loads.live_load_kPa,
                K_LL=K_LL,
                num_floors_supported=max(1, floors_supported),
                is_roof=(level == num_storeys)
            )
            
            # Reduction factor from the reduction formula
            if floor_loads.live_load_kPa > 0:
                reduction_factor = reduced_live_kPa / floor_loads.live_load_kPa
            else:
                reduction_factor = 1.0
            
            cumulative_live_reduced = cumulative_live_unreduced * reduction_factor
            
            # Store result
            envelopes[label].loads_by_level[level] = AxialLoad(
                dead_kN=cumulative_dead,
                live_unreduced_kN=cumulative_live_unreduced,
                live_reduced_kN=cumulative_live_reduced,
                level=level,
                floors_supported=floors_supported
            )
    
    return envelopes


def get_foundation_loads(
    envelopes: Dict[str, ColumnAxialEnvelope]
) -> Dict[str, float]:
    """
    Extract foundation-level axial loads for all columns.
    
    Args:
        envelopes: Column axial envelopes
        
    Returns:
        Dictionary mapping column labels to foundation axial load (kN)
    """
    foundation_loads = {}
    
    for label, envelope in envelopes.items():
        foundation_loads[label] = envelope.max_axial_kN
    
    return foundation_loads


def generate_load_table(
    envelopes: Dict[str, ColumnAxialEnvelope],
    building: Building
) -> str:
    """
    Generate formatted text table of axial loads.
    
    Args:
        envelopes: Column axial envelopes
        building: Building geometry
        
    Returns:
        Formatted string table
    """
    lines = ["Axial Load Accumulation Table", "=" * 80]
    
    # Header
    header = f"{'Column':<10}"
    for level in range(building.num_storeys, -1, -1):
        if level == building.num_storeys:
            header += f"{'Roof':<15}"
        else:
            header += f"{'Level ' + str(level):<15}"
    lines.append(header)
    lines.append("-" * 80)
    
    # Data rows
    for column in building.columns:
        label = column.grid_label
        envelope = envelopes[label]
        
        row = f"{label:<10}"
        for level in range(building.num_storeys, -1, -1):
            load = envelope.get_load_at_level(level)
            row += f"{load.total_reduced_kN:>12.1f} kN"
        lines.append(row)
    
    return "\n".join(lines)
