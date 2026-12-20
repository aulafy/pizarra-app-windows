"""Servidor local con una ventana Edge en modo aplicación."""
import os
from pathlib import Path
import subprocess
import sys
import threading
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
import serve
from analytics.media import ensure_on_path


def main():
    ensure_on_path()
    serve.DATA.mkdir(parents=True, exist_ok=True)
    with serve.ThreadingHTTPServer(("127.0.0.1", 8795), serve.Handler) as server:
        threading.Thread(target=serve.worker, daemon=True).start()
        serve.resume_pending()
        url = "http://127.0.0.1:8795/"
        print("Pizarra", url, " | Ctrl+C to stop the server", flush=True)
        if "--no-browser" not in sys.argv and os.getenv("PIZARRA_TEST") != "1":
            edge = next((p for p in serve.CHROMES if Path(p).name=="msedge.exe" and Path(p).is_file()),None)
            if edge:
                subprocess.Popen([edge, "--app="+url])
            else:
                webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
