"""Emission-line definitions used for the Gaussian fits.

Each line has:
    slug          ASCII name used in file names
    lambda        rest wavelength [Angstrom]
    window        (min, max) wavelength window used for the fit [Angstrom]
    bounds        curve_fit bounds ([A, mu, sigma, C]_min, [A, mu, sigma, C]_max)
    sigma_init    initial guess for sigma [Angstrom]
    threshold_sn  minimum (peak / noise) required to attempt the fit
    vmin, vmax    colour limits of the velocity map [km/s]
"""

import numpy as np

# Lines for the flux / velocity / sigma / S/N maps
MAP_LINES = {
    "Hα": {
        "slug": "Ha",
        "lambda": 6562.80,
        "window": (6535, 6590),
        "bounds": ([0, 6550, 0.5, -np.inf], [np.inf, 6575, 10, np.inf]),
        "sigma_init": 2.0,
        "threshold_sn": 3.0,
        "vmin": -90,
        "vmax": 90,
    },
    "Hβ": {
        "slug": "Hb",
        "lambda": 4861.33,
        "window": (4835, 4885),
        "bounds": ([0, 4845, 0.5, -np.inf], [np.inf, 4875, 10, np.inf]),
        "sigma_init": 2.0,
        "threshold_sn": 3.0,
        "vmin": -90,
        "vmax": 90,
    },
    "[O III]": {
        "slug": "OIII",
        "lambda": 5006.84,
        "window": (4985, 5030),
        "bounds": ([0, 4995, 0.5, -np.inf], [np.inf, 5018, 10, np.inf]),
        "sigma_init": 2.0,
        "threshold_sn": 3.0,
        "vmin": -90,
        "vmax": 90,
    },
    "[N II]": {
        "slug": "NII",
        "lambda": 6583.45,
        "window": (6568, 6600),
        "bounds": ([0, 6575, 0.5, -np.inf], [np.inf, 6592, 10, np.inf]),
        "sigma_init": 2.0,
        "threshold_sn": 3.0,
        "vmin": -90,
        "vmax": 90,
    },
}

# Lines for the BPT diagram (wider windows/bounds, robust noise estimate)
BPT_LINES = {
    "Hα": {
        "slug": "Ha",
        "lambda": 6562.80,
        "window": (6535, 6590),
        "bounds": ([0, 6540, 0.5, -np.inf], [np.inf, 6570, 8, np.inf]),
        "sigma_init": 2.0,
        "threshold_sn": 3.0,
    },
    "Hβ": {
        "slug": "Hb",
        "lambda": 4861.33,
        "window": (4800, 4900),
        "bounds": ([0, 4820, 0.5, -np.inf], [np.inf, 4880, 6, np.inf]),
        "sigma_init": 2.0,
        "threshold_sn": 3.0,
    },
    "[O III]": {
        "slug": "OIII",
        "lambda": 5006.84,
        "window": (4985, 5030),
        "bounds": ([0, 4995, 0.5, -np.inf], [np.inf, 5020, 8, np.inf]),
        "sigma_init": 2.0,
        "threshold_sn": 3.0,
    },
    "[N II]": {
        "slug": "NII",
        "lambda": 6583.45,
        "window": (6570, 6600),
        "bounds": ([0, 6578, 0.3, -np.inf], [np.inf, 6590, 6, np.inf]),
        "sigma_init": 1.5,
        "threshold_sn": 3.0,
    },
}
