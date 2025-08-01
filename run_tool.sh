#!/bin/bash

# Linux/Unix shell script to run OpenSearch Export Tool

echo "Starting OpenSearch Export Tool..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "Python is not installed or not in PATH"
        echo "Please install Python 3.8 or higher"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

echo "Using Python: $PYTHON_CMD"

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "Python version $PYTHON_VERSION is too old. Required: $REQUIRED_VERSION or higher"
    exit 1
fi

# Make sure we're in the right directory
cd "$(dirname "$0")"

# Run the tool
$PYTHON_CMD run_tool.py

exit_code=$?

if [ $exit_code -ne 0 ]; then
    echo ""
    echo "Tool exited with error code: $exit_code"
fi

echo ""
echo "Tool finished"