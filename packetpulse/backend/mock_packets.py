import asyncio
import json
from datetime import datetime, timezone
from scapy.all import IP, TCP, UDP, ICMP, Ether
import random
import time

class MockPacketGenerator:
    """Generate mock packets for testing"""
    
    def __init__(self):
        self.is_running = False
        self.task = None
        self.callbacks = []
        self.packet_count = 0

    def add_callback(self, cb):
        self.callbacks.append(cb)

    def remove_callback(self, cb):
        self.callbacks = [c for c in self.callbacks if c != cb]

    async def generate_packets(self):
        """Generate realistic mock packets in real-time"""
        sources = ["192.168.1.100", "192.168.1.101", "192.168.1.102", "10.0.0.50"]
        destinations = ["8.8.8.8", "1.1.1.1", "8.8.4.4", "192.168.1.1", "172.217.1.1"]
        
        # Traffic patterns
        common_ports = {
            "HTTP": 80,
            "HTTPS": 443,
            "DNS": 53,
            "SSH": 22,
            "FTP": 21,
            "SMTP": 25,
            "POP3": 110,
            "IMAP": 143,
            "MySQL": 3306,
            "PostgreSQL": 5432,
        }
        
        protocol_sequence = 0
        port_scan_src = random.choice(sources)
        port_scan_ports = set()
        
        while self.is_running:
            try:
                self.packet_count += 1
                
                # Realistic packet generation based on traffic patterns
                packet_type = random.choices(
                    ["HTTP", "HTTPS", "DNS", "SSH", "Regular"],
                    weights=[30, 25, 25, 10, 10]
                )[0]
                
                src_ip = random.choice(sources)
                dst_ip = random.choice(destinations)
                
                # Port scan simulation (20% chance)
                is_port_scan = random.random() < 0.20
                if is_port_scan:
                    port_scan_src = src_ip
                    port_scan_ports.add(random.randint(1, 65535))
                    dst_port = random.randint(1, 65535)
                    protocol = "TCP"
                    threat = "port_scan" if len(port_scan_ports) > 5 else None
                else:
                    threat = None
                
                # Generate protocol-specific packets
                if packet_type == "HTTP":
                    protocol = "TCP"
                    src_port = random.randint(49152, 65535)
                    dst_port = 80
                    length = random.randint(200, 1500)
                    info = "HTTP GET request"
                    
                elif packet_type == "HTTPS":
                    protocol = "TCP"
                    src_port = random.randint(49152, 65535)
                    dst_port = 443
                    length = random.randint(150, 800)
                    info = "TLS/SSL Handshake"
                    
                elif packet_type == "DNS":
                    protocol = "UDP"
                    src_port = random.randint(49152, 65535)
                    dst_port = 53
                    length = random.randint(45, 200)
                    domain = random.choice(["google.com", "github.com", "stackoverflow.com", "amazon.com"])
                    info = f"DNS Query: {domain}"
                    
                elif packet_type == "SSH":
                    protocol = "TCP"
                    src_port = random.randint(49152, 65535)
                    dst_port = 22
                    length = random.randint(100, 500)
                    info = "SSH Connection"
                    # Brute force simulation (5% chance)
                    if random.random() < 0.05:
                        threat = "brute_force"
                    
                else:
                    protocol = random.choice(["TCP", "UDP", "ICMP"])
                    src_port = random.randint(1024, 65535) if protocol != "ICMP" else None
                    dst_port = random.choice([80, 443, 53, 3306]) if protocol != "ICMP" else None
                    length = random.randint(64, 1500)
                    info = f"{protocol} packet"
                
                # Construct packet
                packet = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "length": length,
                    "protocol": protocol,
                    "src_ip": src_ip,
                    "dst_ip": dst_ip,
                    "src_port": src_port,
                    "dst_port": dst_port,
                    "info": info,
                    "layers": {
                        "Ethernet": {
                            "src": f"00:11:22:33:44:{random.randint(0, 255):02x}",
                            "dst": f"00:11:22:33:44:{random.randint(0, 255):02x}",
                            "type": "0x0800",
                        },
                        "IP": {
                            "src": src_ip,
                            "dst": dst_ip,
                            "ttl": random.randint(32, 128),
                            "len": length,
                        },
                        protocol: {
                            "sport": src_port,
                            "dport": dst_port,
                            "flags": random.choice(["SYN", "ACK", "SYN-ACK", "FIN", "RST"]) if protocol == "TCP" else None,
                        }
                    },
                    "raw_hex": "".join(f"{random.randint(0, 255):02x}" for _ in range(min(64, length // 2))),
                    "threat": threat,
                }
                
                # Broadcast to all callbacks
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                for cb in self.callbacks:
                    asyncio.run_coroutine_threadsafe(cb(packet), loop)
                
                # Realistic packet timing (5-50 packets per second)
                await asyncio.sleep(random.uniform(0.02, 0.2))
                
            except Exception as e:
                print(f"Error generating mock packet: {e}")
                import traceback
                traceback.print_exc()
                await asyncio.sleep(0.1)

    async def start(self):
        """Start generating packets"""
        if self.is_running:
            print("Mock generator already running")
            return
        self.is_running = True
        self.packet_count = 0
        self.task = asyncio.create_task(self.generate_packets())
        print("✓ Mock packet generator started")

    async def stop(self):
        """Stop generating packets"""
        self.is_running = False
        if self.task:
            await self.task
        print("Mock packet generator stopped")

mock_generator = MockPacketGenerator()
