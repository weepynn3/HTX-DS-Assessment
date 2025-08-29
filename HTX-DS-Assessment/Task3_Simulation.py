import simpy
import random
import pandas as pd

# =========================
# Global Parameters
# =========================
RANDOM_SEED = 42
PATIENT_SEED = 101              # separate seed for patient attributes to generate patients data consistently
patient_rng = random.Random(PATIENT_SEED)                        

SIM_TIME = 24 * 60              # minutes (24 hours)
INTER_ARRIVAL = 10              # mean minutes between arrivals (Poisson arrivals)

# SCENARIO PARAMETERS
#BASELINE: FAST_TRACK_DOCTORS = 1, FAST_TRACK_NURSES = 1, MAIN_ED_DOCTORS = 3, MAIN_ED_NURSES = 3; ALLOW_FT_FOR_SEV2 = False # no severity-2 to Fast Track
#SIMULATION 1: HALF OF SEVERTIY LEVEL 2 PATIENTS GOES TO FAST TRACK: FAST_TRACK_DOCTORS = 1, FAST_TRACK_NURSES = 1, MAIN_ED_DOCTORS = 3, MAIN_ED_NURSES = 3; ALLOW_FT_FOR_SEV2 = True; SEV_LEVEL_FOR_FT = 0.3
#SIMULATION 2: DOUBLING OF CAPACITY IN MAIN ED: FAST_TRACK_DOCTORS = 1, FAST_TRACK_NURSES = 1, MAIN_ED_DOCTORS = 6, MAIN_ED_NURSES = 6; ALLOW_FT_FOR_SEV2 = False # no severity-2 to Fast Track

# Resource capacities
FAST_TRACK_DOCTORS = 1
FAST_TRACK_NURSES = 1
MAIN_ED_DOCTORS = 6
MAIN_ED_NURSES = 6

# Routing & behavior parameters
# Triage by severity (1=critical, 2=urgent, 3=non-urgent)
# Rule: severity 1–2 -> Main ED, severity 3 -> Fast Track (can be overridden by crowding)
ALLOW_FT_FOR_SEV2 = False      # if True, some severity-2 may be routed to Fast Track
SEV_LEVEL_FOR_FT = 0.3   # Change this value (level of severity-2 moving to Fast Track) when ALLOW_FT_FOR_SEV2 = True; 
                               # e.g., level 2 severity is between 0.1 (more severe) and 0.5 (less severe). 
                               # Choose a number between 0.1 and 0.5 to be more conservative

MAX_PATIENTS = None              # Set to None if I do not want to control the total number of patients that was seen in the simulation.

# ABM attributes (distributions for patient heterogeneity)
SEVERITY_WEIGHTS = [0.1, 0.4, 0.5]  # probability for [sev1, sev2, sev3]
PATIENCE_MIN_MAX = (20, 120)        # minutes tolerance to wait before LWBS

# Care process parameters (in minutes)
def draw_fast_track_service():     # light cases
    return random.uniform(10, 20)

def draw_main_ed_service(severity):
    # More severe cases tend to take longer
    base = {1: (30, 50), 2: (20, 40), 3: (15, 30)}[severity]
    return random.uniform(*base)

def draw_lab_time():
    return random.uniform(30, 60)

def draw_bed_hold_time():
    return random.uniform(60, 180)

# Probabilities conditioned on severity (more realistic than single global values)
def prob_lab(severity):
    return {1: 0.6, 2: 0.4, 3: 0.2}[severity]

def prob_admit(severity):
    return {1: 0.7, 2: 0.35, 3: 0.1}[severity]

# =========================
# Patient Agent (ABM layer)
# =========================
class Patient:
    """
    ABM-like patient with internal attributes and decisions,
    progressing through a DES environment with queues/resources.
    """
    _next_id = 1

    def __init__(self, env, rng):
        self.id = Patient._next_id
        Patient._next_id += 1

        self.env = env
        self.arrival_time = env.now

        # Internal attributes (ABM)
        self.r_severity = rng.random()  # Store the random draw for severity/routing
        self.severity = self._draw_severity(self.r_severity)       # 1 (highest priority) to 3
        self.patience = rng.uniform(*PATIENCE_MIN_MAX)  # minutes willing to wait

        # Lifecycle flags / outputs
        self.path = None            # "FastTrack" or "MainED"
        self.wait_time = 0.0
        self.service_time = 0.0
        self.total_time = 0.0
        self.did_lab = False
        self.admitted = False
        self.lwbs = False           # left without being seen
        self.started_service_at = None
        self.completed_at = None

    def _draw_severity(self, r):
        cut1 = SEVERITY_WEIGHTS[0]
        cut2 = SEVERITY_WEIGHTS[0] + SEVERITY_WEIGHTS[1]
        if r < cut1:
            return 1
        elif r < cut2:
            return 2
        return 3

def decide_path(patient):
    # Severity-based triage (clinical rule)
    if patient.severity <= 2 and not ALLOW_FT_FOR_SEV2:
        return "MainED"
    if patient.severity == 3:
        return "FastTrack"
    # For severity 2, use r_severity for routing if ALLOW_FT_FOR_SEV2 is True
    if patient.severity == 2 and ALLOW_FT_FOR_SEV2 and patient.r_severity > SEV_LEVEL_FOR_FT:
        return "FastTrack"
    return "MainED"
# =========================
# DES Processes (resources, queues, events)
# =========================
def patient_process(env, patient, ft_doc, ft_nurse, me_doc, me_nurse, results):
    """
    Full lifecycle for one patient agent through ED.
    Combines ABM (attributes/decisions) with DES (resources/queues).
    """
    # Triage (ABM rule -> DES routing)
    patient.path = decide_path(patient)

    # Choose resources
    if patient.path == "FastTrack":
        # Request both doctor & nurse (FCFS)
        with ft_doc.request(priority=patient.severity) as rdoc, ft_nurse.request(priority=patient.severity) as rnurse:
            # Wait until both available OR patience expires (reneging)
            got = yield (rdoc & rnurse) | env.timeout(patient.patience)
            if got == patient.env.timeout(patient.patience):
                patient.lwbs = True
                patient.total_time = env.now - patient.arrival_time
                results.append(_to_row(patient))
                return

            patient.started_service_at = env.now
            patient.wait_time = patient.started_service_at - patient.arrival_time

            # Service
            svc = draw_fast_track_service()
            yield env.timeout(svc)
            patient.service_time = svc

            # Complete
            patient.completed_at = env.now
            patient.total_time = env.now - patient.arrival_time

    else:
        # Main ED: doctors are prioritized by severity (1 highest)
        with me_doc.request(priority=patient.severity) as rdoc, me_nurse.request(priority=patient.severity) as rnurse:
            # Wait for both OR patience timeout
            got = yield (rdoc & rnurse) | env.timeout(patient.patience)
            if got == patient.env.timeout(patient.patience):
                patient.lwbs = True
                patient.total_time = env.now - patient.arrival_time
                results.append(_to_row(patient))
                return

            patient.started_service_at = env.now
            patient.wait_time = patient.started_service_at - patient.arrival_time

            # Core treatment
            svc = draw_main_ed_service(patient.severity)
            yield env.timeout(svc)
            patient.service_time = svc

            # Optional lab
            if random.random() < prob_lab(patient.severity):
                patient.did_lab = True
                yield env.timeout(draw_lab_time())

            # Discharge vs admit
            if random.random() < prob_admit(patient.severity):
                patient.admitted = True
                yield env.timeout(draw_bed_hold_time())

            patient.completed_at = env.now
            patient.total_time = env.now - patient.arrival_time

    # Record row
    results.append(_to_row(patient))


def _to_row(p):
    return {
        "patient_id": p.id,
        "arrival_time": p.arrival_time,
        "severity": p.severity,
        "patience": p.patience,
        "path": p.path,
        "wait_time": p.wait_time,
        "service_time": p.service_time,
        "total_time": p.total_time,
        "did_lab": p.did_lab,
        "admitted": p.admitted,
        "lwbs": p.lwbs,
        "started_service_at": p.started_service_at,
        "completed_at": p.completed_at
    }

def patient_generator(env, ft_doc, ft_nurse, me_doc, me_nurse, results, max_patients=None):
    """DES arrival process: creates patients with stochastic inter-arrivals."""
    count = 0
    while True:
        if max_patients is not None and count >= max_patients:
            break
        inter = patient_rng.expovariate(1.0 / INTER_ARRIVAL)
        yield env.timeout(inter)
        
        # New ABM patient
        pat = Patient(env, patient_rng)
        env.process(patient_process(env, pat, ft_doc, ft_nurse, me_doc, me_nurse, results))
        count += 1
# =========================
# Runner & KPIs
# =========================
def run_simulation(
    sim_time=SIM_TIME,
    inter_arrival=INTER_ARRIVAL,
    ft_docs=FAST_TRACK_DOCTORS,
    ft_nurses=FAST_TRACK_NURSES,
    me_docs=MAIN_ED_DOCTORS,
    me_nurses=MAIN_ED_NURSES,
    random_seed=RANDOM_SEED,
    max_patients=MAX_PATIENTS
):
    """
    Run one replication and return (df, summary_dict).
    """
    # Bind parameters that are read by generator
    global INTER_ARRIVAL
    INTER_ARRIVAL = inter_arrival

    random.seed(random_seed)
    env = simpy.Environment()

    # Resources
    ft_doc = simpy.PriorityResource(env, capacity=ft_docs)
    ft_nurse = simpy.PriorityResource(env, capacity=ft_nurses)
    me_doc = simpy.PriorityResource(env, capacity=me_docs)  # priority by severity
    me_nurse = simpy.PriorityResource(env, capacity=me_nurses)

    # Results list
    rows = []

    # Start arrivals
    env.process(patient_generator(env, ft_doc, ft_nurse, me_doc, me_nurse, rows, max_patients))

    # Run
    env.run(until=sim_time)

    # Data frame
    df = pd.DataFrame(rows)

    # Summaries
    def safe_mean(s):
        return float(s.mean()) if len(s) else 0.0

    # Basic KPIs
    total = len(df)
    lwbs = int(df["lwbs"].sum()) if total else 0
    kpis = {
        "total_patients": total,
        "lwbs_count": lwbs,
        "lwbs_rate": (lwbs / total) if total else 0.0,
        "avg_wait_time_all": safe_mean(df["wait_time"]) if total else 0.0,
        "avg_total_time_all": safe_mean(df["total_time"]) if total else 0.0,
    }

    # By path
    for path in ["FastTrack", "MainED"]:
        sub = df[df["path"] == path]
        kpis[f"{path}_count"] = len(sub)
        kpis[f"{path}_avg_wait"] = safe_mean(sub["wait_time"])
        kpis[f"{path}_avg_total"] = safe_mean(sub["total_time"])

    # By severity
    for sev in [1, 2, 3]:
        sub = df[df["severity"] == sev]
        kpis[f"sev{sev}_count"] = len(sub)
        kpis[f"sev{sev}_avg_wait"] = safe_mean(sub["wait_time"])
        kpis[f"sev{sev}_lwbs_rate"] = (sub["lwbs"].mean() if len(sub) else 0.0)

    return df, kpis

# =========================
# Script entry
# =========================
if __name__ == "__main__":
    df, kpis = run_simulation()

    print("=== Hybrid DES + ABM ED Simulation ===")
    for k, v in kpis.items():
        if isinstance(v, float):
            print(f"{k:>24}: {v:.3f}")
        else:
            print(f"{k:>24}: {v}")

    # Save detailed results for Task 4 charting
    df.to_csv("hybrid_ed_results.csv", index=False)
    print("\nSaved detailed results to hybrid_ed_results.csv")

    # Export all KPIs to CSV
    pd.DataFrame([kpis]).to_csv("all_statistics.csv", index=False)
    print("Saved all statistics to all_statistics.csv")
