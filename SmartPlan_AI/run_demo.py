"""Serve the offline application at http://127.0.0.1:8000."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser

if __name__ == '__main__':
    root = Path(__file__).resolve().parent / 'web'
    server = ThreadingHTTPServer(('127.0.0.1', 8000), partial(SimpleHTTPRequestHandler, directory=str(root)))
    print('SmartPlan AI: http://127.0.0.1:8000 - Ctrl+C de dung.')
    webbrowser.open('http://127.0.0.1:8000')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
