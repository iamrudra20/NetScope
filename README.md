NetScope — Network Traffic Analysis & Security Monitoring

NetScope is an educational cybersecurity project designed to explore network traffic metadata through a web dashboard and a FastAPI backend.

Project Status: MVP / Demo

«Important: The current version uses simulated network traffic. It does not capture real packets from your device. Security alerts are illustrative demo alerts, not production-grade threat detection.»

🚀 Live Demo

- Frontend: https://netscope-flame.vercel.app
- Backend API: https://netscope-api-vvwn.onrender.com
- API Documentation: https://netscope-api-vvwn.onrender.com/docs
- Health Check: https://netscope-api-vvwn.onrender.com/health

✨ Features

- Dashboard: View packet counts, traffic volume and protocol distribution.
- Live Monitor: Start and stop simulated network traffic.
- Packet Explorer: Explore, search and filter packet metadata.
- Traffic Analytics: View traffic statistics and protocol distribution.
- IP Analysis: Analyze IP addresses found in demo records.
- Security Alerts: View and resolve illustrative security alerts.
- Monitoring Logs: Inspect backend monitoring events.
- Responsive Interface: Designed for desktop and mobile screens.
- REST API & WebSocket: Backend communication and live statistics updates.

🛠️ Technology Stack

Component| Technology
Frontend| React, TypeScript
Build Tool| Vite
Styling| CSS
Charts| Recharts
Icons| Lucide React
Backend| Python, FastAPI
Server| Uvicorn
Live Updates| WebSockets
Hosting| Vercel & Render

🏗️ Architecture

Browser
   |
   v
React + TypeScript
   |
   | REST API + WebSocket
   v
FastAPI Backend
   |
   +-- Traffic Simulator
   |
   +-- Packet Metadata
   |
   +-- Security Alerts
   |
   +-- Monitoring Logs

The frontend communicates with the FastAPI backend. The backend generates synthetic packet records and provides dashboard statistics and monitoring information.

💻 Run Locally

Requirements

- Python 3.11+
- Node.js 20+

1. Clone the repository

git clone https://github.com/iamrudra20/NetScope.git
cd NetScope

2. Start the backend

python -m venv .venv

Activate the virtual environment.

Windows:

.venv\Scripts\activate

Linux / macOS:

source .venv/bin/activate

Install dependencies:

pip install -r requirements.txt

Start the backend:

uvicorn main:app --reload --host 0.0.0.0 --port 8000

Backend documentation:

http://localhost:8000/docs

3. Start the frontend

Open another terminal:

npm install

Create a ".env" file in the project root:

VITE_API_URL=http://localhost:8000

Start the frontend:

npm run dev

Open the local URL provided by Vite, usually:

http://localhost:5173

🔌 API Endpoints

Method| Endpoint| Purpose
GET| "/health"| Backend health
GET| "/api/dashboard/stats"| Dashboard statistics
GET| "/api/packets"| Packet records
GET| "/api/packets/export"| Export packet data
GET| "/api/alerts"| Security alerts
GET| "/api/logs"| Monitoring logs
GET| "/api/traffic/history"| Traffic history
POST| "/api/monitoring/start?mode=demo"| Start demo monitoring
POST| "/api/monitoring/pause"| Pause demo monitoring
POST| "/api/monitoring/stop"| Stop monitoring
GET| "/api/ip/{address}"| IP analysis
WS| "/ws"| Live statistics

For detailed request and response information, visit the Swagger API documentation.

⚠️ Current Limitations

- Real network packet capture is not yet implemented.
- Traffic data is currently simulated.
- Security alerts are educational examples.
- Data is stored in memory and may reset when the backend restarts.
- Persistent database integration is not yet complete.
- Authentication and role-based access are planned improvements.
- Production-grade threat detection is not yet implemented.

🗺️ Future Roadmap

- [ ] Real-time packet capture with authorized network access.
- [ ] Advanced network threat detection.
- [ ] Database integration and persistent storage.
- [ ] User authentication and role-based access.
- [ ] Improved automated testing.
- [ ] Better real-time monitoring and reconnection.
- [ ] Performance optimization and security hardening.

🔐 Responsible Use

Only monitor networks and devices that you own or have explicit permission to monitor. Do not use this project to intercept private traffic or access unauthorized systems.

👨‍💻 Author

Rudra Pratap Singh

- GitHub: https://github.com/iamrudra20
- Project: https://github.com/iamrudra20/NetScope

---

⭐ If you find this project interesting, consider giving the repository a star!

NetScope — Making Network Monitoring Easier to Explore.


## 📸 Screenshots

### Dashboard
![NetScope Dashboard](Screenshot_20261230-141243.jpg)

### More Interface Views

| Screenshot 2 | Screenshot 3 |
|---|---|
| ![View 2](Screenshot_20261230-141259.jpg) | ![View 3](Screenshot_20261230-141332.jpg) |

| Screenshot 4 | Screenshot 5 |
|---|---|
| ![View 4](Screenshot_20261230-141342.jpg) | ![View 5](Screenshot_20261230-141345.jpg) |

### Additional View
![View 6](Screenshot_20261230-141349.jpg)
