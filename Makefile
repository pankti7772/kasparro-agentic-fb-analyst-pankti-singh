.PHONY: setup run test clean

setup:
	pip install -r requirements.txt

run:
	python -m src.run

test:
	pytest tests/

clean:
	rm -rf reports/* logs/*
	find . -type d -name "__pycache__" -exec rm -rf {} +
