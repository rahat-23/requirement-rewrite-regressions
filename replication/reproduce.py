"""Execute from any directory with Python 3.12 and the pinned packages installed."""
from pathlib import Path
import subprocess,sys
for name in ['run.py','reconcile.py','diagnostics.py','verify.py','figures.py']:
    subprocess.run([sys.executable,str(Path(__file__).resolve().with_name(name))],check=True)
