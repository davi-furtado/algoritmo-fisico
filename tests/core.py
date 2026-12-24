import sys
from json import dumps
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core import pipeline

path = input()
result = pipeline.process_file(path)
print(dumps(result, indent=2))
