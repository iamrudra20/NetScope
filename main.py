from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional
import asyncio, csv, io, os
from fastapi.responses import StreamingResponse
from .database import Base, engine, get_db, SessionLocal
from .models import Packet, Alert, EventLog
from .monitor import monitor, get_stats

Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    monitor.running = False
    if monitor.task:
        monitor.task.cancel()

app = FastAPI(title="NetScope API", version="1.0.0", lifespan=lifespan)
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
def health():
    return {"status":"ok","service":"NetScope API"}

@app.get("/api/dashboard/stats")
def dashboard_stats(db: Session = Depends(get_db)):
    result = get_stats(db)
    result["monitoring_active"] = monitor.running
    result["mode"] = monitor.mode
    return result

@app.get("/api/traffic/history")
def traffic_history(db: Session = Depends(get_db)):
    rows = db.query(Packet).order_by(desc(Packet.id)).limit(60).all()
    return [{"time": p.timestamp.isoformat(), "bytes": p.size, "protocol": p.protocol} for p in reversed(rows)]

@app.get("/api/packets")
def packets(search: Optional[str] = None, protocol: Optional[str] = None,
            page: int = Query(1, ge=1), page_size: int = Query(25, ge=1, le=100),
            db: Session = Depends(get_db)):
    q = db.query(Packet)
    if protocol and protocol.upper() != "ALL": q = q.filter(Packet.protocol == protocol.upper())
    if search: q = q.filter((Packet.src_ip.contains(search)) | (Packet.dst_ip.contains(search)))
    total = q.count()
    rows = q.order_by(desc(Packet.id)).offset((page-1)*page_size).limit(page_size).all()
    return {"items":[packet_dict(p) for p in rows], "total":total, "page":page, "page_size":page_size}

def packet_dict(p):
    return {"id":p.id,"timestamp":p.timestamp.isoformat(),"src_ip":p.src_ip,"dst_ip":p.dst_ip,
            "src_port":p.src_port,"dst_port":p.dst_port,"protocol":p.protocol,"size":p.size,
            "direction":p.direction,"tcp_flags":p.tcp_flags}

@app.get("/api/packets/export")
def export_packets(db: Session = Depends(get_db)):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["timestamp","source_ip","destination_ip","source_port","destination_port","protocol","size","direction"])
    for p in db.query(Packet).order_by(desc(Packet.id)).limit(5000):
        writer.writerow([p.timestamp.isoformat(),p.src_ip,p.dst_ip,p.src_port,p.dst_port,p.protocol,p.size,p.direction])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition":"attachment; filename=netscope-packets.csv"})

@app.get("/api/alerts")
def alerts(db: Session = Depends(get_db)):
    return [{"id":a.id,"timestamp":a.timestamp.isoformat(),"source_ip":a.source_ip,
             "destination_ip":a.destination_ip,"detection_type":a.detection_type,
             "severity":a.severity,"explanation":a.explanation,"recommendation":a.recommendation,
             "resolved":a.resolved} for a in db.query(Alert).order_by(desc(Alert.id)).limit(200)]

@app.post("/api/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    a = db.get(Alert, alert_id)
    if not a: raise HTTPException(404, "Alert not found")
    a.resolved = True; db.commit()
    return {"ok":True}

@app.delete("/api/alerts/{alert_id}")
def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    a = db.get(Alert, alert_id)
    if not a: raise HTTPException(404, "Alert not found")
    db.delete(a); db.commit()
    return {"ok":True}

@app.get("/api/interfaces")
def interfaces():
    try:
        from scapy.all import get_if_list
        return {"interfaces":get_if_list(),"live_capture_available":True}
    except Exception:
        return {"interfaces":[],"live_capture_available":False,
                "message":"Scapy or packet-capture permissions are unavailable. Demo mode remains available."}

@app.post("/api/monitoring/start")
async def start_monitoring(mode: str = "demo", db: Session = Depends(get_db)):
    if mode not in ("demo", "live"): raise HTTPException(400, "Mode must be demo or live")
    if mode == "live":
        raise HTTPException(501, "Live capture agent is not connected. Run the separately deployed Linux agent; demo mode is available.")
    if monitor.running: return {"status":"already_running","mode":monitor.mode}
    monitor.mode = "demo"; monitor.running = True; monitor.paused = False
    monitor.task = asyncio.create_task(monitor.demo_loop(SessionLocal))
    db.add(EventLog(level="INFO", message="Demo monitoring started")); db.commit()
    return {"status":"started","mode":"demo"}

@app.post("/api/monitoring/stop")
def stop_monitoring(db: Session = Depends(get_db)):
    monitor.running = False; monitor.paused = False
    db.add(EventLog(level="INFO", message="Monitoring stopped")); db.commit()
    return {"status":"stopped"}

@app.post("/api/monitoring/pause")
def pause_monitoring():
    if not monitor.running: raise HTTPException(409, "Monitoring is not running")
    monitor.paused = True
    return {"status":"paused"}

@app.post("/api/monitoring/resume")
def resume_monitoring():
    if not monitor.running: raise HTTPException(409, "Monitoring is not running")
    monitor.paused = False
    return {"status":"resumed"}

@app.get("/api/ip/{address}")
def ip_analysis(address: str, db: Session = Depends(get_db)):
    rows = db.query(Packet).filter((Packet.src_ip == address) | (Packet.dst_ip == address)).all()
    return {"address":address,"packet_count":len(rows),"total_bytes":sum(p.size for p in rows),
            "protocols":list({p.protocol for p in rows}),"communications":[packet_dict(p) for p in rows[-100:]]}

@app.get("/api/logs")
def logs(db: Session = Depends(get_db)):
    return [{"id":x.id,"timestamp":x.timestamp.isoformat(),"level":x.level,"message":x.message}
            for x in db.query(EventLog).order_by(desc(EventLog.id)).limit(200)]

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept(); monitor.clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        monitor.clients.discard(ws)
