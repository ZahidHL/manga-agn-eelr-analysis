"""Flux / velocity / sigma / S/N maps of Hα, Hβ, [O III], [N II] from the ORIGINAL MaNGA cube.

Usage:
    python scripts/map_original_cube.py --config configs/manga-11863-3703.yaml --n-jobs -1
"""

import argparse

from mangatools.cli import add_common_args
from mangatools.io import load_config, load_manga_cube
from mangatools.lines import MAP_LINES
from mangatools.maps import fit_all_lines
from mangatools.plotting import plot_line_maps


def main():
    p = add_common_args(argparse.ArgumentParser(description=__doc__,
                        formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--n-jobs", type=int, default=1, help="Processes (-1 = all cores)")
    args = p.parse_args()

    cfg = load_config(args.config, args.data_dir)
    wave, cube = load_manga_cube(cfg["manga_file"], cfg["z"])

    results = fit_all_lines(cube, wave, MAP_LINES, robust=False, n_jobs=args.n_jobs)
    plot_line_maps(results, "Original cube", args.outdir,
                   prefix=f"{cfg['name']}_original", show=args.show)


if __name__ == "__main__":
    main()
