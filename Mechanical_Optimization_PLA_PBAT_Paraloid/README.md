# Thermoplastic Blend Optimization — Example Dataset

Example data from a closed-loop optimization of **PLA / PBAT / Paraloid** blends. Bayesian Optimization picks which compositions to make next, based on the tensile results so far.

## Workflow

Each composition goes through the same four steps:

1. **Extrusion** — the blend is compounded on the automated extrusion line (dispenser + robot + extruder).
2. **Injection molding** — 5 specimens are injected per composition.
3. **Tensile testing** — the specimens are tested.
4. **Optimization** — a Bayesian Optimization model is trained on all results so far and proposes the next compositions.

## Experimental design

The campaign starts with a Latin Hypercube Sampling (LHS) design, followed by four optimization iterations:

| Stage       | Compositions | IDs in `Experimental_guide.csv` |
|-------------|:------------:|:-------------------------------:|
| LHS         | 9            | 1–9                             |
| Iteration 0 | 5            | 10–14                           |
| Iteration 1 | 5            | 15–19                           |
| Iteration 2 | 5            | 20–24                           |
| Iteration 3 | 5            | 25–29                           |
| **Total**   | **29**       |                                 |

`Experimental_guide.csv` is the master list of compositions. Columns: `Composition` (ID), `PBAT`, `Paraloid`, `PLA` (mass fractions), `Iteration`.

## Repository structure

```
.
├── Experimental_guide.csv          # All compositions, all iterations
├── Pareto_opt_loop.ipynb           # Code to perform the bayesian optimization and obtain the related plots
├── Extrusion/
│   ├── Inputs/<batch>/             # One folder per extrusion run
│   │   ├── compositions.csv        # Recipe for each cup in the batch
│   │   └── dispenserSetup.csv      # Which material is loaded in each dispenser
│   └── Outputs/<batch>/            # Logs for the same runs
│       ├── <batch>_log.csv         # Extruder: zone temperatures, torque, RPM, pressure, feeder
│       ├── Dispenser_log_<batch>_<datetime>.csv
│       └── Robot_log_<batch>_<datetime>.csv
└── Tensile testing/
    └── PLA_PBAT_Paraloid/
        ├── Final_results_PLA_PBAT_Paraloid.csv   # Summary mechanical properties per specimen
        ├── raw_tensile/                          # Raw test-machine exports
        └── raw_temperature/                      # Ambient sensor logs (DHT11) during testing
```

## Extrusion

### Inputs

Each folder in `Extrusion/Inputs/` is one extrusion run (a **batch**) covering several compositions.

> **Note:** In `compositions.csv`, the `Composition` column is the **cup number** within that batch. It is *not* the composition ID used in `Experimental_guide.csv`. One composition is usually spread across several cups, so you need the PBAT/Paraloid/PLA fractions to match cups to compositions.

### Batch folder naming

- `LHS_PLA_PBAT_Paraloid_batchN`: LHS batches.
- `PLA_PBAT_Paraloid_itX_bY`: iteration *X*, batch *Y* (`PLA_PBAT_Para_*` is an older short form of the same name).
- **Timestamp suffix** (e.g. `_batch1` and `_batch1_20260721_115600`): the first run was interrupted and restarted. The restarted run got a timestamp so it would not overwrite the original.

### Outputs

Each folder in `Extrusion/Outputs/` holds the logs of the matching input batch: one each from the **extruder**, the **dispenser** and the **robot**.

## Tensile testing

`Tensile testing/PLA_PBAT_Paraloid/` contains:

- **`Final_results_PLA_PBAT_Paraloid.csv`**: one row per specimen with the computed properties (Young's modulus, yield stress, elongation at break, maximum force, …) plus the blend fractions and iteration.
- **`raw_tensile/`**: raw exports from the tensile tester.
- **`raw_temperature/`**: ambient logs from a DHT11 sensor recorded during each test session.

Raw file names follow `<stage>_PLA_PBAT_Paraloid_<AxN>_<BxN>...csv`, where `AxN` means *composition A of that stage, N specimens*. For example, `it0_4x5_5x5` = compositions 4 and 5 of iteration 0, five specimens each. Files with suffixes such as `_extra`, `_def`, `_b` or `_c` are repeated or extra test sessions.