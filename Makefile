PYTHON ?= python3

.PHONY: install dev test prod clean

install:
	$(PYTHON) -m venv venv
	venv/bin/pip install --upgrade pip
	venv/bin/pip install -r requirements.txt

dev:
	$(PYTHON) app.py

test:
	$(PYTHON) -m unittest discover -s tests -v

prod:
	gunicorn --bind 0.0.0.0:5001 app:app

clean:
	rm -rf __pycache__ tests/__pycache__ .pytest_cache
