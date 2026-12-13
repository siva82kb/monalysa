"""
Tests for the causal moving averages of the ulfunc sub-package.
"""

import numpy as np
import pytest
from scipy import signal

from monalysa.ulfunc import measures, ulint, uluse

FS = 10
N_WIN = 10


def _partial_mean(x, n_shift):
    """Mean over the samples that are available in each causal window."""
    avg = [np.mean(x[max(0, k - N_WIN + 1):k + 1]) for k in range(len(x))]
    return np.array(avg)[::n_shift]


def _old_average(x, n_shift):
    avg = signal.lfilter(b=np.ones(N_WIN), a=np.array([N_WIN]), x=x)
    return avg[::n_shift]


def _use(x, winshift):
    return uluse.average_uluse(x, 1.0, winshift, FS)[1]


def _intuse(x, winshift):
    return ulint.average_intuse(x, x, 1.0, winshift, FS)[1]


def _activity(x, winshift):
    return ulint.average_ulactivity(x, 1.0, winshift, FS)[1]


def _latindex(x, winshift):
    return measures.average_latindex(x, 1.0, winshift, FS)[1]


ALL = [_use, _intuse, _activity, _latindex]


@pytest.mark.parametrize("func", ALL)
@pytest.mark.parametrize("winshift", [1.0, 0.2, 0.1])
def test_constant_signal_gives_constant_average(func, winshift):
    assert np.allclose(func(np.ones(50), winshift), 1.0)


@pytest.mark.parametrize("winshift", [1.0, 0.2, 0.1])
def test_use_matches_partial_window_mean(winshift):
    x = (np.random.default_rng(0).uniform(size=87) > 0.5).astype(float)
    ref = _partial_mean(x, int(winshift * FS))
    assert np.allclose(_use(x, winshift), ref)


@pytest.mark.parametrize("winshift", [1.0, 0.2, 0.1])
def test_activity_matches_partial_window_mean(winshift):
    x = np.random.default_rng(1).uniform(0, 5, 87)
    ref = _partial_mean(x, int(winshift * FS))
    assert np.allclose(_activity(x, winshift), ref)


@pytest.mark.parametrize("winshift", [1.0, 0.2, 0.1])
def test_latindex_matches_partial_window_mean(winshift):
    x = np.random.default_rng(2).uniform(-1, 1, 87)
    ref = _partial_mean(x, int(winshift * FS))
    assert np.allclose(_latindex(x, winshift), ref)


@pytest.mark.parametrize("winshift", [1.0, 0.2, 0.1])
def test_intuse_matches_partial_window_ratio(winshift):
    rng = np.random.default_rng(3)
    use = (rng.uniform(size=87) > 0.3).astype(float)
    intsig = rng.uniform(0, 5, 87) * use
    n_shift = int(winshift * FS)
    avg = ulint.average_intuse(intsig, use, 1.0, winshift, FS)[1]
    num, den = _partial_mean(intsig, n_shift), _partial_mean(use, n_shift)
    ref = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
    assert np.allclose(avg, ref)


def test_full_windows_equal_previous_values():
    rng = np.random.default_rng(4)
    use = (rng.uniform(size=200) > 0.5).astype(float)
    intsig = rng.uniform(0, 5, 200) * use
    lat = rng.uniform(-1, 1, 200)
    first = N_WIN - 1
    np.testing.assert_array_equal(_use(use, 0.1)[first:],
                                  _old_average(use, 1)[first:])
    np.testing.assert_array_equal(_activity(intsig, 0.1)[first:],
                                  _old_average(intsig, 1)[first:])
    np.testing.assert_array_equal(_latindex(lat, 0.1)[first:],
                                  _old_average(lat, 1)[first:])


def test_average_use_times_intensity_equals_activity():
    rng = np.random.default_rng(5)
    use = (rng.uniform(size=200) > 0.4).astype(float)
    intsig = rng.uniform(0, 5, 200) * use
    avg_use = uluse.average_uluse(use, 1.0, 0.2, FS)[1]
    avg_int = ulint.average_intuse(intsig, use, 1.0, 0.2, FS)[1]
    avg_act = ulint.average_ulactivity(intsig, 1.0, 0.2, FS)[1]
    assert np.allclose(avg_use * avg_int, avg_act)


def test_signal_shorter_than_window():
    x = np.ones(4)
    assert np.allclose(_use(x, 0.1), 1.0)
