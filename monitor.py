import asyncio, random, socket
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from .models import Packet, Alert, EventLog

PRIVATE_IPS = ["192.168.1.10", "192.168.1.22", "10.0.0.5", "192.168.1.40"]
PUBLIC_TEST_IPS = ["203.0.113.12", "198.51.100.8", "203.0.113.44", "198.51.100.21"]
PORTS = [53, 80, 443, 22, 8080, 3306, 123, 25]
PROTOCOLS = ["TCP", "TCP", "UDP", "UDP", "ICMP", "DNS"]

class Monitor:
    def __init__(self):
        self.running = False
        self.paused = False
        self.mode = "demo"
        self.interface = None
        self.task = None
        self.clients = set()

    async def broadcast(self, payload):
        dead = []
        for ws in list(self.clients):
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.clients.discard(ws)

    async def demo_loop(self, session_factory):
        while self.running:
            if not self.paused:
                db = session_factory()
                try:
                    burst = random.random() < 0.07
                    for _ in range(random.randint(2, 8) if not burst else random.randint(18, 30)):
                        src = random.choice(PRIVATE_IPS)
                        dst = random.choice(PUBLIC_TEST_IPS)
                        proto = random.choice(PROTOCOLS)
                        port = random.choice(PORTS)
                        packet = Packet(src_ip=src, dst_ip=dst,
                            src_port=random.randint(30000, 60000) if proto in ("TCP", "UDP", "DNS") else None,
                            dst_port=port if proto in ("TCP", "UDP", "DNS") else None,
                            protocol=proto, size=random.randint(64, 1450),
                            direction=random.choice(["outbound", "inbound"]),
                            tcp_flags=random.choice(["SYN", "ACK", "PSH,ACK"]) if proto == "TCP" else None)
                        db.add(packet)
                    db.add(EventLog(level="INFO", message="Demo traffic batch processed"))
                    db.commit()
                    stats = get_stats(db)
                    await self.broadcast({"type": "stats", "data": stats})
                finally:
                    db.close()
            await asyncio.sleep(2)

def get_stats(db: Session):
    packets = db.query(Packet).all()
    total = len(packets)
    def count(proto): return sum(1 for p in packets if p.protocol == proto)
    return {
        "total_packets": total,
        "incoming_packets": sum(p.direction == "inbound" for p in packets),
        "outgoing_packets": sum(p.direction == "outbound" for p in packets),
        "tcp_packets": count("TCP"), "udp_packets": count("UDP"),
        "icmp_packets": count("ICMP"),
        "total_bytes": sum(p.size for p in packets),
        "suspicious_activities": db.query(Alert).filter(Alert.resolved == False).count(),
        "monitoring_active": True,
        "mode": "demo"
    }

monitor = Monitor()
