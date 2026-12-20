"""Run a private end-to-end acceptance check against a running local Pizarra."""
import argparse
import http.client
import json
from pathlib import Path
import sys
import time
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analytics.media import probe, ensure_on_path


def request(path, video=None):
    con = http.client.HTTPConnection("127.0.0.1", 8795, timeout=1800)
    try:
        if video:
            with video.open("rb") as stream:
                con.request("POST", path, stream, {"Content-Length": str(video.stat().st_size)})
        else:
            con.request("GET", path)
        response = con.getresponse()
        data = response.read()
        if response.status >= 400:
            raise RuntimeError(f"Local server returned HTTP {response.status}")
        return data if path.endswith(".pdf") else json.loads(data)
    finally:
        con.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    parser.add_argument("--hours", type=float, default=48)
    args = parser.parse_args()
    version = sys.getwindowsversion()
    if version.build < 22000 or version.product_type != 1:
        raise SystemExit("Run this check on Windows 11.")
    ensure_on_path()
    duration = probe(args.video)["duration"]
    if duration < 90 * 60:
        raise SystemExit("Select a complete recording of at least 90 minutes.")
    if not request("/api/models")["ok"]:
        raise SystemExit("Download the analysis models first.")
    start = time.monotonic()
    match = request("/api/matches?" + urllib.parse.urlencode({"filename":"Acceptance"+args.video.suffix}), args.video)
    mid = match["id"]
    print("Local test match", mid, flush=True)
    while time.monotonic() - start < args.hours * 3600:
        item = next(m for m in request("/api/matches") if m["id"] == mid)
        if item["status"] == "error" or item.get("numbers_error"):
            raise RuntimeError("Review the failed match in Pizarra.")
        if item["status"] == "ready" and item.get("numbers_at"):
            break
        time.sleep(15)
    else:
        raise TimeoutError("Check timed out. Local analysis may still be running.")
    data = request("/data/" + mid + ".json")
    meta = data["meta"]
    if not data["tracks"] or abs(len(data["boxes"]) / meta["fps"] - duration) > 2:
        raise RuntimeError("Missing tracks or incomplete video timeline")
    if not request("/api/matches/" + mid + "/report.pdf").startswith(b"%PDF"):
        raise RuntimeError("Invalid PDF")
    result = dict(build=version.build, duration=duration, frames=len(data["boxes"]),
                  tracks=len(data["tracks"]), device=meta.get("device"), pdf=True,
                  elapsed=round(time.monotonic()-start), version=request("/api/version")["version"])
    dest = ROOT / "output" / mid / "acceptance.json"
    dest.write_text(json.dumps(result, indent=2))
    print(result)


if __name__ == "__main__":
    main()
