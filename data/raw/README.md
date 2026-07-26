# Raw data (not distributed with this repository)

The ERCE 2019 microdata are the property of UNESCO-LLECE and are not
redistributed here. They are free to download after accepting the terms of use.

## How to obtain the files

1. Go to the LLECE / UNESCO data portal:
   https://es.unesco.org/fieldoffice/santiago/llece/ERCE2019
   (databases are published under "Bases de datos" / "Databases")
2. Download the ERCE 2019 database package.
3. Extract it and copy these two files into this directory:

```
data/raw/
├── ERCE_2019_QA6.rds   # sixth-grade student questionnaire + achievement
└── ERCE_2019_QP6.rds   # sixth-grade teacher questionnaire
```

The package also ships `.sav` (SPSS) and `.dta` (Stata) versions of the same
data. This pipeline reads the `.rds` files because they are far smaller and load
faster. To use SPSS files instead, swap `pyreadr.read_r` for
`pyreadstat.read_sav` in `src/data.py` and update the filenames in
`src/config.py`.

## Which variables are used

See `docs/variables.md` for the full mapping of ERCE variable names to the
constructs reported in the manuscript.
