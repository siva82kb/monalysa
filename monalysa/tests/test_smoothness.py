"""
Tests for the smoothness module.
"""

import numpy as np
import pytest

from monalysa.quality.smoothness import (
    dimensionless_jerk,
    log_dimensionless_jerk,
    sparc,
)


def _gaussian_speed():
    t = np.arange(-1, 1, 0.01)
    return np.exp(-5 * pow(t, 2))


def test_sparc_reproduces_docstring_value():
    value, _, _ = sparc(_gaussian_speed(), fs=100.)
    assert value == pytest.approx(-1.41403, abs=1e-5)


def test_sparc_is_amplitude_invariant():
    speed = _gaussian_speed()
    assert sparc(7.0 * speed, fs=100.)[0] == pytest.approx(sparc(speed, fs=100.)[0])


def test_sparc_rejects_a_profile_without_movement():
    with pytest.raises(ValueError, match="no non-zero samples"):
        sparc(np.zeros(200), fs=100.)


def test_log_dimensionless_jerk_reproduces_docstring_value():
    move = _gaussian_speed()
    assert log_dimensionless_jerk(np.array([move]).T, fs=100.) == pytest.approx(-5.81636, abs=1e-5)
    assert log_dimensionless_jerk(np.array([move, move, move]).T, fs=100.) == pytest.approx(-5.81636, abs=1e-5)


def test_dimensionless_jerk_rejects_an_unknown_data_type():
    with pytest.raises(ValueError, match="jerk provided is not valid"):
        dimensionless_jerk(_gaussian_speed(), fs=100., data_type='jerk')


def test_dimensionless_jerk_reports_the_number_of_samples():
    with pytest.raises(ValueError, match=r"\(2 given\)"):
        dimensionless_jerk(np.array([0.0, 1.0]), fs=100.)
