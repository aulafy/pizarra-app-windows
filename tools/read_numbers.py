"""Read candidate shirt numbers locally. A vote counts once per video frame."""
import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analytics.shirt_ocr import ShirtReader
from analytics.shirtnum import span, verdict

WIN_S = 6.0
MIN_H = 64
PER_WIN = 6
TILE = (150, 230)

p = argparse.ArgumentParser()
p.add_argument("clip"); p.add_argument("--from", dest="t0", type=float, default=0.0)
p.add_argument("--to", dest="t1", type=float, default=None); p.add_argument("--max", type=int, default=None)
p.add_argument("--tids", default=None, help="solo estos ids de ByteTrack (coma), para evaluar")
p.add_argument("--out", default=None, help="archivo de salida (por defecto output/<id>/numbers.json)")
p.add_argument("--budget-min", type=float, default=None, help="tiempo máximo: se leen primero los tracks más largos")
p.add_argument("--min-h", type=int, default=None, help="alto mínimo del recuadro (px)")
a = p.parse_args()

d = json.loads((ROOT / "web" / "data" / f"{a.clip}.json").read_text())
meta = d["meta"]; fps = meta["fps"]
out_p = Path(a.out) if a.out else ROOT / "output" / a.clip / "shirt_candidates.json"
only = {int(x) for x in a.tids.split(",")} if a.tids else None
cache = json.loads(out_p.read_text()) if out_p.exists() else {}
f_lo = int(a.t0 * fps); f_hi = int((a.t1 if a.t1 is not None else meta["seconds"]) * fps)

# recuadros por track (índice ≥ 0) o por track sin campo (índice < 0), con su equipo
occ: dict = defaultdict(list)
for f in range(f_lo, min(f_hi, len(d["boxes"]))):
    for bx in d["boxes"][f]:
        ti = bx[0]
        if ti >= 0:
            t = d["tracks"][ti]
            if t.get("role") == "referee" or t.get("team") not in ("A", "B"):
                continue
            team = t["team"]
        else:
            team = bx[5] if len(bx) > 5 else None
            if team not in ("A", "B", "G"):
                continue
        if bx[4] - bx[2] >= (a.min_h or MIN_H):
            occ[ti].append((f, bx[1:5], team))

# ventanas por track
jobs = []
win = int(WIN_S * fps)
for ti, v in occ.items():
    v.sort(key=lambda o: o[0])
    start = v[0][0]; cur = []
    for o in v + [(10 ** 12, None, None)]:
        if o[0] - start > win or o[1] is None:
            if len(cur) >= 3:
                tid_ = int(d["tracks"][ti]["track_id"]) if ti >= 0 else -ti - 1
                key = f"{tid_}:{cur[0][0]}-{cur[-1][0]}"
                if key not in cache and (only is None or tid_ in only):
                    jobs.append((key, ti, cur))
            start, cur = o[0], []
        if o[1] is not None:
            cur.append(o)
# primero los tracks que más tiempo están a la vista (un nombre confirmado cubre más partido) y, dentro, los recortes
# más grandes; con presupuesto de tiempo, lo que no dé tiempo se queda sin leer
dur = {ti: len(v) for ti, v in occ.items()}
jobs.sort(key=lambda j: (-dur.get(j[1], 0), -max(b[3] - b[1] for _, b, _ in j[2])))
if a.max:
    jobs = jobs[: a.max]
out_p.parent.mkdir(parents=True, exist_ok=True)
reader = ShirtReader()
need = defaultdict(list)
for key, ti, cur in jobs:
    for segment in np.array_split(np.arange(len(cur)), min(PER_WIN, len(cur))):
        f, b, _ = max((cur[j] for j in segment), key=lambda o: o[1][3]-o[1][1])
        need[f].append((key, b))
video = ROOT / "web/data" / (a.clip + ".mp4")
cap = cv2.VideoCapture(str(video if video.is_file() else meta["video_path"]))
if not cap.isOpened():
    raise RuntimeError("Cannot open match video")
start = time.monotonic()
samples = defaultdict(dict)
last = -1
for i, f in enumerate(sorted(need)):
    if a.budget_min and time.monotonic() - start > 60 * a.budget_min:
        break
    if f - last > 24:
        cap.set(cv2.CAP_PROP_POS_FRAMES, f)
    else:
        for _ in range(last + 1, f):
            cap.grab()
    ok, img = cap.read()
    last = f
    if not ok:
        continue
    for key, b in need[f]:
        x1, y1, x2, y2 = map(int, b)
        h, w = y2-y1, x2-x1
        patch = img[max(0,y1-h//10):y2, max(0,x1-w//4):x2+w//4]
        if patch.size:
            samples[key][f] = reader.read(cv2.resize(patch, TILE, interpolation=cv2.INTER_CUBIC))
    if i % 100 == 0:
        print(f"{i+1}/{len(need)} · reading shirts", flush=True)
cap.release()
for key, ti, cur in jobs:
    votes = samples[key]
    if len(votes) < 3:
        continue
    frames = sorted(votes)
    per = [votes[f] for f in frames]
    num, agree, others = verdict(per)
    matching = [f for f in frames if votes[f] == num]
    if others or not matching or matching[-1] - matching[0] < fps * .2:
        num = None
    row = dict(track=ti, num=num, agree=agree, others=others, reads=per, fr=frames,
               team=cur[0][2], f0=cur[0][0], f1=cur[-1][0], tid=int(key.split(":")[0]))
    if num is not None:
        row["s0"], row["s1"] = span(per, frames, num, row["f0"], row["f1"])
    cache[key] = row
temp = out_p.with_suffix(".json.tmp")
temp.write_text(json.dumps(cache))
temp.replace(out_p)
read = sum(v.get("num") is not None for v in cache.values())
print(f"Done: {read} candidate numbers in {len(cache)} intervals")
