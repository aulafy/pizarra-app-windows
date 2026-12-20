"""Verifica los pesos oficiales y ejecuta ambos modelos en CPU en Windows."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path.cwd()))
from analytics import models_dl
models_dl.install("analisis")
if models_dl.JOB.get("error"):
    raise RuntimeError(models_dl.JOB["error"])
from serve import models_status
assert models_status()["ok"], models_status()
from analytics.pipeline import Settings, load_models
player, pitch, kw1, kw2, backend = load_models(Settings())
assert backend=="torch"
image=np.full((360,640,3),(30,115,40),np.uint8)
assert player(image,verbose=False,**kw1)[0].boxes is not None
assert pitch(image,verbose=False,**kw2)[0].keypoints is not None
print("Player and pitch inference OK")

import cv2
import torch
from analytics.device import resolve
from analytics.shirt_ocr import ShirtReader
from analytics.shirtnum import verdict

assert resolve("auto", torch) == ("cpu", False)
reader = ShirtReader()
for text, expected in (("", None), ("A", None), ("7", 7), ("23", 23)):
    sample = np.full((230,150,3),235,np.uint8)
    cv2.putText(sample,text,(75-12*len(text),102),0,1.2,(10,10,10),3,cv2.LINE_AA)
    assert reader.read(sample) == expected, text
assert verdict([7, 7, None])[0] is None
assert verdict([7, 7, 7, 12])[0] is None
print("Offline shirt reader and CPU fallback OK")
