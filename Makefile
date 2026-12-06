.PHONY: help generate dq test build pipeline demo stack-up stack-down ai-test

help:
	@echo "generate  Generate deterministic mock data"
	@echo "dq        Run local data-quality checks"
	@echo "test      Run Python unit tests"
	@echo "build     Build Java and Scala modules with Maven"
	@echo "pipeline  Run the complete offline pipeline"
	@echo "demo      Generate small demo data and dashboard JSON"
	@echo "ai-test   Run AI service tests"
	@echo "stack-up  Start the full Docker stack"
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

demo:
	python src/python/generate_mock_data.py --output-dir data/demo --days 7 --users 50 --products 30 --orders 300 --events 1200 --seed 2026
	python src/python/local_dq.py --data-dir data/demo --output outputs/demo_data_quality_report.json --fail-on-error
	python src/python/build_dashboard_data.py --input-dir data/demo --output dashboard/data.json

ai-test:
	python -m unittest discover -s ai_service -v

stack-up:
	docker compose up -d --build

stack-down:
	docker compose down
