# <span style="color:#555"><span style="color:#A62B17">**Mo**</span>vement  A<span style="color:#A62B17">**nalys**</span>is Libr<span style="color:#A62B17">**a**</span>ry (Monalysa)</span>

Monalysa, _aka_ <u>**Mo**</u>vement a<u>**nalys**</u>is libr<u>**a**</u>ry, is a unified python library for the quantitative analysis of sensorimotor behavior. Monalysa provides a set of data structures, functions, and classes for representing, analyzing, and visualizing movement-related data from different technologies (motion capture, inertial measurement units, robots, force/torque sensors, force plates, etc.).

## Purpose of the library
In the spirit of open science, the monalysa library provides open-source code for a set of commonly used methods, measures, and tools for analyzing movement data. Such a library can be a step towards the standardization of procedures used for movement analysis.

## Who is this library for?
This library is aimed at students, researchers, clinicians and industry professionals working with movement data.

## Installing Monalysa 
Monalysa is available through PyPI and can be easily installed using the following pip command.
```console
(.venv) $ pip install monalysa  
````

## Quick start
The following example estimates upper limb (UL) use from forearm acceleration using the GMAC algorithm.
```python
import numpy as np
from monalysa.ulfunc import uluse

fs = 50  # sampling frequency in Hz
t = np.arange(0, 60, 1 / fs)
accl = np.array([0.5 * np.sin(0.2 * 2 * np.pi * t),
                 0.1 * np.sin(0.05 * 2 * np.pi * t),
                 0.8 * np.sin(0.02 * 2 * np.pi * t) + 0.01]).T

# Column 0 is the forearm axis and points from the elbow to the forearm.
_, use, pitch, amag = uluse.from_gmac(accl, fs=fs, accl_farm_inx=0,
                                      elb_to_farm=True)
print("Samples:", len(use))
print("Fraction of time with UL use:", use.mean())
print("Pitch range (deg):", pitch.min().round(1), pitch.max().round(1))
```
This prints the following output.
```console
Samples: 3000
Fraction of time with UL use: 0.596
Pitch range (deg): -86.8 77.4
```

## Examples
Jupyter notebooks with worked examples are available in the [`docs/source/notebooks`](https://github.com/siva82kb/monalysa/tree/main/docs/source/notebooks) folder.
- [Movement generation and analysis](https://github.com/siva82kb/monalysa/blob/main/docs/source/notebooks/movements.ipynb)
- [Movement smoothness analysis](https://github.com/siva82kb/monalysa/blob/main/docs/source/notebooks/smoothness_analysis.ipynb)
- [Movement smoothness analysis from IMU data](https://github.com/siva82kb/monalysa/blob/main/docs/source/notebooks/smoothness_analysis_imu.ipynb)
- [Upper limb functioning analysis](https://github.com/siva82kb/monalysa/blob/main/docs/source/notebooks/ulfunctioning_analysis.ipynb)
- [GMAC pitch and activity counts from acceleration](https://github.com/siva82kb/monalysa/blob/main/docs/source/notebooks/gmac_with_only_accl.ipynb)

## Read the Documentation
You can find the documentation for the Monalysa library at [https://monalysa.readthedocs.io/en/latest/](https://monalysa.readthedocs.io/en/latest/).

## Contributors
Sivakumar Balasubramanian, Tanya Subash, Alejandro Melendez-Calderon, Camila Shirota.