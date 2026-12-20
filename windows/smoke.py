import os
import json
import subprocess
import sys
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
