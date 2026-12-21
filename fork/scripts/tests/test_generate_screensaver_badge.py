import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

CODE = """
import sys
sys.modules['PIL'] = None
import fork.scripts.generate_screensaver_badge as g
for fn in (g.generate_badge_png_bytes, g.generate_vehicle_png_bytes):
  try:
    fn()
  except ImportError:
    pass
  else:
    raise AssertionError(fn.__name__ + ' did not raise ImportError')
print('OK')
"""


def test_badge_generator_import_without_pillow_does_not_exit():
  """Regression: the on-device screensaver imports this module, and Pillow is absent from the AGNOS venv.

  A sys.exit() at import time raised SystemExit (not caught by `except Exception`), killing the UI
  process on every start and leaving the device stuck on the boot logo.
  """
  env = dict(os.environ)
  env["PYTHONPATH"] = str(REPO) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
  res = subprocess.run([sys.executable, "-c", CODE], cwd=REPO, env=env, capture_output=True, text=True, timeout=60)
  assert res.returncode == 0, res.stdout + res.stderr
  assert "OK" in res.stdout
