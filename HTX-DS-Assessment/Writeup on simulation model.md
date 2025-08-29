## e) Simulation Model Algorithm & Output Interpretation

### Simulation Model Algorithm

This simulation uses a hybrid **Discrete Event Simulation (DES)** and **Agent-Based Modeling (ABM)** approach to model patient flow in an Emergency Department (ED):

1. **Patient Generation (ABM):**
   - Patients arrive stochastically, with inter-arrival times drawn from an exponential distribution.
   - Each patient is assigned a severity level (1=critical, 2=urgent, 3=non-urgent) and a patience threshold (how long they are willing to wait before leaving).
   - Severity and patience are generated using a dedicated random number generator to ensure consistent patient profiles across scenarios.

2. **Routing Decision (Triage):**
   - By default, severity 1 and 2 patients are routed to Main ED, while severity 3 patients go to Fast Track.
   - If `ALLOW_FT_FOR_SEV2` is enabled, some severity-2 patients may be routed to Fast Track based on their severity draw and the `SEV_LEVEL_FOR_FT` threshold.

3. **Resource Queues (DES):**
   - Patients request doctor and nurse resources in their assigned path (Main ED or Fast Track).
   - If resources are unavailable, patients wait in queue up to their patience limit. If exceeded, they leave without being seen (LWBS).

4. **Service and Outcomes:**
   - Once resources are available, patients receive treatment. Service times depend on severity and path.
   - Some patients may require lab tests or admission, with probabilities based on severity.
   - All relevant timestamps and outcomes are recorded for each patient.

5. **Data Collection:**
   - The simulation records detailed patient-level data (arrival time, severity, path, wait time, service time, total time, LWBS status, etc.).
   - Summary statistics and key performance indicators (KPIs) are computed at the end of each run.

### How to Interpret Simulation Outputs

- **hybrid_ed_results.csv:**  
  Contains detailed records for each patient, including:
  - `arrival_time`: When the patient arrived.
  - `severity`: Triage severity level.
  - `patience`: Maximum wait time before LWBS.
  - `path`: Assigned ED path (MainED or FastTrack).
  - `wait_time`: Time spent waiting for resources.
  - `service_time`: Time spent receiving care.
  - `total_time`: Total time in ED.
  - `did_lab`, `admitted`, `lwbs`: Flags for lab, admission, and LWBS status.

- **all_statistics.csv:**  
  Provides summary KPIs, such as:
  - Total patients seen
  - LWBS count and rate
  - Average wait and total times (overall and by path)
  - Breakdown by severity (counts, average wait, LWBS rate)

**Interpretation Tips:**
- Use the summary statistics to compare scenarios (e.g., changes in LWBS rate or average wait time when routing rules or resource levels are adjusted).
- The patient-level data allows for deeper analysis, such as identifying bottlenecks or understanding the experience of different severity groups.
- Visualizations help communicate the impact of operational changes and highlight areas for improvement in ED