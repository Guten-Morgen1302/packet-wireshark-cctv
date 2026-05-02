import React from "react";
import { Packet } from "../hooks/usePacketStream";

const THREAT_COLORS: Record<string, string> = {
  port_scan: "bg-red-900 text-red-200",
  brute_force: "bg-orange-900 text-orange-200",
  dns_tunneling: "bg-yellow-900 text-yellow-200",
  icmp_flood: "bg-purple-900 text-purple-200",
};

export default function AlertBadge({ packet }: { packet: Packet | null }) {
  if (!packet?.threat) return null;

  const color = THREAT_COLORS[packet.threat] || "bg-gray-900 text-gray-200";

  return (
    <span className={`${color} px-2 py-1 rounded text-xs font-semibold whitespace-nowrap`}>
      🚨 {packet.threat.replace(/_/g, " ").toUpperCase()}
    </span>
  );
}
