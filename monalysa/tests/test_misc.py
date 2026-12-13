"""
A set of tests for the misc module.

Author: Sivakumar Balasubramanian
Email: siva82kb@gmail.com
Date: 25 Oct 2022
"""

import sys
sys.path.append("..")
import numpy as np
import pytest

import monalysa
from monalysa import misc


def test_monalysa_import():
    assert '__version__' in dir(monalysa)
    assert 'misc' in dir(monalysa)
    assert 'readers' in dir(monalysa)
    assert 'ulfunc' in dir(monalysa)


def test_is_integer_num():
    assert misc.is_integer_num(5)
    assert misc.is_integer_num(5.0)
    assert misc.is_integer_num(5.1) == False
    assert misc.is_integer_num(-12)
    assert misc.is_integer_num(-12.3453) == False
    assert misc.is_integer_num('sdagads') == False


@pytest.mark.parametrize("num,expected", [
    (np.int64(5), True),
    (np.int32(5), True),
    (np.uint8(5), True),
    (np.int64(-5), True),
    (np.float64(5.0), True),
    (np.float32(5.0), True),
    (np.float64(5.5), False),
    (np.float64("nan"), False),
    (np.float64("inf"), False),
    (5, True),
    (5.0, True),
    (5.5, False),
    (True, True),
])
def test_is_integer_num_numpy_scalars(num, expected):
    assert misc.is_integer_num(num) is expected
    
    
def test_is_binary_signal():
    # Create randomb bindary data
    nsig = 100
    reps = 100
    nnan = 10
    for i in range(reps):
        _sig = np.random.randint(0, 2, nsig)
        
        # Without nans
        assert misc.is_binary_signal(_sig, allownan=True)
        assert misc.is_binary_signal(_sig, allownan=True)
        
        # With random nans.
        _naninx = np.random.randint(0, nsig, 10)
        _signan = 1.0 * _sig.copy()
        _signan[_naninx] = np.NaN
        assert misc.is_binary_signal(_signan, allownan=False) == False
        assert misc.is_binary_signal(_signan, allownan=True)
        
        # Non-binary values.
        _otherinx = np.random.randint(0, nsig, 10)
        _signan[_otherinx] = np.random.randn(nnan)
        assert misc.is_binary_signal(_signan, allownan=False) == False
        assert misc.is_binary_signal(_signan, allownan=True) == False        
        
