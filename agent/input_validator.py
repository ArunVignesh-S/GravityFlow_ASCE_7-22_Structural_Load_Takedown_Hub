"""
Input Validator Module
======================
Validates user inputs and provides warnings for unrealistic parameters.

Functions:
    - validate_geometry: Check grid spacings and storey counts
    - validate_loads: Check load values are reasonable
    - validate_building: Complete building validation
"""

from typing import List, Tuple
from dataclasses import dataclass

from inputs.geometry import Building, GridSpacing
from inputs.loads import FloorLoads, RoofLoads


@dataclass
class ValidationResult:
    """Result of a validation check."""
    is_valid: bool
    message: str
    severity: str  # "error", "warning", "info"


def validate_geometry(building: Building) -> List[ValidationResult]:
    """
    Validate building geometry parameters.
    
    Checks:
        - Storey count reasonable (1-200)
        - Storey height reasonable (2.5m - 6m typical)
        - Bay spacings reasonable (3m - 15m typical)
        
    Args:
        building: Building to validate
        
    Returns:
        List of validation results
    """
    results = []
    
    # Storey count
    if building.num_storeys < 1:
        results.append(ValidationResult(
            False, "Number of storeys must be at least 1", "error"
        ))
    elif building.num_storeys > 200:
        results.append(ValidationResult(
            True, f"Very tall building ({building.num_storeys} storeys) - verify inputs", "warning"
        ))
    
    # Storey height
    if building.storey_height < 2.5:
        results.append(ValidationResult(
            True, f"Low storey height ({building.storey_height}m) - typical minimum is 2.5m", "warning"
        ))
    elif building.storey_height > 6.0:
        results.append(ValidationResult(
            True, f"High storey height ({building.storey_height}m) - typical maximum is 6m", "warning"
        ))
    
    # Bay spacings
    grid = building.grid_spacing
    
    for i, spacing in enumerate(grid.x_spacings):
        if spacing < 3.0:
            results.append(ValidationResult(
                True, f"X-bay {i+1} spacing ({spacing}m) is small - typical minimum is 3m", "warning"
            ))
        elif spacing > 15.0:
            results.append(ValidationResult(
                True, f"X-bay {i+1} spacing ({spacing}m) is large - typical maximum is 15m", "warning"
            ))
    
    for i, spacing in enumerate(grid.y_spacings):
        if spacing < 3.0:
            results.append(ValidationResult(
                True, f"Y-bay {i+1} spacing ({spacing}m) is small - typical minimum is 3m", "warning"
            ))
        elif spacing > 15.0:
            results.append(ValidationResult(
                True, f"Y-bay {i+1} spacing ({spacing}m) is large - typical maximum is 15m", "warning"
            ))
    
    return results


def validate_loads(floor_loads: FloorLoads, roof_loads: RoofLoads) -> List[ValidationResult]:
    """
    Validate load parameters.
    
    Checks:
        - Dead loads reasonable (2-10 kPa typical)
        - Live loads reasonable (1.5-10 kPa typical)
        - Roof LL typically lower than floor LL
        
    Args:
        floor_loads: Floor load parameters
        roof_loads: Roof load parameters
        
    Returns:
        List of validation results
    """
    results = []
    
    # Floor dead load
    if floor_loads.total_dead_kPa < 2.0:
        results.append(ValidationResult(
            True, f"Low floor DL ({floor_loads.total_dead_kPa} kPa) - typical minimum is 2 kPa", "warning"
        ))
    elif floor_loads.total_dead_kPa > 10.0:
        results.append(ValidationResult(
            True, f"High floor DL ({floor_loads.total_dead_kPa} kPa) - verify heavy construction", "warning"
        ))
    
    # Floor live load
    if floor_loads.live_load_kPa < 1.5:
        results.append(ValidationResult(
            True, f"Low floor LL ({floor_loads.live_load_kPa} kPa) - typical minimum is 1.9 kPa", "warning"
        ))
    elif floor_loads.live_load_kPa > 10.0:
        results.append(ValidationResult(
            True, f"High floor LL ({floor_loads.live_load_kPa} kPa) - verify heavy occupancy", "warning"
        ))
    
    # Roof loads
    if roof_loads.live_load_kPa > floor_loads.live_load_kPa:
        results.append(ValidationResult(
            True, "Roof LL exceeds floor LL - unusual unless accessible roof", "info"
        ))
    
    return results


def validate_building(
    building: Building,
    floor_loads: FloorLoads,
    roof_loads: RoofLoads
) -> Tuple[bool, List[ValidationResult]]:
    """
    Complete validation of building and loads.
    
    Args:
        building: Building geometry
        floor_loads: Floor loads
        roof_loads: Roof loads
        
    Returns:
        Tuple of (is_valid, list of results)
    """
    results = []
    results.extend(validate_geometry(building))
    results.extend(validate_loads(floor_loads, roof_loads))
    
    # Check for errors
    has_errors = any(not r.is_valid for r in results)
    
    return (not has_errors, results)
