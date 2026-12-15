"""Spaxel-by-spaxel line maps (flux, velocity, sigma, S/N)."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .fitting import fit_line

KEYS = ("flux", "vel", "sigma", "sn")


def _fit_row(args):
    """Fit one row of spaxels. Top-level so it can be pickled by multiprocessing."""
    block, wave_fit, lam0, bounds, sigma_init, threshold_sn, robust = args
    out = []
    for x in range(block.shape[1]):
        out.append(fit_line(wave_fit, block[:, x], lam0, bounds,
                            sigma_init, threshold_sn, robust))
    return out


def fit_line_map(cube, wave, line, robust=False, n_jobs=1):
    """Fit one emission line in every spaxel of ``cube`` (nwave, ny, nx).

    ``line`` is an entry of ``lines.MAP_LINES`` / ``lines.BPT_LINES``.
    ``n_jobs``: number of processes (1 = serial, -1 = all cores).
    Returns a dict of 2D maps: flux, vel, sigma, sn (NaN where no fit).
    """
    wmin, wmax = line["window"]
    mask = (wave > wmin) & (wave < wmax)
    wave_fit = wave[mask]
    sub = cube[mask]  # (n_fit, ny, nx)
    ny, nx = sub.shape[1:]

    jobs = [
        (sub[:, y, :], wave_fit, line["lambda"], line["bounds"],
         line.get("sigma_init", 2.0), line.get("threshold_sn", 3.0), robust)
        for y in range(ny)
    ]

    if n_jobs == -1:
        n_jobs = os.cpu_count() or 1

    if n_jobs == 1:
        rows = [_fit_row(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=n_jobs) as ex:
            rows = list(ex.map(_fit_row, jobs, chunksize=1))

    maps = {k: np.full((ny, nx), np.nan) for k in KEYS}
    for y, row in enumerate(rows):
        for x, res in enumerate(row):
            if res is not None:
                for k in KEYS:
                    maps[k][y, x] = res[k]
    return maps


def fit_all_lines(cube, wave, lines, robust=False, n_jobs=1):
    """Run :func:`fit_line_map` for every line in ``lines``."""
    results = {}
    for name, line in lines.items():
        print(f"Fitting {name}...")
        results[name] = fit_line_map(cube, wave, line, robust=robust, n_jobs=n_jobs)
    print("All lines processed.")
    return results
