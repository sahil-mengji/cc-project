# Detailed Setup and Installation Guide

## Prerequisites

- **Linux**: Ubuntu 20.04 LTS or later
- **Memory**: 8GB minimum (16GB recommended)
- **Disk Space**: 20GB free
- **Internet**: Required for downloading dependencies

## Step-by-Step Installation

### Phase 1: System Dependencies

The installation script will automatically install:

```bash
build-essential          # Compiler and build tools
git                      # Version control
cmake                    # Build configuration
python3-dev              # Python development headers
libfox-1.6-dev          # GUI library for SUMO
libgdal-dev              # Geographic data library
libgeos-dev              # Geometry engine
```

### Phase 2: SUMO Installation

SUMO (Simulation of Urban Mobility) is installed from source:

- **Version**: 1.14.1
- **Installation Path**: `$HOME/simulation-tools/sumo`
- **Features Enabled**: Full build with TraCI support

**Manual Installation** (if needed):

```bash
cd ~/simulation-tools
git clone https://github.com/eclipse/sumo.git sumo
cd sumo
git checkout v1.14.1
mkdir -p build/cmake-build
cd build/cmake-build
cmake ../..
make -j$(nproc)
make install
```

### Phase 3: NS-3 Installation

NS-3 is downloaded as pre-built package:

- **Version**: 3.36
- **Installation Path**: `$HOME/simulation-tools/ns-3-allinone`
- **Build Time**: ~10-15 minutes

**Manual Installation** (if needed):

```bash
cd ~/simulation-tools/ns-3-allinone
wget https://www.nsnam.org/releases/ns-allinone-3.36.tar.bz2
tar xjf ns-allinone-3.36.tar.bz2
cd ns-allinone-3.36
./build.py --enable-examples --enable-tests
```

### Phase 4: Python Environment

A Python virtual environment is created to isolate dependencies:

```bash
python3 -m venv /home/sahil/Desktop/cc-project/venv
source /home/sahil/Desktop/cc-project/venv/bin/activate
pip install -r requirements.txt
```

### Phase 5: Environment Configuration

The setup script generates `setup_env.sh` which configures:

- **SUMO_HOME**: Points to SUMO installation
- **NS3_HOME**: Points to NS-3 installation
- **PYTHONPATH**: Includes TraCI and simulation libraries
- **PATH**: Includes simulator executables

**To activate**:

```bash
source /home/sahil/Desktop/cc-project/setup_env.sh
```

## Verification

After installation, verify everything is working:

```bash
# Activate environment
source /home/sahil/Desktop/cc-project/setup_env.sh

# Verify SUMO
sumo --version

# Verify Python packages
python3 -c "import numpy, pandas, traci; print('All packages OK')"

# Check NS-3
ls -la $NS3_PATH/ns3
```

## Creating SUMO Network Files

To run simulations, you need SUMO network and route files:

### 1. Create Network File (freeway.net.xml)

```bash
cd /home/sahil/Desktop/cc-project/config

# Create a simple multi-lane freeway network
netgenerate --net-file=freeway.net.xml \
    --highway-mode \
    --grid-width=5000 \
    --grid-length=500 \
    --grid-spacing=500
```

### 2. Create Route File (freeway.rou.xml)

Create `freeway.rou.xml` with vehicle definitions:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">
    <vType id="vehicle" accel="0.8" decel="4.5" sigma="0.2" length="5" minGap="2.5" maxSpeed="50"/>

    <route id="route1" edges="edge0 edge1 edge2"/>

    <!-- Generate vehicles -->
    <flow id="flow1" type="vehicle" route="route1" begin="0" end="100" number="20"/>
</routes>
```

## Project Structure After Installation

```
cc-project/
├── venv/                          # Python virtual environment
├── src/
│   ├── algorithms/
│   │   ├── dtosc.py              # DTOSC algorithm implementation
│   │   └── __init__.py
│   ├── sumo/
│   │   ├── sumo_interface.py     # SUMO TraCI wrapper
│   │   └── __init__.py
│   ├── ns3/
│   │   ├── ns3_interface.py      # NS-3 socket interface
│   │   └── __init__.py
│   └── utils/
│       ├── __init__.py
│       └── helpers.py
├── config/
│   ├── simulation_config.json    # Main configuration
│   ├── freeway.sumocfg           # SUMO configuration
│   ├── freeway.net.xml           # SUMO network (generated)
│   └── freeway.rou.xml           # SUMO routes (generated)
├── scripts/
│   ├── install_dependencies.sh   # Installation script
│   ├── run_simulation.py         # Main simulation runner
│   └── analyze_results.py        # Result analysis
├── results/                       # Output directory
├── docs/
│   ├── SETUP_GUIDE.md            # This file
│   ├── CONFIG_GUIDE.md           # Configuration guide
│   └── API_REFERENCE.md          # API documentation
├── requirements.txt              # Python dependencies
├── setup_env.sh                  # Environment setup (auto-generated)
└── README.md
```

## Running Your First Simulation

```bash
# 1. Activate environment
source /home/sahil/Desktop/cc-project/setup_env.sh

# 2. Ensure SUMO network files exist
cd /home/sahil/Desktop/cc-project/config
netgenerate --net-file=freeway.net.xml --highway-mode

# 3. Create a simple route file (or copy example)
# See section above for freeway.rou.xml

# 4. Run simulation
cd /home/sahil/Desktop/cc-project
python3 scripts/run_simulation.py --config config/simulation_config.json

# 5. View results
ls -la results/
```

## Troubleshooting

### SUMO Installation Issues

**Error**: `libfox-1.6-dev not found`

- **Solution**: Install development version: `sudo apt-get install libfox-1.6-dev-1.6.56`

**Error**: `TraCI import fails`

- **Solution**: Ensure `PYTHONPATH` includes SUMO tools: `export PYTHONPATH=$SUMO_HOME/tools:$PYTHONPATH`

### NS-3 Issues

**Error**: `ns-3 command not found`

- **Solution**: Build NS-3 and add to PATH

**Error**: Python bindings not available

- **Solution**: Rebuild NS-3 with `--enable-python-bindings`

### Python Environment Issues

**Error**: `ModuleNotFoundError: No module named 'traci'`

- **Solution**:
  1. Activate virtual environment: `source venv/bin/activate`
  2. Reinstall: `pip install --upgrade traci`

**Error**: Permissions denied

- **Solution**: Run installation script with proper permissions or use `sudo`

## Additional Resources

- **SUMO Documentation**: http://sumo.dlr.de/
- **NS-3 Documentation**: https://www.nsnam.org/docs/
- **TraCI Python Bindings**: https://sumo.dlr.de/docs/TraCI/Interfacing_TraCI_from_Python/
- **3GPP TR 36.885**: V2X Channel Models

## Support

For issues:

1. Check the troubleshooting section above
2. Review log files in `results/` directory
3. Refer to simulator documentation
4. Check GitHub issues for the projects
