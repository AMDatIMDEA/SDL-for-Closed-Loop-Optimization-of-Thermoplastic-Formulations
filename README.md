# Asterion: A Self-Driving Laboratory for Closed-Loop Optimization of Thermoplastic Formulations
[![DOI](https://zenodo.org/badge/github/1470355650.svg)](https://doi.org/10.5281/zenodo.25052839)

This repository contains the data and code that support the article:

> **A Self-Driving Laboratory for Closed-Loop Optimization of Thermoplastic Formulations**
> Miguel Hernández-del-Valle, Petronela Chovancová, Javier Llorca, and Maciej Haranczyk\*

The article presents a modular materials acceleration platform for thermoplastic formulations. It combines gravimetric pellet and powder dispensing, robotic feeding with twin-screw extrusion, specimen molding, automated tensile testing, and Bayesian optimization.

The platform is demonstrated in two experimental campaigns. Each has its own folder in this repository with its datasets, code, and README.

## Contents

| Folder | Campaign | What it contains |
|--------|----------|------------------|
| [`Color_project/`](Color_project/) | **Polypropylene color matching** | Single-objective Bayesian optimization of a five-pigment PP mixture to match a target RGB color, scored from webcam images. The campaign also shows material carryover between successive formulations. |
| [`Mechanical_Optimization_PLA_PBAT_Paraloid/`](Mechanical_Optimization_PLA_PBAT_Paraloid/) | **PLA / PBAT / impact-modifier blends** | Noise-aware, multi-objective Bayesian optimization (qLogNEHVI) of tensile stress at yield and elongation at break. It runs 9 initial LHS formulations and then 4 optimization rounds of 5 compositions each, 29 compositions in total. |

### 1. Color matching: `Color_project/`

- `Color_detection.py`: the closed-loop script. It captures a photo of each sample, measures its mean RGB, fits a Gaussian process, and proposes the next mixtures.
- `Color_evaluation.ipynb`: post-hoc analysis. It re-measures all images and plots the distance to the target and the GP uncertainty across batches.
- `rgb_hull.ipynb`: estimates the closest color to the target that the five base colors can reach (convex hull in RGB space).
- `Data/`: the target color and the cumulative dataset for each batch (`Batch0.csv` … `Batch12.csv`).
- `Images/`: cropped webcam photos of every sample (`photo_batch_<batch>_<sample>.jpg`).

[`Color_project/README.md`](Color_project/README.md) describes the method and file formats in detail.

### 2. Mechanical optimization: `Mechanical_Optimization_PLA_PBAT_Paraloid/`

- `Experimental_guide.csv`: the master list of all 29 compositions (PLA, PBAT and Paraloid mass fractions) and the iteration each belongs to.
- `Pareto_opt_loop.ipynb`: the multi-objective Bayesian optimization loop, plus the Pareto front and hypervolume analysis and plots.
- `Extrusion/`: recipe and dispenser setup files for each extrusion run (`Inputs/`), and the matching extruder, dispenser and robot logs (`Outputs/`).
- `Tensile testing/`: per-specimen summary of mechanical properties, raw tensile-tester exports, and ambient temperature logs recorded during testing.

[`Mechanical_Optimization_PLA_PBAT_Paraloid/README.md`](Mechanical_Optimization_PLA_PBAT_Paraloid/README.md) explains the folder naming, file formats, and how cups map to compositions.

## Citation

If you use this data or code, please cite the article above. Full citation details (journal, year, DOI) will be added here after publication.

## Contact

Correspondence: Miguel Hernández-Del-Valle, miguel.hernandez@imdeamaterials.org ([@mhdelvalle](https://github.com/mhdelvalle) on GitHub).
