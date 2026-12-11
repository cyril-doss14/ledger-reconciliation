.PHONY: setup data run test
setup:
	python -m pip install -r requirements.txt
data:
	python -m src.generate
run:
	python -m src.run
test:
	python -m pytest -q
