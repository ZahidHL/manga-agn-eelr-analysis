"""BPT diagram ([O III]/Hβ vs [N II]/Hα): demarcation lines and classification."""

import numpy as np

# Class codes
UNCLASSIFIED, STAR_FORMING, COMPOSITE, AGN = -1, 0, 1, 2
LABELS = {STAR_FORMING: "Star forming", COMPOSITE: "Composite", AGN: "AGN"}
COLORS = {STAR_FORMING: "blue", COMPOSITE: "green", AGN: "red", UNCLASSIFIED: "gray"}

KEWLEY_ASYMPTOTE = 0.47      # x where the Kewley+01 curve diverges
KAUFFMANN_ASYMPTOTE = 0.05   # x where the Kauffmann+03 curve diverges


def kewley01(log_nii_ha):
    """Kewley et al. (2001) maximum starburst line (valid for x < 0.47)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return 0.61 / (log_nii_ha - KEWLEY_ASYMPTOTE) + 1.19


def kauffmann03(log_nii_ha):
    """Kauffmann et al. (2003) pure star-formation line (valid for x < 0.05)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return 0.61 / (log_nii_ha - KAUFFMANN_ASYMPTOTE) + 1.3


def safe_ratio(num, den):
    """num/den with zeros/negatives turned into NaN."""
    with np.errstate(divide="ignore", invalid="ignore"):
        r = num / den
    r[~np.isfinite(r) | (r <= 0)] = np.nan
    return r


def classify(log_nii_ha, log_oiii_hb):
    """Classify each spaxel (vectorised).

    * Star forming: x < 0.05 and below Kauffmann+03.
    * AGN: above Kewley+01, or x >= 0.47 (beyond the curve's asymptote).
    * Composite: everything in between.
    Spaxels with NaN ratios are left as -1.
    """
    x, y = log_nii_ha, log_oiii_hb
    cls = np.full(x.shape, UNCLASSIFIED, dtype=int)
    valid = np.isfinite(x) & np.isfinite(y)

    sf = valid & (x < KAUFFMANN_ASYMPTOTE) & (y < kauffmann03(x))
    agn = valid & ~sf & ((x >= KEWLEY_ASYMPTOTE) | (y > kewley01(x)))
    comp = valid & ~sf & ~agn

    cls[sf], cls[comp], cls[agn] = STAR_FORMING, COMPOSITE, AGN
    return cls


def bpt_ratios(results, min_sn=3.0):
    """Compute log([N II]/Hα) and log([O III]/Hβ), masking S/N < ``min_sn``."""
    ha, hb = results["Hα"], results["Hβ"]
    oiii, nii = results["[O III]"], results["[N II]"]

    log_nii_ha = np.log10(safe_ratio(nii["flux"], ha["flux"]))
    log_oiii_hb = np.log10(safe_ratio(oiii["flux"], hb["flux"]))

    with np.errstate(invalid="ignore"):
        ok = (ha["sn"] > min_sn) & (hb["sn"] > min_sn) \
            & (oiii["sn"] > min_sn) & (nii["sn"] > min_sn)
    log_nii_ha[~ok] = np.nan
    log_oiii_hb[~ok] = np.nan
    return log_nii_ha, log_oiii_hb
