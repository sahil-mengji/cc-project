#!/bin/bash

# Comprehensive installation script for vehicular edge computing simulation environment
# This script sets up SUMO, NS-3, and Python dependencies

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PROJECT_DIR="/home/sahil/Desktop/cc-project"
INSTALL_DIR="$HOME/simulation-tools"
SUMO_VERSION="1.14.1"
NS3_VERSION="3.36"

# Function to print messages
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Step 1: Update system packages
print_status "Step 1: Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Step 2: Install system dependencies
print_status "Step 2: Installing system dependencies..."
sudo apt-get install -y \
    build-essential \
    git \
    cmake \
    python3 \
    python3-pip \
    python3-dev \
    python3-venv \
    gcc \
    g++ \
    pkg-config \
    libxml2-dev \
    libxslt1-dev \
    libproj-dev \
    libfox-1.6-dev \
    libgdal-dev \
    libgeos-dev \
    libgeos++-dev \
    libopenblas-dev \
    liblapack-dev \
    gfortran \
    wget \
    curl \
    unzip \
    vim \
    nano

print_status "System dependencies installed successfully"

# Step 3: Create installation directory
print_status "Step 3: Creating installation directory..."
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

# Step 4: Install SUMO
print_status "Step 4: Installing SUMO (Simulation of Urban Mobility)..."
if [ ! -d "$INSTALL_DIR/sumo" ]; then
    git clone --recursive https://github.com/eclipse/sumo.git sumo
    cd sumo
    git checkout v${SUMO_VERSION}
    mkdir -p build/cmake-build
    cd build/cmake-build
    cmake ../..
    make -j$(nproc)
    make install
    cd "$INSTALL_DIR"
    print_status "SUMO installed successfully"
else
    print_warning "SUMO already installed, skipping..."
fi

# Step 5: Install NS-3
print_status "Step 5: Installing NS-3 (Network Simulator 3)..."
if [ ! -d "$INSTALL_DIR/ns-3" ]; then
    mkdir -p ns-3-allinone
    cd ns-3-allinone
    wget https://www.nsnam.org/releases/ns-allinone-${NS3_VERSION}.tar.bz2
    tar xjf ns-allinone-${NS3_VERSION}.tar.bz2
    cd ns-allinone-${NS3_VERSION}
    ./build.py --enable-examples --enable-tests
    print_status "NS-3 installed successfully"
else
    print_warning "NS-3 already installed, skipping..."
fi

# Step 6: Setup Python virtual environment
print_status "Step 6: Setting up Python virtual environment..."
cd "$PROJECT_DIR"
python3 -m venv venv
source venv/bin/activate

# Step 7: Install Python packages
print_status "Step 7: Installing Python dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

print_status "Python dependencies installed successfully"

# Step 8: Configure environment variables
print_status "Step 8: Setting up environment variables..."
cat > "$PROJECT_DIR/setup_env.sh" << 'EOF'
#!/bin/bash

# Source this file to configure the simulation environment

export CC_PROJECT_DIR="/home/sahil/Desktop/cc-project"
export SIMULATION_TOOLS_DIR="$HOME/simulation-tools"

# SUMO configuration
export SUMO_HOME="$SIMULATION_TOOLS_DIR/sumo"
export PATH="$SUMO_HOME/bin:$PATH"
export PYTHONPATH="$SUMO_HOME/tools:$PYTHONPATH"

# NS-3 configuration
export NS3_HOME="$SIMULATION_TOOLS_DIR/ns-3-allinone/ns-allinone-3.36"
export NS3_PATH="$NS3_HOME/ns-3.36"
export PATH="$NS3_PATH/ns3:$PATH"
export PYTHONPATH="$NS3_PATH/bindings/python:$PYTHONPATH"

# Python virtual environment
source "$CC_PROJECT_DIR/venv/bin/activate"

# Custom Python path
export PYTHONPATH="$CC_PROJECT_DIR/src:$PYTHONPATH"

# Logging
export LOG_DIR="$CC_PROJECT_DIR/logs"
mkdir -p "$LOG_DIR"

echo "Simulation environment configured successfully!"
echo "SUMO_HOME: $SUMO_HOME"
echo "NS3_HOME: $NS3_HOME"
echo "CC_PROJECT_DIR: $CC_PROJECT_DIR"
EOF

chmod +x "$PROJECT_DIR/setup_env.sh"

# Step 9: Verify installations
print_status "Step 9: Verifying installations..."

# Check SUMO
if command -v sumo &> /dev/null; then
    print_status "✓ SUMO verified: $(sumo --version)"
else
    print_warning "⚠ SUMO not found in PATH"
fi

# Check NS-3
if [ -d "$INSTALL_DIR/ns-3-allinone/ns-allinone-${NS3_VERSION}/ns-3.36" ]; then
    print_status "✓ NS-3 verified"
else
    print_warning "⚠ NS-3 not found"
fi

# Check Python packages
source "$PROJECT_DIR/venv/bin/activate"
python3 -c "import numpy; import pandas; import traci" 2>/dev/null && print_status "✓ Python packages verified" || print_warning "⚠ Some Python packages not found"

print_status "========================================="
print_status "Installation completed successfully!"
print_status "========================================="
print_status ""
print_status "To activate the environment, run:"
print_status "  source $PROJECT_DIR/setup_env.sh"
print_status ""
print_status "Next steps:"
print_status "  1. Review configuration files in $PROJECT_DIR/config/"
print_status "  2. Check documentation in $PROJECT_DIR/docs/"
print_status "  3. Run: python3 $PROJECT_DIR/scripts/run_simulation.py"
print_status ""
