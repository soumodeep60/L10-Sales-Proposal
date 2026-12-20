import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # so `import app` works from any folder
os.environ.setdefault("MODE", "mock")                          # tests never need API keys
