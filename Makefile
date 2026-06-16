PYTHON ?= python3

.PHONY: help setup test demo quality scorecard workflow workflow-plan train api

help:
	@echo "Content Intelligence Platform commands"
	@echo "  make setup          Install Python requirements"
	@echo "  make test           Run unit tests"
	@echo "  make demo           Run the metric/model demo"
	@echo "  make quality        Run production data quality checks"
	@echo "  make scorecard      Generate the content performance scorecard"
	@echo "  make workflow-plan  Print the local workflow plan"
	@echo "  make workflow       Run the full local workflow"
	@echo "  make train          Regenerate historical data and train the launch model"
	@echo "  make api            Start the FastAPI metric abstraction service"

setup:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m unittest discover -s tests

demo:
	$(PYTHON) src/content_intelligence/run_demo.py

quality:
	$(PYTHON) src/content_intelligence/data_quality.py

scorecard:
	$(PYTHON) src/content_intelligence/build_scorecard.py

workflow-plan:
	$(PYTHON) orchestration/content_intelligence_workflow.py

workflow:
	$(PYTHON) orchestration/content_intelligence_workflow.py --run

train:
	$(PYTHON) src/content_intelligence/generate_historical_launches.py --output data/generated/historical_launches.csv --rows 500
	$(PYTHON) src/content_intelligence/train_launch_success_model.py --input data/generated/historical_launches.csv --output models/launch_success_model.json --threshold 0.55

api:
	uvicorn content_intelligence.api:app --app-dir src --reload
