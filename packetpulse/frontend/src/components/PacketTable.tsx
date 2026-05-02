import { Packet } from "../hooks/usePacketStream";

const PROTOCOL_COLORS: Record<string, string> = {
  HTTP:  "bg-green-900/40 text-green-300",
  TLS:   "bg-blue-900/40 text-blue-300",
  DNS:   "bg-yellow-900/40 text-yellow-300",
  TCP:   "bg-gray-800 text-gray-300",
  UDP:   "bg-purple-900/40 text-purple-300",
  ICMP:  "bg-orange-900/40 text-orange-300",
  ARP:   "bg-teal-900/40 text-teal-300",
  SSH:   "bg-indigo-900/40 text-indigo-300",
  UNKNOWN: "bg-gray-900 text-gray-500",
};

const THREAT_ROW: Record<string, string> = {
  port_scan:    "border-l-4 border-red-500 bg-red-950/30",
  brute_force:  "border-l-4 border-orange-500 bg-orange-950/30",
  dns_tunneling:"border-l-4 border-yellow-500 bg-yellow-950/20",
};

interface Props {
  packets: Packet[];
  onSelect: (pkt: Packet) => void;
  selected: Packet | null;
  displayFilter: string;
}

export default function PacketTable({ packets, onSelect, selected, displayFilter }: Props) {
  // Client-side display filter — matches on protocol, src_ip, dst_ip, info
  const filtered = displayFilter.trim()
    ? packets.filter((p) => {
        const f = displayFilter.toLowerCase();
        return (
          p.protocol.toLowerCase().includes(f) ||
          (p.src_ip ?? "").includes(f) ||
          (p.dst_ip ?? "").includes(f) ||
          p.info.toLowerCase().includes(f)
        );
      })
    : packets;

  return (
    <div className="overflow-auto h-full font-mono text-xs">
      <table className="w-full table-fixed border-collapse">
        <thead className="sticky top-0 bg-zinc-900 text-zinc-400 border-b border-zinc-700">
          <tr>
            <th className="w-12 px-2 py-1 text-left">#</th>
            <th className="w-32 px-2 py-1 text-left">Time</th>
            <th className="w-36 px-2 py-1 text-left">Source</th>
            <th className="w-36 px-2 py-1 text-left">Destination</th>
            <th className="w-24 px-2 py-1 text-left">Protocol</th>
            <th className="w-16 px-2 py-1 text-left">Len</th>
            <th className="px-2 py-1 text-left">Info</th>
            <th className="w-24 px-2 py-1 text-left">Threat</th>
          </tr>
        </thead>
        <tbody>
          {filtered.map((pkt) => (
            <tr
              key={pkt.id}
              onClick={() => onSelect(pkt)}
              className={`cursor-pointer border-b border-zinc-800 hover:bg-zinc-700 transition-colors
                ${selected?.id === pkt.id ? "bg-zinc-600" : ""}
                ${pkt.threat ? THREAT_ROW[pkt.threat] ?? "" : ""}
              `}
            >
              <td className="px-2 py-0.5 text-zinc-500">{pkt.id}</td>
              <td className="px-2 py-0.5 text-zinc-400">
                {new Date(pkt.timestamp).toLocaleTimeString("en-US", { hour12: false })}
              </td>
              <td className="px-2 py-0.5">{pkt.src_ip ?? pkt.layers?.Ethernet?.src ?? "—"}</td>
              <td className="px-2 py-0.5">{pkt.dst_ip ?? pkt.layers?.Ethernet?.dst ?? "—"}</td>
              <td className="px-2 py-0.5">
                <span className={`px-1.5 py-0.5 rounded text-[10px] font-semibold ${PROTOCOL_COLORS[pkt.protocol] ?? PROTOCOL_COLORS.UNKNOWN}`}>
                  {pkt.protocol}
                </span>
              </td>
              <td className="px-2 py-0.5 text-zinc-400">{pkt.length}</td>
              <td className="px-2 py-0.5 truncate max-w-xs text-zinc-300">{pkt.info}</td>
              <td className="px-2 py-0.5">
                {pkt.threat && (
                  <span className="text-red-400 font-bold text-[10px] uppercase">⚠ {pkt.threat.replace("_", " ")}</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}