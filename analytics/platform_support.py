"""Everything that differs between Windows and other systems, in one place.

Imported by `analytics/__init__.py`, so the server and every process it starts behave the same way.
"""
from __future__ import annotations

import locale
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

WINDOWS = os.name == "nt"
NO_WINDOW = dict(creationflags=0x08000000) if WINDOWS else {}      # CREATE_NO_WINDOW


# ---------------- one at a time, between threads and processes ----------------
def try_lock(f) -> bool:
    """Take the lock on an open file without waiting."""
    try:
        if WINDOWS:
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def lock(f) -> None:
    while not try_lock(f):
        time.sleep(0.01)


def unlock(f) -> None:
    if WINDOWS:
        import msvcrt
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(f, fcntl.LOCK_UN)


# ---------------- processes ----------------
def process_tree(root: int) -> list[int]:
    """A process and everything it started."""
    import psutil
    try:
        p = psutil.Process(root)
        return [root] + [c.pid for c in p.children(recursive=True)]
    except psutil.Error:
        return [root]


def born(pid: int) -> str:
    """When the process started: numbers are reused, so the number alone is not enough. Empty if it is gone."""
    import psutil
    try:
        return f"{psutil.Process(pid).create_time():.3f}"
    except psutil.Error:
        return ""


def stop(pids: list[int], alive) -> None:
    import psutil
    procs = []
    for pid in pids:
        try:
            procs.append(psutil.Process(pid))
        except psutil.Error:
            pass
    for action in ("terminate", "kill"):
        for p in procs:
            try:
                getattr(p, action)()
            except psutil.Error:
                pass
        end = time.time() + 2
        while alive() and time.time() < end:
            time.sleep(0.05)


class awake:
    """Keep the PC from sleeping while a match is analysed (a full match takes hours). The screen may turn off."""

    def __enter__(self):
        if WINDOWS:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        return self

    def __exit__(self, *_):
        if WINDOWS:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


# ---------------- files ----------------
def link_video(src: Path, dst: Path) -> None:
    """Show the match video in web/data without a second copy. Symbolic links need administrator rights on Windows."""
    src, dst = Path(src).resolve(), Path(dst)
    if dst.exists() and os.path.samefile(src, dst):
        return
    dst.unlink(missing_ok=True)
    if not WINDOWS:
        dst.symlink_to(src)
        return
    try:
        os.link(src, dst)
    except OSError:                                        # another drive, or a disk without hard links
        shutil.copyfile(src, dst)


def copy_fast(src: Path, dst: Path) -> None:
    if Path(src).is_dir():
        shutil.copytree(src, dst)
    elif Path(src).exists():
        shutil.copy2(src, dst)


def open_shared(path):
    """Open for reading without stopping others from replacing or deleting the file (Windows blocks them by default)."""
    if not WINDOWS:
        return open(path, "rb")
    import ctypes
    import msvcrt
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.restype = wintypes.HANDLE
    k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                              wintypes.DWORD, wintypes.HANDLE]
    h = k.CreateFileW(str(path), 0x80000000, 1 | 2 | 4, None, 3, 0x80, None)
    if h is None or h == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    return os.fdopen(msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY), "rb")


def reveal(path) -> None:
    """Show a file in its folder."""
    if WINDOWS:
        subprocess.Popen(f'explorer.exe /select,"{path}"')
    elif sys.platform == "darwin":
        subprocess.run(["open", "-R", str(path)])


def downloads() -> Path:
    """The Downloads folder, wherever the user keeps it."""
    if WINDOWS:
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as k:
                p = Path(os.path.expandvars(winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")[0]))
            if p.is_dir():
                return p
        except OSError:
            pass
    p = Path.home() / "Downloads"
    return p if p.is_dir() else Path.home()


_TOAST = """
$null = [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
$x = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent(1)
$t = $x.GetElementsByTagName('text')
$null = $t.Item(0).AppendChild($x.CreateTextNode($env:PIZARRA_TOAST_TITLE))
$null = $t.Item(1).AppendChild($x.CreateTextNode($env:PIZARRA_TOAST_TEXT))
$id = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($id).Show([Windows.UI.Notifications.ToastNotification]::new($x))
"""


def notify(title: str, text: str) -> None:
    """Desktop notification. The match name travels as data, never inside the script: a person typed it."""
    if WINDOWS:
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", _TOAST], capture_output=True, timeout=30,
                       env=dict(os.environ, PIZARRA_TOAST_TITLE=title, PIZARRA_TOAST_TEXT=text), **NO_WINDOW)


def system_summary() -> str:
    import platform
    import psutil
    ram = psutil.virtual_memory().total / 2 ** 30
    return f"{platform.system()} {platform.release()} {platform.version()} · {platform.machine()} · {platform.processor()} · {ram:.0f} GB RAM"


def bold_font() -> str:
    for p in (Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "arialbd.ttf",
              Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")):
        if p.exists():
            return str(p)
    import matplotlib
    return str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans-Bold.ttf")


# ---------------- Windows behaviour that would otherwise break the app ----------------
def _patient(fn, seconds: float = 8.0):
    """Antivirus, OneDrive, or a page reading the file can hold it for a moment: try again before failing."""
    def run(*a, **k):
        end, wait = time.time() + seconds, 0.02
        while True:
            try:
                return fn(*a, **k)
            except PermissionError:
                if time.time() >= end:
                    raise
                time.sleep(wait)
                wait = min(wait * 1.6, 0.4)
    run.patient = True
    return run


def _unicode_images() -> None:
    """OpenCV cannot open images under folders such as C:\\Users\\José on Windows: read and write the bytes here."""
    import cv2
    import numpy as np

    def imread(path, flags=cv2.IMREAD_COLOR):
        try:
            data = np.fromfile(str(path), np.uint8)
        except OSError:
            return None
        return cv2.imdecode(data, flags) if data.size else None

    def imwrite(path, img, params=None):
        ok, data = cv2.imencode(Path(path).suffix, img, params or [])
        if ok:
            data.tofile(str(path))
        return ok
    cv2.imread, cv2.imwrite = imread, imwrite


def _visual_cpp() -> None:
    """A clean Windows has no Visual C++ runtime, and PyTorch and ONNX cannot load without it. Setup installs the DLLs in
    the app folder (package msvc-runtime), with no administrator rights: load them first so the others find them."""
    import ctypes
    system = Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32"
    for name in ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_1.dll", "concrt140.dll", "vcomp140.dll"):
        if (system / name).exists():
            continue
        for folder in (Path(sys.prefix), Path(sys.prefix) / "Scripts"):
            if (folder / name).exists():
                try:
                    ctypes.WinDLL(str(folder / name))
                    break
                except OSError:
                    pass


def setup() -> None:
    if not WINDOWS or getattr(os.replace, "patient", False):
        return
    _visual_cpp()
    for name in ("replace", "rename"):
        setattr(os, name, _patient(getattr(os, name)))
    _unicode_images()
    for s in (sys.stdout, sys.stderr):
        if s is not None and (s.encoding or locale.getpreferredencoding()).lower().replace("-", "") != "utf8":
            s.reconfigure(encoding="utf-8", errors="replace")
