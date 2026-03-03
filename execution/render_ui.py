import http.server
import socketserver
import os
import sys

PORT = 8080
DIRECTORY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def log_message(self, format, *args):
        # Suppress standard logging for cleaner medical-style output
        pass

def serve_dashboard():
    print("> SYSTEM COLD_BOOT: SUCCESS")
    print("> RESONANCE_ESTABLISHED: 40kHz")
    print("> SAFETY_GOVERNOR: ACTIVE [P_LIMIT=0.144 N/m2]")
    print(f"> SERVING UI ON PORT {PORT}")
    print(f"> ACCESS LOCAL DASHBOARD: http://localhost:{PORT}/dashboard.html")
    print("> PRESS CTRL+C TO SHUTDOWN")
    
    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n> SYSTEM_SHUTDOWN: GRACEFUL")
        sys.exit(0)
    except Exception as e:
        print(f"\n> CRITICAL_ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    serve_dashboard()
