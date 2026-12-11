import requests
import time

def get_ip_location(ip_address):
    """Fetches the latitude and longitude of an IP address."""
    # We use ip-api.com because it's free and requires no API key
    url = f"http://ip-api.com/json/{ip_address}"
    
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        
        if data['status'] == 'success':
            return {
                'ip': ip_address,
                'country': data['country'],
                'city': data['city'],
                'lat': data['lat'],
                'lon': data['lon'],
                'isp': data['isp']
            }
        else:
            return None
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

if __name__ == "__main__":
    # Let's test with a known malicious IP
    test_ips = [
        "185.220.101.4",  # Tor exit node in Germany
        "8.8.8.8",        # Google DNS in the US
        "127.0.0.1"       # Localhost (will fail GeoIP)
    ]

    for ip in test_ips:
        print(f"\n🌍 Looking up {ip}...")
        location = get_ip_location(ip)
        
        if location:
            print(f"✅ Found: {location['city']}, {location['country']} ({location['isp']})")
            print(f"📍 Coordinates: Lat {location['lat']}, Lon {location['lon']}")
        else:
            print("❌ Could not locate this IP (Private or Invalid IP)")
            
        time.sleep(1) # Be polite to the free API
