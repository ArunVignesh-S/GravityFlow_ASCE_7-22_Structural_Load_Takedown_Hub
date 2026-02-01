"""
Codes Module
============
ASCE 7-2022 constants, lookup tables, and reduction formulas.

Functions:
    - get_live_load_reduction: ASCE 7-22 Section 4.7 live load reduction
    - m2_to_ft2: Unit conversion helper
    
Reference: ASCE 7-22 Section 4.7 - Live Load Reduction
"""

import math
from typing import Literal


# Unit conversion constants
M2_TO_FT2 = 10.7639  # 1 m² = 10.7639 ft²
KPA_TO_PSF = 20.8854  # 1 kPa = 20.8854 psf


def m2_to_ft2(area_m2: float) -> float:
    """Convert square meters to square feet."""
    return area_m2 * M2_TO_FT2


def ft2_to_m2(area_ft2: float) -> float:
    """Convert square feet to square meters."""
    return area_ft2 / M2_TO_FT2


def kpa_to_psf(pressure_kpa: float) -> float:
    """Convert kPa to psf."""
    return pressure_kpa * KPA_TO_PSF


def psf_to_kpa(pressure_psf: float) -> float:
    """Convert psf to kPa."""
    return pressure_psf / KPA_TO_PSF


# Live load element factor K_LL per ASCE 7-22 Table 4.7-1
K_LL_VALUES = {
    "interior_column": 4,
    "exterior_column": 4,
    "edge_column": 4,
    "corner_column": 4,
    "edge_beam": 2,
    "interior_beam": 2,
    "cantilever": 1,
    "one_way_slab": 1,
    "two_way_slab": 1,
}


def get_k_ll(element_type: str) -> int:
    """
    Get live load element factor K_LL per ASCE 7-22 Table 4.7-1.
    
    Args:
        element_type: Type of structural element
        
    Returns:
        K_LL factor (1, 2, or 4)
    """
    return K_LL_VALUES.get(element_type.lower(), 4)


def get_live_load_reduction(
    A_T_m2: float,
    L_o_kPa: float,
    K_LL: int = 4,
    num_floors_supported: int = 1,
    is_roof: bool = False
) -> float:
    """
    Calculate reduced live load per ASCE 7-22 Section 4.7.
    
    The reduced live load L shall be determined from:
    L = L_o * (0.25 + 15 / sqrt(K_LL * A_T))
    
    Where:
        L = reduced design live load per ft² (converted to kPa)
        L_o = unreduced design live load per ft²
        K_LL = live load element factor (Table 4.7-1)
        A_T = tributary area in ft²
    
    Limitations:
        - L shall not be less than 0.50*L_o for members supporting one floor
        - L shall not be less than 0.40*L_o for members supporting two or more floors
        - Live load reduction not permitted for L_o > 4.79 kPa (100 psf)
        - Live load reduction not permitted for roof live loads
    
    Args:
        A_T_m2: Tributary area in square meters
        L_o_kPa: Unreduced live load in kPa
        K_LL: Live load element factor (default 4 for columns)
        num_floors_supported: Number of floors supported by the member
        is_roof: True if calculating for roof (no reduction allowed)
        
    Returns:
        Reduced live load in kPa
    """
    # No reduction for roofs
    if is_roof:
        return L_o_kPa
    
    # Convert to imperial for calculation
    A_T_ft2 = m2_to_ft2(A_T_m2)
    L_o_psf = kpa_to_psf(L_o_kPa)
    
    # No reduction if L_o > 100 psf (4.79 kPa)
    if L_o_psf > 100:
        return L_o_kPa
    
    # Influence area
    A_I = K_LL * A_T_ft2
    
    # No reduction if influence area < 400 ft²
    if A_I < 400:
        return L_o_kPa
    
    # ASCE 7-22 Equation 4.7-1
    reduction_factor = 0.25 + 15.0 / math.sqrt(A_I)
    
    # Apply minimum limits
    if num_floors_supported == 1:
        min_factor = 0.50  # Single floor minimum
    else:
        min_factor = 0.40  # Multi-floor minimum
    
    reduction_factor = max(reduction_factor, min_factor)
    
    # Cap at 1.0 (no increase)
    reduction_factor = min(reduction_factor, 1.0)
    
    # Calculate reduced live load
    L_reduced_kPa = L_o_kPa * reduction_factor
    
    return L_reduced_kPa


def get_cumulative_influence_area(
    tributary_area_m2: float,
    K_LL: int,
    num_floors: int
) -> float:
    """
    Calculate cumulative influence area for multi-storey support.
    
    For a column supporting N floors:
    A_I_cumulative = K_LL * (sum of tributary areas for all floors supported)
    
    If tributary area is constant per floor:
    A_I_cumulative = K_LL * tributary_area * num_floors
    
    Args:
        tributary_area_m2: Tributary area per floor (m²)
        K_LL: Live load element factor
        num_floors: Number of floors supported
        
    Returns:
        Cumulative influence area in ft²
    """
    cumulative_trib_ft2 = m2_to_ft2(tributary_area_m2) * num_floors
    return K_LL * cumulative_trib_ft2
