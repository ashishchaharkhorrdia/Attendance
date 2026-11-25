#!/usr/bin/env bash
# Quick Launcher for Face & Image Recognition System
set -e

# Change directory to script folder
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

echo "=========================================================="
echo "    Launching AI Face Recognition & Inspection System    "
echo "=========================================================="

# Run main dashboard using active python3
python3 main.py "$@"
