import streamlit as st
import pandas as pd
import time
from inputs.geometry import Building
from inputs.loads import FloorLoads, RoofLoads
from engine.accumulation import accumulate_column_loads
from engine.tributary import assign_tributary_areas

def run_analysis(building, floor_loads, roof_loads):
    """
    Orchestrates the gravity load analysis.
    
    Args:
        building (Building): Building geometry.
        floor_loads (FloorLoads): Floor loads.
        roof_loads (RoofLoads): Roof loads.
        
    Returns:
        dict: Analysis results.
    """
    start_time = time.time()
    
    # Run calculation
    envelopes = accumulate_column_loads(building, floor_loads, roof_loads)
    trib_areas = assign_tributary_areas(building)
    
    # Build results DataFrame
    results_data = []
    for column in building.columns:
        label = column.grid_label
        envelope = envelopes[label]
        foundation = envelope.get_load_at_level(0)
        
        results_data.append({
            'Column': label,
            'Type': column.column_type.value,
            'Trib. Area (m2)': round(trib_areas[label], 2),
            'Dead (kN)': round(foundation.dead_kN, 1),
            'Live Unreduced (kN)': round(foundation.live_unreduced_kN, 1),
            'Live Reduced (kN)': round(foundation.live_reduced_kN, 1),
            'Total (kN)': round(foundation.total_reduced_kN, 1),
        })
    
    results_df = pd.DataFrame(results_data)
    
    # Calculate stats
    total_live_unreduced = results_df['Live Unreduced (kN)'].sum()
    total_live_reduced = results_df['Live Reduced (kN)'].sum()
    
    stats = {
        'max_load': results_df['Total (kN)'].max(),
        'min_load': results_df['Total (kN)'].min(),
        'total_load': results_df['Total (kN)'].sum(),
        'avg_reduction': (1 - total_live_reduced / total_live_unreduced) * 100 if total_live_unreduced > 0 else 0,
        'calc_time': time.time() - start_time
    }
    
    results = {
        'building': building,
        'floor_loads': floor_loads,
        'roof_loads': roof_loads,
        'envelopes': envelopes,
        'trib_areas': trib_areas,
        'df': results_df,
        'stats': stats
    }
    
    # Store in session state
    st.session_state.results = results
    st.session_state.calculated = True
    
    return results
