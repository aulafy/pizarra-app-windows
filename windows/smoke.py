import os
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from analytics.media import ensure_on_path, probe
ensure_on_path()
exe = os.getenv('PIZARRA_TEST') == '1'
p = subprocess.Popen(['./Pizarra.exe'] if exe else [sys.executable, 'windows/launcher.py', '--no-browser'])
try:
    def get(path):
        return urllib.request.urlopen('http://127.0.0.1:8795/'+path, timeout=5).read()
    for _ in range(60):
        if p.poll() is not None:
            raise RuntimeError('Server stopped')
        try:
            assert isinstance(json.loads(get('api/matches')),list)
            break
        except OSError:
            time.sleep(.5)
    else:
        raise TimeoutError()
    assert b'Pizarra' in get('')
    assert 'items' in json.loads(get('api/models'))
    if exe:
        from serve import CHROMES
        edge = next(c for c in CHROMES if c.endswith("msedge.exe") and Path(c).is_file())
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            page = subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-first-run",
                                   "--user-data-dir=" + profile, "--lang=es-ES",
                                   "--virtual-time-budget=2000", "--dump-dom", "http://127.0.0.1:8795/"],
                                  capture_output=True, check=True, timeout=60)
            assert b"<title>Pizarra " in page.stdout and b"Matches</title>" in page.stdout, page.stdout[:500]
            assert b"Upload match" in page.stdout
            print("English match library loaded in Microsoft Edge")
    dest=Path('web/data/check.mp4')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','color=green:s=640x360:d=2','-c:v','libx264',str(dest)],check=True)
    assert probe(dest)['width']==640
    assert get('data/check.mp4')==dest.read_bytes()
finally:
    if exe:
        subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], check=True)
    else:
        p.terminate()
    p.wait(timeout=15)
