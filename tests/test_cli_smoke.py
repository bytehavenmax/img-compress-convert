import subprocess
import sys

def test_help():
    proc = subprocess.run([sys.executable, "-m", "icc", "-h"], capture_output=True)
    assert proc.returncode == 0
    out = proc.stdout.decode().lower()
    assert "batch compress" in out or "usage" in out

