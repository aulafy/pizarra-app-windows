"""Offline number candidates from tracked torso crops using PP-OCRv4."""
from importlib.util import find_spec
from pathlib import Path
import re

import cv2
import numpy as np


def weights():
    package = find_spec("rapidocr_onnxruntime")
    if package and package.origin:
        return Path(package.origin).parent / "models/ch_PP-OCRv4_rec_infer.onnx"


class ShirtReader:
    def __init__(self):
        import onnxruntime as ort
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        self.model = ort.InferenceSession(str(weights()), options, providers=["CPUExecutionProvider"])
        self.labels = [""] + self.model.get_modelmeta().custom_metadata_map["character"].splitlines() + [" "]

    def read(self, crop):
        h, w = crop.shape[:2]
        batch = np.zeros((2, 3, 48, 320), np.float32)
        for i, (left, top, right, bottom) in enumerate(((.25,.24,.75,.53),(.31,.28,.69,.49))):
            patch = crop[int(top*h):int(bottom*h), int(left*w):int(right*w)]
            width = min(320, max(1, round(48 * patch.shape[1] / patch.shape[0])))
            batch[i, :, :, :width] = cv2.resize(patch, (width, 48)).transpose(2,0,1) / 127.5 - 1
        scores = self.model.run(None, {self.model.get_inputs()[0].name: batch})[0]
        votes = set()
        for row in scores:
            ids = row.argmax(axis=1)
            keep = (ids != 0) & np.r_[True, ids[1:] != ids[:-1]]
            if keep.sum() not in (1, 2) or row.max(axis=1)[keep].min() < .90:
                continue
            text = "".join(self.labels[j] for j in ids[keep])
            if re.fullmatch("[1-9][0-9]?", text):
                votes.add(int(text))
        return votes.pop() if len(votes) == 1 else None
