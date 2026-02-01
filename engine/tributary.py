"""
Tributary Area Engine
=====================
Core calculation logic for tributary areas and column classification.

Functions:
    - classify_column_type: Determine if column is INTERIOR/EDGE/CORNER
    - calculate_tributary_area: Calculate tributary area for a column
    - assign_tributary_areas: Batch assignment for all columns

Uses Shapely for geometric verification.
"""

from typing import Dict, Tuple
from shapely.geometry import Polygon, Point

from inputs.geometry import Building, Column, ColumnType, GridSpacing


def classify_column_type(column: Column, building: Building) -> ColumnType:
    """
    Classify column as INTERIOR, EDGE, or CORNER based on grid position.
    
    Logic:
        - CORNER: At any corner of the grid (i=0 or i=max) AND (j=0 or j=max)
        - EDGE: On any edge but not corner
        - INTERIOR: Not on any edge
        
    Args:
        column: Column to classify
        building: Building containing the column
        
    Returns:
        ColumnType enum value
    """
    grid = building.grid_spacing
    max_i = grid.num_columns_x - 1
    max_j = grid.num_columns_y - 1
    
    i = column.grid_i
    j = column.grid_j
    
    is_x_edge = (i == 0 or i == max_i)
    is_y_edge = (j == 0 or j == max_j)
    
    if is_x_edge and is_y_edge:
        return ColumnType.CORNER
    elif is_x_edge or is_y_edge:
        return ColumnType.EDGE
    else:
        return ColumnType.INTERIOR


def get_adjacent_bay_sizes(column: Column, building: Building) -> Tuple[float, float, float, float]:
    """
    Get bay sizes adjacent to a column (left, right, above, below).
    
    Returns (left, right, below, above) where:
        - left = bay width to the left (in X direction, or 0 if at edge)
        - right = bay width to the right (or 0 if at edge)
        - below = bay depth below (in Y direction, or 0 if at edge)
        - above = bay depth above (or 0 if at edge)
    """
    grid = building.grid_spacing
    i = column.grid_i
    j = column.grid_j
    
    # X direction bays
    left = grid.x_spacings[i - 1] if i > 0 else 0.0
    right = grid.x_spacings[i] if i < grid.num_bays_x else 0.0
    
    # Y direction bays
    below = grid.y_spacings[j - 1] if j > 0 else 0.0
    above = grid.y_spacings[j] if j < grid.num_bays_y else 0.0
    
    return left, right, below, above


def calculate_tributary_area(column: Column, building: Building) -> float:
    """
    Calculate tributary area for a column.
    
    Tributary area = half-spans in each direction:
        - INTERIOR: (left/2 + right/2) * (below/2 + above/2)
        - EDGE: half in one direction, half-spans in other
        - CORNER: quarter bay (half-span in both edge directions)
    
    Args:
        column: Column to calculate for
        building: Building containing the column
        
    Returns:
        Tributary area in square meters
    """
    left, right, below, above = get_adjacent_bay_sizes(column, building)
    
    # Tributary width (X direction) = half of adjacent bays
    trib_width = (left / 2) + (right / 2)
    
    # Tributary depth (Y direction) = half of adjacent bays  
    trib_depth = (below / 2) + (above / 2)
    
    # Tributary area
    area = trib_width * trib_depth
    
    return area


def calculate_tributary_polygon(column: Column, building: Building) -> Polygon:
    """
    Create Shapely polygon representing tributary area for visualization.
    
    Args:
        column: Column to calculate for
        building: Building containing the column
        
    Returns:
        Shapely Polygon representing tributary area
    """
    left, right, below, above = get_adjacent_bay_sizes(column, building)
    
    x = column.x
    y = column.y
    
    # Polygon corners (counter-clockwise)
    coords = [
        (x - left / 2, y - below / 2),
        (x + right / 2, y - below / 2),
        (x + right / 2, y + above / 2),
        (x - left / 2, y + above / 2),
    ]
    
    return Polygon(coords)


def assign_tributary_areas(building: Building) -> Dict[str, float]:
    """
    Calculate tributary areas for all columns in building.
    
    Also updates column_type for each column.
    
    Args:
        building: Building with columns
        
    Returns:
        Dictionary mapping column labels to tributary areas (m²)
    """
    areas = {}
    
    for column in building.columns:
        # Classify column type
        column.column_type = classify_column_type(column, building)
        
        # Calculate tributary area
        area = calculate_tributary_area(column, building)
        areas[column.grid_label] = area
    
    return areas


def get_column_summary(building: Building) -> str:
    """
    Generate a text summary of column classifications and tributary areas.
    
    Args:
        building: Building with columns
        
    Returns:
        Formatted string summary
    """
    areas = assign_tributary_areas(building)
    
    lines = ["Column Summary", "=" * 50]
    lines.append(f"{'Label':<10} {'Type':<10} {'Trib. Area (m²)':<15}")
    lines.append("-" * 50)
    
    for column in building.columns:
        lines.append(
            f"{column.grid_label:<10} "
            f"{column.column_type.value:<10} "
            f"{areas[column.grid_label]:<15.2f}"
        )
    
    return "\n".join(lines)
