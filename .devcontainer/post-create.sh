#!/usr/bin/env bash
set -euo pipefail

echo "=== Cognitive Castle Dev Container Setup ==="

pip install -r requirements-nlp.txt -e ".[dev]"

pip install pre-commit
pre-commit install

echo ""
echo "=== Verification ==="
echo "python: $(python --version)"
echo "pytest: $(python -m pytest --version 2>&1 | head -1)"
echo "ruff:   $(python -m ruff --version 2>&1 | head -1)"
echo ""
echo "Ready. Run: pytest tests/ -v --ignore=tests/benchmarks"
