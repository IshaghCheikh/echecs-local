import json
from pathlib import Path

from .td import NAMES

MODEL = json.loads(Path(__file__).with_name('weights.json').read_text())
WEIGHTS = tuple(MODEL['weights'][name] for name in NAMES)
