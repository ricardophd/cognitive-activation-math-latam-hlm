# Cognitive activation, mathematical confidence, and achievement in Latin America

Replication package for the paper *Where mathematical confidence matters most:
Cognitive activation, self-efficacy, and sixth-grade achievement in 15 Latin
American school systems*, a secondary analysis of **ERCE 2019**
(UNESCO-LLECE) covering **63,286 sixth-grade students in 3,169 schools across 15
countries**.

The pipeline reproduces every number, table, and figure in the article from the
raw ERCE files.

## What the study finds

| Result | Estimate |
|---|---|
| Achievement variance between countries / schools / students | 18.0% / 32.6% / 49.4% |
| Teacher-reported cognitive activation (adjusted) | **-1.75** points per SD (*p* = .065) |
| Pooled across countries (random effects) | **-1.04**, 95% CI [-2.92, 0.83], *I²* = 34% |
| Country-specific slopes | -8.8 (Honduras) to +7.1 (Peru) |
| Student mathematics self-efficacy | **+20.86** points per SD (*p* < .001) |
| Self-efficacy as mediator | indirect effect 0.18, 95% CI [-0.08, 0.44], not significant |
| Cognitive activation x self-efficacy | **-1.35** (*p* < .001) |

The headline: the instructional-quality dimension theorised to matter most for
conceptual learning shows no positive association with achievement when measured
by teacher self-report, while students' mathematical confidence is the dominant
malleable correlate and matters most where instruction is least demanding.

## Quick start

```bash
git clone https://github.com/USERNAME/cognitive-activation-math-latam-hlm.git
cd cognitive-activation-math-latam-hlm

python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Download the ERCE 2019 data first: see data/raw/README.md
./run_all.sh          # or: make all
```

Runtime is roughly 10 to 20 minutes, dominated by the 20 mixed models in step 4
and the 75 within-country models in step 6.

## Getting the data

The ERCE microdata belong to UNESCO-LLECE and are **not redistributed here**.
They are free to download. Place these two files in `data/raw/`:

```
data/raw/ERCE_2019_QA6.rds    # sixth-grade student questionnaire + achievement
data/raw/ERCE_2019_QP6.rds    # sixth-grade teacher questionnaire
```

Full instructions: [`data/raw/README.md`](data/raw/README.md).

## Pipeline

Each step writes to `outputs/` and can be run on its own once step 1 has run.

| Step | Script | Produces |
|---|---|---|
| 1 | `01_build_sample.py` | Analytic sample (`data/interim/analytic_sample.pkl`) |
| 2 | `02_descriptives.py` | Table 1, Table 2, Cronbach's alpha |
| 3 | `03_variance.py` | Three-level variance decomposition and ICCs |
| 4 | `04_multilevel.py` | Table 3, Models 1 to 4 |
| 5 | `05_mediation.py` | 2-1-1 mediation with Monte Carlo interval |
| 6 | `06_meta.py` | Country slopes and random-effects meta-analysis |
| 7 | `00_framework_figure.py`, `07_figures.py` | Figure 1, then Figures 2 to 6, as 600 dpi TIFF |
| 9 | `09_weighted_check.py` | Weighted sensitivity check of focal coefficients |
| 8 | `08_validate.py` | Compares your run against `expected_results.json` |

Step 8 is the one to watch: it re-checks a fresh run against the published
values and exits non-zero if anything drifts beyond tolerance.

## Repository layout

```
├── src/
│   ├── config.py      # paths, variable names, analysis constants
│   ├── data.py        # loading, teacher linkage, sample construction
│   ├── models.py      # multilevel fitting, Rubin pooling, mediation, meta-analysis
│   └── viz.py         # figures
├── scripts/           # numbered pipeline steps
├── tests/             # unit tests (no microdata needed)
├── docs/
│   ├── variables.md      # ERCE variable to construct mapping
│   └── analysis_notes.md # modelling decisions and known deviations
├── expected_results.json # reference values for validation
└── run_all.sh / Makefile
```

## Method summary

Students are nested in schools within countries, so all models are
random-intercept models with country fixed effects. The estimated model is

```
Y_ij = g00 + g10*SelfEff_ij + g01*CogAct_j + g11*(CogAct_j x SelfEff_ij)
       + gx'X_ij + gw'W_j + d'C_j + u_0j + e_ij
```

Three features are worth knowing before reading the code:

- **Plausible values.** Achievement comes as five draws from each student's
  posterior proficiency distribution. Every model is fit five times and pooled by
  Rubin's rules, so standard errors carry measurement uncertainty. The mean of
  the five values is used only for descriptives.
- **Teacher linkage.** ERCE links teachers to schools, not students. Since one
  sixth-grade class is typically assessed per school, cognitive activation is the
  school mean of the assessed mathematics teachers. Uruguay lacks the
  mathematics-teacher flag entirely and is excluded, leaving 15 countries.
- **Weights.** The normalised student weight (`WS`, scaled to 1,000 per country)
  is used for descriptives and correlations. The multilevel, mediation and
  within-country models are **unweighted**; `09_weighted_check.py` re-estimates
  the focal coefficients with weights as a sensitivity analysis.

See [`docs/analysis_notes.md`](docs/analysis_notes.md) for the full rationale.

## Tests

```bash
make test     # or: python3 -m pytest tests/ -q
```

Unit tests cover the weighting, Rubin pooling, meta-analysis, and reliability
functions and require no data.

## Known limitations

These are stated in the paper and repeated here so nobody rediscovers them the
hard way:

1. **Cross-sectional.** Associations are not causal. Self-efficacy and
   achievement are reciprocally related, so that coefficient is inflated relative
   to any one-directional effect.
2. **Unweighted models, no replicate weights.** The multilevel models apply
   neither survey weights nor the BRR replicate weights ERCE supplies. In the
   weighted check the interaction is smaller and less precise. A design-based
   multilevel analysis is the most useful contribution a reader could make.
3. **Self-reported instruction.** Cognitive activation is a teacher self-report
   and vulnerable to reference-group bias, which is central to interpreting the
   null result rather than incidental to it.
4. **Coarse linkage.** Teacher measures attach at school level, adding error.

## Citing

Cite both the article and this code. Machine-readable metadata is in
[`CITATION.cff`](CITATION.cff).

## Licence

Code is MIT licensed (see [`LICENSE`](LICENSE)). The ERCE 2019 microdata are
governed by UNESCO-LLECE terms and are not covered by this licence.
