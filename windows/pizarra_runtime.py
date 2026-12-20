"""Load the Visual C++ libraries before anything else in the app's own Python.

A new Windows PC may not have the Visual C++ runtime, and PyTorch, OpenCV and ONNX cannot load without it. Setup installs
it in the app folder (package msvc-runtime), with no administrator rights. install.ps1 copies this file to site-packages
next to pizarra_runtime.pth, so every program of the app gets it whatever its first import is.
"""
import os
import sys

NAMES = ("vcruntime140.dll", "vcruntime140_1.dll", "vcruntime140_threads.dll", "msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll",
         "msvcp140_atomic_wait.dll", "msvcp140_codecvt_ids.dll", "concrt140.dll", "vcomp140.dll")


def load():
    """Names loaded from the app folder; the ones Windows already has are left to Windows."""
    if os.name != "nt":
        return []
    import ctypes
    system = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32")
    done = []
    for name in NAMES:
        if os.path.exists(os.path.join(system, name)):
            continue
        for folder in (os.path.join(sys.prefix, "Scripts"), sys.prefix):
            path = os.path.join(folder, name)
            if os.path.exists(path):
                try:
                    ctypes.WinDLL(path)
                    done.append(name)
                    break
                except OSError:
                    pass
    return done


try:
    LOADED = load()
except Exception:  # noqa: BLE001  a problem here must never stop Python from starting
    LOADED = []
