#!/usr/bin/env zsh
# Minimal environment setup for the DTOSC simulation project
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${0}")/.." && pwd)"
VENV_DIR="$ROOT_DIR/.venv"

echo "Root: $ROOT_DIR"

if [ ! -d "$VENV_DIR" ]; then
  echo "Creating Python virtual environment at $VENV_DIR"
  python3 -m venv "$VENV_DIR"
fi

echo "Activating virtualenv..."
source "$VENV_DIR/bin/activate"

echo "Upgrading pip and installing Python dependencies from requirements.txt"
pip install --upgrade pip
pip install -r "$ROOT_DIR/requirements.txt"

echo
echo "NOTE: System-level dependencies (SUMO and NS-3) are NOT installed by this script."
echo "See docs/SIM_SETUP.md for platform-specific instructions to install SUMO and NS-3."
echo
echo "After installing SUMO and/or NS-3 follow these steps to run a smoke test:" 
echo "  1) source $VENV_DIR/bin/activate"
echo "  2) python3 $ROOT_DIR/scripts/run_simulation.py --config $ROOT_DIR/config/simulation_config.json"

echo "Setup complete (Python env)."

exit 0
