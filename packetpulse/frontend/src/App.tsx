import { useState } from "react";
import { usePacketStream } from "./hooks/usePacketStream";
import PacketTable from "./components/PacketTable";
import PacketDetail from "./components/PacketDetail";
import HexDump from "./components/HexDump";
import type { Packet } from "./hooks/usePacketStream";

export default function App() {
  // Dynamically get backend URL based on current host
  const getBackendUrl = () => {
    const host = window.location.hostname;
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    return `${wsProtocol}//${host}:8000/ws/packets`;
  };

  const { packets, connected, paused, togglePause, clear } = usePacketStream(getBackendUrl());
  const [selected, setSelected] = useState<Packet | null>(null);
  const [displayFilter, setDisplayFilter] = useState("");
  const [bpfFilter, setBpfFilter] = useState("");

  const startCapture = async () => {
    const backendHost = window.location.hostname;
    const backendUrl = `http://${backendHost}:8000/capture/start`;
    try {
      const response = await fetch(backendUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ interface: "Ethernet", bpf_filter: bpfFilter }),
      });
      const data = await response.json();
      console.log("Capture response:", data);
      if (data.mode === "mock") {
        alert("Real packet capture not available. Using mock mode for testing.");
      }
    } catch (error) {
      console.error("Error starting capture:", error);
    }
  };

  const startTestMode = async () => {
    const backendHost = window.location.hostname;
    const backendUrl = `http://${backendHost}:8000/test/start`;
    try {
      const response = await fetch(backendUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });
      const data = await response.json();
      console.log("Test mode started:", data);
    } catch (error) {
      console.error("Error starting test mode:", error);
    }
  };

  const stopCapture = async () => {
    const backendHost = window.location.hostname;
    const backendUrl = `http://${backendHost}:8000/capture/stop`;
    try {
      const response = await fetch(backendUrl, { method: "POST" });
      const data = await response.json();
      console.log("Capture stopped:", data);
    } catch (error) {
      console.error("Error stopping capture:", error);
    }
  };

  const threatCount = packets.filter((p: Packet) => p.threat).length;

  return (
    <div className="h-screen bg-zinc-900 text-white flex flex-col overflow-hidden">
      {/* ── Toolbar ── */}
      <header className="flex items-center gap-3 px-4 py-2 bg-zinc-950 border-b border-zinc-700 shrink-0">
        <span className="text-blue-400 font-bold text-lg">⚡ PacketPulse AI</span>
        <div className={`w-2 h-2 rounded-full ${connected ? "bg-green-400" : "bg-red-500"}`} />
        <span className="text-xs text-zinc-500">{connected ? "Live" : "Disconnected"}</span>

        {/* BPF Filter */}
        <input
          value={bpfFilter}
          onChange={(e: React.ChangeEvent<HTMLInputElement>) => setBpfFilter(e.target.value)}
          placeholder="BPF filter: tcp port 80"
          className="bg-zinc-800 border border-zinc-600 rounded px-2 py-1 text-xs w-48 focus:outline-none focus:border-blue-500"
        />
        <button onClick={startCapture} className="px-3 py-1 bg-blue-600 hover:bg-blue-500 rounded text-xs font-semibold">▶ Start</button>
        <button onClick={startTestMode} className="px-3 py-1 bg-purple-600 hover:bg-purple-500 rounded text-xs font-semibold">🧪 Test</button>
        <button onClick={stopCapture} className="px-3 py-1 bg-zinc-700 hover:bg-zinc-600 rounded text-xs">⏹ Stop</button>
        <button onClick={togglePause} className={`px-3 py-1 rounded text-xs ${paused ? "bg-yellow-600" : "bg-zinc-700 hover:bg-zinc-600"}`}>
          {paused ? "▶ Resume" : "⏸ Pause"}
        </button>
        <button onClick={clear} className="px-3 py-1 bg-zinc-700 hover:bg-zinc-600 rounded text-xs">🗑 Clear</button>

        {/* Display Filter */}
        <input
          value={displayFilter}
          onChange={(e: React.ChangeEvent<HTMLInputElement>) => setDisplayFilter(e.target.value)}
          placeholder="Display filter: DNS, 192.168..."
          className="bg-zinc-800 border border-zinc-600 rounded px-2 py-1 text-xs w-52 focus:outline-none focus:border-green-500"
        />

        {/* Stats */}
        <span className="ml-auto text-xs text-zinc-400">{packets.length} packets</span>
        {threatCount > 0 && (
          <span className="text-xs text-red-400 font-bold">⚠ {threatCount} threats</span>
        )}
      </header>

      {/* ── Three-Pane Layout ── */}
      <div className="flex flex-col flex-1 overflow-hidden">
        {/* Pane 1 — Packet List (60%) */}
        <div className="h-[60%] border-b border-zinc-700 overflow-hidden">
          <PacketTable
            packets={packets}
            onSelect={setSelected}
            selected={selected}
            displayFilter={displayFilter}
          />
        </div>

        {/* Pane 2+3 — Detail + Hex (40%) */}
        <div className="flex h-[40%] overflow-hidden">
          <div className="w-1/2 border-r border-zinc-700 overflow-hidden">
            <PacketDetail packet={selected} />
          </div>
          <div className="w-1/2 overflow-hidden">
            <HexDump packet={selected} />
          </div>
        </div>
      </div>
    </div>
  );
}