"""
A set of tests for the ulfunc sub-package.

Author: Sivakumar Balasubramanian
Email: siva82kb@gmail.com
Date: 26 Oct 2022
"""

import sys
sys.path.append("..")

import numpy as np
from scipy import signal

import monalysa
from monalysa import ulfunc
from monalysa.ulfunc import uluse


def test_monalysa_import():
    assert 'misc' in dir(monalysa)
    assert 'readers' in dir(monalysa)
    assert 'preprocess' in dir(monalysa)
    assert 'quality' in dir(monalysa)
    assert 'ulfunc' in dir(monalysa)


def test_ulfunc_import():
    print(dir(monalysa))
    assert 'uluse' in dir(ulfunc)
    assert 'ulint' in dir(ulfunc)
    assert 'measures' in dir(ulfunc)
    assert 'visualizations' in dir(ulfunc)


def _accl_mag_reference(accl, fs, fc=0.01, nc=2, nam=None):
    """Per-column implementation used before the axis fix (3 columns only)."""
    nam = int(fs / 2) if nam is None else nam
    sos = signal.butter(nc, fc, btype='highpass', fs=fs, output='sos')
    zi = signal.sosfilt_zi(sos)
    filt = np.array([signal.sosfilt(sos, accl[:, i], zi=zi * accl[0, i])[0]
                     for i in range(3)]).T
    return signal.lfilter(np.ones(nam) / nam, 1,
                          np.linalg.norm(filt, axis=1), axis=0)


def _make_accl(ncols, fs=50, dur=20):
    rng = np.random.default_rng(0)
    return rng.standard_normal((int(fs * dur), ncols))


def test_estimate_accl_mag_3_columns_matches_reference():
    accl = _make_accl(3)
    out = uluse.estimate_accl_mag(accl, fs=50)
    assert np.array_equal(out, _accl_mag_reference(accl, fs=50))


def test_estimate_accl_mag_1_and_2_columns():
    fs = 50
    sos = signal.butter(2, 0.01, btype='highpass', fs=fs, output='sos')
    for ncols in (1, 2):
        accl = _make_accl(ncols)
        out = uluse.estimate_accl_mag(accl, fs=fs)
        zi = signal.sosfilt_zi(sos)
        filt = np.array([signal.sosfilt(sos, accl[:, i],
                                        zi=zi * accl[0, i])[0]
                         for i in range(ncols)]).T
        expected = signal.lfilter(np.ones(int(fs / 2)) / int(fs / 2), 1,
                                  np.linalg.norm(filt, axis=1))
        assert out.shape == (accl.shape[0],)
        assert np.allclose(out, expected)


def test_from_gmac_2_columns():
    accl = _make_accl(2)
    idx, use, pitch, amag = uluse.from_gmac(accl, fs=50, accl_farm_inx=0,
                                            elb_to_farm=True)
    assert len(idx) == len(use) == len(pitch) == len(amag) == accl.shape[0]


def test_estimate_accl_mag_motionless_sensor_has_no_startup_transient():
    fs = 50
    g = np.array([np.sin(np.deg2rad(20)), 0.0, np.cos(np.deg2rad(20))])
    accl = np.tile(g, (int(fs * 180), 1))
    assert uluse.estimate_accl_mag(accl, fs=fs).max() < 1e-6
    _, use, _, _ = uluse.from_gmac(accl, fs=fs, accl_farm_inx=0,
                                   elb_to_farm=True)
    assert np.nansum(use) == 0


def _moving_forearm(fs=50, dur=600):
    t = np.arange(int(fs * dur)) / fs
    g = np.stack([np.sin(0.5 * t), np.zeros_like(t), np.cos(0.5 * t)], axis=1)
    return g + 0.3 * np.sin(2 * np.pi * 1.0 * t)[:, None]


def test_detector_with_hystersis_evaluates_first_sample():
    det = uluse.detector_with_hystersis
    assert np.array_equal(det(np.array([5., 5., 5.]), th=1., th_band=0.),
                          [1, 1, 1])
    assert np.array_equal(det(np.array([0., 5., 0.5]), th=1., th_band=1.),
                          [0, 1, 1])


def test_detector_with_hystersis_nan_gives_nan_and_restarts():
    x = np.array([5., np.nan, np.nan, 0.5, 5.])
    y = uluse.detector_with_hystersis(x, th=1., th_band=1.)
    assert np.array_equal(np.isnan(y), np.isnan(x))
    # The sample after the gap is compared with th, not th - th_band.
    assert np.array_equal(y[[0, 3, 4]], [1, 0, 1])


def test_estimate_accl_mag_nan_gap_does_not_spread():
    fs, nam = 50, 25
    accl = _moving_forearm(fs)
    gapped = accl.copy()
    gapped[1000:1010, 1] = np.nan
    ref = uluse.estimate_accl_mag(accl, fs=fs)
    out = uluse.estimate_accl_mag(gapped, fs=fs)
    assert np.isnan(out[1000:1010 + nam - 1]).all()
    assert not np.isnan(out[:1000]).any()
    assert not np.isnan(out[1010 + nam - 1:]).any()
    assert np.allclose(out[:1000], ref[:1000])
    # The filter restarts in steady state after the gap. The transient decays
    # within about 200 s (high-pass cutoff 0.01 Hz). The difference to
    # the signal without a gap stays small.
    assert np.abs(out[10000:] - ref[10000:]).max() < 1e-3


def test_from_gmac_nan_gap_does_not_zero_the_rest_of_the_recording():
    fs = 50
    accl = _moving_forearm(fs)
    gapped = accl.copy()
    gapped[1000:1010, :] = np.nan
    use = uluse.from_gmac(accl, fs, 0, True)[1]
    use_gap = uluse.from_gmac(gapped, fs, 0, True)[1]
    nan_inx = np.flatnonzero(np.isnan(use_gap))
    assert nan_inx.min() == 1000
    assert nan_inx.max() < 1010 + int(fs) + int(fs / 2)
    assert not np.isnan(use).any()
    assert abs(np.mean(use_gap[10000:]) - np.mean(use[10000:])) < 0.02
