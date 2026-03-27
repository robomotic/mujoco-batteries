"""
extrapolator.py
Extrapolates missing BatterySpecification fields in a battery JSON file using
standard electrochemical formulas.
"""

from __future__ import annotations
import os
import json
import argparse
import copy
from typing import Tuple, List

def extrapolate(data: dict) -> Tuple[dict, List[str]]:
    """
    Given a battery data dict, compute and fill in missing fields using formulas.
    """
    updated = copy.deepcopy(data)
    derived = []

    def _get(key):
        return updated.get(key)

    # 1. Derived Voltages (Pack level)
    series = _get("cells_series")
    if series is not None:
        # Nominal Voltage
        if _get("nominal_voltage") is None:
            cell_v = _get("nominal_cell_voltage")
            if cell_v is not None:
                updated["nominal_voltage"] = round(series * cell_v, 2)
                derived.append("nominal_voltage")
                print(f"  [DERIVED] nominal_voltage = {updated['nominal_voltage']}V")

        # Max Voltage
        if _get("max_voltage") is None:
            cell_v_max = _get("max_cell_voltage")
            if cell_v_max is not None:
                updated["max_voltage"] = round(series * cell_v_max, 2)
                derived.append("max_voltage")
                print(f"  [DERIVED] max_voltage = {updated['max_voltage']}V")

        # Min Voltage
        if _get("min_voltage") is None:
            cell_v_min = _get("min_cell_voltage")
            if cell_v_min is not None:
                updated["min_voltage"] = round(series * cell_v_min, 2)
                derived.append("min_voltage")
                print(f"  [DERIVED] min_voltage = {updated['min_voltage']}V")

    # 2. Energy (Wh)
    if _get("energy_wh") is None:
        nom_v = _get("nominal_voltage")
        cap_ah = _get("capacity_ah")
        if nom_v is not None and cap_ah is not None:
            updated["energy_wh"] = round(nom_v * cap_ah, 2)
            derived.append("energy_wh")
            print(f"  [DERIVED] energy_wh = {updated['energy_wh']}Wh")

    # 3. C-Ratings
    cap_ah = _get("capacity_ah")
    if cap_ah and cap_ah > 0:
        # Continuous C-rating
        if _get("c_rating_continuous") is None:
            max_cont_i = _get("max_continuous_current")
            if max_cont_i is not None:
                updated["c_rating_continuous"] = round(max_cont_i / cap_ah, 2)
                derived.append("c_rating_continuous")
                print(f"  [DERIVED] c_rating_continuous = {updated['c_rating_continuous']}C")

        # Burst C-rating
        if _get("c_rating_burst") is None:
            max_burst_i = _get("max_burst_current")
            if max_burst_i is not None:
                updated["c_rating_burst"] = round(max_burst_i / cap_ah, 2)
                derived.append("c_rating_burst")
                print(f"  [DERIVED] c_rating_burst = {updated['c_rating_burst']}C")

    # ------------------------------------------------------------------
    # Apply Schema Defaults for Optional/Metadata Fields
    # ------------------------------------------------------------------

    DEFAULTS = {
        "burst_duration": 10.0,
        "min_soc": 0.2,
        "max_soc": 1.0,
        "cell_balance_tolerance": 0.05,
        "ambient_temperature": 25.0,
        "internal_resistance_temp_coeff": 0.0005,
        "protocol": "None",
        "mass_kg": 0.0,
    }

    for key, default in DEFAULTS.items():
        if key not in updated or updated[key] is None:
            updated[key] = default
            derived.append(key)
            print(f"  [DEFAULT] {key} = {default}")

    return updated, derived

def process_file(path: str, dry_run: bool = False) -> bool:
    print(f"\nProcessing: {path}")
    try:
        with open(path, "r") as f:
            data = json.load(f)
    except Exception as e:
        print(f"  [ERROR] Cannot read file: {e}")
        return False

    updated, derived = extrapolate(data)
    if not derived:
        print("  [OK] No missing fields detected.")
        return True

    if dry_run:
        print(f"  [DRY-RUN] Would add/fill {len(derived)} field(s)")
    else:
        with open(path, "w") as f:
            json.dump(updated, f, indent=4)
        print(f"  [SAVED] {len(derived)} field(s) updated.")
    return True

def main():
    parser = argparse.ArgumentParser(description="Extrapolate missing BatterySpecification fields.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", "-i", help="Path to single battery JSON.")
    group.add_argument("--all", action="store_true", help="Process all JSONs.")
    parser.add_argument("--root", default="battery_assets", help="Root search directory.")
    parser.add_argument("--dry-run", action="store_true", help="Don't save changes.")
    args = parser.parse_args()

    if args.input:
        process_file(args.input, args.dry_run)
    else:
        for root, _, files in os.walk(args.root):
            for file in files:
                if file.endswith(".json"):
                    process_file(os.path.join(root, file), args.dry_run)

if __name__ == "__main__":
    main()
