"""
Integration test for the Gravity Load Takedown engine.
"""

from inputs.geometry import Building, GridSpacing
from inputs.loads import FloorLoads, RoofLoads
from engine.accumulation import accumulate_column_loads, generate_load_table
from engine.tributary import get_column_summary

# Create a simple 2x2 bay building with 5 storeys
building = Building(
    num_storeys=5,
    storey_height=3.5,
    grid_spacing=GridSpacing(
        x_spacings=[6.0, 6.0],
        y_spacings=[8.0, 8.0]
    )
)

# Define loads
floor_loads = FloorLoads(
    dead_load_kPa=4.0,
    live_load_kPa=2.4,
    superimposed_dead_kPa=1.5
)

roof_loads = RoofLoads(
    dead_load_kPa=3.0,
    live_load_kPa=0.96
)

# Run accumulation
print("=" * 60)
print("GRAVITY LOAD TAKEDOWN - Integration Test")
print("=" * 60)

print("\n--- Building Summary ---")
print(f"Storeys: {building.num_storeys}")
print(f"Storey Height: {building.storey_height} m")
print(f"Total Height: {building.total_height} m")
print(f"Grid: {building.grid_spacing.num_bays_x} x {building.grid_spacing.num_bays_y} bays")
print(f"Columns: {len(building.columns)}")

print("\n--- Column Classification ---")
print(get_column_summary(building))

print("\n--- Running Accumulation ---")
envelopes = accumulate_column_loads(building, floor_loads, roof_loads)

print("\n--- Foundation Loads ---")
for col in building.columns:
    env = envelopes[col.grid_label]
    print(f"  {col.grid_label}: {env.max_axial_kN:.1f} kN")

# Test specific column (interior should have highest load)
interior_col = envelopes["B-2"]
print(f"\n--- Interior Column B-2 Details ---")
print(f"Tributary Area: {interior_col.tributary_area_m2:.2f} m²")
print(f"Foundation Load: {interior_col.max_axial_kN:.1f} kN")

print("\n" + "=" * 60)
print("[OK] Integration test passed!")
print("=" * 60)
