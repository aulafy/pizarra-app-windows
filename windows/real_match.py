"""End-to-end check of the packaged app with a real clip, the way a coach would use it.

Usage: python windows/real_match.py Pizarra-Windows-x64.zip clip.mp4 "C:/Users/Public/José Coach/Análisis fútbol/Pizarra" [seconds]
Standard library only: it runs outside the app. The clip stays on the machine.
"""
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.parse
import zipfile

PORT = 8795
T0 = time.monotonic()
RESULTS = []


def call(method, path, body=None, kind="application/json"):
    con = http.client.HTTPConnection("127.0.0.1", PORT, timeout=600)
    try:
        headers = {"Origin": f"http://127.0.0.1:{PORT}"}
        if isinstance(body, Path):
            headers.update({"Content-Length": str(body.stat().st_size), "Content-Type": "application/octet-stream"})
            with body.open("rb") as f:
                con.request(method, path, f, headers)
                r = con.getresponse()
                return r.status, r.read()
        data = None if body is None else json.dumps(body).encode()
        if data is not None:
            headers["Content-Type"] = kind
        con.request(method, path, data, headers)
        r = con.getresponse()
        return r.status, r.read()
    finally:
        con.close()


def get(path):
    status, data = call("GET", path)
    assert status == 200, f"{path}: HTTP {status} {data[:200]!r}"
    return json.loads(data)


def wait(what, seconds, ready, every=3.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            value = ready()
            if value:
                return value
        except (OSError, http.client.HTTPException):
            pass
        time.sleep(every)
    raise TimeoutError(what)


def check(name, ok, detail=""):
    RESULTS.append(dict(check=name, ok=bool(ok), detail=str(detail)[:300], at=round(time.monotonic() - T0)))
    print(("ok    " if ok else "FAIL  ") + f"{time.monotonic() - T0:6.0f} s  {name}  {detail}", flush=True)


def upload(clip, name):
    status, data = call("POST", "/api/matches?" + urllib.parse.urlencode(dict(title="Cádiz – Málaga", filename=name)), clip)
    assert status == 201, (status, data[:200])
    return json.loads(data)["id"]


def analysers():
    out = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                          "(Get-CimInstance Win32_Process | Where-Object {$_.CommandLine -like '*analyze.py*' -and "
                          "$_.Name -like 'python*'} | Measure-Object).Count"], capture_output=True, text=True).stdout
    return int(out.strip() or 0)


def main():
    package, clip, home = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    home.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(package) as z:      # the ZIP already contains the Pizarra folder
        z.extractall(home.parent)
    if not (home / "Pizarra.exe").is_file():
        raise FileNotFoundError(f"The package does not contain {home.name}/Pizarra.exe")
    log = (home.parent / "console.txt").open("wb")
    env = dict(os.environ, PIZARRA_TEST="1")
    for k in ("PYTHONUTF8", "PYTHONPATH", "VIRTUAL_ENV"):
        env.pop(k, None)
    app = subprocess.Popen([str(home / "Pizarra.exe")], cwd=home, env=env, stdout=log, stderr=subprocess.STDOUT,
                           stdin=subprocess.DEVNULL)

    def started():
        if app.poll() is not None:
            raise RuntimeError("Pizarra.exe closed during setup")
        return get("/api/version")
    version = wait("first launch", 1500, started)
    check("first launch installs and opens", version["version"], version["version"])

    if len(sys.argv) > 4:      # shorter clip for PCs without a graphics card, cut with the app's own ffmpeg
        py = home / ".venv" / "Scripts" / "python.exe"
        ff = subprocess.run([str(py), "-c", "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"], capture_output=True,
                            text=True, encoding="utf-8", env=dict(env, PYTHONUTF8="1"), check=True).stdout.strip()
        short = home.parent / "clip corto.mp4"
        subprocess.run([ff, "-v", "error", "-y", "-i", str(clip), "-t", sys.argv[4], "-c:v", "libx264", "-crf", "18", "-an",
                        str(short)], check=True)
        clip = short
    status, _ = call("POST", "/api/models/download/analisis", {})
    check("model download starts", status in (200, 202), status)
    models = wait("models", 1200, lambda: (lambda m: m if m["ok"] else None)(get("/api/models")))
    check("analysis models installed", models["ok"])

    mid = upload(clip, "Cádiz – Málaga 1ª parte.mp4")
    seen = []

    def finished():
        m = get(f"/api/matches/{mid}")
        step = f"{m['status']}/{m.get('stage')}/{m.get('step')}"
        if not seen or seen[-1] != step:
            seen.append(step)
            print(f"        {time.monotonic() - T0:6.0f} s  {step}", flush=True)
        return m if m["status"] in ("ready", "error") else None
    started_at = time.monotonic()
    m = wait("analysis", 4200, finished)
    took = round(time.monotonic() - started_at)
    check("real clip analysed", m["status"] == "ready", m.get("error") or f"{took} s")
    if m["status"] != "ready":
        logf = home / "output" / f"{mid}.log"
        print(logf.read_text("utf-8", "replace")[-5000:] if logf.exists() else "no log")
    else:
        d = get(f"/data/{mid}.json")
        placed = sum(len(b) for b in d["boxes"])
        frames = len(d["boxes"])
        print(f"        {took / max(1, frames / d['meta']['fps']):.0f} s of analysis per second of video", flush=True)
        check("players tracked", len(d["tracks"]) >= 15 and placed > 1000, f"{len(d['tracks'])} tracks, {placed} boxes")
        check("pitch recognised", (d["meta"].get("homography_coverage") or d["meta"].get("homography") or 1) and d["homs"],
              d["meta"].get("calibration") and str(d["meta"]["calibration"])[:120])
        check("shirt reader finished", not m.get("numbers_error"), m.get("numbers_error") or m.get("numbers_read"))
        for name in (f"{mid}.jpg", f"{mid}.mp4"):
            status, data = call("GET", f"/data/{name}")
            check(f"served {name[-3:]}", status == 200 and len(data) > 5000, f"{status}, {len(data)} bytes")
        for team in "AB":
            t = time.monotonic()
            status, data = call("GET", f"/api/matches/{mid}/report.pdf?team={team}")
            check(f"PDF report team {team}", status == 200 and data[:4] == b"%PDF", f"{status}, {len(data)} bytes, {time.monotonic() - t:.0f} s")
        status, data = call("POST", "/api/ask", dict(id=mid, q="our box entries"))
        check("question about the match", status == 200, status)

    again = subprocess.run([str(home / "Pizarra.exe")], cwd=home, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
    check("second launch finds the open app", again.returncode == 0 and b"already open" in again.stdout, again.stdout[-200:])

    other = upload(clip, "segundo.mp4")
    wait("second analysis", 600, lambda: analysers() > 0)
    status, _ = call("POST", f"/api/matches/{other}/cancel", {})
    state = wait("cancel", 60, lambda: (lambda x: x if x["status"] not in ("queued", "processing") else None)(get(f"/api/matches/{other}")), 1)
    time.sleep(3)
    check("cancel stops the analysis", state.get("cancelled") and analysers() == 0, f"{status}, {analysers()} left")

    # delete a match while another window is still playing its video
    con = http.client.HTTPConnection("127.0.0.1", PORT, timeout=60)
    con.request("GET", f"/data/{mid}.mp4", headers={"Range": "bytes=0-"})
    playing = con.getresponse()
    playing.read(1 << 16)
    status, data = call("DELETE", f"/api/matches/{mid}")
    con.close()
    left = [str(p.relative_to(home)) for d in ("uploads", "web/data", "output") for p in (home / d).glob(f"{mid}*")]
    check("delete while the video is playing", status == 200 and not left, f"{status} {data[:150] if status != 200 else ''} {left}")

    subprocess.run(["taskkill", "/PID", str(app.pid), "/T", "/F"], capture_output=True)
    reopened = subprocess.Popen([str(home / "Pizarra.exe")], cwd=home, env=env, stdout=log, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL)
    t = time.monotonic()
    wait("reopen", 120, lambda: get("/api/version"), 1)
    check("reopens after being closed abruptly", True, f"{time.monotonic() - t:.0f} s")
    subprocess.run(["taskkill", "/PID", str(reopened.pid), "/T", "/F"], capture_output=True)

    # a new version copied over an older one brings its new libraries
    site = home / ".venv" / "Lib" / "site-packages"
    (site / "pizarra_runtime.pth").unlink()
    (home / ".venv" / "ready-requirements.txt").write_text("older version")
    updated = subprocess.Popen([str(home / "Pizarra.exe")], cwd=home, env=env, stdout=log, stderr=subprocess.STDOUT,
                               stdin=subprocess.DEVNULL)
    wait("update", 900, lambda: get("/api/version"), 2)
    check("updating over an older version renews the libraries", (site / "pizarra_runtime.pth").is_file())
    subprocess.run(["taskkill", "/PID", str(updated.pid), "/T", "/F"], capture_output=True)
    return took


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    code, took = 1, None
    try:
        took = main()
        code = 0 if all(r["ok"] for r in RESULTS) else 1
    except Exception:  # noqa: BLE001
        import traceback
        traceback.print_exc()
    console = Path(sys.argv[3]).parent / "console.txt"
    if code and console.exists():
        print("---- console ----\n" + console.read_text("utf-8", "replace")[-6000:])
    Path("real_match.json").write_text(json.dumps(dict(analysis_seconds=took, checks=RESULTS), indent=1, ensure_ascii=False), encoding="utf-8")
    sys.stdout.flush()
    os._exit(code)
