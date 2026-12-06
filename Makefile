.PHONY: help generate dq test build pipeline stack-down

help:
	@echo "generate  Generate deterministic mock data"
	@echo "dq        Run local data-quality checks"
	@echo "test      Run Python unit tests"
	@echo "build     Build Java and Scala modules with Maven"
	@echo "pipeline  Run the complete offline pipeline"
	@echo "stack-down Stop Docker Compose services"

generate:
	python src/python/generate_mock_data.py --output-dir data/mock

dq:
	python src/python/local_dq.py --data-dir data/mock --output outputs/data_quality_report.json --fail-on-error

test:
	python -m unittest discover -s tests -v

build:
	mvn clean package

pipeline:
	python src/python/run_pipeline.py

stack-down:
	docker compose down
