"""
Plots Module
============
Plotly-based visualizations for gravity load takedown results.

Functions:
    - plot_tributary_areas: Interactive tributary area diagram
    - plot_axial_accumulation: Axial load accumulation chart
    - plot_storey_loads: Storey-wise load bar chart
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List

from inputs.geometry import Building, Column, ColumnType
from engine.tributary import assign_tributary_areas, calculate_tributary_polygon
from engine.accumulation import ColumnAxialEnvelope


def plot_tributary_areas(building: Building) -> go.Figure:
    """
    Create interactive plot of building grid with tributary areas.
    
    Features:
    - Column positions marked
    - Tributary area polygons colored by type
    - Hover info with area values
    
    Args:
        building: Building geometry
        
    Returns:
        Plotly Figure object
    """
    fig = go.Figure()
    
    # Assign areas and types
    areas = assign_tributary_areas(building)
    
    # Color mapping
    colors = {
        ColumnType.INTERIOR: 'rgba(99, 110, 250, 0.3)',
        ColumnType.EDGE: 'rgba(239, 85, 59, 0.3)',
        ColumnType.CORNER: 'rgba(0, 204, 150, 0.3)',
    }
    
    border_colors = {
        ColumnType.INTERIOR: 'rgb(99, 110, 250)',
        ColumnType.EDGE: 'rgb(239, 85, 59)',
        ColumnType.CORNER: 'rgb(0, 204, 150)',
    }
    
    # Draw tributary areas
    for column in building.columns:
        polygon = calculate_tributary_polygon(column, building)
        x, y = polygon.exterior.xy
        
        fig.add_trace(go.Scatter(
            x=list(x),
            y=list(y),
            fill='toself',
            fillcolor=colors[column.column_type],
            line=dict(color=border_colors[column.column_type], width=1),
            name=column.grid_label,
            text=f"{column.grid_label}<br>Type: {column.column_type.value}<br>Area: {areas[column.grid_label]:.2f} m²",
            hoverinfo='text',
            showlegend=False,
        ))
    
    # Draw column points
    interior_cols = [c for c in building.columns if c.column_type == ColumnType.INTERIOR]
    edge_cols = [c for c in building.columns if c.column_type == ColumnType.EDGE]
    corner_cols = [c for c in building.columns if c.column_type == ColumnType.CORNER]
    
    for cols, name, color in [
        (interior_cols, 'Interior', 'rgb(99, 110, 250)'),
        (edge_cols, 'Edge', 'rgb(239, 85, 59)'),
        (corner_cols, 'Corner', 'rgb(0, 204, 150)'),
    ]:
        if cols:
            fig.add_trace(go.Scatter(
                x=[c.x for c in cols],
                y=[c.y for c in cols],
                mode='markers+text',
                marker=dict(size=12, color=color, symbol='square'),
                text=[c.grid_label for c in cols],
                textposition='top center',
                name=name,
            ))
    
    # Grid lines
    grid = building.grid_spacing
    x_lines = [0.0]
    for spacing in grid.x_spacings:
        x_lines.append(x_lines[-1] + spacing)
    
    y_lines = [0.0]
    for spacing in grid.y_spacings:
        y_lines.append(y_lines[-1] + spacing)
    
    for x in x_lines:
        fig.add_vline(x=x, line_dash="dot", line_color="gray", opacity=0.5)
    for y in y_lines:
        fig.add_hline(y=y, line_dash="dot", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title="Tributary Area Plan",
        xaxis_title="X (m)",
        yaxis_title="Y (m)",
        yaxis_scaleanchor="x",
        yaxis_scaleratio=1,
        showlegend=True,
        legend=dict(x=1.02, y=1),
        margin=dict(l=50, r=150, t=50, b=50),
    )
    
    return fig


def plot_3d_building_loads(
    envelopes: Dict[str, ColumnAxialEnvelope],
    building: Building
) -> go.Figure:
    """
    Create a 3D visualization of the building grid with axial loads.
    Columns are shown as lines with color indicating load magnitude.
    
    Args:
        envelopes: All column envelopes
        building: Building geometry
        
    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    # Track max load for color scale normalization
    all_loads = []
    for env in envelopes.values():
        for load in env.loads_by_level.values():
            all_loads.append(load.total_reduced_kN)
    max_load = max(all_loads) if all_loads else 1.0

    # Draw Columns as lines
    for column in building.columns:
        env = envelopes[column.grid_label]
        
        z_vals = []
        x_vals = []
        y_vals = []
        loads = []
        
        for level in range(building.num_storeys + 1):
            load = env.get_load_at_level(level)
            z_vals.append(level * building.storey_height)
            x_vals.append(column.x)
            y_vals.append(column.y)
            loads.append(load.total_reduced_kN)
            
        fig.add_trace(go.Scatter3d(
            x=x_vals, y=y_vals, z=z_vals,
            mode='lines+markers',
            line=dict(
                color=loads,
                colorscale='Viridis',
                width=8,
                showscale=(column == building.columns[0]) # Show scale only once
            ),
            marker=dict(size=4, color='black'),
            name=column.grid_label,
            hoverinfo='text',
            text=[f"Col {column.grid_label}<br>Lvl {i}<br>Load {l:.1f} kN" for i, l in enumerate(loads)]
        ))

    # Add floor planes (faint wireframes)
    grid = building.grid_spacing
    x_grid = [0.0]
    for s in grid.x_spacings: x_grid.append(x_grid[-1] + s)
    y_grid = [0.0]
    for s in grid.y_spacings: y_grid.append(y_grid[-1] + s)

    for level in range(building.num_storeys + 1):
        z = level * building.storey_height
        for x in x_grid:
            fig.add_trace(go.Scatter3d(
                x=[x, x], y=[y_grid[0], y_grid[-1]], z=[z, z],
                mode='lines', line=dict(color='rgba(100,100,100,0.2)', width=1),
                showlegend=False, hoverinfo='none'
            ))
        for y in y_grid:
            fig.add_trace(go.Scatter3d(
                x=[x_grid[0], x_grid[-1]], y=[y, y], z=[z, z],
                mode='lines', line=dict(color='rgba(100,100,100,0.2)', width=1),
                showlegend=False, hoverinfo='none'
            ))

    fig.update_layout(
        title=f"3D Axial Load View: {building.name}",
        scene=dict(
            xaxis_title="X (m)",
            yaxis_title="Y (m)",
            zaxis_title="Elevation (m)",
            aspectmode='data'
        ),
        margin=dict(l=0, r=0, b=0, t=40)
    )
    
    return fig


def plot_axial_accumulation(
    envelope: ColumnAxialEnvelope,
    building: Building
) -> go.Figure:
    """
    Create axial load accumulation diagram for a column.
    
    Features:
    - Shaded area between unreduced and reduced live loads
    - Professional styling
    
    Args:
        envelope: Column axial envelope
        building: Building geometry
        
    Returns:
        Plotly Figure object
    """
    levels = []
    dead_loads = []
    live_unreduced = []
    live_reduced = []
    total_reduced = []
    
    for level in range(building.num_storeys, -1, -1):
        load = envelope.get_load_at_level(level)
        level_name = "Roof" if level == building.num_storeys else f"L{level}"
        levels.append(level_name)
        dead_loads.append(load.dead_kN)
        live_unreduced.append(load.live_unreduced_kN)
        live_reduced.append(load.live_reduced_kN)
        total_reduced.append(load.total_reduced_kN)
    
    fig = go.Figure()
    
    # Dead Load
    fig.add_trace(go.Scatter(
        x=dead_loads, y=levels,
        mode='lines+markers', name='Dead Load',
        line=dict(color='rgb(55, 83, 109)', width=3),
        marker=dict(size=8),
    ))
    
    # Shaded Area for Reduction
    fig.add_trace(go.Scatter(
        x=live_unreduced, y=levels,
        mode='lines', name='Unreduced Live',
        line=dict(width=0),
        showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=live_reduced, y=levels,
        mode='lines', name='ASCE 7-22 Reduction',
        fill='tonextx',
        fillcolor='rgba(0, 204, 150, 0.2)',
        line=dict(width=0)
    ))

    fig.add_trace(go.Scatter(
        x=live_unreduced, y=levels,
        mode='lines+markers', name='Live (Unreduced)',
        line=dict(color='rgb(239, 85, 59)', width=2, dash='dash'),
        marker=dict(size=6),
    ))
    
    fig.add_trace(go.Scatter(
        x=live_reduced, y=levels,
        mode='lines+markers', name='Live (Reduced)',
        line=dict(color='rgb(0, 204, 150)', width=3),
        marker=dict(size=8),
    ))

    fig.add_trace(go.Scatter(
        x=total_reduced, y=levels,
        mode='lines+markers', name='Total Logged (1.2D + 1.6L)',
        line=dict(color='rgb(255, 255, 255)', width=4), # Assuming dark theme context
        marker=dict(size=10, symbol='diamond'),
        visible='legendonly' # Hide by default to keep clean
    ))
    
    fig.update_layout(
        title=f"Axial Load Accumulation - Column {envelope.column_label}",
        xaxis_title="Axial Load (kN)",
        yaxis_title="Level",
        yaxis=dict(autorange='reversed'),
        legend=dict(x=1.02, y=1),
        margin=dict(l=50, r=150, t=50, b=50),
        hovermode="y unified"
    )
    
    return fig


def plot_storey_loads(
    envelopes: Dict[str, ColumnAxialEnvelope],
    building: Building
) -> go.Figure:
    """
    Create bar chart comparing loads across all columns at foundation.
    
    Args:
        envelopes: All column envelopes
        building: Building geometry
        
    Returns:
        Plotly Figure object
    """
    labels = []
    dead_loads = []
    live_loads = []
    types = []
    
    for column in building.columns:
        envelope = envelopes[column.grid_label]
        foundation = envelope.get_load_at_level(0)
        
        labels.append(column.grid_label)
        dead_loads.append(foundation.dead_kN)
        live_loads.append(foundation.live_reduced_kN)
        types.append(column.column_type.value)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=labels,
        y=dead_loads,
        name='Dead Load',
        marker_color='rgb(55, 83, 109)',
    ))
    
    fig.add_trace(go.Bar(
        x=labels,
        y=live_loads,
        name='Live Load (Reduced)',
        marker_color='rgb(0, 204, 150)',
    ))
    
    fig.update_layout(
        title="Foundation Loads by Column",
        xaxis_title="Column",
        yaxis_title="Axial Load (kN)",
        barmode='stack',
        legend=dict(x=1.02, y=1),
        margin=dict(l=50, r=150, t=50, b=50),
    )
    
    return fig


def plot_load_reduction_comparison(
    envelopes: Dict[str, ColumnAxialEnvelope],
    building: Building
) -> go.Figure:
    """
    Compare unreduced vs reduced live loads for all columns.
    
    Args:
        envelopes: All column envelopes
        building: Building geometry
        
    Returns:
        Plotly Figure object
    """
    labels = []
    unreduced = []
    reduced = []
    reduction_pct = []
    
    for column in building.columns:
        envelope = envelopes[column.grid_label]
        foundation = envelope.get_load_at_level(0)
        
        labels.append(column.grid_label)
        unreduced.append(foundation.live_unreduced_kN)
        reduced.append(foundation.live_reduced_kN)
        
        if foundation.live_unreduced_kN > 0:
            pct = (1 - foundation.live_reduced_kN / foundation.live_unreduced_kN) * 100
        else:
            pct = 0
        reduction_pct.append(pct)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Live Load Comparison", "Reduction Percentage"),
        column_widths=[0.6, 0.4]
    )
    
    fig.add_trace(go.Bar(
        x=labels,
        y=unreduced,
        name='Unreduced',
        marker_color='rgb(239, 85, 59)',
    ), row=1, col=1)
    
    fig.add_trace(go.Bar(
        x=labels,
        y=reduced,
        name='Reduced',
        marker_color='rgb(0, 204, 150)',
    ), row=1, col=1)
    
    fig.add_trace(go.Bar(
        x=labels,
        y=reduction_pct,
        name='Reduction %',
        marker_color='rgb(99, 110, 250)',
        text=[f"{p:.1f}%" for p in reduction_pct],
        textposition='outside',
        showlegend=False,
    ), row=1, col=2)
    
    fig.update_layout(
        title="Live Load Reduction Analysis (ASCE 7-22)",
        barmode='group',
        legend=dict(x=0.5, y=-0.15, orientation='h'),
        margin=dict(l=50, r=50, t=80, b=80),
    )
    
    fig.update_yaxes(title_text="Live Load (kN)", row=1, col=1)
    fig.update_yaxes(title_text="Reduction (%)", row=1, col=2)
    
    return fig
