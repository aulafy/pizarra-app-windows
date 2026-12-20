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
