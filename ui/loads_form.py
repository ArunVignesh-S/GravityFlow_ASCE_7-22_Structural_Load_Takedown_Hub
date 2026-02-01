import streamlit as st
from inputs.loads import FloorLoads, RoofLoads

def render_loads_form():
    """
    Renders the loads input form in the sidebar.
    Returns:
        tuple: (FloorLoads, RoofLoads) objects.
    """
    st.subheader("⚖️ Loads (kPa)")
    
    # Occupancy preset
    occupancy = st.selectbox(
        "Occupancy Type",
        ["Office", "Residential", "Retail", "Custom"],
        index=["Office", "Residential", "Retail", "Custom"].index(st.session_state.occupancy),
        key="load_occ",
        help="Select occupancy to auto-populate unreduced live load per ASCE 7-22."
    )
    
    # Update live load based on occupancy
    occupancy_ll = {
        "Office": 2.4,
        "Residential": 1.9,
        "Retail": 4.8,
        "Custom": st.session_state.live_load
    }
    
    if occupancy != st.session_state.occupancy:
        st.session_state.occupancy = occupancy
        if occupancy != "Custom":
            st.session_state.live_load = occupancy_ll[occupancy]
        st.rerun()
    
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.dead_load = st.number_input(
            "Dead Load",
            min_value=1.0,
            max_value=15.0,
            value=st.session_state.dead_load,
            step=0.5,
            key="load_dl",
            help="Structural self-weight and permanent fixtures."
        )
    with col2:
        st.session_state.live_load = st.number_input(
            "Live Load",
            min_value=0.5,
            max_value=15.0,
            value=st.session_state.live_load,
            step=0.1,
            disabled=(occupancy != "Custom"),
            key="load_ll",
            help="Unreduced live load L_o. This will be automatically reduced based on ASCE 7-22 rules."
        )
    
    st.session_state.superimposed_dead = st.number_input(
        "Superimposed Dead",
        min_value=0.0,
        max_value=5.0,
        value=st.session_state.superimposed_dead,
        step=0.1,
        key="load_sdl"
    )
    
    st.caption("Roof Loads")
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.roof_dead = st.number_input(
            "Roof DL",
            min_value=1.0,
            max_value=10.0,
            value=st.session_state.roof_dead,
            step=0.5,
            key="load_rdl"
        )
    with col2:
        st.session_state.roof_live = st.number_input(
            "Roof LL",
            min_value=0.5,
            max_value=5.0,
            value=st.session_state.roof_live,
            step=0.1,
            key="load_rll",
            help="Live load on the roof. Note: ASCE 7-22 accumulation rules differ for roofs."
        )
    
    floor_loads = FloorLoads(
        dead_load_kPa=st.session_state.dead_load,
        live_load_kPa=st.session_state.live_load,
        superimposed_dead_kPa=st.session_state.superimposed_dead
    )
    
    roof_loads = RoofLoads(
        dead_load_kPa=st.session_state.roof_dead,
        live_load_kPa=st.session_state.roof_live
    )
    
    return floor_loads, roof_loads
