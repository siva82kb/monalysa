"""
Tests for the NaN-returning paths of the ulfunc.measures module.
"""

import numpy as np

from monalysa.ulfunc import measures


def test_hq_of_an_all_nan_signal_is_nan():
    assert np.isnan(measures.Hq(np.full(5, np.nan), 50))


def test_rq_without_activity_is_nan():
    rq, side = measures.Rq(np.zeros(5), np.zeros(5), 50)
    assert np.isnan(rq) and np.isnan(side)


def test_instantaneous_latindex_is_nan_where_both_limbs_are_inactive():
    index, latindex = measures.instantaneous_latindex(np.array([1.0, 0.0]), np.array([0.0, 0.0]))
    np.testing.assert_array_equal(index, [0, 1])
    assert latindex[0] == 1.0
    assert np.isnan(latindex[1])
