# Variable mapping

ERCE ships Spanish variable names. This table maps them to the constructs used
in the manuscript. Derived index scales (ACCPP, EFMAT, ISECF, DISMA, AAEMA,
ORGMA, DISPR) are supplied by LLECE already standardised to M = 0, SD = 1 across
the region.

## Outcome

| ERCE | Manuscript | File | Notes |
|---|---|---|---|
| `MAT_1` ... `MAT_5` | Mathematics achievement | QA6 | Five plausible values, regional scale M = 700, SD = 100 |

## Focal predictors

| ERCE | Manuscript | File | Notes |
|---|---|---|---|
| `ACCPP` | Cognitive activation | QP6 | *Activación cognitiva*, teacher-reported; aggregated to school mean of assessed mathematics teachers |
| `EFMAT` | Mathematics self-efficacy | QA6 | *Autoeficacia en matemáticas*, student-reported; built from items `E6IT24_01`-`E6IT24_07` |

## Student covariates

| ERCE | Manuscript | File |
|---|---|---|
| `ISECF` | Family socioeconomic index | QA6 |
| `SEX` | Sex (1 = girl, 0 = boy) | QA6 |
| `EDAD` | Age in years | QA6 |
| `REPC` | Grade repetition (0 = never, 1 = one or more) | QA6 |
| `PREE` | Preschool attendance | QA6 |
| `AAEMA` | Support for learning, mathematics class | QA6 |
| `ORGMA` | Class organisation, mathematics class | QA6 |
| `DISMA` | Disruption, mathematics class | QA6 |

## School and teacher covariates

| ERCE | Manuscript | File | Notes |
|---|---|---|---|
| `DISPR` | Classroom disruption | QP6 | Teacher-reported |
| `PPIT04` | Years of teaching experience | QP6 | |
| `PPIT14` | Holds a teaching qualification | QP6 | Recoded 1 = yes |
| `PPIT07_01` | Teaches mathematics in the assessed classroom | QP6 | Used for the student-teacher linkage |
| derived | School mean SES | QA6 | School mean of `ISECF` |
| derived | Class size | QA6 | Count of assessed students per school |

## Design variables

| ERCE | Purpose |
|---|---|
| `WS` | Normalised student weight, scaled to 1,000 per country, so countries contribute equally |
| `WT` | Total student weight (population scale; not used in the pooled models) |
| `RWS001`-`RWS100` | Balanced repeated replicate weights (not used; see Limitations) |
| `IDCNTRY`, `IDSCHOOL`, `IDSTUD` | Identifiers; school IDs repeat across countries, so a composite key is built |

## Notes on two decisions

**Uruguay is excluded.** `PPIT07_01` is missing for all Uruguayan teachers, so no
mathematics-teacher linkage is possible. The analytic sample therefore covers 15
countries.

**Teachers link to schools, not students.** ERCE identifies teachers at the school
level, and one sixth-grade class is typically assessed per school, so the school
mean of the assessed mathematics teachers serves as the classroom-level measure.
