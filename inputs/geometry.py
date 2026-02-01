"""
Geometry Module
===============
Defines structural geometry classes for grid layouts and column positions.

Classes:
    - GridSpacing: X and Y bay spacings
    - Column: Individual column with position and type
    - Building: Complete building geometry with grid and storeys
    
Units: meters for geometry, kN for loads
"""

from dataclasses import dataclass, field
from typing import List, Literal, Optional
from enum import Enum


class ColumnType(Enum):
    """Classification of column based on grid position."""
    INTERIOR = "INTERIOR"
    EDGE = "EDGE"
    CORNER = "CORNER"


@dataclass
class GridSpacing:
    """
    Defines bay spacings in X and Y directions.
    
    Attributes:
        x_spacings: List of bay widths in X direction (meters)
        y_spacings: List of bay widths in Y direction (meters)
        
    Example:
        GridSpacing(x_spacings=[6.0, 6.0, 7.5], y_spacings=[8.0, 8.0])
        Creates a 3x2 bay grid with variable spacing.
    """
    x_spacings: List[float]
    y_spacings: List[float]
    
    @property
    def num_bays_x(self) -> int:
        """Number of bays in X direction."""
        return len(self.x_spacings)
    
    @property
    def num_bays_y(self) -> int:
        """Number of bays in Y direction."""
        return len(self.y_spacings)
    
    @property
    def num_columns_x(self) -> int:
        """Number of column lines in X direction."""
        return self.num_bays_x + 1
    
    @property
    def num_columns_y(self) -> int:
        """Number of column lines in Y direction."""
        return self.num_bays_y + 1


@dataclass
class Column:
    """
    Represents a single structural column.
    
    Attributes:
        id: Unique identifier
        grid_label: Grid reference (e.g., "A-1", "B-2")
        x: X coordinate in meters
        y: Y coordinate in meters
        column_type: INTERIOR, EDGE, or CORNER
        grid_i: Grid index in X direction (0-based)
        grid_j: Grid index in Y direction (0-based)
    """
    id: int
    grid_label: str
    x: float
    y: float
    column_type: ColumnType = ColumnType.INTERIOR
    grid_i: int = 0
    grid_j: int = 0


@dataclass
class Building:
    """
    Complete building geometry definition.
    
    Attributes:
        num_storeys: Number of floors (excluding roof)
        storey_height: Typical floor-to-floor height (meters)
        grid_spacing: Bay spacing configuration
        columns: List of all columns (auto-generated)
        name: Optional building identifier
    """
    num_storeys: int
    storey_height: float
    grid_spacing: GridSpacing
    columns: List[Column] = field(default_factory=list)
    name: str = "Building"
    
    def __post_init__(self):
        """Auto-generate columns if not provided."""
        if not self.columns:
            self.generate_columns()
    
    def generate_columns(self) -> None:
        """
        Generate column grid from bay spacings.
        Labels: A, B, C... for X and 1, 2, 3... for Y.
        """
        self.columns = []
        
        # Calculate cumulative X positions
        x_positions = [0.0]
        for spacing in self.grid_spacing.x_spacings:
            x_positions.append(x_positions[-1] + spacing)
        
        # Calculate cumulative Y positions
        y_positions = [0.0]
        for spacing in self.grid_spacing.y_spacings:
            y_positions.append(y_positions[-1] + spacing)
        
        col_id = 1
        for i, x in enumerate(x_positions):
            for j, y in enumerate(y_positions):
                # Generate label (A-1, B-2, etc.)
                x_label = chr(ord('A') + i)
                y_label = str(j + 1)
                label = f"{x_label}-{y_label}"
                
                column = Column(
                    id=col_id,
                    grid_label=label,
                    x=x,
                    y=y,
                    grid_i=i,
                    grid_j=j
                )
                self.columns.append(column)
                col_id += 1
    
    def get_column_by_label(self, label: str) -> Optional[Column]:
        """
        Lookup column by grid reference.
        
        Args:
            label: Grid label (e.g., "A-1", "B-2")
            
        Returns:
            Column if found, None otherwise
        """
        for col in self.columns:
            if col.grid_label == label:
                return col
        return None
    
    def get_column_by_index(self, i: int, j: int) -> Optional[Column]:
        """
        Lookup column by grid indices.
        
        Args:
            i: Grid index in X direction (0-based)
            j: Grid index in Y direction (0-based)
            
        Returns:
            Column if found, None otherwise
        """
        for col in self.columns:
            if col.grid_i == i and col.grid_j == j:
                return col
        return None
    
    @property
    def total_height(self) -> float:
        """Total building height in meters."""
        return self.num_storeys * self.storey_height
