"""Local server plus an Edge window in app mode."""
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
import serve
from analytics.media import ensure_on_path

PORT = 8795
PORT_FILE = ROOT / "output" / ".port"


def open_window(url):
    if "--no-browser" in sys.argv or os.getenv("PIZARRA_TEST") == "1":
        return
    edge = next((p for p in serve.CHROMES if Path(p).name == "msedge.exe" and Path(p).is_file()), None)
    if edge:
        subprocess.Popen([edge, "--app=" + url])
    else:
        webbrowser.open(url)


def running_url(wait=15):
    """Address of the Pizarra already open in this folder."""
    end = time.time() + wait
    while time.time() < end:
        try:
            url = f"http://127.0.0.1:{int(PORT_FILE.read_text())}/"
            with urllib.request.urlopen(url + "api/version", timeout=2) as r:
                if "version" in json.load(r):
                    return url
        except (OSError, ValueError):
            pass
        time.sleep(.5)


def bind():
    for port in range(PORT, PORT + 20):
        try:
            return serve.Servidor(("127.0.0.1", port), serve.Handler)
        except OSError:
            continue
    raise SystemExit("Pizarra could not find a free local port. Restart the PC and try again.")


def main():
    ensure_on_path()
    serve.DATA.mkdir(parents=True, exist_ok=True)
    (ROOT / "output").mkdir(exist_ok=True)
    lock = serve.unica()
    if lock is None:
        url = running_url()
        if not url:
            raise SystemExit("Pizarra is already running but does not respond. Close its black window and try again.")
        print("Pizarra is already open. Showing its window.", flush=True)
        return open_window(url)
    with bind() as server:
        port = server.server_address[1]
        PORT_FILE.write_text(str(port))
        serve.parar_huerfano()
        serve.resume_pending()
        for job in (serve.worker, serve.copia_diaria, serve.poner_al_dia):
            threading.Thread(target=job, daemon=True).start()
        url = f"http://127.0.0.1:{port}/"
        print("Pizarra", url, "\nKeep this window open while you use Pizarra. Close it to stop.", flush=True)
        open_window(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            if serve.RUN["proc"] is not None:
                serve._matar(serve.RUN["proc"])
            PORT_FILE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
