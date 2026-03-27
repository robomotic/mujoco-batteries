![MuJoCo Batteries Banner](images/banner.png)

# MuJoCo Batteries Assets

This repository serves as the official battery and power source database for the **mjlab** project. Our goal is to provide a comprehensive, standardized, and easily accessible collection of battery specifications and simulation data for robotics applications, particularly for those using **MuJoCo**.

This database is a key part of the mjlab simulation environment, built according to the **[motor database design proposal](https://github.com/robomotic/mjlab/blob/feature/motor-database-extension/docs/motors/design-proposal.md)**.

## Repository Structure

The core of the repository is located in the `battery_assets/` directory.

### `battery_assets/`
Each subdirectory corresponds to a battery vendor:

- **Vendor Folder**: (e.g., `tattu/`, `samsung/`, `panasonic/`, `maxwell/`, etc.)
    - `info.md`: Contains a link to the vendor's official website.
    - `[battery_model].json`: Technical parameters including chemistry, nominal voltage, capacity, discharge rates, internal resistance, and physical dimensions.
    - `[model_id].step`: CAD geometry file.
    - `[model_id].stl`: Mesh file for simulation/visualization.

### `utils/`
Contains Python utilities for working with the battery database, including scripts for data validation, format conversion, and simulation integration.

For detailed instructions on how to properly model a battery, refer to the **[Example Model Battery Wiki](https://github.com/robomotic/mujoco-batteries/wiki/Example-Model-Battery)**.

## Battery Metadata Schema

The JSON files for each battery follow a structured schema for compatibility with simulation environments.

Example (`unitree/unitree_g1_9ah.json`):

```json
{
  "battery_id": "unitree_g1_9ah",
  "manufacturer": "Unitree Robotics",
  "model": "G1 High-Performance Li-ion Battery",
  "chemistry": "Li-ion",
  "cells_series": 6,
  "cells_parallel": 1,
  "nominal_cell_voltage": 3.6,
  "max_cell_voltage": 4.2,
  "min_cell_voltage": 2.5,
  "min_operating_voltage": 3.0,
  "capacity_ah": 9.0,
  "internal_resistance": 0.015,
  "max_continuous_current": 15.12,
  "max_burst_current": 30.0,
  "energy_wh": 199.8,
  "nominal_voltage": 21.6,
  "max_voltage": 25.2,
  "min_voltage": 15.0,
  "mass_kg": 1.2,
  "ocv_curve": [
    [0.0, 2.5],
    [0.1, 3.2],
    [0.5, 3.6],
    [1.0, 4.2]
  ]
}
```

## Tooling & Workflow

To maintain the quality and completeness of the battery database, the `utils/` directory contains tools to assist in creating and verifying assets.

### 1. `extrapolator.py`
Many vendor datasheets are missing critical fields. This script uses standard electro-chemical formulas to derive missing parameters (such as energy density, capacity in Wh, or peak discharge current) from the values you provide. It also fills in safe default values for categorical fields like connector types and protocols.

**When to use:** Run this immediately after creating a new JSON file with initial data from a datasheet.

```bash
# Run on a single file (always recommended to try --dry-run first)
python3 utils/extrapolator.py --input battery_assets/tattu/22000_6s.json

# Run on all assets in the repository
python3 utils/extrapolator.py --all
```

### 2. `validate_batteries.py`
Ensures that all JSON files match the required `BatterySpecification` schema, verifies data types, and flags missing values.

**When to use:** Run this to confirm your contribution is complete before submitting.

```bash
python3 utils/validate_batteries.py --root battery_assets
```

### 3. `update_info_md.py`
Automatically refreshes the `info.md` files in each vendor directory. It scans the JSON assets and generates status reports, highlighting missing fields and derived constants for each battery.

**When to use:** Run this final step to update the documentation within the folder.

```bash
python3 utils/update_info_md.py
```

---

## Contributing

To add a new vendor or battery asset, please **create an issue** in the repository first.

### Recommended Contribution Workflow (The "Standard Path"):
To ensure consistency and quality, please follow these steps in order:

1.  **Skeleton**: Create the vendor folder and an initial `.json` file with only the fields found on the datasheet.
2.  **Extrapolate**: Run `python3 utils/extrapolator.py --input <path_to_json>`. This will compute physics constants (Energy density, capacity Wh, etc.) and fill in standard defaults.
3.  **Manual Edit**: Open the updated JSON and manually fill in any values that the script marked as `null` (such as `cycle_life` or specialized sensor data) if they are available.
4.  **Validate**: Run `python3 utils/validate_batteries.py`. Your asset is ready when the summary reports `SUCCESS` for your file.
5.  **Document**: Run `python3 utils/update_info_md.py` to update the vendor's local `info.md` status page.
6.  **PR**: Submit your Pull Request with the JSON and any associated 3D models (`.step`/`.stl`).
