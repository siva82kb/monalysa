"""
A set of tests for the experimental module.
"""

import numpy as np

from monalysa.experimental import get_move_segment_times


def _speed_to_vel(spd):
    return np.column_stack([spd, np.zeros_like(spd)])


def test_move_segment_times_uses_speedth():
    dt = 0.01
    t = np.arange(0, 10, dt)

    def bump(c, w, a):
        return a * np.exp(-(((t - c) / w) ** 2))

    vel = _speed_to_vel(bump(2.0, 0.3, 1.0) + bump(6.0, 0.3, 0.08))
    low = get_move_segment_times(vel, dt, speedth=0.05, onth=0.1, offth=0.1)
    high = get_move_segment_times(vel, dt, speedth=0.5, onth=0.1, offth=0.1)
    assert len(low) == 2
    assert len(high) == 1


def test_move_segment_times_merges_short_pause_for_both_orders():
    dt = 0.01
    spd = np.zeros(1000)
    spd[200:300] = 1.0
    spd[305:400] = 1.0
    for flag in (True, False):
        out = get_move_segment_times(_speed_to_vel(spd), dt, onth=0.1,
                                     offth=0.2, remove_on_before_off=flag,
                                     durtol=0.01)
        assert out.tolist() == [[199, 400]]


def test_move_segment_times_no_segment_returns_empty_array():
    dt = 0.01
    spd = np.zeros(1000)
    spd[500:505] = 1.0
    for flag in (True, False):
        out = get_move_segment_times(_speed_to_vel(spd), dt, onth=0.1,
                                     offth=0.1, remove_on_before_off=flag)
        assert out.shape == (0, 2)
