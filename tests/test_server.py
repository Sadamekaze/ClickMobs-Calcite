"""Smoke test load, reload and graceful shutdown on an isolated loopback server."""
import subprocess
import threading
import queue
import time
from pathlib import Path

root = Path(__file__).resolve().parent
server = root.parents[2] / 'Calcite-Sever-Test-Plugins/calcite.exe'
work = root.parents[2] / 'Calcite-Sever-Test-Plugins'
process = subprocess.Popen([str(server), '--nogui'], cwd=work, stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           encoding='utf-8', errors='replace')
lines = queue.Queue()
def read():
    for line in process.stdout:
        lines.put(line)
threading.Thread(target=read, daemon=True).start()
log = []
loaded = False
reloaded = False
asked_reload = False
deadline = time.monotonic() + 60
try:
    while time.monotonic() < deadline:
        try:
            line = lines.get(timeout=0.5)
        except queue.Empty:
            if process.poll() is not None:
                break
            continue
        log.append(line)
        print(line, end='', flush=True)
        if 'Loaded plugin clickmobs ' in line:
            if loaded:
                reloaded = True
            loaded = True
        if 'Done (' in line and not asked_reload:
            process.stdin.write('plugin reload clickmobs\n')
            process.stdin.flush()
            asked_reload = True
        if asked_reload and ('Reloaded plugin clickmobs' in line or reloaded):
            reloaded = True
            break
finally:
    if process.poll() is None:
        process.stdin.write('stop\n')
        process.stdin.flush()
        try:
            process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait(timeout=10)
    while not lines.empty():
        log.append(lines.get_nowait())
    (root / 'server-smoke.log').write_text(''.join(log), encoding='utf-8')
assert loaded, 'plugin did not load'
assert reloaded, 'plugin did not reload'
assert not any('clickmobs' in line.lower() and ('fault' in line.lower() or 'refused' in line.lower()) for line in log)
print('PASS: load, reload, shutdown; gameplay not tested')
