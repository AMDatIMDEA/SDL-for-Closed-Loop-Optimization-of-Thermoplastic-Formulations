# Color Matching with Bayesian Optimization

Closed-loop experiment that finds a pigment mixture whose color matches a target RGB color.
Each iteration: mix samples → photograph them with a webcam → measure mean RGB → fit a
Gaussian Process (BoTorch) → propose the next mixture(s) to prepare.

## Folder structure

```text
Color_project/
├── Color_detection.py        # Main loop: capture photo, score it, propose next mixture
├── Color_evaluation.ipynb    # Post-hoc analysis: re-measure all photos, plot progress & GP uncertainty
├── rgb_hull.ipynb            # Theoretical best: closest reachable color to the target (convex hull of base colors)
├── Data/
│   ├── Target.csv            # Target color (R, G, B in [0, 1])
│   ├── Batch0.csv            # Initial design: the 5 pure base colors
│   ├── Batch<N>.csv          # Cumulative dataset after batch N-1 + proposed samples for batch N
│   └── compositions.csv      # (generated) Recipe for the next sample, as mass fractions
└── Images/
    └── photo_batch_<B>_<S>.jpg   # Cropped webcam photo of sample S in batch B
```

## Method

- **Inputs (5 variables):** relative amounts of the base colors
  W (white / PP), C (cyan / blue), M (magenta / pink), Y (yellow), K (black), each in [0, 1].
- **Measurement:** the central 20 % of the webcam frame is cropped; the mean pixel value gives R, G, B in [0, 1].
- **Objective:** `Distance = -‖RGB_sample − RGB_target‖` (negative Euclidean distance, so higher is better).
- **Model:** BoTorch `SingleTaskGP` fitted on all samples measured so far.
- **Acquisition:**
  - Batches 1–8: `qLogExpectedImprovement`, 5 candidates per batch (exploration).
  - Batch 9 onward: `PosteriorMean`, 1 candidate per batch (exploitation).
- **Recipe conversion:** the proposed vector is normalized to sum to 1, and the colored
  pigments are scaled to a total loading of 10 % with the rest white (see `compositions.csv`).

## Data format

`Batch<N>.csv` columns:

| Column        | Meaning                                                   |
|---------------|-----------------------------------------------------------|
| Batch, Sample | Batch index and sample index within the batch             |
| W, C, M, Y, K | Optimizer input (relative amount of each base color)      |
| R, G, B       | Measured mean color (NaN until the sample is photographed) |
| Distance      | Negative RGB distance to the target (NaN until measured)  |

Each file is cumulative: it contains every earlier batch plus the newly proposed rows.

## Analysis

- **`Color_evaluation.ipynb`:** recomputes RGB from every saved image, plots distance to
  target per batch (best-so-far curve, best mixture vs. target), and tracks GP uncertainty
  across batches.
- **`rgb_hull.ipynb`:** treats mixing as linear in RGB and finds the closest color to the
  target inside the convex hull of the 5 base colors, which gives an estimate of the lower bound on
  the achievable distance.
