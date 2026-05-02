from collections import defaultdict, deque
from datetime import datetime, timezone
import time

class ThreatEngine:
    def __init__(self):
        # port scan: track SYN packets per src_ip
        self.syn_tracker: dict[str, deque] = defaultdict(lambda: deque(maxlen=200))
        self.syn_ports: dict[str, set] = defaultdict(set)
        # brute force: repeated TCP to same port
        self.conn_tracker: dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        # DNS anomaly
        self.dns_tracker: dict[str, deque] = defaultdict(lambda: deque(maxlen=500))

    def analyze(self, packet: dict) -> str | None:
        now = time.time()
        src = packet.get("src_ip")
        if not src:
            return None

        layers = packet.get("layers", {})

        # ── Port Scan Detection ──
        # Many unique dst_ports from one src with SYN flag in <10s window
        if "TCP" in layers:
            tcp = layers["TCP"]
            if "SYN" in tcp.get("flags", []) and "ACK" not in tcp.get("flags", []):
                self.syn_tracker[src].append(now)
                self.syn_ports[src].add(packet.get("dst_port"))
                # clean old entries beyond 10s
                while self.syn_tracker[src] and now - self.syn_tracker[src][0] > 10:
                    self.syn_tracker[src].popleft()
                if len(self.syn_ports[src]) > 15 and len(self.syn_tracker[src]) > 15:
                    self.syn_ports[src].clear()
                    return "port_scan"

        # ── Brute Force Detection ──
        # >20 TCP connections to port 22/3389 in 10s
        dst_port = packet.get("dst_port")
        if dst_port in (22, 3389, 5900) and "TCP" in layers:
            key = f"{src}:{dst_port}"
            self.conn_tracker[key].append(now)
            while self.conn_tracker[key] and now - self.conn_tracker[key][0] > 10:
                self.conn_tracker[key].popleft()
            if len(self.conn_tracker[key]) > 20:
                return "brute_force"

        # ── DNS Tunneling Detection ──
        # High-frequency DNS or long/high-entropy qnames
        if "DNS" in layers:
            qname = layers["DNS"].get("qname", "")
            self.dns_tracker[src].append(now)
            while self.dns_tracker[src] and now - self.dns_tracker[src][0] > 5:
                self.dns_tracker[src].popleft()
            # >50 DNS queries in 5s OR extremely long subdomain
            if len(self.dns_tracker[src]) > 50 or len(qname) > 100:
                return "dns_tunneling"

        return None