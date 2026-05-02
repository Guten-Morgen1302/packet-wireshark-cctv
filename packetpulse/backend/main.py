import asyncio
import json
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from capture import capture_engine
from mock_packets import mock_generator
from models import CaptureConfig

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="PacketPulse AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── WebSocket Connection Manager ──
class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        self.active = [w for w in self.active if w != ws]

    async def broadcast(self, data: dict):
        dead = []
        logger.debug(f"Broadcasting to {len(self.active)} clients")
        for ws in self.active:
            try:
                await ws.send_json(data)
            except Exception as e:
                logger.error(f"Error sending to client: {e}")
                dead.append(ws)
        for ws in dead:
            self.active.remove(ws)

manager = ConnectionManager()

# ── Broadcast callback registered with capture engine ──
async def broadcast_packet(packet: dict):
    await manager.broadcast(packet)

@app.websocket("/ws/packets")
async def packet_stream(websocket: WebSocket):
    logger.info("✓ WebSocket connection initiated")
    await manager.connect(websocket)
    logger.info(f"✓ WebSocket connected. Active: {len(manager.active)}")
    
    capture_engine.add_callback(broadcast_packet)
    mock_generator.add_callback(broadcast_packet)
    
    try:
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Client: {data}")
    except WebSocketDisconnect:
        logger.info("✗ WebSocket disconnected")
        manager.disconnect(websocket)
        capture_engine.remove_callback(broadcast_packet)
        mock_generator.remove_callback(broadcast_packet)

# ── REST API ──
@app.post("/capture/start")
async def start_capture(config: CaptureConfig):
    """Start real packet capture"""
    logger.info(f"Starting real capture: interface={config.interface}")
    try:
        capture_engine.start(interface=config.interface, bpf_filter=config.bpf_filter)
        logger.info("✓ Real capture started")
        return {"status": "started", "mode": "real", "interface": config.interface}
    except Exception as e:
        logger.error(f"✗ Real capture failed: {e}")
        logger.info("→ Falling back to mock mode...")
        await mock_generator.start()
        return {"status": "started", "mode": "mock", "error": str(e)}

@app.post("/capture/stop")
async def stop_capture():
    """Stop packet capture"""
    logger.info("Stopping capture...")
    capture_engine.stop()
    await mock_generator.stop()
    logger.info("✓ Capture stopped")
    return {"status": "stopped"}

@app.post("/test/start")
async def start_test_mode():
    """Start test mode with mock packets"""
    logger.info("Starting TEST MODE with mock packets")
    await mock_generator.start()
    return {"status": "started", "mode": "test"}

@app.post("/test/stop")
async def stop_test_mode():
    """Stop test mode"""
    logger.info("Stopping TEST MODE")
    await mock_generator.stop()
    return {"status": "stopped"}

@app.get("/capture/status")
def capture_status():
    return {
        "real_running": capture_engine.is_running,
        "mock_running": mock_generator.is_running,
        "real_packets": capture_engine.packet_count,
        "mock_packets": mock_generator.packet_count,
        "connections": len(manager.active),
    }

@app.get("/interfaces")
def list_interfaces():
    from scapy.all import get_if_list
    return {"interfaces": get_if_list()}

@app.get("/health")
def health():
    return {
        "status": "ok",
        "connections": len(manager.active),
        "real_capture": capture_engine.is_running,
        "mock_mode": mock_generator.is_running,
    }