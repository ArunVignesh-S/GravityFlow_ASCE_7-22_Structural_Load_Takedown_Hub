"""
Explainer Module
================
Generates narrative explanations of calculation results.

Functions:
    - explain_tributary_area: Explain how tributary area was calculated
    - explain_live_load_reduction: Explain ASCE 7-22 reduction
    - explain_accumulation: Explain load accumulation process
"""

from typing import Dict

from inputs.geometry import Building, Column, ColumnType
from inputs.codes import get_live_load_reduction, m2_to_ft2, K_LL_VALUES
from engine.tributary import assign_tributary_areas, get_adjacent_bay_sizes
from engine.accumulation import ColumnAxialEnvelope


def explain_tributary_area(column: Column, building: Building) -> str:
    """
    Generate explanation of tributary area calculation for a column.
    
    Args:
        column: Column to explain
        building: Building context
        
    Returns:
        Formatted explanation string
    """
    left, right, below, above = get_adjacent_bay_sizes(column, building)
    
    trib_width = (left / 2) + (right / 2)
    trib_depth = (below / 2) + (above / 2)
    area = trib_width * trib_depth
    
    explanation = f"""
## Tributary Area Calculation: Column {column.grid_label}

**Column Type:** {column.column_type.value}
**Grid Position:** ({column.grid_i}, {column.grid_j})

### Adjacent Bay Sizes
- Left (X-): {left:.2f} m
- Right (X+): {right:.2f} m
- Below (Y-): {below:.2f} m
- Above (Y+): {above:.2f} m

### Tributary Dimensions
- Tributary Width = {left/2:.2f} + {right/2:.2f} = {trib_width:.2f} m
- Tributary Depth = {below/2:.2f} + {above/2:.2f} = {trib_depth:.2f} m

### Tributary Area
**A_T = {trib_width:.2f} × {trib_depth:.2f} = {area:.2f} m²**
"""
    return explanation


def explain_live_load_reduction(
    tributary_area_m2: float,
    L_o_kPa: float,
    num_floors: int
) -> str:
    """
    Explain ASCE 7-22 live load reduction calculation.
    
    Args:
        tributary_area_m2: Tributary area in m²
        L_o_kPa: Unreduced live load in kPa
        num_floors: Number of floors supported
        
    Returns:
        Formatted explanation string
    """
    from inputs.codes import get_live_load_reduction
    
    A_T_ft2 = m2_to_ft2(tributary_area_m2)
    K_LL = 4  # Columns
    A_I = K_LL * A_T_ft2
    
    L_reduced = get_live_load_reduction(
        A_T_m2=tributary_area_m2,
        L_o_kPa=L_o_kPa,
        K_LL=K_LL,
        num_floors_supported=num_floors
    )
    
    reduction_factor = L_reduced / L_o_kPa if L_o_kPa > 0 else 1.0
    
    explanation = f"""
## Live Load Reduction (ASCE 7-22 Section 4.7)

### Input Parameters
- Tributary Area: {tributary_area_m2:.2f} m² = {A_T_ft2:.1f} ft²
- Unreduced Live Load (L_o): {L_o_kPa:.2f} kPa
- K_LL (columns): {K_LL}
- Floors Supported: {num_floors}

### Calculation
1. Influence Area: A_I = K_LL × A_T = {K_LL} × {A_T_ft2:.1f} = {A_I:.1f} ft²

2. ASCE 7-22 Equation 4.7-1:
   L = L_o × (0.25 + 15/√(K_LL × A_T))
   
3. Minimum Factor:
   - Single floor: 0.50
   - Multiple floors: 0.40
   
### Result
- Reduction Factor: {reduction_factor:.3f}
- Reduced Live Load: **{L_reduced:.2f} kPa**
"""
    return explanation


def explain_column_loads(envelope: ColumnAxialEnvelope, building: Building) -> str:
    """
    Generate narrative explanation of column load accumulation.
    
    Args:
        envelope: Column axial envelope
        building: Building context
        
    Returns:
        Formatted explanation string
    """
    explanation = f"""
## Load Accumulation: Column {envelope.column_label}

**Tributary Area:** {envelope.tributary_area_m2:.2f} m²

### Level-by-Level Breakdown
"""
    
    for level in range(building.num_storeys, -1, -1):
        load = envelope.get_load_at_level(level)
        
        if level == building.num_storeys:
            level_name = "Roof"
        else:
            level_name = f"Level {level}"
        
        explanation += f"""
#### {level_name} (Floors Supported: {load.floors_supported})
- Dead Load: {load.dead_kN:.1f} kN
- Live Load (unreduced): {load.live_unreduced_kN:.1f} kN
- Live Load (reduced): {load.live_reduced_kN:.1f} kN
- **Total: {load.total_reduced_kN:.1f} kN**
"""
    
    explanation += f"""
### Foundation Load
**Maximum Axial: {envelope.max_axial_kN:.1f} kN**
"""
    
    return explanation
