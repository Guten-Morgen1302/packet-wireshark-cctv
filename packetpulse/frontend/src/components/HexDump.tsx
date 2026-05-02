import React from "react";
import { Packet } from "../hooks/usePacketStream";

export default function HexDump({ packet }: { packet: Packet | null }) {
  if (!packet?.raw_hex) return (
    <div className="flex items-center justify-center h-full text-zinc-600 text-sm">
      No packet selected
    </div>
  );

  const hex = packet.raw_hex;
  const bytes: string[] = [];
  for (let i = 0; i < hex.length; i += 2) bytes.push(hex.slice(i, i + 2));

  const rows: string[][] = [];
  for (let i = 0; i < bytes.length; i += 16) rows.push(bytes.slice(i, i + 16));

  return (
    <div className="overflow-auto h-full font-mono text-xs p-2 bg-zinc-950">
      {rows.map((row, rowIdx) => {
        const offset = (rowIdx * 16).toString(16).padStart(4, "0");
        const hexPart = row.map((b) => b).join(" ").padEnd(47, " ");
        const asciiPart = row
          .map((b) => {
            const code = parseInt(b, 16);
            return code >= 32 && code < 127 ? String.fromCharCode(code) : ".";
          })
          .join("");
        return (
          <div key={rowIdx} className="flex gap-4 hover:bg-zinc-800 px-1">
            <span className="text-zinc-600">{offset}</span>
            <span className="text-blue-300">{hexPart}</span>
            <span className="text-green-300">{asciiPart}</span>
          </div>
        );
      })}
    </div>
  );
}