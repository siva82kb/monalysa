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


def test_instantaneous_latindex_integer_inputs():
    _, li = measures.instantaneous_latindex(np.array([1, 0, 0]),
                                            np.array([0, 1, 0]))
    assert np.allclose(li, [1, -1, np.nan], equal_nan=True)


def test_instantaneous_latindex_all_nan_returns_tuple():
    inx, li = measures.instantaneous_latindex(np.full(4, np.nan), np.ones(4))
    assert len(inx) == len(li) == 4
    assert np.all(np.isnan(li))
