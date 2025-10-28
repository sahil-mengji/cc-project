"""
DTOSC Algorithm Implementation
Dependency-aware Task Offloading and Scheduling with Caching
"""

import numpy as np
from typing import List, Dict, Tuple, Set
from dataclasses import dataclass
from enum import Enum


class TaskState(Enum):
    """Enumeration for task states"""
    WAITING = "waiting"
    SCHEDULED = "scheduled"
    EXECUTED = "executed"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    """Represents a computational task with dependencies"""
    task_id: int
    size: float  # in KB
    computation_cycles: float  # CPU cycles required
    priority: float = 0.0
    deadline: float = 0.0  # in milliseconds
    parent_tasks: List[int] = None  # IDs of parent tasks
    state: TaskState = TaskState.WAITING
    
    def __post_init__(self):
        if self.parent_tasks is None:
            self.parent_tasks = []


@dataclass
class Vehicle:
    """Represents a vehicle in the network"""
    vehicle_id: str
    x: float  # position x
    y: float  # position y
    speed: float  # m/s
    assigned_rsu: str = None
    task_queue: List[Task] = None
    cache_size: float = 100.0  # in MB
    
    def __post_init__(self):
        if self.task_queue is None:
            self.task_queue = []


@dataclass
class RSU:
    """Represents a Road Side Unit"""
    rsu_id: str
    x: float  # position x
    y: float  # position y
    computation_capacity: float  # CPU cycles/ms
    cache_size: float  # in MB
    cached_tasks: Set[int] = None
    
    def __post_init__(self):
        if self.cached_tasks is None:
            self.cached_tasks = set()


class DTOSCScheduler:
    """
    Dependency-aware Task Offloading and Scheduling with Caching (DTOSC)
    Main algorithm implementation
    """
    
    def __init__(self, config: Dict):
        """
        Initialize DTOSC scheduler
        
        Args:
            config: Configuration dictionary with parameters
        """
        self.config = config
        self.vehicles: Dict[str, Vehicle] = {}
        self.rsus: Dict[str, RSU] = {}
        self.tasks: Dict[int, Task] = {}
        self.current_time = 0.0
        
    def add_vehicle(self, vehicle: Vehicle):
        """Add a vehicle to the simulation"""
        self.vehicles[vehicle.vehicle_id] = vehicle
        
    def add_rsu(self, rsu: RSU):
        """Add an RSU to the network"""
        self.rsus[rsu.rsu_id] = rsu
        
    def add_task(self, task: Task):
        """Add a task to the system"""
        self.tasks[task.task_id] = task
        
    def calculate_task_priority(self, task: Task) -> float:
        """
        Calculate task priority based on deadline and dependencies
        
        Priority = (1 / deadline) * depth_factor
        """
        if task.deadline == 0:
            deadline_factor = 1.0
        else:
            deadline_factor = 1.0 / task.deadline
            
        # Calculate depth in DAG (number of parent tasks)
        depth_factor = 1.0 + (len(task.parent_tasks) * 0.1)
        
        priority = deadline_factor * depth_factor
        return priority
        
    def update_task_priorities(self):
        """Update priorities for all tasks based on DAG structure"""
        for task in self.tasks.values():
            task.priority = self.calculate_task_priority(task)
            
    def distance(self, x1: float, y1: float, x2: float, y2: float) -> float:
        """Calculate Euclidean distance"""
        return np.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)
    
    def assign_vehicles_to_rsus(self, communication_range: float = 500.0):
        """
        Assign each vehicle to nearest RSU within communication range
        
        Args:
            communication_range: Maximum distance in meters
        """
        for vehicle in self.vehicles.values():
            nearest_rsu = None
            min_distance = communication_range
            
            for rsu in self.rsus.values():
                dist = self.distance(vehicle.x, vehicle.y, rsu.x, rsu.y)
                if dist < min_distance:
                    min_distance = dist
                    nearest_rsu = rsu.rsu_id
                    
            vehicle.assigned_rsu = nearest_rsu
            
    def calculate_offloading_efficiency(self, task: Task, vehicle_id: str) -> float:
        """
        Calculate offloading efficiency metric
        
        Efficiency = (Local_Execution_Time - Offloading_Time) / Offloading_Time
        
        Args:
            task: Task to offload
            vehicle_id: Vehicle ID
            
        Returns:
            Efficiency score (higher is better)
        """
        vehicle = self.vehicles[vehicle_id]
        
        if vehicle.assigned_rsu is None:
            return -float('inf')  # Cannot offload without RSU connection
            
        rsu = self.rsus[vehicle.assigned_rsu]
        
        # Local execution time
        vehicle_cpu = self.config.get('vehicle_cpu_capacity', 1000)  # cycles/ms
        local_time = task.computation_cycles / vehicle_cpu
        
        # Offloading time = transmission_time + execution_time + transmission_back
        transmission_delay = self.config.get('base_transmission_delay', 5.0)  # ms
        rsu_cpu = rsu.computation_capacity
        execution_time = task.computation_cycles / rsu_cpu
        total_offloading_time = transmission_delay + execution_time + transmission_delay
        
        if total_offloading_time == 0:
            return -float('inf')
            
        efficiency = (local_time - total_offloading_time) / total_offloading_time
        return efficiency
        
    def knapsack_caching(self, rsu_id: str, available_tasks: List[Task]) -> List[int]:
        """
        Solve 0-1 knapsack problem for optimal caching decisions
        
        Args:
            rsu_id: RSU to cache on
            available_tasks: List of tasks that could be cached
            
        Returns:
            List of task IDs to cache
        """
        rsu = self.rsus[rsu_id]
        cache_capacity = rsu.cache_size
        
        # Filter tasks that fit
        suitable_tasks = [t for t in available_tasks if t.size <= cache_capacity]
        
        if not suitable_tasks:
            return []
            
        # Simple greedy approach: cache tasks with highest priority per unit size
        tasks_sorted = sorted(
            suitable_tasks,
            key=lambda t: t.priority / max(t.size, 0.1),
            reverse=True
        )
        
        cached_ids = []
        used_space = 0
        
        for task in tasks_sorted:
            if used_space + task.size <= cache_capacity:
                cached_ids.append(task.task_id)
                used_space += task.size
            else:
                break
                
        return cached_ids
        
    def make_offloading_decision(self, task: Task, vehicle_id: str) -> Tuple[bool, str]:
        """
        Decide whether to offload task or execute locally
        
        Args:
            task: Task to make decision for
            vehicle_id: Vehicle ID
            
        Returns:
            Tuple of (should_offload, location_id)
        """
        vehicle = self.vehicles[vehicle_id]
        
        # Check if vehicle has RSU assigned
        if vehicle.assigned_rsu is None:
            return (False, vehicle_id)  # Execute locally
            
        # Calculate offloading efficiency
        efficiency = self.calculate_offloading_efficiency(task, vehicle_id)
        
        # Check cache hit
        rsu = self.rsus[vehicle.assigned_rsu]
        if task.task_id in rsu.cached_tasks:
            efficiency += self.config.get('cache_hit_bonus', 50.0)
            
        # Decision threshold
        threshold = self.config.get('offloading_threshold', 0.2)
        
        if efficiency > threshold:
            return (True, vehicle.assigned_rsu)
        else:
            return (False, vehicle_id)
            
    def schedule_tasks(self, tasks: List[Task], vehicles: List[str]) -> Dict[int, str]:
        """
        Main scheduling function - assigns tasks to locations
        
        Args:
            tasks: List of tasks to schedule
            vehicles: List of vehicle IDs
            
        Returns:
            Dictionary mapping task_id to location_id (vehicle or RSU)
        """
        scheduling_result = {}
        
        # Sort tasks by priority (high to low)
        sorted_tasks = sorted(tasks, key=lambda t: t.priority, reverse=True)
        
        for task in sorted_tasks:
            # Try to find best vehicle for this task
            best_location = None
            best_score = -float('inf')
            
            for vehicle_id in vehicles:
                should_offload, location = self.make_offloading_decision(task, vehicle_id)
                
                if should_offload:
                    efficiency = self.calculate_offloading_efficiency(task, vehicle_id)
                    if efficiency > best_score:
                        best_score = efficiency
                        best_location = location
                        
            # If no good offloading found, execute locally on first available vehicle
            if best_location is None:
                best_location = vehicles[0] if vehicles else "local"
                
            scheduling_result[task.task_id] = best_location
            task.state = TaskState.SCHEDULED
            
        return scheduling_result


class PowerFrequencyOptimizer:
    """Optimize power and frequency allocation for tasks"""
    
    def __init__(self, config: Dict):
        self.config = config
        
    def optimize_power(self, task: Task, rsu: RSU) -> Tuple[float, float]:
        """
        Optimize power and frequency for task execution
        
        Args:
            task: Task to optimize
            rsu: RSU executing the task
            
        Returns:
            Tuple of (optimal_frequency, optimal_power)
        """
        # Base frequency and power
        base_freq = self.config.get('base_frequency', 1000)  # MHz
        base_power = self.config.get('base_power', 10)  # W
        
        # Dynamic voltage and frequency scaling (DVFS)
        # Frequency = base_frequency * (cycles_required / deadline)
        if task.deadline > 0:
            required_freq = task.computation_cycles / task.deadline
            optimal_freq = min(required_freq, base_freq)
        else:
            optimal_freq = base_freq
            
        # Power scales with frequency squared (approximately)
        power_ratio = (optimal_freq / base_freq) ** 2
        optimal_power = base_power * power_ratio
        
        return (optimal_freq, optimal_power)
