"""
ASCE 7-22 Live Load Reduction Validation Benchmarks
--------------------------------------------------
Compares engine-calculated reduction factors against manual hand-calculations.
"""

import sys
import os
from dataclasses import dataclass
from typing import List

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from inputs.geometry import Building, GridSpacing, Column
from inputs.loads import FloorLoads, RoofLoads
from engine.accumulation import accumulate_column_loads
from engine.tributary import assign_tributary_areas

@dataclass
class Benchmark:
    name: str
    column_label: str
    num_storeys: int
    tributary_area: float
    expected_R: float # Expected Live Load Reduction Factor
    tolerance: float = 0.005

def run_benchmarks():
    print("=" * 60)
    print(" ASCE 7-22 LIVE LOAD REDUCTION VALIDATION")
    print("=" * 60)

    # Manual Benchmarks (based on ASCE 7-22 Eq 4.7-1)
    # R = [0.25 + 4.57 / sqrt(K_LL * AT_total)]
    # For 5-storey building: AT_total = AT * 5
    
    # Case 1: Interior Column, 6x6m grid, 5 storeys
    # AT_total = 36 * 5 = 180 m2. K_LL = 4. K_LL * AT_total = 720 m2.
    # R = [0.25 + 4.57 / sqrt(720)] = 0.25 + 0.1703 = 0.4203
    # Note: Engine might result in 0.42 or 0.4 depending on exact 4.57 value used.
    
    benchmarks = [
        Benchmark("Interior Column (5-Story)", "B-2", 5, 36.0, 0.4203),
        # Case 2: Edge Column, 6x6m grid, 5 storeys
        # AT_total = 18 * 5 = 90 m2. K_LL = 4. K_LL * AT_total = 360 m2.
        # R = [0.25 + 4.57 / sqrt(360)] = 0.25 + 0.2408 = 0.4908
        Benchmark("Edge Column (5-Story)", "A-2", 5, 18.0, 0.4908),
        # Case 3: Corner Column, 6x6m grid, 5 storeys
        # AT_total = 9 * 5 = 45 m2. K_LL = 4. K_LL * AT_total = 180 m2.
        # R = [0.25 + 4.57 / sqrt(180)] = 0.25 + 0.3406 = 0.5906
        Benchmark("Corner Column (5-Story)", "A-1", 5, 9.0, 0.5906),
    ]

    # Setup Building
    grid = GridSpacing(x_spacings=[6.0, 6.0], y_spacings=[6.0, 6.0])
    building = Building(num_storeys=5, storey_height=3.5, grid_spacing=grid, name="Benchmark Building")
    
    floor_loads = FloorLoads(dead_load_kPa=4.0, live_load_kPa=2.4) # 2.4 kPa allows reduction
    roof_loads = RoofLoads(dead_load_kPa=3.0, live_load_kPa=1.0) # Roof live not reduced by this rule
    
    # Calculate
    envelopes = accumulate_column_loads(building, floor_loads, roof_loads)
    trib_areas = assign_tributary_areas(building)

    passed_count = 0
    for b in benchmarks:
        env = envelopes[b.column_label]
        load_at_base = env.get_load_at_level(0)
        
        # Engine calculated R
        actual_R = load_at_base.live_reduced_kN / load_at_base.live_unreduced_kN if load_at_base.live_unreduced_kN > 0 else 1.0
        actual_area = trib_areas[b.column_label]
        
        diff = abs(actual_R - b.expected_R)
        area_diff = abs(actual_area - b.tributary_area)
        
        status = "PASS" if diff <= b.tolerance else "FAIL"
        if status == "PASS": passed_count += 1
        
        print(f"\nBenchmark: {b.name}")
        print(f"  Column: {b.column_label}")
        print(f"  Tributary Area: {actual_area:.2f} m2 (Expected {b.tributary_area:.2f}, Diff {area_diff:.3f})")
        print(f"  Red. Factor R : {actual_R:.4f} (Expected {b.expected_R:.4f}, Diff {diff:.4f})")
        print(f"  Result: {status}")

    print("\n" + "=" * 60)
    print(f" FINAL SUMMARY: {passed_count}/{len(benchmarks)} Benchmarks Passed")
    print("=" * 60)
    
    if passed_count < len(benchmarks):
        sys.exit(1)

if __name__ == "__main__":
    run_benchmarks()
