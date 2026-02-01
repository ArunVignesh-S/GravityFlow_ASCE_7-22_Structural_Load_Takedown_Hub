"""
Gravity Load Takedown - Streamlit Web Application
==================================================
Interactive web interface for structural gravity load analysis.

Run with: streamlit run app.py
"""

import streamlit as st
from pathlib import Path

# Modular UI Imports
from ui.geometry_form import render_geometry_form, render_project_setup
from ui.loads_form import render_loads_form
from ui.calculator import run_analysis
from ui.results_view import render_results
from inputs.geometry import Building

# Page configuration
st.set_page_config(
    page_title="Gravity Load Takedown",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    """Load custom CSS styling."""
    css_file = Path(__file__).parent / "assets" / "style.css"
    if css_file.exists():
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# =============================================================================
# Session State Initialization
# =============================================================================

def init_session_state():
    """Initialize all session state variables."""
    defaults = {
        # Building configuration
        'building_name': 'New Building',
        'num_storeys': 5,
        'storey_height': 3.5,
        'num_bays_x': 2,
        'num_bays_y': 2,
        'x_spacings': [6.0, 6.0],
        'y_spacings': [8.0, 8.0],
        'equal_spacing_x': True,
        'equal_spacing_y': True,
        
        # Load configuration
        'occupancy': 'Office',
        'dead_load': 4.0,
        'live_load': 2.4,
        'superimposed_dead': 1.5,
        'roof_dead': 3.0,
        'roof_live': 0.96,
        
        # Calculation results
        'results': None,
        'calculated': False,
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

# =============================================================================
# Sidebar - Input Forms
# =============================================================================

with st.sidebar:
    st.title("🏢 Gravity Load Takedown")
    st.caption("ASCE 7-2022 Compliant")
    
    with st.expander("📖 Getting Started"):
        st.markdown("""
        1. **Setup**: Define building name and story count.
        2. **Grid**: Configure X/Y spans and spacings.
        3. **Loads**: Select occupancy or set custom kPa loads.
        4. **Analyze**: Click 'Run Analysis' to generate metrics.
        5. **Export**: Grab your Excel or ETABS-ready data.
        """)
    
    st.divider()
    
    # Render modular forms
    render_project_setup()
    st.divider()
    
    geom_data = render_geometry_form()
    st.divider()
    
    floor_loads, roof_loads = render_loads_form()
    st.divider()
    
    # Run Analysis Button
    if st.button("🚀 Run Analysis", type="primary", use_container_width=True):
        with st.spinner("Running gravity load analysis..."):
            try:
                # Create building object
                building = Building(
                    num_storeys=geom_data['num_storeys'],
                    storey_height=geom_data['storey_height'],
                    grid_spacing=geom_data['grid_spacing'],
                    name=st.session_state.building_name
                )
                
                # Execute analysis
                run_analysis(building, floor_loads, roof_loads)
                st.success("Analysis complete!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {str(e)}")

# =============================================================================
# Main Area - Results Display
# =============================================================================

# Header & Quick Metrics
st.title(f"🏢 {st.session_state.building_name}")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Storeys", st.session_state.num_storeys)
with col2:
    total_height = st.session_state.num_storeys * st.session_state.storey_height
    st.metric("Total Height", f"{total_height:.1f} m")
with col3:
    footprint_x = sum(st.session_state.x_spacings)
    footprint_y = sum(st.session_state.y_spacings)
    st.metric("Footprint", f"{footprint_x:.0f} x {footprint_y:.0f} m")
with col4:
    num_cols = (st.session_state.num_bays_x + 1) * (st.session_state.num_bays_y + 1)
    st.metric("Columns", num_cols)

st.divider()

# Render modular results view
render_results()

# Footer
st.divider()
st.caption("Gravity Load Takedown v1.0 | ASCE 7-2022 Compliant | Built with Streamlit")
