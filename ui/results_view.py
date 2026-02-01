import streamlit as st
import pandas as pd
from outputs.plots import (
    plot_tributary_areas,
    plot_storey_loads,
    plot_load_reduction_comparison,
    plot_3d_building_loads,
    plot_axial_accumulation
)

def render_results():
    """Renders the results display in the main area."""
    if not st.session_state.calculated or not st.session_state.results:
        st.info("Run analysis to see results.")
        return

    results = st.session_state.results
    df = results['df']
    stats = results['stats']
    building = results['building']
    envelopes = results['envelopes']

    # Tabs for different views
    tab_summary, tab_table, tab_viz, tab_export = st.tabs(["📊 Summary", "📋 Results", "📈 Visualizations", "💾 Export"])

    with tab_summary:
        st.subheader("Results Summary")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Max Column Load", f"{stats['max_load']:.1f} kN")
        with col2:
            st.metric("Min Column Load", f"{stats['min_load']:.1f} kN")
        with col3:
            st.metric("Total Building Load", f"{stats['total_load']:.0f} kN")
        with col4:
            st.metric("Avg LL Reduction", f"{stats['avg_reduction']:.1f}%")
        
        st.caption(f"Calculation completed in {stats['calc_time']:.3f}s")
        
        with st.expander("📝 Engineering Assumptions & Basis"):
            st.info("""
            **Analysis Engine (v1.0):**
            - **Codes**: ASCE 7-2022 Section 4.7 (Live Load Reduction).
            - **Reduction**: Applied per Eq. 4.7-1: $L = L_o [0.25 + 4.57/\\sqrt{K_{LL} A_T}]$.
            - **Limits**: $0.4 L_o$ for multi-storey, $0.5 L_o$ for single storey.
            - **Live Loads**: Reduction not applied to Roof LL or loads > 4.79 kPa.
            - **Geometry**: Rectangular grid with straight columns (no transfers).
            """)

    with tab_table:
        st.subheader("Column Axial Loads at Foundation")
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                'Total (kN)': st.column_config.NumberColumn(format="%.1f")
            }
        )
        
        st.subheader("Level-by-Level Breakdown")
        selected_col = st.selectbox(
            "Select Column for Detail",
            [c.grid_label for c in building.columns],
            key="results_col_select"
        )
        
        if selected_col:
            envelope = envelopes[selected_col]
            level_data = []
            for level in range(building.num_storeys, -1, -1):
                load = envelope.get_load_at_level(level)
                level_name = "Roof" if level == building.num_storeys else f"Level {level}"
                level_data.append({
                    'Level': level_name,
                    'Floors Supported': load.floors_supported,
                    'Dead (kN)': round(load.dead_kN, 1),
                    'Live Unreduced (kN)': round(load.live_unreduced_kN, 1),
                    'Live Reduced (kN)': round(load.live_reduced_kN, 1),
                    'Total (kN)': round(load.total_reduced_kN, 1),
                })
            st.dataframe(pd.DataFrame(level_data), use_container_width=True, hide_index=True)
            
            # Add accumulation chart
            st.markdown(f"**Axial Load Accumulation - {selected_col}**")
            fig_acc = plot_axial_accumulation(envelope, building)
            st.plotly_chart(fig_acc, use_container_width=True)

    with tab_viz:
        st.subheader("Analysis Visualizations")
        
        # 3D Building View
        st.markdown("**3D Axial Load Distribution**")
        fig_3d = plot_3d_building_loads(envelopes, building)
        st.plotly_chart(fig_3d, use_container_width=True)
        
        st.divider()

        # Tributary area plot
        st.markdown("**Tributary Area Plan**")
        fig_trib = plot_tributary_areas(building)
        st.plotly_chart(fig_trib, use_container_width=True)
        
        st.divider()
        
        # Foundation loads bar chart
        st.markdown("**Foundation Loads by Column**")
        fig_loads = plot_storey_loads(envelopes, building)
        st.plotly_chart(fig_loads, use_container_width=True)
        
        st.divider()
        
        # Live load reduction comparison
        st.markdown("**Live Load Reduction Analysis**")
        fig_reduction = plot_load_reduction_comparison(envelopes, building)
        st.plotly_chart(fig_reduction, use_container_width=True)

    with tab_export:
        st.subheader("Professional Export Formats")
        
        from outputs.excel_export import export_to_excel_buffer, export_etabs_table_csv
        
        col1, col2, col3 = st.columns(3)
        
        project_slug = st.session_state.building_name.replace(' ', '_')
        
        with col1:
            # Enhanced Excel with Formatting
            excel_buffer = export_to_excel_buffer(envelopes, building, df)
            st.download_button(
                label="📊 Download Excel Report",
                data=excel_buffer,
                file_name=f"{project_slug}_calculation_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                help="High-fidelity Excel file with formatted breakdowns and top-10% column highlights."
            )
        
        with col2:
            # ETABS Import Format
            etabs_csv = export_etabs_table_csv(envelopes, building)
            st.download_button(
                label="🏗️ Download ETABS CSV",
                data=etabs_csv,
                file_name=f"{project_slug}_ETABS_import.csv",
                mime="text/csv",
                use_container_width=True,
                help="CSV formatted for direct database import into ETABS Axial Forces table."
            )
            
        with col3:
            # Simple Summary CSV
            csv = df.to_csv(index=False)
            st.download_button(
                label="📄 Download Summary CSV",
                data=csv,
                file_name=f"{project_slug}_summary.csv",
                mime="text/csv",
                use_container_width=True
            )
