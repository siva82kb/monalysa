"""
Helper for the causal moving averages of the ``ulfunc`` sub-package.

----
"""

import numpy as np
from scipy import signal


def causal_moving_average(x: np.array, n_win: int) -> np.array:
    """Computes the causal moving average of ``x`` over ``n_win`` samples.

    Output sample ``k`` is the mean of ``x[max(0, k - n_win + 1):k + 1]``. The
    first ``n_win - 1`` samples are divided by the number of samples that are
    available, so that a partial window is not biased towards zero.

    Parameters
    ----------
    x : np.array
        1D numpy array of the signal that is to be averaged.
    n_win : int
        Number of samples in the averaging window.

    Returns
    -------
    np.array
        1D numpy array with the same length as ``x``.
    """
    avg = signal.lfilter(b=np.ones(n_win), a=np.array([n_win]), x=x)
    n_part = min(n_win - 1, len(avg))
    avg[:n_part] *= n_win / np.arange(1, n_part + 1)
    return avg
