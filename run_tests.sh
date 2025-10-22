#!/bin/bash

# Install test dependencies
echo "Installing test dependencies..."
uv sync --extra test

# Run all tests
echo "Running all tests..."
uv run pytest tests/ -v

# Run tests with coverage (optional)
echo "Running tests with coverage..."
uv run pytest tests/ --cov=sec_filings --cov-report=html --cov-report=term-missing

echo "Test execution completed!"
echo "Coverage report available in htmlcov/index.html"