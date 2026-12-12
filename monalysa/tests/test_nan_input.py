"""
Tests of the UL use and intensity functions with missing (NaN) input.
"""

import sys
sys.path.append("..")

import numpy as np
import pytest

from monalysa import misc
from monalysa.ulfunc import ulint, uluse


def test_is_nonnegative_ignores_nan():
    assert misc.is_nonnegative(np.array([np.nan, 0., 2.]))
    assert misc.is_nonnegative(np.full(5, np.nan))
    assert not misc.is_nonnegative(np.array([np.nan, -1., 2.]))


def test_use_and_intensity_functions_accept_all_nan_input():
    x = np.full(100, np.nan)
    for out in (uluse.from_vec_mag(x, 3.),
                uluse.from_vec_mag_dblth(x, 1., 4.),
                ulint.from_vec_mag(x, x, 1),
                ulint.average_intuse(x, x, 1., .5, 10),
                ulint.average_ulactivity(x, 1., .5, 10)):
        assert len(out[0]) == len(out[1])
        assert len(out[1]) > 0
        assert np.isnan(out[1]).all()
    assert len(uluse.from_vec_mag(x, 3.)[1]) == len(x)
    assert len(ulint.from_vec_mag(x, x, 1)[1]) == len(x)


def test_use_and_intensity_functions_reject_negative_values():
    x = np.array([np.nan, -1., 2., 3.] * 10)
    with pytest.raises(AssertionError):
        uluse.from_vec_mag(x, 3.)
    with pytest.raises(AssertionError):
        uluse.from_vec_mag_dblth(x, 1., 4.)
    with pytest.raises(AssertionError):
        ulint.from_vec_mag(x, np.ones(len(x)), 1)
    with pytest.raises(AssertionError):
        ulint.average_intuse(x, np.ones(len(x)), 1., .5, 10)
    with pytest.raises(AssertionError):
        ulint.average_ulactivity(x, 1., .5, 10)
