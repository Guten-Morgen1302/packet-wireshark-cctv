import React from "react";
import { Packet } from "../hooks/usePacketStream";

interface ProtocolStats {
  protocol: string;
  count: number;
  bytes: number;
}

export default function StatsPanel({ packets }: { packets: Packet[] }) {
  const stats: Record<string, ProtocolStats> = {};

  packets.forEach((p) => {
    if (!stats[p.protocol]) {
      stats[p.protocol] = { protocol: p.protocol, count: 0, bytes: 0 };
    }
    stats[p.protocol].count++;
    stats[p.protocol].bytes += p.length;
  });

  const sorted = Object.values(stats).sort((a, b) => b.count - a.count);
  const totalBytes = sorted.reduce((sum, s) => sum + s.bytes, 0);

  return (
    <div className="overflow-auto h-full font-mono text-xs p-3 bg-zinc-950">
      <div className="text-zinc-300 mb-3 font-semibold">Protocol Statistics</div>
      <table className="w-full">
        <thead className="border-b border-zinc-700 text-zinc-400 mb-2">
          <tr>
            <th className="text-left pb-2">Protocol</th>
            <th className="text-right pb-2">Count</th>
            <th className="text-right pb-2">Bytes</th>
            <th className="text-right pb-2">%</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((s) => (
            <tr key={s.protocol} className="border-b border-zinc-800 hover:bg-zinc-900">
              <td className="py-1 text-blue-400">{s.protocol}</td>
              <td className="text-right text-green-300">{s.count}</td>
              <td className="text-right text-yellow-300">{(s.bytes / 1024).toFixed(2)} KB</td>
              <td className="text-right text-purple-300">
                {((s.bytes / totalBytes) * 100).toFixed(1)}%
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
