import asyncio
import logging
from scapy.all import AsyncSniffer
from dissector import dissect_packet
from threat_engine import ThreatEngine

logger = logging.getLogger(__name__)
threat_engine = ThreatEngine()

class CaptureEngine:
    def __init__(self):
        self.sniffer = None
        self.is_running = False
        self.callbacks = []           # list of async coroutines to push packets to
        self.packet_count = 0

    def add_callback(self, cb):
        self.callbacks.append(cb)
        logger.info(f"Callback added. Total callbacks: {len(self.callbacks)}")

    def remove_callback(self, cb):
        self.callbacks = [c for c in self.callbacks if c != cb]
        logger.info(f"Callback removed. Total callbacks: {len(self.callbacks)}")

    def _on_packet(self, pkt):
        self.packet_count += 1
        if self.packet_count % 10 == 0:
            logger.info(f"Packets captured: {self.packet_count}")
        
        parsed = dissect_packet(pkt)
        threat = threat_engine.analyze(parsed)
        parsed["threat"] = threat
        
        logger.debug(f"Broadcasting packet {self.packet_count} to {len(self.callbacks)} callbacks")
        
        # Schedule all callbacks in event loop
        loop = asyncio.get_event_loop()
        for cb in self.callbacks:
            asyncio.run_coroutine_threadsafe(cb(parsed), loop)

    def start(self, interface: str = None, bpf_filter: str = ""):
        if self.is_running:
            return
        
        # If no interface specified, use first available
        if not interface:
            from scapy.all import get_if_list
            interfaces = get_if_list()
            if not interfaces:
                raise ValueError("No network interfaces available")
            interface = interfaces[0]
        
        try:
            self.sniffer = AsyncSniffer(
                iface=interface,
                filter=bpf_filter if bpf_filter else None,
                prn=self._on_packet,
                store=False,
            )
            self.sniffer.start()
            self.is_running = True
        except Exception as e:
            print(f"Error starting sniffer: {e}")
            raise

    def stop(self):
        if self.sniffer and self.is_running:
            self.sniffer.stop()
            self.is_running = False

capture_engine = CaptureEngine()   # singleton