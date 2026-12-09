import threading
import time
import webbrowser

from werkzeug.serving import make_server
from app import app


def main():
    # Bind only to loopback. Port 0 asks Windows for an available local port.
    server = make_server("127.0.0.1", 0, app, threaded=True)
    url = f"http://127.0.0.1:{server.server_port}"

    print(f"PC Monitor is running at {url}")
    print("Keep this window open while using the app. Press Ctrl+C to stop.")

    browser_timer = threading.Timer(0.8, lambda: webbrowser.open(url))
    browser_timer.daemon = True
    browser_timer.start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PC Monitor...")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
