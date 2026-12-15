"""Spatially resolved BPT diagram ([O III]/Hβ vs [N II]/Hα) of the HOST (EELR) cube.

Usage:
    python scripts/run_bpt.py --config configs/manga-8615-3701.yaml --n-jobs -1
"""

import argparse

import numpy as np

from mangatools import bpt
from mangatools.cli import add_common_args
from mangatools.io import load_config, load_rest_wavelength, read_cube, require
from mangatools.lines import BPT_LINES
from mangatools.maps import fit_all_lines
from mangatools.plotting import plot_bpt_diagram, plot_bpt_map, plot_ratio_maps


def main():
    p = add_common_args(argparse.ArgumentParser(description=__doc__,
                        formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--n-jobs", type=int, default=1, help="Processes (-1 = all cores)")
    p.add_argument("--min-sn", type=float, default=3.0, help="Minimum S/N of the 4 lines (default 3)")
    args = p.parse_args()

    cfg = load_config(args.config, args.data_dir)
    wave = load_rest_wavelength(cfg["manga_file"], cfg["z"])
    cube = read_cube(require(cfg, "host_file"))

    results = fit_all_lines(cube, wave, BPT_LINES, robust=True, n_jobs=args.n_jobs)
    log_nii_ha, log_oiii_hb = bpt.bpt_ratios(results, min_sn=args.min_sn)
    cls = bpt.classify(log_nii_ha, log_oiii_hb)

    prefix = cfg["name"]
    plot_bpt_map(cls, args.outdir, prefix, args.show)
    plot_bpt_diagram(log_nii_ha, log_oiii_hb, cls, args.outdir, prefix, args.show)
    plot_ratio_maps(log_nii_ha, log_oiii_hb, args.outdir, prefix, args.show)

    n_total = cls.size
    n_valid = int(np.sum(cls >= 0))
    print("\n=== BPT classification statistics ===")
    print(f"Total spaxels: {n_total}")
    print(f"Spaxels with BPT data: {n_valid} ({100 * n_valid / n_total:.1f}%)")
    for code, label in bpt.LABELS.items():
        n = int(np.sum(cls == code))
        pct = 100 * n / n_valid if n_valid else 0.0
        print(f"  {label}: {n} ({pct:.1f}% of spaxels with data)")


if __name__ == "__main__":
    main()
