PY  := ./.venv/bin/𝜋thon
PIP := ./.venv/bin/pip

.PHONY: run install

run:
	@stty -echoctl 2>/dev/null || true; \
	trap 'stty echoctl 2>/dev/null || true' EXIT; \
	$(PY) main.py

install:
	$(PIP) install -r .req
