"""
Utility functions and helpers for simulation
"""

import json
import csv
import os
from pathlib import Path
from typing import Dict, List, Any


def load_config(config_file: str) -> Dict[str, Any]:
    """Load configuration from JSON file"""
    with open(config_file, 'r') as f:
        return json.load(f)


def save_config(config: Dict[str, Any], output_file: str):
    """Save configuration to JSON file"""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w') as f:
        json.dump(config, f, indent=2)


def merge_configs(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively merge override config into base config"""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_configs(result[key], value)
        else:
            result[key] = value
    return result


def create_results_directory(base_path: str) -> str:
    """Create timestamped results directory"""
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_dir = os.path.join(base_path, f"simulation_{timestamp}")
    os.makedirs(results_dir, exist_ok=True)
    return results_dir


def export_to_csv(data: List[Dict], filename: str):
    """Export list of dictionaries to CSV file"""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    if not data:
        return
        
    fieldnames = data[0].keys()
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def calculate_statistics(values: List[float]) -> Dict[str, float]:
    """Calculate basic statistics"""
    import numpy as np
    return {
        'mean': float(np.mean(values)),
        'median': float(np.median(values)),
        'std': float(np.std(values)),
        'min': float(np.min(values)),
        'max': float(np.max(values))
    }


class ResultCollector:
    """Collect and store simulation results"""
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.metrics = []
        self.traces = []
        self.events = []
        
    def add_metric(self, metric: Dict[str, Any]):
        """Add a metric entry"""
        self.metrics.append(metric)
        
    def add_trace(self, trace: Dict[str, Any]):
        """Add a trace entry"""
        self.traces.append(trace)
        
    def add_event(self, event: Dict[str, Any]):
        """Add an event entry"""
        self.events.append(event)
        
    def save(self):
        """Save all collected data"""
        if self.metrics:
            export_to_csv(self.metrics, os.path.join(self.output_dir, 'metrics.csv'))
        if self.traces:
            export_to_csv(self.traces, os.path.join(self.output_dir, 'traces.csv'))
        if self.events:
            export_to_csv(self.events, os.path.join(self.output_dir, 'events.csv'))
