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
