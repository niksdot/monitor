import sys
import threading
import webbrowser

from werkzeug.serving import make_server

from app import app, start_sampler


def main():
    # Take the first sample before serving so the first page load has data.
    try:
        start_sampler()
    except Exception as exc:
        print(f"PC Monitor: metrics sampler failed to start: {exc}", file=sys.stderr)

    # Bind only to loopback. Port 0 asks Windows for an available local port.
    server = make_server("127.0.0.1", 0, app, threaded=True)
    url = f"http://127.0.0.1:{server.server_port}"

    print(f"PC Monitor is running at {url}")
    print("Keep this window open while using the app. Press Ctrl+C to stop.")

    browser_timer = threading.Timer(0.8, lambda: webbrowser.open(url))
    browser_timer.daemon = True
    browser_timer.start()

    try:
        # Werkzeug's serve_forever() swallows KeyboardInterrupt and returns
        # normally, so the stop message must not depend on catching it.
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        print("\nStopping PC Monitor...")
        server.server_close()


if __name__ == "__main__":
    main()
