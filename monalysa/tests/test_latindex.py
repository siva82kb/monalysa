"""
A set of tests for the laterality index functions of the ulfunc.measures
module.
"""

import numpy as np

from monalysa.ulfunc import measures, uluse


def test_average_latindex_uses_winshift():
    rng = np.random.default_rng(0)
    li = rng.uniform(-1, 1, 1000)
    use = (rng.uniform(size=1000) > 0.5).astype(float)
    args = dict(windur=0.25, winshift=0.05, fs=100)
    inx, avg = measures.average_latindex(li, **args)
    inx_u, avg_u = uluse.average_uluse(use, **args)
    assert np.array_equal(inx, inx_u)
    assert len(avg) == len(avg_u)
