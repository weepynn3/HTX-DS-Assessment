# HTX-DS-Assessment Emergency Department Simulation

## Overview
This project simulates patient flow in an Emergency Department using a hybrid Discrete Event Simulation (DES) and Agent-Based Modeling (ABM) approach. It generates patient profiles, simulates their journey through ED resources, and produces summary statistics and charts.

## Setup

1. **Install Python 3.8+** (recommended).
2. **Install required libraries:**

   Open a terminal in this folder and run:
   ```
   pip install -r requirements.txt
   ```

## Running the Simulation

1. **Run the main simulation:**
   ```
   python Task3_Simulation.py
   ```
   This will generate:
   - `hybrid_ed_results.csv` (detailed patient-level results)
   - `all_statistics.csv` (summary KPIs)

## Files

- `Task3_Simulation.py` — Main simulation code.
- `requirements.txt` — Python dependencies.
- `README.md` — This documentation.

## Customization

- Edit parameters at the top of `Task3_Simulation.py` to change resource capacities, routing rules, and simulation settings.
- Set `MAX_PATIENTS` to limit the number of patients in a run.

## Output

- Patient-level and summary statistics in CSV format.



