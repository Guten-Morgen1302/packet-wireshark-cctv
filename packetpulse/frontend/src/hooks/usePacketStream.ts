import { useEffect, useRef, useState, useCallback } from "react";

export interface Packet {
  id?: number;
  timestamp: string;
  src_ip: string | null;
  dst_ip: string | null;
  src_port: number | null;
  dst_port: number | null;
  protocol: string;
  length: number;
  info: string;
  layers: Record<string, any>;
  raw_hex: string | null;
  threat: string | null;
}

export function usePacketStream(url: string) {
  const [packets, setPackets] = useState<Packet[]>([]);
  const [connected, setConnected] = useState(false);
  const [paused, setPaused] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const counterRef = useRef(0);
  const pausedRef = useRef(false);

  const connect = useCallback(() => {
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => {
      setConnected(false);
      // Auto-reconnect after 2s
      setTimeout(connect, 2000);
    };
    ws.onmessage = (event) => {
      if (pausedRef.current) return;
      const pkt: Packet = JSON.parse(event.data);
      pkt.id = ++counterRef.current;
      setPackets((prev) => {
        const updated = [pkt, ...prev];
        return updated.slice(0, 5000); // ring buffer — keep last 5000
      });
    };
  }, [url]);

  useEffect(() => {
    connect();
    return () => wsRef.current?.close();
  }, [connect]);

  const togglePause = () => {
    pausedRef.current = !pausedRef.current;
    setPaused(pausedRef.current);
  };

  const clear = () => {
    setPackets([]);
    counterRef.current = 0;
  };

  return { packets, connected, paused, togglePause, clear };
}