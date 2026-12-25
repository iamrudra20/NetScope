
NetScope — Network Traffic Analyzer

NetScope is an educational network monitoring and cybersecurity project designed to explore network traffic, packet information, traffic analytics, and security alerts.

Live Demo

🌐 "Open NetScope" (https://netscope-flame.vercel.app)

«Demo limitation: The hosted website currently uses synthetic sample traffic and illustrative security alerts. It does not capture actual network packets from your device. The backend starter is separate and is not connected to the hosted demo.»

Features

- Dashboard for network activity overview
- Live Monitor with start, pause, and clear controls (demo traffic)
- Packet Explorer with search and protocol filters
- Traffic analytics and IP summaries
- Illustrative security alerts
- Monitoring logs
- Responsive interface for desktop and mobile
- FastAPI backend starter
- Optional network interface discovery using Scapy

Technology Stack

Frontend

- React
- Vite
- JavaScript
- CSS

Backend

- Python
- FastAPI
- SQLite
- WebSockets (starter architecture)
- Scapy (optional interface discovery)

Project Structure

NetScope/
├── frontend/
└── backend/

Run Locally

Requirements

- Python 3.11+
- Node.js 20+

1. Start the Backend

cd backend
python -m venv .venv

Activate the environment:

Windows

.venv\Scripts\activate

macOS / Linux

source .venv/bin/activate

Install dependencies and start the server:

pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

2. Start the Frontend

Open another terminal:

cd frontend
npm install
npm run dev

Open the local frontend:

"http://localhost:5173"

Backend API documentation:

"http://localhost:8000/docs"

Current Implementation Status

NetScope is currently an educational project with a working frontend demo and a separate backend starter.

The following are not yet implemented as production features:

- Actual live packet capture using Scapy
- Production authentication and multi-user access
- Advanced threat detection and security heuristics
- Production-level backend deployment and hardening

The live monitoring interface currently demonstrates simulated traffic. The live-mode backend endpoint is not implemented yet.

Future Scope

- Integrate authorized live packet capture
- Connect frontend with the backend API
- Add advanced traffic analysis
- Improve security alert detection
- Add user authentication
- Deploy the backend with WebSocket support

Responsible Use

Use network monitoring features only on networks and devices you own or have explicit permission to monitor.

Sample IP addresses and traffic shown in the demo are illustrative.

Author

Rudra Pratap Singh

GitHub: "@iamrudra20" (https://github.com/iamrudra20)
