import React from "react";
import { Packet } from "../hooks/usePacketStream";

function TreeNode({ label, value }: { label: string; value: any }) {
  const [open, setOpen] = React.useState(true);
  if (typeof value === "object" && value !== null) {
    return (
      <div className="ml-3">
        <div
          className="flex items-center gap-1 cursor-pointer text-blue-400 hover:text-blue-300"
          onClick={() => setOpen(!open)}
        >
          <span>{open ? "▼" : "▶"}</span>
          <span className="font-semibold">{label}</span>
        </div>
        {open && (
          <div className="ml-4 border-l border-zinc-700 pl-2">
            {Object.entries(value).map(([k, v]) => (
              <TreeNode key={k} label={k} value={v} />
            ))}
          </div>
        )}
      </div>
    );
  }
  return (
    <div className="ml-3 flex gap-2 text-xs py-0.5">
      <span className="text-zinc-400 min-w-[120px]">{label}:</span>
      <span className="text-green-300">{String(value)}</span>
    </div>
  );
}

export default function PacketDetail({ packet }: { packet: Packet | null }) {
  if (!packet) return (
    <div className="flex items-center justify-center h-full text-zinc-600 text-sm">
      Click a packet to inspect it
    </div>
  );

  return (
    <div className="overflow-auto h-full font-mono text-xs p-2 bg-zinc-950">
      <div className="text-zinc-300 mb-2 font-semibold">
        Frame {packet.id} — {packet.length} bytes captured
      </div>
      {Object.entries(packet.layers).map(([layer, fields]) => (
        <TreeNode key={layer} label={layer} value={fields} />
      ))}
    </div>
  );
}