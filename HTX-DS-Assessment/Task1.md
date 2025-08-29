# Task1:
### Discuss briefly how you would use simulation to evaluate the hospital system and how it can be used to redesign or improve system capacity. Keep your response to a maximum of 500 words.


For this Emergency Department (ED) case, I used a combination of Agent-Based Modelling (ABM) and Discrete-Event Simulation (DES) in order to model key aspects of patient flow and system capacity.

ABM is used to model patients’ attributes - severity, patience, and individual response to waiting times, which allows the simulation to mimic triage decisions based on patients' condition and heterogeneous patient behaviors. For example, a patient’s severity score determines whether they are directed to Fast Track or Main ED, while their patience level determines whether they may leave the ED if waiting times exceed tolerances (leave without being seen (LWBS)).

DES is used to model the overall ED process flow because the current ED system in Singapore is largely process-driven and contrained by resources. DES explicitly models individual patients as they move through sequential steps — Fast Track or Main ED treatment, laboratory tests, discharge, or admission — and captures queues and resource contention (doctors, nurses, beds).

In contrast to DES, System Dynamics (SD) models aggregated flows and do not capture individual patient waiting times, queue lengths, or resource contention. The assumption here is that patients’ interactions with the environment are limited to their movement through the ED and their decisions to stay or leave are based on patience thresholds.

While the ED process flow can be relatively complex (Fig. 4, Ansah, John Pastor, et al., 2021), the model abstracts away a large part of the details. The modelled ED system faces multiple constraints: limited doctors, nurses, and beds, finite laboratory capacity, and a finite number of beds. These constraints, combined with increasing patient flows, determine whether the ED is pushed past its operational “breaking point,” which can be measured through patient waiting times. If waiting times exceed clinical tolerances, patient outcomes may worsen, including life-threatening delays, or may leave without being seen. DES allows these constraints to be modeled directly and their effects quantified.

Using DES, the simulation can explore two main aspects of system performance:

Patient flow – modeling different types of patients (serious vs. non-serious) and varying how the patients are triaged.  

Resource scenarios – varying the number of doctors, nurses to evaluate how changes in hospital resources influence key performance indicators (KPIs) such as average waiting time, patients seen, number of LWBS patients. 

By running these experiments, the simulation produces actionable insights for hospital administrators, highlighting bottlenecks, predicting critical points where the system may fail, and supporting evidence-based decisions to improve ED capacity, optimise resource allocation, and reduce patient waiting times.



<u>Reference<u>: 

Ansah, John Pastor, et al. "Modeling Emergency Department crowding: Restoring the balance between demand for and supply of emergency medicine." Plos one 16.1 (2021): e0244097.