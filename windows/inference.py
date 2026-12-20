"""Verifica los pesos oficiales y ejecuta ambos modelos en CPU en Windows."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path.cwd()))
from analytics import models_dl
manifest=models_dl.manifest()
manifest["groups"]["analisis"]["items"] = [i for i in manifest["groups"]["analisis"]["items"] if i["format"]=="pt"]
assert len(manifest["groups"]["analisis"]["items"])==2
models_dl.manifest=lambda:manifest
models_dl.install("analisis")
if models_dl.JOB.get("error"):
    raise RuntimeError(models_dl.JOB["error"])
from analytics.pipeline import Settings, load_models
player, pitch, kw1, kw2, backend = load_models(Settings())
assert backend=="torch"
image=np.full((360,640,3),(30,115,40),np.uint8)
assert player(image,verbose=False,**kw1)[0].boxes is not None
assert pitch(image,verbose=False,**kw2)[0].keypoints is not None
print("Player and pitch inference OK")
