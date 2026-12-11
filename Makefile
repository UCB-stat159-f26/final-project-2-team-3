CONDA ?= conda
ENV_NAME := stat159-final
EXECUTED_DIR := _build/executed
NOTEBOOKS := $(wildcard notebooks/*.ipynb notebooks/original/*.ipynb notebooks/combined/*.ipynb) team_contributions_reflections.ipynb main_narrative.ipynb

.PHONY: all env

all:
	$(CONDA) run --no-capture-output --name $(ENV_NAME) python -m nbconvert --to notebook --execute --ExecutePreprocessor.timeout=120 --output-dir "$(EXECUTED_DIR)" $(NOTEBOOKS)

env:
	$(CONDA) env update --name $(ENV_NAME) --file environment.yml
