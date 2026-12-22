PYTHON ?= python3
HOST   ?= 127.0.0.1
PORT   ?= 8000

.PHONY: help install run check clean

help:
	@echo "Targets:"
	@echo "  make install   Install Python dependencies from requirements.txt"
	@echo "  make run       Run the Django dev server (HOST=$(HOST) PORT=$(PORT))"
	@echo "  make check     Run Django system checks"
	@echo "  make clean     Remove __pycache__ directories and logs/"
	@echo ""
	@echo "Overrides:  make run PORT=8080  |  make run PYTHON=.venv/bin/python"

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) manage.py runserver $(HOST):$(PORT)

check:
	$(PYTHON) manage.py check

clean:
	find . -type d -name __pycache__ -not -path "./.git/*" -exec rm -rf {} +
	rm -rf logs
