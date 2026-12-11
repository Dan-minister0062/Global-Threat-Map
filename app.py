from flask import Flask, render_template
from flask_socketio import SocketIO
import time
import threading
import json
import os
import requests

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

EVE_LOG = "/var/log/suricata/eve.json"

# Your Kali machine location (Casablanca, Morocco)
MY_LAT = 33.5731 
MY_LON = -7.5898 

# Cache to avoid spamming the free GeoIP API
ip_cache = {}

def get_ip_location(ip_address):
    """Fetches the latitude, longitude, and ISP of an IP address."""
    if ip_address in ip_cache:
        return ip_cache[ip_address]

    # Don't lookup local/private IPs
    if ip_address.startswith("192.168.") or ip_address.startswith("10.") or ip_address.startswith("127."):
        return None

    url = f"http://ip-api.com/json/{ip_address}"
    try:
        response = requests.get(url, timeout=3)
        data = response.json()
        
        if data['status'] == 'success':
            loc = {
                'lat': data['lat'],
                'lon': data['lon'],
                'city': data['city'],
                'country': data['country'],
                'isp': data.get('isp', 'Unknown ISP')  # <--- ADDED ISP HERE
            }
            ip_cache[ip_address] = loc
            return loc
    except Exception:
        pass
    return None

def monitor_suricata():
    """Watches the Suricata log and pushes real attacks to the map."""
    print("⏳ Waiting for Suricata log file...")
    while not os.path.exists(EVE_LOG):
        time.sleep(2)

    print("✅ Connected to Suricata. Monitoring for real attacks...")
    
    with open(EVE_LOG, 'r') as f:
        # Go to the end of the file so we only read NEW attacks
        f.seek(0, 2) 
        
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue

            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue

            # Look for alerts only
            if event.get("event_type") == "alert":
                src_ip = event.get("src_ip")
                signature = event.get("alert", {}).get("signature", "Unknown")
                
                if not src_ip:
                    continue
                
                print(f"\n🔔 NEW ALERT DETECTED: {signature}")
                print(f"   Source IP: {src_ip}")
                
                # Get location
                location = get_ip_location(src_ip)
                
                if location:
                    print(f"✅ GeoIP Success: {src_ip} -> {location['city']}, {location['country']} ({location['isp']})")
                    print(f"🌍 Firing line from {location['city']} to Casablanca!")
                    
                    socketio.emit('new_attack', {
                        'attacker': {
                            'lat': location['lat'],
                            'lon': location['lon'],
                            'ip': src_ip,
                            'city': location['city'],
                            'country': location['country'],
                            'isp': location['isp']
                        },
                        'target': {'lat': MY_LAT, 'lon': MY_LON}
                    })
                else:
                    print(f"⚠️ Skipping local/unknown IP: {src_ip}")

@app.route('/')
def index():
    return render_template('map.html')

if __name__ == '__main__':
    # Start the Suricata monitor in the background
    threading.Thread(target=monitor_suricata, daemon=True).start()
    
    # Run the server
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
