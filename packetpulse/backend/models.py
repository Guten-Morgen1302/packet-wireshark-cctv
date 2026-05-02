from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class PacketModel(BaseModel):
    id: Optional[int] = None
    timestamp: str
    src_ip: Optional[str] = None
    dst_ip: Optional[str] = None
    src_mac: Optional[str] = None
    dst_mac: Optional[str] = None
    src_port: Optional[int] = None
    dst_port: Optional[int] = None
    protocol: str
    length: int
    info: str
    layers: Dict[str, Any] = {}   # Full dissection tree
    raw_hex: Optional[str] = None
    threat: Optional[str] = None  # None | "port_scan" | "dns_tunnel" | etc.

class CaptureConfig(BaseModel):
    interface: str = "eth0"
    bpf_filter: str = ""
    max_packets: int = 10000