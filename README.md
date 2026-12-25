# NetScope — Network Traffic Analyzer

NetScope is an educational, responsive network-traffic dashboard with a FastAPI backend, SQLite metadata store, REST APIs, WebSocket updates and a demo traffic simulator.

## Current implementation status

- Working demo-mode traffic simulator and packet metadata persistence.
- Dashboard metrics and charts backed by API data.
- Packet explorer with search/protocol filter and CSV export.
- IP address summary, alerts/log views, monitoring controls.
- WebSocket broadcasts of updated dashboard stats.
- Responsive UI for desktop, tablet and mobile.
- Scapy interface discovery is optional.

**Not yet implemented:** actual Scapy live packet capture agent, production authentication/multi-user authorization, advanced threat heuristics and full production hardening. The Live mode endpoint deliberately returns HTTP 501 instead of pretending to capture traffic. Do not expose this starter publicly with sensitive data until authentication and deployment security are added.

## Run locally

Requirements: Python 3.11+, Node.js 20+.

Terminal 1:
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2:
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Start Demo Monitoring from the dashboard. API docs: http://localhost:8000/docs.

## Configuration

Set `VITE_API_URL` in the frontend environment if the API is not at `http://localhost:8000`. Set `CORS_ORIGINS` in the backend to a comma-separated list of trusted frontend origins. Never use wildcard CORS with credentials in production.

## Deployment notes

The demo backend can run on a normal Python web host. The frontend can be built with `npm run build` and hosted on a static host. Set `VITE_API_URL` to the backend URL and configure backend CORS accordingly. WebSockets must be supported by the backend host.

Raw packet capture cannot run inside a normal browser or static frontend host. A future live agent must run on an authorized Linux host with appropriate packet-capture capabilities, send only minimized metadata over authenticated TLS, and enforce interface allow-lists. Do not capture networks without explicit authorization.

## Tests

```bash
cd backend
pytest
```

## Important

The demo generator uses documentation-only TEST-NET IP address ranges for simulated remote endpoints. All generated values are synthetic.
