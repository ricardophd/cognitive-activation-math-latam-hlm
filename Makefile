.PHONY: all setup sample descriptives variance models mediation meta figures validate weighted test clean

PY := python3

all: sample descriptives variance models mediation meta figures validate weighted

setup:
	$(PY) -m pip install -r requirements.txt

sample:
	$(PY) scripts/01_build_sample.py

descriptives:
	$(PY) scripts/02_descriptives.py

variance:
	$(PY) scripts/03_variance.py

models:
	$(PY) scripts/04_multilevel.py

mediation:
	$(PY) scripts/05_mediation.py

meta:
	$(PY) scripts/06_meta.py

weighted:
	$(PY) scripts/09_weighted_check.py

figures:
	$(PY) scripts/00_framework_figure.py
	$(PY) scripts/07_figures.py

validate:
	$(PY) scripts/08_validate.py

test:
	$(PY) -m pytest tests/ -q

clean:
	rm -rf data/interim/* outputs/tables/*.csv outputs/tables/*.json outputs/figures/*.tiff
