# DialysisFlow-AgentBench v0.2.1

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24354744.svg)](https://doi.org/10.5281/zenodo.24354744)
[![tests](https://github.com/MHKhan50/dialysisflow-agentbench/actions/workflows/tests.yml/badge.svg)](https://github.com/MHKhan50/dialysisflow-agentbench/actions/workflows/tests.yml)

**Re-placing displaced dialysis patients after a unit closure: independent unit agents, coordinated agents and an exact optimum on 1,200 synthetic networks**

Dataset on Hugging Face: [MHkhan50/dialysisflow-agentbench](https://huggingface.co/datasets/MHkhan50/dialysisflow-agentbench) (all 1,200 scenarios and every policy result).

> Research benchmark on **synthetic operational data only**. It models chairs, shifts, travel time and a shared transport fleet. It holds no patient data, no clinical information and makes no clinical or treatment decisions.

## Question

When one dialysis unit closes some or all of its shifts, its patients must be placed in free chairs at nearby units. Can receiving units acting as separate agents do this as well as a central planner? Does coordination through a shared ledger close the gap? How far are simple policies from the exact optimum on the number of patients placed and on the gap between patients who need transport and those who travel independently?

## Model

Each scenario is generated from its own seed:

- 4 to 6 receiving units, 8 to 16 chairs each, four shifts (MWF morning and afternoon, TTS morning and afternoon).
- Chairs already in use: 60–75% (low scarcity), 75–85% (medium) or 85–95% (high).
- The closed unit loses two shifts (partial) or all four (full); 80–100% of its chairs were occupied.
- About 35% of displaced patients need transport. They can travel at most 45 minutes and each needs a seat in the shared transport fleet for their shift. Independent patients can travel at most 75 minutes.
- A patient keeps their weekday pattern. Moving between morning and afternoon is allowed and adds a burden of 20 minutes.

1,200 scenarios: 3 scarcity levels × 2 severities × 200 seeds.

## Policies

| Policy | What it does |
|---|---|
| `list_order_greedy` | Central planner; patients in list order, each to the lowest-burden free option |
| `most_constrained_greedy` | Central planner; patients with the fewest options first |
| `independent_units` | Each unit offers its own chairs, nearest patients first, in one round, and books transport as if no other unit used the fleet |
| `independent_units_gated` | The same proposals checked against the shared fleet before commit; bookings that do not fit are dropped |
| `quota_units` | One round of separate offers, but each unit may book only its own fixed share of transport seats |
| `repeated_independent_units` | Rounds of separate offers in which lapsed chairs are offered again, but transport is still booked as if the whole fleet were free |
| `coordinated_units` | Rounds of offers against a shared ledger; patients accept their best offer and units re-offer what is left |
| `optimal_throughput` | Exact MILP: most patients placed, then least burden |
| `optimal_fair` | Exact MILP: highest placement rate for the worse-off cohort, then most placed, then least burden |

No policy has errors added on purpose (v0.1.0 did; see CHANGELOG). The only source of infeasible plans is units acting on their own view of the shared transport fleet.

## Results (1,200 scenarios, 95% bootstrap intervals over scenarios)

| Policy | Placed (%) | Unmet, transport (%) | Unmet, independent (%) | Cohort gap (points) | Mean burden (min) | Feasible plans (%) |
|---|---|---|---|---|---|---|
| list_order_greedy | 83.3 [82.2, 84.3] | 25.5 | 12.1 | 15.5 [14.7, 16.2] | 30.9 | 100 |
| most_constrained_greedy | 83.6 [82.5, 84.6] | 17.5 | 16.0 | 16.9 [16.1, 17.8] | 30.5 | 100 |
| independent_units | 70.4 [69.1, 71.7] | 30.6 | 29.1 | 11.8 [11.1, 12.4] | 22.8 | 52.2 |
| independent_units_gated | 67.6 [66.4, 68.8] | 38.7 | 29.1 | 16.4 [15.7, 17.1] | 22.9 | 100 |
| quota_units | 66.6 [65.4, 67.8] | 51.2 | 24.1 | 28.7 [27.7, 29.7] | 23.3 | 100 |
| repeated_independent_units | 85.4 [84.3, 86.5] | 17.5 | 13.0 | 8.1 [7.5, 8.8] | 26.0 | 36.4 |
| coordinated_units | 83.0 [81.9, 84.1] | 26.0 | 12.2 | 16.0 [15.2, 16.7] | 26.1 | 100 |
| optimal_throughput | 83.6 [82.5, 84.6] | 23.9 | 12.5 | 13.8 [13.1, 14.4] | 25.0 | 100 |
| optimal_fair | 83.6 [82.4, 84.6] | 21.7 | 13.6 | 10.0 [9.4, 10.6] | 25.0 | 100 |

The cohort gap is computed in each scenario and then averaged, so it is not the difference between the two average unmet rates in the same row. Full intervals: `results/summary.md` and `results/results.json`. Every MILP stage was solved to proven optimality; the code stops otherwise.

![Placement and cohort gap by scarcity](results/fig_fulfilment_gap.png)

What the numbers show:

1. **Independent units lose patients.** In one round they placed 70.4% against 83.6% at the optimum (paired difference −13.2 points, 95% CI −13.9 to −12.4); 47.8% of their plans overbooked the transport fleet, by 1.97 seats on average when they did. A safety gate made every plan feasible but placed even fewer (67.6%): the gate removes bad bookings, it does not find new places.
2. **Stronger decentralised baselines separate the causes.** Repeated rounds re-offer lapsed chairs and placed 85.4%, but 63.6% of those plans overbooked transport (only 36.4% feasible). Fixed transport quotas kept every plan feasible but placed 66.6% and left 51.2% of transport patients unplaced. Lapsed offers are fixed by rounds; the shared fleet needs a shared record.
3. **Coordination recovers almost all of it.** Rounds of offers against a shared ledger placed 83.0%, within 0.5 points of the optimum, at about one extra minute of burden per patient.
4. **Placing as many as possible is easy here; fairness is not.** Both greedy planners matched or nearly matched the optimal number placed, but the cohort gap was 15.5–16.9 points against 10.0 for the fair optimum, and under high scarcity 23.3 against 4.1. Only the fair objective kept patients who need transport from falling behind.
5. Maximising the worse-off cohort cost nothing in patients placed and almost nothing in burden compared with the throughput optimum.

## Paper

`paper/main.pdf`: *Separate Units Lose Patients, Greedy Planners Lose Fairness: Re-placing Dialysis Patients After a Unit Closure* (LaTeX source in `paper/`).

## Sensitivity to transport

`results/sensitivity_summary.csv` varies the share of patients who need transport (0.20, 0.35, 0.50) and the fleet size (0.5, 1.0, 1.5 times the default) at medium scarcity, 200 scenarios per setting with the same seeds. With half the fleet, the greedy planner, coordinated units and both optima all left a 40–49 point gap; with 1.5 times the fleet the fairness-first optimum held it to 2.3–5.6 points. Fleet size mattered more than transport demand.

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python3 run_benchmark.py            # 1,200 scenarios plus the sensitivity sweep, about 3 minutes on a laptop CPU
```

`--per-cell N` changes the number of seeds per scarcity × severity cell; `--seed` the first seed.

## Files

- `dialysisflow/network.py`: seeded scenario generator
- `dialysisflow/policies.py`: the nine policies, including the exact MILP (SciPy/HiGHS)
- `dialysisflow/evaluate.py`: scoring, paired bootstrap, outputs
- `results/`: per-scenario rows, summary, `results.json`, chart

## Limitations

- Synthetic networks. Chair counts, occupancy, travel limits, transport share and fleet size are illustrative, not taken from any service.
- Travel is straight-line distance converted to minutes. There is no road network, traffic or multi-day planning.
- The two cohorts are an operational construct (needs transport or not). The cohort gap is not a validated social or clinical fairness measure.
- Unit agents are rule-based. Language-model unit agents that read the ledger and make offers are planned for version 0.3.
- Clinical priority, infection control, staffing rules and patient preference are not modelled.

## Related work

Dialysis scheduling has been studied with exact optimisation, for example patient and technician scheduling (Farhadi, Ansari and Jara-Moroni, *Health Care Management Science*, 2023, doi:10.1007/s10729-023-09642-7) and branch-and-price appointment scheduling (Reihaneh, Ansari and Farhadi, *European Journal of Operational Research*, 2023, doi:10.1016/j.ejor.2023.01.024). Exact equitable re-placement of dialysis patients after a disruption has been studied by Liu and Mostafavi (*Healthcare Analytics*, 2023, doi:10.1016/j.health.2023.100268). This benchmark asks what is lost when receiving units decide separately instead of following one plan, and how a central planner's order rule decides who is left without a place.

## Datasets, models and demos

- Scenarios (Kaggle): <https://www.kaggle.com/datasets/muzammalhussain11/dialysisflow-dialysis-unit-closure-scenarios>

## Citation and licence

```bibtex
@misc{hussain2026dialysis,
  author    = {Hussain, Muzammal},
  title     = {{Separate Units Lose Patients, Greedy Planners Lose Fairness: Re-placing Dialysis Patients After a Unit Closure}},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24468135},
  url       = {https://doi.org/10.5281/zenodo.24468135}
}
```

Software (code, notebooks, results): [doi:10.5281/zenodo.24354744](https://doi.org/10.5281/zenodo.24354744).

See `CITATION.cff`. Code: MIT licence.

## Data licence

Data: CC BY 4.0 ([`DATA_LICENSE.txt`](DATA_LICENSE.txt)); the same licence is used on the Kaggle dataset. Code: MIT.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
