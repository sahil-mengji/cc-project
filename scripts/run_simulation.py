#!/usr/bin/env python3
"""
Main simulation orchestrator
Coordinates SUMO, NS-3, and DTOSC algorithm
"""

import argparse
import json
import logging
import sys
import os
from typing import Dict, Any, List

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from algorithms.dtosc import DTOSCScheduler, Task, Vehicle, RSU, TaskState
from sumo.sumo_interface import SUMOSimulator, VehicleTracer
from ns3.ns3_interface import NS3Connector, TransmissionSimulator
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('simulation.log')
    ]
)
logger = logging.getLogger(__name__)


class SimulationOrchestrator:
    """Main simulation orchestrator"""
    
    def __init__(self, config_file: str):
        """
        Initialize orchestrator
        
        Args:
            config_file: Path to configuration JSON file
        """
        with open(config_file, 'r') as f:
            self.config = json.load(f)
            
        self.sumo_sim = None
        self.ns3_conn = None
        self.scheduler = None
        self.transmission_sim = None
        self.vehicle_tracer = None
        self.metrics = {
            'total_tasks': 0,
            'offloaded_tasks': 0,
            'completed_tasks': 0,
            'total_latency': 0.0,
            'total_energy': 0.0,
            'cache_hits': 0
        }
        
    def initialize(self):
        """Initialize all simulation components"""
        logger.info("Initializing simulation components...")
        
        # Initialize scheduler
        self.scheduler = DTOSCScheduler(self.config.get('algorithm', {}))
        
        # Initialize SUMO
        sumo_config = self.config.get('sumo', {})
        self.sumo_sim = SUMOSimulator(
            sumo_config.get('config_file', 'config/freeway.sumocfg'),
            verbose=sumo_config.get('verbose', False)
        )
        
        # Initialize NS-3 (optional, for now just create connector)
        ns3_config = self.config.get('ns3', {})
        self.ns3_conn = NS3Connector(
            host=ns3_config.get('host', 'localhost'),
            port=ns3_config.get('port', 5555)
        )
        
        # Initialize transmission simulator
        self.transmission_sim = TransmissionSimulator(
            self.config.get('channel', {})
        )
        
        # Initialize vehicle tracer
        self.vehicle_tracer = VehicleTracer()
        
        logger.info("Simulation components initialized successfully")
        
    def setup_network(self):
        """Setup network with vehicles and RSUs"""
        logger.info("Setting up network topology...")
        
        network_config = self.config.get('network', {})
        
        # Create RSUs
        rsu_count = network_config.get('rsu_count', 5)
        for i in range(rsu_count):
            x = 500 + i * 1000
            y = 250
            rsu = RSU(
                rsu_id=f"RSU_{i}",
                x=x,
                y=y,
                computation_capacity=network_config.get('rsu_cpu_capacity', 5000),
                cache_size=1000.0  # 1GB
            )
            self.scheduler.add_rsu(rsu)
            logger.debug(f"Added RSU {rsu.rsu_id} at ({x}, {y})")
            
        logger.info(f"Network setup complete: {rsu_count} RSUs")
        
    def generate_tasks(self, vehicle_id: str, time_step: float) -> List[Task]:
        """Generate tasks for a vehicle"""
        tasks = []
        task_config = self.config.get('tasks', {})
        
        # Probabilistic task generation
        generation_rate = task_config.get('task_generation_rate', 5.0)
        num_tasks = np.random.poisson(generation_rate * time_step)
        
        task_id_base = hash(f"{vehicle_id}_{time_step}") % 1000000
        
        for i in range(num_tasks):
            task = Task(
                task_id=task_id_base + i,
                size=np.random.exponential(task_config.get('avg_task_size', 100.0)),
                computation_cycles=np.random.exponential(
                    task_config.get('avg_computation_cycles', 1000000)
                ),
                deadline=np.random.uniform(*task_config.get('deadline_range', [50, 200]))
            )
            tasks.append(task)
            self.scheduler.add_task(task)
            
        return tasks
        
    def run_step(self, time_step: float):
        """Execute one simulation step"""
        
        # Step SUMO
        if self.sumo_sim:
            self.sumo_sim.step(time_step)
            
        # Get vehicle positions from SUMO
        positions = self.sumo_sim.get_vehicle_positions()
        
        # Update vehicles in scheduler
        for vehicle_id, (x, y) in positions.items():
            speed = self.sumo_sim.get_vehicle_speed(vehicle_id)
            
            if vehicle_id not in self.scheduler.vehicles:
                vehicle = Vehicle(
                    vehicle_id=vehicle_id,
                    x=x,
                    y=y,
                    speed=speed,
                    cache_size=100.0  # 100MB
                )
                self.scheduler.add_vehicle(vehicle)
            else:
                vehicle = self.scheduler.vehicles[vehicle_id]
                vehicle.x = x
                vehicle.y = y
                vehicle.speed = speed
                
            # Record trace
            state = {
                'id': vehicle_id,
                'x': x,
                'y': y,
                'speed': speed,
                'time': self.sumo_sim.current_time
            }
            self.vehicle_tracer.record_state(vehicle_id, state)
            
        # Assign vehicles to RSUs
        self.scheduler.assign_vehicles_to_rsus(
            communication_range=self.config.get('network', {}).get('communication_range', 500)
        )
        
        # Generate and schedule tasks
        for vehicle_id in self.scheduler.vehicles:
            new_tasks = self.generate_tasks(vehicle_id, time_step)
            for task in new_tasks:
                self.metrics['total_tasks'] += 1
                
        # Update task priorities
        self.scheduler.update_task_priorities()
        
        # Run scheduling algorithm
        vehicle_ids = list(self.scheduler.vehicles.keys())
        task_list = [t for t in self.scheduler.tasks.values() if t.state == TaskState.WAITING]
        
        if task_list and vehicle_ids:
            scheduling = self.scheduler.schedule_tasks(task_list, vehicle_ids)
            
            for task_id, location in scheduling.items():
                task = self.scheduler.tasks[task_id]
                
                # Check if offloaded to RSU
                if location.startswith('RSU_'):
                    self.metrics['offloaded_tasks'] += 1
                    task.state = TaskState.EXECUTED
                    self.metrics['completed_tasks'] += 1
                else:
                    task.state = TaskState.EXECUTED
                    self.metrics['completed_tasks'] += 1
        
    def run(self):
        """Run the complete simulation"""
        logger.info(f"Starting simulation: {self.config.get('simulation', {}).get('name', 'DTOSC')}")
        
        try:
            # Initialize
            self.initialize()
            self.setup_network()
            
            # Start SUMO
            if self.sumo_sim:
                self.sumo_sim.start(gui=self.config.get('sumo', {}).get('gui', False))
            
            # Simulation loop
            duration = self.config.get('simulation', {}).get('duration', 100.0)
            time_step = self.config.get('simulation', {}).get('time_step', 1.0)
            
            time = 0.0
            step = 0
            
            while time < duration and not self.sumo_sim.is_simulation_end():
                self.run_step(time_step)
                time += time_step
                step += 1
                
                if step % 10 == 0:
                    logger.info(f"Step {step} (t={time:.1f}s)")
                    
            logger.info("Simulation completed successfully")
            
        except Exception as e:
            logger.error(f"Simulation error: {e}", exc_info=True)
            raise
        finally:
            self.cleanup()
            
    def cleanup(self):
        """Cleanup and close simulators"""
        logger.info("Cleaning up...")
        
        if self.sumo_sim and self.sumo_sim.is_running:
            self.sumo_sim.stop()
            
        if self.ns3_conn and self.ns3_conn.is_connected:
            self.ns3_conn.disconnect()
            
        # Export results
        self.export_results()
        
    def export_results(self):
        """Export simulation results"""
        logger.info("Exporting results...")
        
        output_config = self.config.get('output', {})
        results_dir = output_config.get('results_dir', 'results')
        
        os.makedirs(results_dir, exist_ok=True)
        
        # Export metrics
        metrics_file = os.path.join(results_dir, 'metrics.txt')
        with open(metrics_file, 'w') as f:
            f.write("=== Simulation Metrics ===\n")
            f.write(f"Total Tasks: {self.metrics['total_tasks']}\n")
            f.write(f"Offloaded Tasks: {self.metrics['offloaded_tasks']}\n")
            f.write(f"Completed Tasks: {self.metrics['completed_tasks']}\n")
            f.write(f"Offloading Rate: {(self.metrics['offloaded_tasks']/max(self.metrics['total_tasks'],1))*100:.1f}%\n")
            
        logger.info(f"Results exported to {results_dir}")
        
        # Print summary
        logger.info("=== Simulation Summary ===")
        logger.info(f"Total Tasks: {self.metrics['total_tasks']}")
        logger.info(f"Offloaded Tasks: {self.metrics['offloaded_tasks']}")
        logger.info(f"Offloading Rate: {(self.metrics['offloaded_tasks']/max(self.metrics['total_tasks'],1))*100:.1f}%")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='DTOSC Vehicular Edge Computing Simulator'
    )
    parser.add_argument(
        '--config',
        default='config/simulation_config.json',
        help='Configuration file path'
    )
    parser.add_argument(
        '--param',
        action='append',
        help='Override parameter (e.g., network.vehicle_count=30)'
    )
    
    args = parser.parse_args()
    
    # Create orchestrator
    orchestrator = SimulationOrchestrator(args.config)
    
    # Run simulation
    orchestrator.run()


if __name__ == '__main__':
    main()
