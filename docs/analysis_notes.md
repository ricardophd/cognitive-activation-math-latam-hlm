# Analysis notes

## Model sequence

All models are random-intercept models with country fixed effects, estimated on
each of the five plausible values and pooled by Rubin's rules.

| Model | Adds | Purpose |
|---|---|---|
| 1 | Student and school covariates, country dummies | Baseline |
| 2 | `z_ACCPP` | Total adjusted association of cognitive activation |
| 3 | `z_EFMAT`, student-reported classroom scales | Direct effect and the mediator |
| 4 | `z_ACCPP:z_EFMAT` | Cross-level interaction |

The combined estimated model (Model 4) is

```
Y_ij = g00 + g10*SelfEff_ij + g01*CogAct_j + g11*(CogAct_j x SelfEff_ij)
       + gx'X_ij + gw'W_j + d'C_j + u_0j + e_ij
```

## Plausible values

Achievement is reported as five plausible values, which are draws from each
student's posterior proficiency distribution rather than point scores. Analysing
a single plausible value, or their mean, understates uncertainty. Every model is
therefore estimated five times and combined:

```
estimate = mean(estimates)
T = Ubar + (1 + 1/5) * B
```

where `Ubar` is the mean sampling variance and `B` the variance across plausible
values. The mean of the five values (`MAT`) is used only for descriptive tables
and correlations, never for inference.

## Variance decomposition

Country variance comes from a null model grouped by country; school and student
variance from a model with country fixed effects grouped by school. This
sequential approach is used because a single three-level fit on 63,286 cases is
slow to converge in statsmodels.

## Convergence warnings

Within-country models for smaller samples occasionally fail the default
optimizer. `fit_mixed()` catches this and retries with L-BFGS. The scripts
silence the resulting `ConvergenceWarning`; results were checked against
alternative optimizers.

## Known deviation from best practice

Standard errors do not use the balanced repeated replicate weights
(`RWS001`-`RWS100`) that ERCE supplies for design-based variance estimation.
They use model-based standard errors with normalised weights instead. With
63,286 cases this is unlikely to change substantive conclusions, but it means
reported standard errors are modestly optimistic. Implementing BRR is the most
valuable extension to this code.
