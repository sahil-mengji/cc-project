# Configuration Guide

## Overview

The simulation is configured through JSON files located in `config/` directory. Main configuration is in `simulation_config.json`.

## Configuration Parameters

### Simulation Settings

```json
{
  "simulation": {
    "name": "DTOSC VEC Simulation",
    "duration": 100.0,              # Total simulation time in seconds
    "time_step": 1.0,               # Time step duration in seconds
    "random_seed": 42               # Seed for reproducibility
  }
}
```

### Network Configuration

```json
{
  "network": {
    "vehicle_count": 20,            # Number of vehicles in simulation
    "rsu_count": 5,                 # Number of Road Side Units
    "communication_range": 500.0,   # V2I range in meters
    "vehicle_cpu_capacity": 1000,   # Vehicle CPU capacity (cycles/ms)
    "rsu_cpu_capacity": 5000        # RSU CPU capacity (cycles/ms)
  }
}
```

### Task Generation

```json
{
  "tasks": {
    "task_generation_rate": 5.0,              # Tasks generated per vehicle per sec
    "avg_task_size": 100.0,                   # Average task size in KB
    "avg_computation_cycles": 1000000,        # Average CPU cycles required
    "deadline_range": [50, 200]               # Deadline range in milliseconds
  }
}
```

Parameters:

- **task_generation_rate**: Controls workload intensity
- **avg_task_size**: Larger values increase transmission overhead
- **avg_computation_cycles**: Affects execution time on RSU/vehicle
- **deadline_range**: Stricter deadlines favor offloading

### Wireless Channel Parameters

```json
{
  "channel": {
    "path_loss_ref": 32,                # Path loss at reference distance (dB)
    "path_loss_exponent": 2.5,          # Path loss exponent (2-4 typical)
    "ref_distance": 1.0,                # Reference distance (meters)
    "noise_floor": -90,                 # Noise floor (dBm)
    "propagation_speed": 300000000      # Speed of light (m/s)
  }
}
```

Path Loss Model:
$$PL(d) = PL_0 + 10 \cdot n \cdot \log_{10}(d/d_0)$$

Where:

- $PL_0$ = path_loss_ref
- $n$ = path_loss_exponent
- $d$ = distance
- $d_0$ = ref_distance

### Algorithm Parameters

```json
{
  "algorithm": {
    "vehicle_cpu_capacity": 1000,       # Vehicle CPU capacity (cycles/ms)
    "base_transmission_delay": 5.0,     # Base transmission overhead (ms)
    "offloading_threshold": 0.2,        # Efficiency threshold for offloading
    "cache_hit_bonus": 50.0,            # Bonus efficiency for cache hits
    "base_frequency": 1000,             # Base frequency (MHz)
    "base_power": 10.0                  # Base power consumption (W)
  }
}
```

**offloading_threshold**: Tasks offload if efficiency > threshold

- Lower values: More aggressive offloading
- Higher values: More local execution

### SUMO Configuration

```json
{
  "sumo": {
    "config_file": "config/freeway.sumocfg",  # SUMO config file path
    "gui": false,                              # Use GUI (slow, for debugging)
    "verbose": false                           # Verbose output
  }
}
```

### NS-3 Configuration

```json
{
  "ns3": {
    "host": "localhost",        # NS-3 server host
    "port": 5555,              # NS-3 server port
    "data_rate": 10,           # Data rate (Mbps)
    "transmission_range": 500.0 # Transmission range (meters)
  }
}
```

### Output Configuration

```json
{
  "output": {
    "results_dir": "results",      # Results directory
    "export_traces": true,         # Export vehicle traces
    "export_metrics": true,        # Export metrics CSV
    "export_interval": 10.0        # Export interval (seconds)
  }
}
```

## Configuration Scenarios

### Scenario 1: Light Traffic, Good Connectivity

```json
{
  "network": {
    "vehicle_count": 10,
    "communication_range": 700.0
  },
  "tasks": {
    "task_generation_rate": 2.0,
    "avg_task_size": 50.0,
    "deadline_range": [100, 300]
  },
  "algorithm": {
    "offloading_threshold": 0.1
  }
}
```

### Scenario 2: Heavy Traffic, Challenging Connectivity

```json
{
  "network": {
    "vehicle_count": 50,
    "communication_range": 300.0
  },
  "tasks": {
    "task_generation_rate": 10.0,
    "avg_task_size": 200.0,
    "deadline_range": [30, 100]
  },
  "channel": {
    "path_loss_exponent": 4.0,
    "noise_floor": -85
  },
  "algorithm": {
    "offloading_threshold": 0.5
  }
}
```

### Scenario 3: Mix: Optimize for Energy

```json
{
  "algorithm": {
    "base_power": 20.0,
    "cache_hit_bonus": 100.0,
    "offloading_threshold": 0.3
  },
  "network": {
    "rsu_count": 10
  }
}
```

## Runtime Configuration

### Command-Line Override

```bash
# Override specific parameters
python3 scripts/run_simulation.py \
    --config config/simulation_config.json \
    --param "network.vehicle_count=30" \
    --param "tasks.task_generation_rate=7.0"
```

### Multiple Simulations

Create parameter sweep configuration:

```json
{
  "sweep": {
    "parameter": "network.vehicle_count",
    "values": [10, 20, 30, 40, 50],
    "base_config": "simulation_config.json"
  }
}
```

Run sweep:

```bash
python3 scripts/run_simulation.py --sweep config/sweep_config.json
```

## Results Output

### Generated Files

1. **metrics.csv**: Performance metrics

   - Offloading rate, latency, cache hit rate, energy consumption

2. **traces.csv**: Vehicle trajectories

   - Position, speed, task assignments

3. **network_stats.csv**: Network statistics

   - Transmission delays, packet loss, throughput

4. **scheduling_log.json**: Detailed scheduling decisions
   - Task assignments, priorities, efficiency scores

### Analyzing Results

```python
import pandas as pd

# Load metrics
df = pd.read_csv('results/metrics.csv')

# Average latency
print(f"Avg Latency: {df['latency'].mean():.2f} ms")

# Offloading rate
print(f"Offloading Rate: {df['offloaded'].mean()*100:.1f}%")

# Cache hit rate
print(f"Cache Hit Rate: {df['cache_hit'].mean()*100:.1f}%")
```

## Performance Tuning

### For Higher Offloading Rate

```json
{
  "algorithm": {
    "offloading_threshold": 0.0,
    "cache_hit_bonus": 200.0
  }
}
```

### For Lower Latency

```json
{
  "network": {
    "rsu_count": 10,
    "communication_range": 600.0
  },
  "algorithm": {
    "cache_hit_bonus": 100.0
  }
}
```

### For Energy Efficiency

```json
{
  "algorithm": {
    "base_power": 30.0,
    "base_frequency": 500
  }
}
```

## Validation

After changing configuration, validate:

```bash
python3 scripts/validate_config.py config/simulation_config.json
```

This checks:

- JSON syntax
- Parameter ranges
- File dependencies
- Path accessibility
