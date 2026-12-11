# 🌍 Global Threat Intelligence Map

<img src="screenshots/Today's_Progress.png" alt="Threat Map" width="100%" />

## 📖 Overview
The **Global Threat Intelligence Map** is a real-time visualization tool that tracks network attacks as they happen. It reads Suricata IDS logs, uses a GeoIP API to find the physical location of the attacker, and draws a glowing red attack line on a dark-themed world map.

## 🚀 Features
- **Real-Time WebSockets:** Attacks are pushed to the frontend instantly.
- **GeoIP Lookup:** Translates attacker IPs to Latitude/Longitude and ISP data.
- **Cinematic UI:** Uses Leaflet.js with ant-path animations, a threat ticker, and a top-countries leaderboard.
- **Sound Alerts:** (Optional) Plays an audio ping when a threat is detected.

## 🏗️ Architecture
1. **Suricata** logs attacks to `/var/log/suricata/eve.json`.
2. **Python (Flask)** tails the log, extracts the IP, and finds its location.
3. **Socket.IO** pushes the coordinates to the browser.
4. **Leaflet.js** draws the animated attack line.

## 🛠️ Installation
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
