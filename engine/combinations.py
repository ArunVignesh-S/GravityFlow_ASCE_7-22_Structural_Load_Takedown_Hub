"""
Load Combinations Module
========================
ASCE 7-22 load combination generation.

Functions:
    - get_asce_combinations: Standard ASCE 7-22 gravity combinations
    - apply_combination: Apply load factors to axial loads
"""

from dataclasses import dataclass
from typing import List, Dict

from inputs.loads import LoadCase, ASCE_LOAD_COMBINATIONS
from engine.accumulation import AxialLoad, ColumnAxialEnvelope


@dataclass
class FactoredLoad:
    """
    Factored axial load for design.
    
    Attributes:
        load_case: Name of load combination
        factored_kN: Factored axial load
    """
    load_case: str
    factored_kN: float


def apply_combination(
    axial_load: AxialLoad,
    load_case: LoadCase,
    use_reduced_live: bool = True
) -> FactoredLoad:
    """
    Apply load factors to axial loads.
    
    Args:
        axial_load: Unfactored axial load
        load_case: Load case with factors
        use_reduced_live: Use reduced live load (default True)
        
    Returns:
        FactoredLoad object
    """
    dead_factor = load_case.get_factor("dead")
    live_factor = load_case.get_factor("live")
    
    live_load = axial_load.live_reduced_kN if use_reduced_live else axial_load.live_unreduced_kN
    
    factored = (dead_factor * axial_load.dead_kN) + (live_factor * live_load)
    
    return FactoredLoad(
        load_case=load_case.name,
        factored_kN=factored
    )


def get_governing_combination(
    axial_load: AxialLoad,
    load_cases: List[LoadCase] = None
) -> FactoredLoad:
    """
    Find governing (maximum) load combination.
    
    Args:
        axial_load: Unfactored axial load
        load_cases: List of load cases (default: ASCE combinations)
        
    Returns:
        Governing FactoredLoad
    """
    if load_cases is None:
        load_cases = ASCE_LOAD_COMBINATIONS
    
    max_load = None
    
    for case in load_cases:
        factored = apply_combination(axial_load, case)
        if max_load is None or factored.factored_kN > max_load.factored_kN:
            max_load = factored
    
    return max_load


def get_all_combinations(
    envelope: ColumnAxialEnvelope,
    level: int = 0,
    load_cases: List[LoadCase] = None
) -> List[FactoredLoad]:
    """
    Calculate all load combinations for a column at specified level.
    
    Args:
        envelope: Column axial envelope
        level: Floor level (default 0 = foundation)
        load_cases: List of load cases
        
    Returns:
        List of FactoredLoad objects
    """
    if load_cases is None:
        load_cases = ASCE_LOAD_COMBINATIONS
    
    axial = envelope.get_load_at_level(level)
    
    return [apply_combination(axial, case) for case in load_cases]
