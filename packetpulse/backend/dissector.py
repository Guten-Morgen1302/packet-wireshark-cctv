from scapy.all import Packet, Ether, IP, IPv6, TCP, UDP, ICMP, ARP, DNS, Raw
from scapy.layers.http import HTTP, HTTPRequest, HTTPResponse
from datetime import datetime, timezone
import binascii

def dissect_packet(pkt: Packet) -> dict:
    result = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "length": len(pkt),
        "protocol": "UNKNOWN",
        "info": "",
        "layers": {},
        "src_ip": None, "dst_ip": None,
        "src_mac": None, "dst_mac": None,
        "src_port": None, "dst_port": None,
        "raw_hex": binascii.hexlify(bytes(pkt)).decode(),
        "threat": None,
    }

    # Layer 2 — Ethernet
    if pkt.haslayer(Ether):
        eth = pkt[Ether]
        result["src_mac"] = eth.src
        result["dst_mac"] = eth.dst
        result["layers"]["Ethernet"] = {
            "src": eth.src, "dst": eth.dst, "type": hex(eth.type)
        }

    # Layer 3 — IP
    if pkt.haslayer(IP):
        ip = pkt[IP]
        result["src_ip"] = ip.src
        result["dst_ip"] = ip.dst
        result["protocol"] = "IP"
        result["layers"]["IP"] = {
            "version": ip.version, "ihl": ip.ihl, "tos": ip.tos,
            "len": ip.len, "id": ip.id, "ttl": ip.ttl,
            "proto": ip.proto, "src": ip.src, "dst": ip.dst,
            "flags": str(ip.flags),
        }
    elif pkt.haslayer(IPv6):
        ip = pkt[IPv6]
        result["src_ip"] = ip.src
        result["dst_ip"] = ip.dst
        result["protocol"] = "IPv6"
        result["layers"]["IPv6"] = {"src": ip.src, "dst": ip.dst, "nh": ip.nh}

    # Layer 3 — ARP
    if pkt.haslayer(ARP):
        arp = pkt[ARP]
        result["protocol"] = "ARP"
        result["info"] = f"Who has {arp.pdst}? Tell {arp.psrc}" if arp.op == 1 else f"{arp.psrc} is at {arp.hwsrc}"
        result["layers"]["ARP"] = {
            "op": "request" if arp.op == 1 else "reply",
            "src_ip": arp.psrc, "dst_ip": arp.pdst,
            "src_mac": arp.hwsrc, "dst_mac": arp.hwdst,
        }

    # Layer 4 — TCP
    if pkt.haslayer(TCP):
        tcp = pkt[TCP]
        result["src_port"] = tcp.sport
        result["dst_port"] = tcp.dport
        flags = {
            "SYN": bool(tcp.flags & 0x02), "ACK": bool(tcp.flags & 0x10),
            "FIN": bool(tcp.flags & 0x01), "RST": bool(tcp.flags & 0x04),
            "PSH": bool(tcp.flags & 0x08), "URG": bool(tcp.flags & 0x20),
        }
        active_flags = [f for f, v in flags.items() if v]
        result["layers"]["TCP"] = {
            "sport": tcp.sport, "dport": tcp.dport,
            "seq": tcp.seq, "ack": tcp.ack,
            "flags": active_flags, "window": tcp.window,
        }
        # Determine app-layer protocol by port
        if tcp.dport == 80 or tcp.sport == 80:
            result["protocol"] = "HTTP"
        elif tcp.dport == 443 or tcp.sport == 443:
            result["protocol"] = "TLS"
        elif tcp.dport == 22 or tcp.sport == 22:
            result["protocol"] = "SSH"
        elif tcp.dport == 21 or tcp.sport == 21:
            result["protocol"] = "FTP"
        elif tcp.dport == 25 or tcp.sport == 25:
            result["protocol"] = "SMTP"
        else:
            result["protocol"] = "TCP"
        result["info"] = f"{tcp.sport} → {tcp.dport} [{','.join(active_flags)}] Seq={tcp.seq}"

    # Layer 4 — UDP
    elif pkt.haslayer(UDP):
        udp = pkt[UDP]
        result["src_port"] = udp.sport
        result["dst_port"] = udp.dport
        result["layers"]["UDP"] = {"sport": udp.sport, "dport": udp.dport, "len": udp.len}
        result["protocol"] = "UDP"
        result["info"] = f"{udp.sport} → {udp.dport} Len={udp.len}"

    # Layer 4 — ICMP
    elif pkt.haslayer(ICMP):
        icmp = pkt[ICMP]
        icmp_types = {0: "Echo Reply", 8: "Echo Request", 3: "Dest Unreachable", 11: "TTL Exceeded"}
        result["protocol"] = "ICMP"
        result["info"] = icmp_types.get(icmp.type, f"Type={icmp.type}")
        result["layers"]["ICMP"] = {"type": icmp.type, "code": icmp.code}

    # Layer 7 — DNS
    if pkt.haslayer(DNS):
        dns = pkt[DNS]
        qname = dns.qd.qname.decode() if dns.qd else "?"
        result["protocol"] = "DNS"
        result["info"] = f"{'Query' if dns.qr == 0 else 'Response'}: {qname}"
        result["layers"]["DNS"] = {
            "id": dns.id, "qr": "query" if dns.qr == 0 else "response",
            "qname": qname, "ancount": dns.ancount,
        }

    # Layer 7 — HTTP (requires scapy-http or scapy HTTP layer)
    if pkt.haslayer(HTTPRequest):
        http = pkt[HTTPRequest]
        method = http.Method.decode() if http.Method else "?"
        host = http.Host.decode() if http.Host else "?"
        path = http.Path.decode() if http.Path else "/"
        result["protocol"] = "HTTP"
        result["info"] = f"{method} {host}{path}"
        result["layers"]["HTTP"] = {"method": method, "host": host, "path": path}
    elif pkt.haslayer(HTTPResponse):
        http = pkt[HTTPResponse]
        status = http.Status_Code.decode() if http.Status_Code else "?"
        result["protocol"] = "HTTP"
        result["info"] = f"HTTP Response {status}"
        result["layers"]["HTTP"] = {"status_code": status}

    return result