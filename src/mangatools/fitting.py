"""Single-Gaussian + constant continuum fit of an emission line."""

import numpy as np
from scipy.optimize import curve_fit

from .io import C_KMS


def gaussian(x, A, mu, sigma, C):
    """Gaussian of amplitude A, centre mu, width sigma, plus constant C."""
    return A * np.exp(-((x - mu) ** 2) / (2 * sigma**2)) + C


def robust_noise(spec, window_size=5):
    """Noise estimate: median of the rms of sigma-clipped sliding windows."""
    n = len(spec)
    if n < window_size * 2:
        return np.nanstd(spec)

    rms_values = []
    for i in range(0, n - window_size, window_size):
        window = spec[i : i + window_size]
        median = np.nanmedian(window)
        mad = np.nanmedian(np.abs(window - median))
        keep = np.abs(window - median) < 3 * mad
        if np.sum(keep) > window_size // 2:
            rms_values.append(np.nanstd(window[keep]))

    return np.nanmedian(rms_values) if rms_values else np.nanstd(spec)


def fit_line(wave_fit, spec, lam0, bounds, sigma_init=2.0,
             threshold_sn=3.0, robust=False, maxfev=5000):
    """Fit one emission line in one spectrum.

    Parameters
    ----------
    wave_fit, spec : 1D arrays inside the fitting window.
    lam0 : rest wavelength of the line [Angstrom].
    bounds : bounds passed to ``curve_fit`` for (A, mu, sigma, C).
    robust : if True, use a sigma-clipped noise estimate, reject unphysical
        fits and derive S/N from the fit covariance. If False, the noise is
        the std of the first 15 pixels of the window and S/N = A / noise.

    Returns
    -------
    dict with ``flux``, ``vel`` [km/s], ``sigma`` [Angstrom], ``sn``; or None
    if the spectrum is unusable or the fit fails.
    """
    good = np.isfinite(spec)
    if good.sum() < 5:
        return None

    continuum = np.nanmedian(spec)
    spec2 = spec - continuum
    noise = robust_noise(spec2) if robust else np.nanstd(spec2[:15])

    if not np.isfinite(noise) or noise <= 0:
        return None

    amp = np.nanmax(spec2)
    if not np.isfinite(amp) or amp < threshold_sn * noise:
        return None

    mu0 = wave_fit[np.nanargmax(spec2)]

    try:
        popt, pcov = curve_fit(
            gaussian, wave_fit[good], spec[good],
            p0=[amp, mu0, sigma_init, continuum],
            bounds=bounds, maxfev=maxfev,
        )
    except (RuntimeError, ValueError):
        return None

    A, mu, sigma, _ = popt
    if robust and (A < 0 or sigma < bounds[0][2] or sigma > bounds[1][2]):
        return None

    sn = A / noise
    if robust and pcov is not None and np.all(np.isfinite(pcov)):
        A_err = np.sqrt(pcov[0, 0])
        if 0 < A_err < A:
            sn = A / A_err

    return {
        "flux": A * sigma * np.sqrt(2 * np.pi),
        "vel": C_KMS * (mu - lam0) / lam0,
        "sigma": sigma,
        "sn": sn,
    }
