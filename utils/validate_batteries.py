from __future__ import annotations
import os
import json
import argparse
from dataclasses import dataclass, fields, field
from typing import Optional, Any, Tuple, List, Dict, Union

@dataclass
class BatterySpecification:
    # ============================================================================
    # REQUIRED FIELDS (physics-critical parameters)
    # ============================================================================

    # Identity (required)
    battery_id: str                              # "unitree_g1_9ah"
    manufacturer: str                          # "Unitree Robotics"
    model: str                                 # "G1 High-Performance Li-ion Battery"
    chemistry: str                             # "Li-ion", "LiFePO4", etc.

    # Cell Configuration (required)
    cells_series: int                          # Number of cells in series (e.g., 6 for 6S)
    cells_parallel: int                       # Number of cells in parallel (e.g., 1)

    # Electrical Properties (required - cell level)
    nominal_cell_voltage: float                # V
    max_cell_voltage: float                    # V (fully charged)
    min_cell_voltage: float                    # V (fully discharged)
    
    # Electrical Properties (required - pack level)
    capacity_ah: float                         # Ah
    internal_resistance: float                 # Ω
    max_continuous_current: float             # A
    max_burst_current: float                  # A
    
    # Thermal Properties (required)
    thermal_capacity: float                   # J/K
    thermal_resistance: float                 # K/W
    max_temperature: float                    # °C
    min_temperature: float                    # °C

    # ============================================================================
    # OPTIONAL FIELDS (metadata and derived constants)
    # ============================================================================

    # Pack Voltage (optional - can be derived)
    nominal_voltage: Optional[float] = None
    max_voltage: Optional[float] = None
    min_voltage: Optional[float] = None
    min_operating_voltage: Optional[float] = None

    # Performance Characteristics (optional)
    burst_duration: float = 10.0               # s
    c_rating_continuous: Optional[float] = None
    c_rating_burst: Optional[float] = None
    energy_wh: Optional[float] = None
    
    # Curves (optional - for high fidelity simulation)
    internal_resistance_soc_curve: Optional[List[List[float]]] = None
    ocv_curve: Optional[List[List[float]]] = None
    
    # Limits and Tolerances (optional)
    min_soc: float = 0.2
    max_soc: float = 1.0
    cell_balance_tolerance: float = 0.05
    
    # Physical Properties (optional)
    mass_kg: float = 0.0
    volume_liters: Optional[float] = None
    dimensions: Optional[List[float]] = None   # [L, W, H] in mm
    weight: Optional[float] = None             # redundant with mass_kg but kept for compatibility
    
    # Thermal/Environment (optional)
    ambient_temperature: float = 25.0
    internal_resistance_temp_coeff: float = 0.0005
    
    # 3D Assets (optional)
    step_file: Optional[str] = None
    stl_file: Optional[str] = None

    # Communication (optional)
    protocol: str = "None"
    protocol_params: Optional[Dict] = None

def validate_battery(file_path: str) -> bool:
    print(f"Validating {file_path}...")
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
    except Exception as e:
        print(f"  [ERROR] Failed to parse JSON: {e}")
        return False

    spec_fields = {f.name: f.type for f in fields(BatterySpecification)}
    
    # Identify required fields (those without a default value)
    # In dataclasses, fields with a default value have a default factory or default value.
    # We can check if the field has a default value by looking at field().default.
    required_fields = []
    for f in fields(BatterySpecification):
        if f.default == field().default and f.default_factory == field().default_factory:
            required_fields.append(f.name)

    # Check for missing required fields
    missing_required = []
    for field_name in required_fields:
        if field_name not in data:
            missing_required.append(field_name)

    if missing_required:
        print(f"  [ERROR] Missing required fields: {', '.join(missing_required)}")
        # return False # We might want to allow it to continue to show more errors

    # Check for extra fields
    extra = set(data.keys()) - set(spec_fields.keys())
    if extra:
        print(f"  [WARNING] Extra fields detected: {', '.join(extra)}")

    # Type checking and None checking
    success = True if not missing_required else False
    if not missing_required:
        success = True

    for field_name, value in data.items():
        if field_name in spec_fields:
            if value is None:
                if field_name in required_fields:
                    print(f"  [WARNING] Required field '{field_name}' is null. Please provide this value manually.")
                    success = False
                continue
            
            # Simple type check (can be improved)
            expected_type = spec_fields[field_name]
            # Handle Optional and Union types if needed, but for now basic check
            # if not isinstance(value, expected_type):
            #     print(f"  [WARNING] Type mismatch for {field_name}: expected {expected_type}, got {type(value)}")
    
    if success:
        print(f"  [SUCCESS] {file_path} is valid.")
    else:
        print(f"  [FAILED] {file_path} has validation errors.")
    
    return success

def main():
    parser = argparse.ArgumentParser(description="Validate battery JSON files against the BatterySpecification schema.")
    parser.add_argument("--root", type=str, default="battery_assets", help="Root directory to search for battery assets.")
    parser.add_argument("--file", type=str, help="Specific file to validate.")
    args = parser.parse_args()

    if args.file:
        validate_battery(args.file)
    else:
        root_dir = args.root
        if not os.path.exists(root_dir):
            print(f"Directory {root_dir} not found.")
            return

        for root, _, files in os.walk(root_dir):
            for file in files:
                if file.endswith(".json"):
                    validate_battery(os.path.join(root, file))

if __name__ == "__main__":
    main()
