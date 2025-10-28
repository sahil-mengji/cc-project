# Simulation Environment Setup (SUMO + NS-3 + Python orchestrator)

This document explains the recommended steps to set up the simulation environment used to reproduce the experiments in this repository.

## Overview

- SUMO: traffic/mobility simulator. We use TraCI to fetch vehicle positions at each timestep.
- NS-3: network-level packet-level simulator (optional). You can either build NS-3 with Python bindings or use an IPC/socket-based co-simulation approach.
- Python orchestrator: runs DTOSC scheduler, connects to SUMO via TraCI and (optionally) to NS-3 via a connector.

## Quick (Ubuntu) setup

1. Install OS packages (Ubuntu/Debian):

```bash
sudo apt update
sudo apt install -y build-essential cmake git python3 python3-venv python3-pip \
    libxerces-c-dev pkg-config libxml2-dev libboost-all-dev
```

2. Create Python venv and install Python deps (this repo provides a helper):

```bash
cd /path/to/cc-project
./scripts/setup_env.sh
```

This installs Python-only packages from `requirements.txt` (including `traci` and `sumolib`).

## SUMO installation

Option A — system packages (fast):

```bash
sudo apt install -y sumo sumo-tools sumo-doc
```

Option B — build from source (recommended for latest SUMO):

```bash
git clone https://github.com/eclipse/sumo.git
cd sumo
mkdir build && cd build
cmake ..
make -j$(nproc)
sudo make install
```

After installing SUMO you should be able to run `sumo` and `sumo-gui`. The Python packages `sumolib` and `traci` (installed in the venv) will work with your SUMO installation.

## NS-3 installation

NS-3 is not available via pip; it must be downloaded and built. Two main approaches to co-simulate NS-3 with Python:

- Build NS-3 with Python bindings (`--enable-python` during build) and import its modules in Python.
- Run NS-3 as a separate process and communicate via sockets/IPC or files (this repo's `ns3_interface` expects a connector — see code comments).

Simple NS-3 build steps (example):

```bash
# get ns-3 (example tag)
git clone https://gitlab.com/nsnam/ns-3-dev.git ns-3-dev
cd ns-3-dev
# follow project-specific build instructions (waf)
./waf configure --enable-examples --enable-tests --enable-python
./waf build -j$(nproc)
```

Refer to the official NS-3 documentation for details: https://www.nsnam.org/docs/

## Python integration options

- Preferred: Use SUMO (via `traci`) to drive mobility and a Python orchestrator that forwards event descriptions to NS-3 (socket/IPC) — easier to integrate and avoids rebuilding ns-3.
- Advanced: Build NS-3 Python bindings and import NS-3 directly into the orchestrator (more complex build but tighter integration).

## Repository-specific notes

- `scripts/run_simulation.py` is the main orchestrator. It uses `sumo.sumo_interface` and `ns3.ns3_interface`. Inspect those modules for the exact connector implementation.
- `config/freeway.sumocfg` exists and points to `freeway.net.xml` and `freeway.rou.xml`. Ensure those network/route files exist in `config/` or the working directory.
- The project includes a `TransmissionSimulator` fallback (see `ns3.ns3_interface`) so you can run a functional simulation without a full NS-3 setup for initial testing.

## Running a smoke test

1. Install system deps and run `./scripts/setup_env.sh`.
2. Ensure SUMO is installed and `sumo` is on PATH.
3. Run the orchestrator:

```bash
source .venv/bin/activate
python3 scripts/run_simulation.py --config config/simulation_config.json
```

## Troubleshooting

- If TraCI cannot connect, check the port in `config/freeway.sumocfg` (`traci_server` block) and ensure SUMO is launched with TraCI enabled (the orchestrator's `SUMOSimulator.start(gui=False)` will attempt this).
- If NS-3 is not available, the orchestrator currently constructs an `NS3Connector` — if you do not have NS-3, the connector should be mocked or you can rely on the repository's `TransmissionSimulator`.

## Further improvements (next steps)

- Add a small Dockerfile or VM image with SUMO+NS-3 preinstalled for reproducibility.
- Add a simple example scenario (small `freeway.*.xml`) and a CI job that runs the Python unit tests and a mocked smoke test.

---

If you want, I can now:

1. Update `README.md`/`QUICKSTART.md` with a short Quickstart based on this doc.
2. Create a minimal example `config/freeway.*.xml` (tiny net/rou) and an end-to-end smoke test that runs without NS-3.

Tell me which of these you'd like me to do next.
