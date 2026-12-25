"""NetScope educational demo API. All generated traffic is synthetic.
Run from repository root: uvicorn backend.main:app --host 0.0.0.0 --port 8000
"""
import asyncio
import csv
import io
import random
from collections import Counter
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

app = FastAPI(title="NetScope API", description="Educational demo; traffic is simulated.", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

MAX_PACKETS, MAX_LOGS = 500, 150
packets: list[dict[str, Any]] = []
alerts: list[dict[str, Any]] = []
logs: list[dict[str, Any]] = []
history: list[dict[str, int]] = []
monitoring_active = False
monitoring_task: asyncio.Task | None = None
websockets: set[WebSocket] = set()
packet_id = alert_id = 1
SOURCES = ["192.168.1.10", "192.168.1.12", "10.0.0.8", "172.16.0.4"]
DESTINATIONS = ["8.8.8.8", "1.1.1.1", "142.250.72.14", "93.184.216.34"]
PORTS = {"TCP": [80, 443, 22, 8080], "UDP": [53, 123, 443], "ICMP": [None], "DNS": [53]}


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def add_log(level: str, message: str) -> None:
    logs.insert(0, {"level": level, "message": message, "timestamp": timestamp()})
    del logs[MAX_LOGS:]


def get_stats() -> dict[str, Any]:
    counts = Counter(p["protocol"] for p in packets)
    return {
        "total_packets": len(packets),
        "incoming_packets": sum(p["direction"] == "INBOUND" for p in packets),
        "outgoing_packets": sum(p["direction"] == "OUTBOUND" for p in packets),
        "tcp_packets": counts["TCP"], "udp_packets": counts["UDP"], "icmp_packets": counts["ICMP"],
        "total_bytes": sum(p["size"] for p in packets),
        "suspicious_activities": sum(not a["resolved"] for a in alerts),
        "monitoring_active": monitoring_active, "mode": "demo",
    }


async def broadcast() -> None:
    message = {"type": "stats", "data": get_stats()}
    for ws in list(websockets):
        try:
            await ws.send_json(message)
        except Exception:
            websockets.discard(ws)


def generate_packet() -> None:
    global packet_id, alert_id
    protocol = random.choice(["TCP", "TCP", "TCP", "UDP", "UDP", "ICMP", "DNS"])
    src, dst = random.choice(SOURCES), random.choice(DESTINATIONS)
    port, size = random.choice(PORTS[protocol]), random.randint(64, 1450)
    direction = random.choice(["INBOUND", "OUTBOUND"])
    packets.insert(0, {
        "id": packet_id, "timestamp": timestamp(), "src_ip": src, "dst_ip": dst,
        "src_port": random.randint(1024, 65535) if direction == "OUTBOUND" else port,
        "dst_port": port if direction == "OUTBOUND" else random.randint(1024, 65535),
        "protocol": protocol, "size": size, "direction": direction,
    })
    packet_id += 1
    del packets[MAX_PACKETS:]
    # Teaching heuristic only: illustrative SSH-related event, not proof of an attack.
    if port == 22 and random.random() < 0.35:
        alerts.insert(0, {
            "id": alert_id, "timestamp": timestamp(), "detection_type": "Unusual SSH activity (demo rule)",
            "explanation": "The simulator generated traffic involving TCP port 22. This heuristic is illustrative, not proof of an attack.",
            "source_ip": src, "destination_ip": dst, "severity": "MEDIUM", "resolved": False,
        })
        alert_id += 1
        add_log("WARNING", f"Demo heuristic alert: SSH-related traffic {src} -> {dst}")
        del alerts[100:]
    add_log("INFO", f"Generated {protocol} demo packet {src} -> {dst} ({size} bytes)")


async def simulator() -> None:
    while monitoring_active:
        for _ in range(random.randint(2, 5)):
            generate_packet()
        history.append({"bytes": sum(p["size"] for p in packets[:25])})
        del history[:-30]
        await broadcast()
        await asyncio.sleep(2)


@app.get("/")
def root():
    return {"name": "NetScope API", "version": "1.0.0", "mode": "demo", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok", "mode": "demo", "traffic_source": "synthetic"}


@app.get("/api/dashboard/stats")
def dashboard_stats():
    return get_stats()


@app.get("/api/packets")
def get_packets(limit: int = 200):
    return {"items": packets[:max(1, min(limit, MAX_PACKETS))]}


@app.get("/api/alerts")
def get_alerts():
    return alerts


@app.get("/api/logs")
def get_logs():
    return logs


@app.get("/api/traffic/history")
def traffic_history():
    return history


@app.post("/api/monitoring/start")
async def start_monitoring(mode: str = "demo"):
    global monitoring_active, monitoring_task
    if mode != "demo":
        raise HTTPException(status_code=400, detail="Only demo mode is available. Real packet capture is not enabled.")
    if not monitoring_active:
        monitoring_active = True
        monitoring_task = asyncio.create_task(simulator())
        add_log("INFO", "Demo monitoring started; all packet data is synthetic.")
    return {"status": "started", "mode": "demo"}


async def stop_simulator(status: str):
    global monitoring_active, monitoring_task
    monitoring_active = False
    if monitoring_task and not monitoring_task.done():
        monitoring_task.cancel()
        await asyncio.gather(monitoring_task, return_exceptions=True)
    add_log("INFO", f"Demo monitoring {status}.")
    await broadcast()
    return {"status": status}


@app.post("/api/monitoring/pause")
async def pause_monitoring():
    return await stop_simulator("paused")


@app.post("/api/monitoring/stop")
async def stop_monitoring():
    return await stop_simulator("stopped")


@app.get("/api/packets/export")
def export_packets():
    output = io.StringIO()
    fields = ["id", "timestamp", "src_ip", "src_port", "dst_ip", "dst_port", "protocol", "size", "direction"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(packets)
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=netscope-packets.csv"})


@app.get("/api/ip/{address}")
def analyze_ip(address: str):
    matches = [p for p in packets if p["src_ip"] == address or p["dst_ip"] == address]
    return {"address": address, "packet_count": len(matches), "total_bytes": sum(p["size"] for p in matches), "protocols": sorted({p["protocol"] for p in matches})}


@app.post("/api/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: int):
    alert = next((a for a in alerts if a["id"] == alert_id), None)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert["resolved"] = True
    add_log("INFO", f"Alert {alert_id} marked as resolved.")
    await broadcast()
    return alert


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    websockets.add(ws)
    try:
        await ws.send_json({"type": "stats", "data": get_stats()})
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        websockets.discard(ws)
    except Exception:
        websockets.discard(ws)


add_log("INFO", "NetScope API ready. Start demo monitoring to generate synthetic traffic.")
