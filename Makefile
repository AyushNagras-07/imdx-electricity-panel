PYTHON ?= python3

.PHONY: setup fetch run test clean docker-run

setup:
	$(PYTHON) -m pip install -r requirements.txt

fetch:
	PYTHONPATH=. $(PYTHON) -m src.fetch_sources

run:
	PYTHONPATH=. $(PYTHON) -m src.fetch_sources
	PYTHONPATH=. $(PYTHON) -m src.build_panel
	PYTHONPATH=. $(PYTHON) -m src.quality_audit
	PYTHONPATH=. $(PYTHON) -m src.make_charts
	PYTHONPATH=. $(PYTHON) -m src.sql_checks
	PYTHONPATH=. $(PYTHON) -m unittest discover -s tests -v

test:
	PYTHONPATH=. $(PYTHON) -m src.sql_checks
	PYTHONPATH=. $(PYTHON) -m unittest discover -s tests -v

clean:
	rm -rf outputs/*.csv outputs/*.json outputs/*.png docs/source_lineage.png panel.csv __pycache__ src/__pycache__ tests/__pycache__

docker-run:
	docker build -t imdx-electricity-panel .
	docker run --rm -v "$(PWD)/outputs:/app/outputs" -v "$(PWD)/docs:/app/docs" imdx-electricity-panel
