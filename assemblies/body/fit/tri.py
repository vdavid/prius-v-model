# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Places from pixels in two or more photos whose cameras are fitted, with how far each photo misses. Photos of the right side are mirrored:

    uv run assemblies/body/fit/tri.py '{"name": {"photo": [x, y], ...}, ...}' 

Pixels are the full photo's. Photos from similar angles leave the depth open, so take one from the side too.
"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from cameras import project

HERE = Path(__file__).parent
C=json.load(open(HERE / 'cameras.json'))['photos']
T=json.load(open(HERE / 'points.json'))['photos']
for k,v in C.items(): v['side']=T[k].get('side') or 1
C|=json.load(open(HERE / 'cameras-more.json'))
def solve(seen,start=(500,1450,-1950)):
    one=lambda p:[(project(C[k]['camera'],C[k]['size'],(p*[C[k]['side'],1,1])[None])[0]-q)/C[k]['size'][0]*1600 for k,q in seen.items()]
    s=least_squares(lambda p:np.concatenate(one(p)),start,x_scale=100,loss='soft_l1')
    return s.x,{k:round(float(np.hypot(*m)),1) for k,m in zip(seen,one(s.x))}
if __name__=='__main__':
    for k,v in json.loads(sys.argv[1]).items():
        x,m=solve(v); print(f'{k:22}',np.round(x).astype(int).tolist(),m)
