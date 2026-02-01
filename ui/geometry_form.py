import streamlit as st
from inputs.geometry import Building, GridSpacing

def render_geometry_form():
    """
    Renders the geometry input form in the sidebar.
    Returns:
        dict: Session state updates or data.
    """
    st.subheader("📐 Grid Geometry")
    
    col1, col2 = st.columns(2)
    with col1:
        new_bays_x = st.number_input(
            "X Bays",
            min_value=1,
            max_value=10,
            value=st.session_state.num_bays_x,
            key="geom_bx",
            help="Number of spans in the X direction (Global X-axis)."
        )
    with col2:
        new_bays_y = st.number_input(
            "Y Bays",
            min_value=1,
            max_value=10,
            value=st.session_state.num_bays_y,
            key="geom_by",
            help="Number of spans in the Y direction (Global Y-axis)."
        )
    
    # Update spacings if bay count changed
    if new_bays_x != st.session_state.num_bays_x:
        st.session_state.num_bays_x = new_bays_x
        st.session_state.x_spacings = [6.0] * new_bays_x
        st.rerun()
    
    if new_bays_y != st.session_state.num_bays_y:
        st.session_state.num_bays_y = new_bays_y
        st.session_state.y_spacings = [8.0] * new_bays_y
        st.rerun()
    
    # Equal spacing toggles
    st.session_state.equal_spacing_x = st.checkbox(
        "Equal X spacing",
        value=st.session_state.equal_spacing_x,
        key="geom_eqx"
    )
    st.session_state.equal_spacing_y = st.checkbox(
        "Equal Y spacing",
        value=st.session_state.equal_spacing_y,
        key="geom_eqy"
    )
    
    # X Bay Spacings
    st.caption("X Bay Spacings (m)")
    if st.session_state.equal_spacing_x:
        spacing = st.number_input(
            "All X bays",
            min_value=3.0,
            max_value=15.0,
            value=st.session_state.x_spacings[0],
            key="x_equal_val"
        )
        st.session_state.x_spacings = [spacing] * st.session_state.num_bays_x
    else:
        for i in range(st.session_state.num_bays_x):
            st.session_state.x_spacings[i] = st.number_input(
                f"Bay X{i+1}",
                min_value=3.0,
                max_value=15.0,
                value=st.session_state.x_spacings[i],
                key=f"x_bay_val_{i}"
            )
    
    # Y Bay Spacings
    st.caption("Y Bay Spacings (m)")
    if st.session_state.equal_spacing_y:
        spacing = st.number_input(
            "All Y bays",
            min_value=3.0,
            max_value=15.0,
            value=st.session_state.y_spacings[0],
            key="y_equal_val"
        )
        st.session_state.y_spacings = [spacing] * st.session_state.num_bays_y
    else:
        for i in range(st.session_state.num_bays_y):
            st.session_state.y_spacings[i] = st.number_input(
                f"Bay Y{i+1}",
                min_value=3.0,
                max_value=15.0,
                value=st.session_state.y_spacings[i],
                key=f"y_bay_val_{i}"
            )
    
    return {
        'num_storeys': st.session_state.num_storeys,
        'storey_height': st.session_state.storey_height,
        'grid_spacing': GridSpacing(
            x_spacings=st.session_state.x_spacings.copy(),
            y_spacings=st.session_state.y_spacings.copy()
        )
    }

def render_project_setup():
    """Renders the project setup form section."""
    st.subheader("📋 Project Setup")
    
    st.session_state.building_name = st.text_input(
        "Building Name",
        value=st.session_state.building_name,
        key="proj_name"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.num_storeys = st.number_input(
            "Storeys",
            min_value=1,
            max_value=100,
            value=st.session_state.num_storeys,
            key="proj_storeys",
            help="Total number of floors including the roof."
        )
    with col2:
        st.session_state.storey_height = st.number_input(
            "Height (m)",
            min_value=2.5,
            max_value=10.0,
            value=st.session_state.storey_height,
            step=0.1,
            key="proj_height",
            help="Typical height between floors for all storeys."
        )
