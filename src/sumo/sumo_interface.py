"""
SUMO Integration Module
TraCI-based communication with SUMO traffic simulator
"""

import traci
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class SUMOSimulator:
    """Interface for communicating with SUMO through TraCI"""
    
    def __init__(self, sumo_config_file: str, verbose: bool = False):
        """
        Initialize SUMO simulator
        
        Args:
            sumo_config_file: Path to SUMO configuration file
            verbose: Enable verbose output
        """
        self.sumo_config = sumo_config_file
        self.verbose = verbose
        self.is_running = False
        self.current_time = 0
        
    def start(self, gui: bool = False):
        """
        Start SUMO simulation
        
        Args:
            gui: Use SUMO GUI if True, headless otherwise
        """
        try:
            if gui:
                sumoBinary = "sumo-gui"
            else:
                sumoBinary = "sumo"
                
            traci.start([sumoBinary, "-c", self.sumo_config, "--start"])
            self.is_running = True
            logger.info("SUMO simulator started successfully")
        except Exception as e:
            logger.error(f"Failed to start SUMO: {e}")
            raise
            
    def stop(self):
        """Stop SUMO simulation"""
        if self.is_running:
            traci.close()
            self.is_running = False
            logger.info("SUMO simulator stopped")
            
    def step(self, time_step: float = 1.0):
        """
        Advance simulation by one time step
        
        Args:
            time_step: Duration of time step in seconds
        """
        if self.is_running:
            traci.simulationStep()
            self.current_time += time_step
            
    def get_vehicle_positions(self) -> Dict[str, Tuple[float, float]]:
        """
        Get positions of all vehicles in the network
        
        Returns:
            Dictionary mapping vehicle ID to (x, y) coordinates
        """
        positions = {}
        try:
            vehicle_ids = traci.vehicle.getIDList()
            for v_id in vehicle_ids:
                x, y = traci.vehicle.getPosition(v_id)
                positions[v_id] = (x, y)
        except Exception as e:
            logger.error(f"Error getting vehicle positions: {e}")
            
        return positions
        
    def get_vehicle_speed(self, vehicle_id: str) -> float:
        """
        Get speed of a specific vehicle
        
        Args:
            vehicle_id: ID of the vehicle
            
        Returns:
            Speed in m/s
        """
        try:
            return traci.vehicle.getSpeed(vehicle_id)
        except Exception as e:
            logger.error(f"Error getting vehicle speed: {e}")
            return 0.0
            
    def get_all_vehicle_speeds(self) -> Dict[str, float]:
        """
        Get speeds of all vehicles
        
        Returns:
            Dictionary mapping vehicle ID to speed
        """
        speeds = {}
        try:
            vehicle_ids = traci.vehicle.getIDList()
            for v_id in vehicle_ids:
                speeds[v_id] = traci.vehicle.getSpeed(v_id)
        except Exception as e:
            logger.error(f"Error getting vehicle speeds: {e}")
            
        return speeds
        
    def get_vehicle_state(self, vehicle_id: str) -> Dict:
        """
        Get complete state of a vehicle
        
        Args:
            vehicle_id: ID of the vehicle
            
        Returns:
            Dictionary with vehicle state information
        """
        try:
            x, y = traci.vehicle.getPosition(vehicle_id)
            speed = traci.vehicle.getSpeed(vehicle_id)
            angle = traci.vehicle.getAngle(vehicle_id)
            road_id = traci.vehicle.getRoadID(vehicle_id)
            
            return {
                'id': vehicle_id,
                'x': x,
                'y': y,
                'speed': speed,
                'angle': angle,
                'road': road_id,
                'timestamp': self.current_time
            }
        except Exception as e:
            logger.error(f"Error getting vehicle state: {e}")
            return {}
            
    def get_all_vehicles_state(self) -> List[Dict]:
        """
        Get state of all vehicles in network
        
        Returns:
            List of vehicle state dictionaries
        """
        states = []
        try:
            vehicle_ids = traci.vehicle.getIDList()
            for v_id in vehicle_ids:
                state = self.get_vehicle_state(v_id)
                if state:
                    states.append(state)
        except Exception as e:
            logger.error(f"Error getting all vehicles state: {e}")
            
        return states
        
    def get_simulation_time(self) -> float:
        """
        Get current simulation time
        
        Returns:
            Current time in seconds
        """
        try:
            return traci.simulation.getTime()
        except Exception as e:
            logger.error(f"Error getting simulation time: {e}")
            return self.current_time
            
    def is_simulation_end(self) -> bool:
        """
        Check if simulation has ended
        
        Returns:
            True if no more vehicles in simulation
        """
        try:
            return len(traci.vehicle.getIDList()) == 0
        except Exception as e:
            logger.error(f"Error checking simulation end: {e}")
            return True


class VehicleTracer:
    """Trace and collect vehicle trajectory data"""
    
    def __init__(self):
        self.traces = {}  # vehicle_id -> list of position history
        
    def record_state(self, vehicle_id: str, state: Dict):
        """Record vehicle state"""
        if vehicle_id not in self.traces:
            self.traces[vehicle_id] = []
        self.traces[vehicle_id].append(state)
        
    def get_trace(self, vehicle_id: str) -> List[Dict]:
        """Get trajectory of a vehicle"""
        return self.traces.get(vehicle_id, [])
        
    def export_traces(self, filename: str):
        """Export traces to CSV file"""
        import csv
        try:
            with open(filename, 'w', newline='') as f:
                if not self.traces:
                    return
                    
                # Get field names from first trace entry
                first_vehicle = list(self.traces.keys())[0]
                if self.traces[first_vehicle]:
                    fieldnames = self.traces[first_vehicle][0].keys()
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    
                    # Write all traces
                    for vehicle_id, trace in self.traces.items():
                        writer.writerows(trace)
                        
            logger.info(f"Traces exported to {filename}")
        except Exception as e:
            logger.error(f"Error exporting traces: {e}")
