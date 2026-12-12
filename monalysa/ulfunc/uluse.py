"""
``uluse.py`` is a module containing different classes, and functions for quantifying
the UL use construct - instantaneous and average use. 

The current version of the module contains the following instantaneous UL use algorithms:

1. Vector magnitude from the Actigraph sensor (with and without hysterisis)
2. GMAC (Gross Movement + Activity Counts)

----
"""

import numpy as np
from scipy import signal

from .. import misc


def from_vec_mag(vecmag: np.array,
                 thresh: float) -> tuple[np.array, np.array]:
    """A single threshold based algorithm for computing UL use
    from activity counts.

    The current version computes UL use at every time instance. Future versions 
    might include options for computing UL use are specificed regular intervals.

    Parameters
    ----------
    vecmag : np.array
        1D numpy array containing the activity counts time series.
    thresh : float
        Threshold for generating the binary UL use output time series.

    Returns 
    -------
    tuple[np.array, np.array]
        A tuple of 1D numpy arrays. The first 1D array is the list of time 
        indices of the computed UL use signal. The second 1D array is the UL 
        use signal, which is a binary signal indicating the presence or absence 
        of a "functional" movement any time instant.
    """
    assert len(vecmag) > 0, "vecmag cannot be a of zero length."
    assert np.nanmin(vecmag) >= 0., "Activity count cannot be negative."

    _use = 1.0 * (vecmag >= thresh)
    _use[np.isnan(vecmag)] = np.nan
    return (np.arange(len(vecmag)), _use)


def from_vec_mag_dblth(vecmag: np.array, thresh_l: float,
                       thresh_h: float) -> tuple[np.array, np.array]:
    """A hysteresis based based algorithm for computing UL use
    from activity counts.

    The current version computes UL use at every time instance. Future versions 
    might include options for computing UL use are specificed regular intervals.
    
    Note: Since this method requires information about the past value of
    UL use, you must ensure that the activity counts input is from a
    continuous time segment.  

    Parameters
    ----------
    vecmag : np.array
        1D numpy array containing the activity counts time series.
    thresh_l : float
        Low threshold below which UL use signal is 0.
    thresh_h : float
        High threshold above which UL use signal is 1.

    Returns
    -------
    tuple[np.array, np.array]
        A tuple of 1D numpy arrays. The first 1D array is the list of time 
        indices of the computed UL use signal. The second ID array is the UL 
        use signal, which is a binary signal indicating the presence or absence 
        of a "functional" movement any time instant.
    """
    assert len(vecmag) > 0, "vecmag cannot be a of zero length."
    assert np.nanmin(vecmag) >= 0., "Activity count cannot be negative."
    assert thresh_l <= thresh_h, "thresh_l must be smaller than thresh_h."

    if thresh_l == thresh_h:
        print("Both thresholds are the same. Using from_vec_mag function to compute UL use.")
        return from_vec_mag(vecmag, thresh_l)

    vecmag = np.array(vecmag)
    _uluse = np.zeros(len(vecmag))
    _uluse[vecmag >= thresh_h] = 1
    _uluse[np.isnan(vecmag)] = np.nan

    # Indices in the intermediate region where the activity count is
    # less than thresh_h but greater than thresh_l.
    _temp = np.where((vecmag >= thresh_l)
                     * (vecmag < thresh_h))[0]
    for i in _temp:
        if np.isnan(_uluse[i - 1]):
            _uluse[i] = 0
        else:
            _uluse[i] = _uluse[i - 1] if i > 0 else 0

    return (np.arange(len(_uluse)), _uluse)


def estimate_accl_pitch(accl: np.array, fs: float, accl_farm_inx: int, elb_to_farm: bool,
                        nwin: int = None) -> np.array:
    """
    Estimates the pitch angle of the forearm from the accelerometer data.

    Parameters
    ----------
    accl : np.array
        2D numpy array containing the acceleration data with columns 
        corresponding to different components (at most 3), and rows 
        corresponding to sampling instants.
    fs : float
        Sampling frequency of the acceleration data. Must be a positive number.
    accl_farm_inx : int
        Index of the forearm component of the acceleration data. Must be an integer between 0 and the number of columns in accl.
    elb_to_farm: bool
        Indicates if the axis points from the elbow to forearm, or the other way around.
    nwin : int, default = int(fs)
        Number of samples to use for moving averaging. Must be a positive integer.
    
    Returns
    -------
    np.array
        1D numpy array containing the pitch angle of the forearm estimated from
        the accelerometer data.
    """
    if nwin is None:
        nwin = int(fs)
    
    assert len(accl.shape) == 2, "accl must be a 2D numpy array."
    assert accl.shape[1] <= 3, "accl must have at most 3 columns."
    assert fs > 0, "fs (sampling frequency) must be a positive number."
    assert accl_farm_inx >= 0 and accl_farm_inx < accl.shape[1], "accl_farm_inx must be an integer between 0 and the number of columns in the accelerometer data."
    assert type(elb_to_farm) == bool, "elb_to_farm must be a boolean."
    assert nwin > 0, "nwin must be a positive integer."

    # Moving averaging using the causal filter
    acclf = signal.lfilter(np.ones(nwin) / nwin, 1, accl, axis=0) if nwin > 1 else accl
    # Compute the norm of the acceleration vector
    acclfn = acclf / np.linalg.norm(acclf, axis=1, keepdims=True)
    _sign = 1 if elb_to_farm else -1
    return _sign * np.rad2deg(np.arcsin(acclfn[:, accl_farm_inx]))


def estimate_accl_mag(accl: np.array, fs: float, fc: float = 0.01, nc: int = 2,
                      nam: int = None) -> np.array:
    """
    Computes the magnitude of the accelerometer signal.

    The highpass filter starts from the steady state of the first sample.
    Rows that contain a missing value (NaN or infinity) give NaN. The filter
    restarts in steady state at the first sample after each gap. The moving
    average gives NaN for the nam - 1 samples after a gap.

    Parameters
    ----------
    accl : np.array
        2D numpy array containing the acceleration data with columns 
        corresponding to different components (at most 3), and rows 
        corresponding to sampling instants.
    fs : float
        Sampling frequency of the acceleration data.
    fc : float, default = 0.01
        Cutoff frequency for the highpass filter used for filtering the acceleration data.
    nc : int, default = 2
        Order of the highpass filter used for filtering the acceleration data.
    nam : int, default = int(fs / 2)
        Number of samples to use for moving averaging. Must be a positive integer.
    
    Returns
    -------
    np.array
        1D numpy array containing the magnitude of the acceleration data.
    """

    # Default values
    if nam is None:
        nam = int(fs / 2)

    assert len(accl.shape) == 2, "accl must be a 2D numpy array."
    assert accl.shape[1] <= 3, "accl must have at most 3 columns."
    assert fs > 0, "fs must be a positive number."
    assert fc > 0, "fc must be a positive number."
    assert nc > 0, "nc must be a positive integer."
    assert nam > 0, "nam must be a positive integer."
    
    # Highpass filter each contiguous run of finite samples separately, each
    # starting from the steady state of its first sample. The IIR filter
    # would otherwise carry a missing sample into all later outputs.
    sos = signal.butter(nc, fc, btype='highpass', fs=fs, output='sos')
    zi0 = signal.sosfilt_zi(sos)[:, :, None]
    valid = np.isfinite(accl).all(axis=1)
    edges = np.flatnonzero(np.diff(np.r_[0, valid.astype(int), 0]))
    accl_filt = np.full(accl.shape, np.nan)
    for start, stop in zip(edges[::2], edges[1::2]):
        accl_filt[start:stop], _ = signal.sosfilt(
            sos, accl[start:stop], axis=0, zi=zi0 * accl[start])
    
    # Acceleration magnitude (NaN where any component is missing)
    amag = np.linalg.norm(accl_filt, axis=1)
    
    # Return the moving averaged amag
    return signal.lfilter(np.ones(nam) / nam, 1, amag, axis=0)


def detector_with_hystersis(x: np.array, th: float, th_band: float) -> np.array:
    """
    Implements a binary detector with hystersis.

    Parameters
    ----------
    x : np.array
        1D numpy array containing the input signal.
    th : float
        Upper threshold for the detector to output 1.
    th_band : float
        Hystersis band for the detector. The output of the detector will be 1
        as long as the input signal is greater than or equal to (th - th_band).
        If the input signal is less than (th - th_band), the output of the
        detector will be 0.
        The first sample of the signal, and the first sample after missing
        values, is compared with th. Missing values (NaN) give NaN.
    
    Returns
    -------
    np.array
        1D numpy array containing the output of the detector.
    """
    x = np.asarray(x, dtype=float)
    y = np.full(len(x), np.nan)
    for i in range(len(x)):
        if np.isnan(x[i]):
            continue
        if i == 0 or np.isnan(y[i-1]) or y[i-1] == 0:
            y[i] = 1 * (x[i] > th)
        else:
            y[i] = 1 * (x[i] >= (th - th_band))
    return y


def from_gmac(accl: np.array, fs: float,
              accl_farm_inx: int, elb_to_farm: bool,
              nwin: int = None, fc: float = 0.01, nc: int = 2, nam: int = None,
              p_th: float = 10, p_th_band: float = 40,
              am_th: float = 0.1, am_th_band: float = 0) -> tuple[np.array, np.array, np.array, np.array]:
    """
    Computes UL use using the GMAC algorithm with pitch and acceleration magnitude estimated only from acceleration.

    The current version computes UL use at every time instance. Future versions 
    might include options for computing UL use are specificed regular intervals.

    The default values of the parameters are the optimal values found for the generic (inter-subject, inter-limb) model for GMAC in the following paper:
    Balasubramanian, Sivakumar. "GMAC–A simple measure to quantify upper limb use from wrist-worn accelerometers." IEEE Transactions on Neural Systems and Rehabilitation Engineering (2024).

    Parameters
    ----------
    accl : np.array
        2D numpy array containing the acceleration data with columns corresponding to different components (at most 3), and rows 
        corresponding to sampling instants.
    fs : float
        Sampling frequency of the acceleration data. Must be a positive number.
    accl_farm_inx : int
        Index of the forearm component of the acceleration data. Must be an integer between 0 and  and the number of columns in accl.
    elb_to_farm: bool
        Indicates if the axis points from the elbow to forearm, or the other way around.
    nwin : int, default = int(fs)
        Number of samples to use for moving averaging for estimating the pitch angle of the forearm. Must be a positive integer.
    fc : float, default = 0.01
        Cutoff frequency for the highpass filter used for filtering the acceleration data. Must be a positive number.
    nc : int, default = 2
        Order of the highpass filter used for filtering the acceleration data. Must be a positive integer.
    nam : int, default = int(fs / 2)
        Number of samples to use for moving averaging for computing the magnitude of the acceleration. Must be a positive integer.
    p_th : float, default = 10
        Upper threshold for the pitch angle in degrees.
    p_th_band : float, default = 40
        Hystersis band for the pitch angle in degrees.
    am_th : float, default = 0.1
        Upper threshold for the acceleration magnitude.
    am_th_band : float, default = 0
        Hystersis band for the acceleration magnitude.

    Returns
    -------
    tuple[np.array, np.array, np.array, np.array]
        A tuple of 1D numpy arrays. The first 1D array is the list of time 
        indices of the computed UL use signal. The second 1D array is the UL 
        use signal, which is a binary signal indicating the presence or absence 
        of a "functional" movement any time instant. The third and fourth 1D arrays 
        are the pitch angle and acceleration magnitude estimated from the acceleration 
        data, respectively.
    """
    # Default values
    if nwin is None:
        nwin = int(fs)

    if nam is None:
        nam = int(fs / 2)

    # Estimate pitch and acceleration magnitude
    pitch = estimate_accl_pitch(accl, fs=fs, accl_farm_inx=accl_farm_inx,
                                elb_to_farm=elb_to_farm, nwin=nwin)
    accl_mag = estimate_accl_mag(accl, fs=fs, fc=fc, nc=nc, nam=nam)
    
    # Compute GMAC
    _pout = detector_with_hystersis(pitch, th=p_th, th_band=p_th_band)
    _amout = detector_with_hystersis(accl_mag, th=am_th, th_band=am_th_band)
    return (np.arange(len(_pout)), _pout * _amout, pitch, accl_mag)


def average_uluse(usesig: np.array, windur: float, winshift: float,
                  fs: float) -> tuple[np.array, np.array]:
    """Computes the average upper-limb use from the given UL use signal. The
    current version only supports causal averaging.

    Parameters
    ----------
    usesig : np.array
        1D numpy array of the UL use (binary) signal whose average is to be computed.
    windur : float
        Duration in seconds over which the UL use signal is to be averaged.
    winshift : float
        Time shift between two consecutive averaging windows.
    fs : float
        Sampling frequency of the usesig signal.

    Returns
    -------
    tuple[np.array, np.array]
        A tuple of 1D numpy arrays. The first 1D array is the list of time 
        indices of the computed average UL use signal. The second 1D array is
        the average UL use signal.
    """
    assert windur > 0, "windur (averaging window duration) must be a positive number."
    assert winshift > 0, "winshift (time shift between consecutive windows) must be a positive number."
    assert fs > 0, "fs (sampling frequency) must be a positive number."
    assert misc.is_binary_signal(usesig, allownan=True), "Use signal must be a binary signal."

    n_win = int(windur * fs)
    n_shift = int(winshift * fs)
    avguse = signal.lfilter(b=np.ones(n_win), a=np.array([n_win]), x=usesig)
    return (np.arange(0, len(usesig), n_shift), avguse[::n_shift])
