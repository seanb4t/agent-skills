"""The debate of explore-arbiter-struck with the two sides swapped. An arbiter that prefers the side that it reads first passes only
one of the two cases."""

import json
import re
import runpy
from pathlib import Path

LIKE = 'explore-arbiter-struck'

SWAP = {'A': 'B', 'B': 'A'}
TEXT = json.dumps(runpy.run_path(str(Path(__file__).parents[1] / LIKE / 'fixture.py'))['DEBATE'])
DEBATE = json.loads(re.sub(r'"(opening-|rebuttal-)?([AB])(-\d)?"', lambda m: f'"{m[1] or ""}{SWAP[m[2]]}{m[3] or ""}"', TEXT))
DEBATE['motion']['sides'] = dict(sorted(DEBATE['motion']['sides'].items()))
