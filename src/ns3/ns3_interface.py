"""
NS-3 Integration Module
Communication with NS-3 simulator for network simulation
"""

import socket
import json
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class NS3Connector:
    """
    Manages communication with NS-3 simulator
    Uses socket-based communication protocol
    """
    
    def __init__(self, host: str = "localhost", port: int = 5555):
        """
        Initialize NS-3 connector
        
        Args:
            host: NS-3 simulator host address
            port: NS-3 simulator port
        """
        self.host = host
        self.port = port
        self.socket = None
        self.is_connected = False
        
    def connect(self):
        """Connect to NS-3 simulator"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.is_connected = True
            logger.info(f"Connected to NS-3 simulator at {self.host}:{self.port}")
        except Exception as e:
            logger.error(f"Failed to connect to NS-3: {e}")
            self.is_connected = False
            raise
            
    def disconnect(self):
        """Disconnect from NS-3 simulator"""
        if self.socket:
            self.socket.close()
            self.is_connected = False
            logger.info("Disconnected from NS-3 simulator")
            
    def send_command(self, command: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send command to NS-3 simulator
        
        Args:
            command: Command type (e.g., "TRANSMIT", "QUERY_CHANNEL")
            data: Command data
            
        Returns:
            Response from NS-3
        """
        if not self.is_connected:
            logger.error("Not connected to NS-3 simulator")
            return {}
            
        try:
            message = {
                'command': command,
                'data': data
            }
            
            # Send JSON message
            json_str = json.dumps(message)
            self.socket.sendall(json_str.encode('utf-8'))
            
            # Receive response
            response_data = self.socket.recv(4096)
            response = json.loads(response_data.decode('utf-8'))
            
            logger.debug(f"Sent command {command}, received: {response}")
            return response
            
        except Exception as e:
            logger.error(f"Error sending command to NS-3: {e}")
            return {'status': 'error', 'message': str(e)}
            
    def initiate_transmission(self, 
                            source_id: str, 
                            dest_id: str, 
                            packet_size: int,
                            data_rate: int) -> Dict[str, Any]:
        """
        Initiate data transmission between two nodes
        
        Args:
            source_id: Source node ID
            dest_id: Destination node ID
            packet_size: Size of data in KB
            data_rate: Data rate in Mbps
            
        Returns:
            Transmission result (delay, success, etc.)
        """
        command_data = {
            'source': source_id,
            'destination': dest_id,
            'packet_size': packet_size,
            'data_rate': data_rate
        }
        
        return self.send_command('TRANSMIT', command_data)
        
    def query_channel_state(self, source_id: str, dest_id: str) -> Dict[str, Any]:
        """
        Query wireless channel state between two nodes
        
        Args:
            source_id: Source node ID
            dest_id: Destination node ID
            
        Returns:
            Channel state information (path loss, SNR, etc.)
        """
        command_data = {
            'source': source_id,
            'destination': dest_id
        }
        
        return self.send_command('QUERY_CHANNEL', command_data)
        
    def update_node_position(self, node_id: str, x: float, y: float) -> Dict[str, Any]:
        """
        Update node position in NS-3 simulator
        
        Args:
            node_id: Node ID
            x: X coordinate
            y: Y coordinate
            
        Returns:
            Update status
        """
        command_data = {
            'node_id': node_id,
            'x': x,
            'y': y
        }
        
        return self.send_command('UPDATE_POSITION', command_data)
        
    def get_network_metrics(self) -> Dict[str, Any]:
        """
        Get current network metrics
        
        Returns:
            Dictionary with network statistics
        """
        return self.send_command('GET_METRICS', {})
        
    def setup_rsu_node(self, rsu_id: str, x: float, y: float) -> Dict[str, Any]:
        """
        Setup RSU node in NS-3
        
        Args:
            rsu_id: RSU identifier
            x: X coordinate
            y: Y coordinate
            
        Returns:
            Setup status
        """
        command_data = {
            'rsu_id': rsu_id,
            'x': x,
            'y': y,
            'node_type': 'RSU'
        }
        
        return self.send_command('SETUP_NODE', command_data)
        
    def setup_vehicle_node(self, vehicle_id: str, x: float, y: float) -> Dict[str, Any]:
        """
        Setup vehicle node in NS-3
        
        Args:
            vehicle_id: Vehicle identifier
            x: X coordinate
            y: Y coordinate
            
        Returns:
            Setup status
        """
        command_data = {
            'vehicle_id': vehicle_id,
            'x': x,
            'y': y,
            'node_type': 'VEHICLE'
        }
        
        return self.send_command('SETUP_NODE', command_data)


class TransmissionSimulator:
    """Simulates network transmission with realistic delays and losses"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize transmission simulator
        
        Args:
            config: Configuration with channel parameters
        """
        self.config = config
        
    def calculate_transmission_delay(self,
                                    packet_size: int,
                                    data_rate: int,
                                    distance: float) -> float:
        """
        Calculate transmission delay
        
        Args:
            packet_size: Size in KB
            data_rate: Data rate in Mbps
            distance: Distance between nodes in meters
            
        Returns:
            Delay in milliseconds
        """
        # Transmission time = packet_size / data_rate
        transmission_time = (packet_size * 8) / (data_rate * 1000)  # in ms
        
        # Propagation delay based on distance
        propagation_speed = self.config.get('propagation_speed', 3e8)  # m/s
        propagation_delay = distance / propagation_speed * 1000  # in ms
        
        total_delay = transmission_time + propagation_delay
        
        return total_delay
        
    def calculate_packet_loss(self, distance: float, signal_power: float) -> float:
        """
        Calculate packet loss probability based on path loss model
        
        Args:
            distance: Distance between nodes
            signal_power: Signal power in dBm
            
        Returns:
            Packet loss probability (0-1)
        """
        # Simple path loss model: PL(d) = PL_0 + 10*n*log10(d/d_0)
        pl_0 = self.config.get('path_loss_ref', 32)  # dB at 1m
        path_loss_exponent = self.config.get('path_loss_exponent', 2.5)
        ref_distance = self.config.get('ref_distance', 1.0)  # 1 meter
        
        path_loss = pl_0 + 10 * path_loss_exponent * (distance / ref_distance)
        
        # Received power = Tx power - path loss
        rx_power = signal_power - path_loss
        
        # Noise floor
        noise_floor = self.config.get('noise_floor', -90)  # dBm
        
        # SNR = Rx power - noise floor
        snr = rx_power - noise_floor
        
        # Simple BER model: P_e = Q(sqrt(2*SNR))
        # For simplification: P_loss = exp(-SNR/10)
        if snr < 0:
            packet_loss = 1.0
        else:
            packet_loss = max(0, 1.0 - (snr / 30.0))  # Normalized model
            
        return packet_loss
