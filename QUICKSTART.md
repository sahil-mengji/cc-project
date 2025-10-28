# Complete Setup & Installation Checklist

## Quick Start Summary

You now have a complete project structure for simulating vehicular edge computing systems using SUMO, NS-3, and Python. Follow this guide to get everything running.

---

## **Phase 1: System Preparation (5-10 minutes)**

### 1.1 Check System Requirements

```bash
# Check OS version
lsb_release -a

# Check available RAM
free -h

# Check available disk space
df -h /home/sahil/Desktop/cc-project

# Verify internet connection
ping -c 1 google.com
```

**Requirements:**

- Ubuntu 20.04 LTS or later ✓
- 8GB+ RAM ✓
- 20GB+ free disk space ✓
- Internet connection ✓

### 1.2 Update Package Manager

```bash
sudo apt-get update
sudo apt-get upgrade -y
```

---

## **Phase 2: Automated Installation (20-30 minutes)**

### 2.1 Run Installation Script

```bash
cd /home/sahil/Desktop/cc-project

# Make script executable
chmod +x scripts/install_dependencies.sh

# Run installation (will ask for sudo password)
./scripts/install_dependencies.sh
```

**What this installs:**

- System packages (build-essential, gcc, g++, cmake, etc.)
- SUMO 1.14.1 (from source)
- NS-3 3.36 (pre-built)
- Python virtual environment
- Python dependencies (numpy, pandas, traci, scipy, etc.)

### 2.2 Verify Installation

After the script completes, verify everything:

```bash
# Activate environment
source /home/sahil/Desktop/cc-project/setup_env.sh

# Verify SUMO
sumo --version
# Expected: Version 1.14.1

# Verify Python packages
python3 -c "import numpy; import pandas; import traci; print('✓ All packages OK')"

# Check NS-3
ls -la $NS3_PATH/ns3
# Should show ns3 executable
```

---

## **Phase 3: Project Configuration (5-10 minutes)**

### 3.1 Create SUMO Network Files

```bash
cd /home/sahil/Desktop/cc-project/config

# Generate a freeway network (5km long, 2 lanes)
netgenerate \
    --net-file=freeway.net.xml \
    --highway-mode \
    --grid-width=5000 \
    --grid-length=500 \
    --grid-spacing=500
```

### 3.2 Create SUMO Route File

Create file: `/home/sahil/Desktop/cc-project/config/freeway.rou.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">

    <!-- Define vehicle type -->
    <vType id="vehicle" accel="0.8" decel="4.5" sigma="0.2" length="5" minGap="2.5" maxSpeed="50"/>

    <!-- Define routes -->
    <route id="route1" edges="edge0 edge1 edge2 edge3 edge4"/>

    <!-- Generate vehicles -->
    <flow id="vehicles" type="vehicle" route="route1" begin="0" end="100" number="20"/>
</routes>
```

### 3.3 Review Configuration

Main configuration file: `config/simulation_config.json`

Key parameters to understand:

- `simulation.duration`: Total simulation time (100 seconds)
- `network.vehicle_count`: Number of vehicles (20)
- `network.rsu_count`: Number of RSUs (5)
- `tasks.task_generation_rate`: Tasks per vehicle per second (5.0)
- `algorithm.offloading_threshold`: Decision threshold for offloading (0.2)

---

## **Phase 4: Running Your First Simulation (5 minutes)**

### 4.1 Activate Environment

```bash
source /home/sahil/Desktop/cc-project/setup_env.sh
```

You should see:

```
Simulation environment configured successfully!
SUMO_HOME: /home/.../sumo
NS3_HOME: /home/.../ns-3-allinone/ns-allinone-3.36
CC_PROJECT_DIR: /home/sahil/Desktop/cc-project
```

### 4.2 Run Simulation

```bash
cd /home/sahil/Desktop/cc-project

python3 scripts/run_simulation.py \
    --config config/simulation_config.json
```

Expected output:

```
INFO: Starting simulation: DTOSC VEC Simulation
INFO: Initializing simulation components...
INFO: Setting up network topology...
INFO: Step 10 (t=10.0s)
INFO: Step 20 (t=20.0s)
...
INFO: Simulation completed successfully
```

### 4.3 Check Results

```bash
# View results
ls -la results/

# View metrics
cat results/metrics.txt
```

---

## **Phase 5: Understanding Your Setup**

### 5.1 Project Structure

```
cc-project/
├── src/                          # Core simulation code
│   ├── algorithms/
│   │   └── dtosc.py             # DTOSC scheduling algorithm
│   ├── sumo/
│   │   └── sumo_interface.py    # SUMO TraCI wrapper
│   ├── ns3/
│   │   └── ns3_interface.py     # NS-3 integration
│   └── utils/
│       └── helpers.py           # Utility functions
│
├── config/                       # Configuration files
│   ├── simulation_config.json   # Main configuration
│   ├── freeway.sumocfg          # SUMO config
│   ├── freeway.net.xml          # Network topology (generated)
│   └── freeway.rou.xml          # Vehicle routes (generated)
│
├── scripts/                      # Executable scripts
│   ├── install_dependencies.sh  # Installation
│   ├── run_simulation.py        # Main simulator
│   └── analyze_results.py       # Results analysis
│
├── docs/                         # Documentation
│   ├── SETUP_GUIDE.md           # Detailed setup
│   └── CONFIG_GUIDE.md          # Configuration reference
│
├── results/                      # Output directory
├── requirements.txt              # Python dependencies
├── setup_env.sh                 # Environment activation (auto-generated)
└── README.md
```

### 5.2 How Components Work Together

```
┌─────────────────────────────────────────────────┐
│       Python Simulation Orchestrator             │
│  (scripts/run_simulation.py)                    │
└──────────┬──────────────────────────┬───────────┘
           │                          │
           ▼                          ▼
      ┌────────────┐           ┌──────────────┐
      │    SUMO    │           │   NS-3 (opt) │
      │  TraCI API │           │  Socket API  │
      │            │           │              │
      │ Vehicles   │           │  Network     │
      │ Mobility   │           │  Simulation  │
      │ Positions  │           │              │
      └────────────┘           └──────────────┘
           │
           ▼
┌──────────────────────────────────┐
│   DTOSC Algorithm                │
│  - Task scheduling               │
│  - Offloading decisions          │
│  - Resource allocation           │
│  - Caching optimization          │
└──────────────────────────────────┘
           │
           ▼
      ┌──────────────┐
      │   Results    │
      │   CSV/JSON   │
      │   Logs       │
      └──────────────┘
```

---

## **Phase 6: Running Different Scenarios**

### 6.1 Light Traffic Scenario

```bash
python3 scripts/run_simulation.py \
    --config config/simulation_config.json \
    --param "network.vehicle_count=10" \
    --param "tasks.task_generation_rate=2.0"
```

### 6.2 Heavy Traffic Scenario

```bash
python3 scripts/run_simulation.py \
    --config config/simulation_config.json \
    --param "network.vehicle_count=50" \
    --param "tasks.task_generation_rate=10.0" \
    --param "network.communication_range=300.0"
```

### 6.3 Energy-Optimized Scenario

```bash
python3 scripts/run_simulation.py \
    --config config/simulation_config.json \
    --param "algorithm.base_power=20.0" \
    --param "algorithm.cache_hit_bonus=100.0"
```

---

## **Phase 7: Analyzing Results**

### 7.1 View Metrics

```bash
cat /home/sahil/Desktop/cc-project/results/metrics.txt
```

Output example:

```
=== Simulation Metrics ===
Total Tasks: 1250
Offloaded Tasks: 850
Completed Tasks: 1250
Offloading Rate: 68.0%
```

### 7.2 Analyze with Python

```python
import pandas as pd

# Load metrics
df = pd.read_csv('results/metrics.csv')

# Print statistics
print(f"Offloading Rate: {df['offloaded'].mean()*100:.1f}%")
print(f"Average Latency: {df['latency'].mean():.2f} ms")
print(f"Cache Hit Rate: {df['cache_hit'].mean()*100:.1f}%")

# Visualization
import matplotlib.pyplot as plt
df['latency'].plot(kind='hist', bins=50)
plt.xlabel('Latency (ms)')
plt.title('Task Latency Distribution')
plt.show()
```

---

## **Software Versions Installed**

| Component | Version | Installation Path                      |
| --------- | ------- | -------------------------------------- |
| SUMO      | 1.14.1  | `$HOME/simulation-tools/sumo`          |
| NS-3      | 3.36    | `$HOME/simulation-tools/ns-3-allinone` |
| Python    | 3.x     | System default                         |
| NumPy     | Latest  | Virtual environment                    |
| Pandas    | Latest  | Virtual environment                    |
| TraCI     | 1.13+   | Virtual environment                    |

---

## **Troubleshooting**

### Issue: SUMO command not found

```bash
# Solution: Activate environment
source /home/sahil/Desktop/cc-project/setup_env.sh

# Verify SUMO is in PATH
which sumo
```

### Issue: TraCI import error

```bash
# Solution: Check PYTHONPATH
echo $PYTHONPATH

# Should include SUMO tools directory
# If not, run:
source /home/sahil/Desktop/cc-project/setup_env.sh
```

### Issue: Network files not found

```bash
# Solution: Generate SUMO network files
cd /home/sahil/Desktop/cc-project/config
netgenerate --net-file=freeway.net.xml --highway-mode
```

### Issue: Permission denied on scripts

```bash
# Solution: Make scripts executable
chmod +x /home/sahil/Desktop/cc-project/scripts/*.sh
chmod +x /home/sahil/Desktop/cc-project/scripts/*.py
```

---

## **Next Steps**

1. ✓ **Run basic simulation** (Phase 4)
2. **Explore different configurations** (Phase 6)
3. **Analyze and visualize results** (Phase 7)
4. **Modify DTOSC algorithm** (edit `src/algorithms/dtosc.py`)
5. **Add custom metrics** (edit result collection in `scripts/run_simulation.py`)
6. **Implement NS-3 integration** (extend `src/ns3/ns3_interface.py`)

---

## **Key Files to Modify**

- **Main Algorithm**: `src/algorithms/dtosc.py`
- **Simulation Orchestrator**: `scripts/run_simulation.py`
- **Configuration**: `config/simulation_config.json`
- **SUMO Interface**: `src/sumo/sumo_interface.py`
- **NS-3 Integration**: `src/ns3/ns3_interface.py`

---

## **Documentation References**

- **Setup Details**: `docs/SETUP_GUIDE.md`
- **Configuration Options**: `docs/CONFIG_GUIDE.md`
- **SUMO Official**: http://sumo.dlr.de/
- **NS-3 Official**: https://www.nsnam.org/
- **TraCI Python API**: https://sumo.dlr.de/docs/TraCI/Interfacing_TraCI_from_Python/

---

## **Support & Debug Mode**

Enable verbose logging:

```bash
# Edit config to enable verbose
python3 -c "
import json
config = json.load(open('config/simulation_config.json'))
config['sumo']['verbose'] = True
json.dump(config, open('config/simulation_config.json', 'w'), indent=2)
"

# Run with debug output
python3 scripts/run_simulation.py --config config/simulation_config.json 2>&1 | tee debug.log
```

---

**You're all set! Start with Phase 4 to run your first simulation.** 🚀
