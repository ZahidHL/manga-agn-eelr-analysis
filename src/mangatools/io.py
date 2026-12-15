"""Reading configuration files and FITS cubes."""

from pathlib import Path

import numpy as np
import yaml
from astropy.io import fits

C_KMS = 299792.458  # speed of light [km/s]


def load_config(path, data_dir=None):
    """Read a YAML object config and resolve file paths against ``data_dir``."""
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    for key in ("name", "z", "manga_file"):
        if key not in cfg:
            raise KeyError(f"Config '{path}' is missing required key '{key}'")

    base = Path(data_dir or cfg.get("data_dir", "data"))
    for key in ("manga_file", "host_file", "agn_file"):
        if cfg.get(key):
            cfg[key] = str(base / cfg[key])
    return cfg


def require(cfg, key):
    """Return ``cfg[key]`` or fail with a clear message."""
    if not cfg.get(key):
        raise KeyError(f"This script needs '{key}' in the config file")
    return cfg[key]


def load_rest_wavelength(manga_file, z):
    """Rest-frame wavelength grid [Angstrom] of a MaNGA LOGCUBE."""
    with fits.open(manga_file) as hdul:
        return np.array(hdul["WAVE"].data) / (1 + z)


def load_manga_cube(manga_file, z):
    """Return ``(wave_rest, flux_cube)`` from an original MaNGA LOGCUBE."""
    with fits.open(manga_file) as hdul:
        wave = np.array(hdul["WAVE"].data) / (1 + z)
        flux = np.array(hdul["FLUX"].data)
    return wave, flux


def read_cube(filename):
    """Read a decomposed cube (host/EELR or AGN) stored in the primary HDU."""
    return np.array(fits.getdata(filename, 0))


def get_spectrum(cube, x, y):
    """Spectrum of spaxel ``(x, y)`` from a cube of shape (nwave, ny, nx)."""
    return cube[:, y, x]
