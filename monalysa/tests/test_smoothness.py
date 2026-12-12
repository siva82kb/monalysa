"""
A set of tests for the quality.smoothness module.
"""

import numpy as np

from monalysa.quality import smoothness


def test_ldlj_imu_gyro_correction_matches_analytic_jerk():
    # Minimum-jerk translation of amplitude A and duration T along the world
    # x axis, sensor rotating about its y axis at rate w.
    fs, T, A, w, g = 100.0, 1.0, 0.3, 2.0, 9.81
    t = np.arange(0.0, T, 1.0 / fs)
    tau = t / T
    acc_lin = A / T**2 * (60 * tau - 180 * tau**2 + 120 * tau**3)
    a_world = np.column_stack([acc_lin, np.zeros_like(t), g * np.ones_like(t)])

    def ry(th):
        c, s = np.cos(th), np.sin(th)
        return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])

    accls = np.array([ry(w * tk).T @ aw for tk, aw in zip(t, a_world)])
    gyros = np.tile([0.0, w, 0.0], (len(t), 1))
    jerk_factor = smoothness.log_dimensionless_jerk_imu_factors(
        accls, gyros, fs)[2]
    assert abs(jerk_factor + np.log(720 * A**2 / T**5)) < 0.05
    smoothness.log_dimensionless_jerk_imu(accls, gyros, fs)


def test_sparc_selected_band_stays_below_nyquist():
    t = np.arange(-1, 1, 0.1)
    move = np.exp(-5 * t**2)
    _, _, (f_sel, _) = smoothness.sparc(move, fs=10.)
    assert f_sel.max() <= 5.
