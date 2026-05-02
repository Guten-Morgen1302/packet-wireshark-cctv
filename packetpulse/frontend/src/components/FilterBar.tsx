import React from "react";

interface Props {
  displayFilter: string;
  onFilterChange: (filter: string) => void;
  threatCount: number;
}

export default function FilterBar({ displayFilter, onFilterChange, threatCount }: Props) {
  return (
    <div className="flex items-center gap-3 px-4 py-2 bg-zinc-900 border-b border-zinc-700 text-xs">
      <span className="text-zinc-400">Display Filter:</span>
      <input
        value={displayFilter}
        onChange={(e) => onFilterChange(e.target.value)}
        placeholder="tcp, http, dns, ip.src==192.168.1.1"
        className="flex-1 bg-zinc-800 border border-zinc-600 rounded px-2 py-1 text-xs focus:outline-none focus:border-blue-500"
      />
      {threatCount > 0 && (
        <span className="ml-auto bg-red-600 text-white px-2 py-1 rounded text-xs font-semibold">
          ⚠ {threatCount} Threats
        </span>
      )}
    </div>
  );
}
