"""Compare original, host-galaxy and AGN spectra of one spaxel (full range + Hα/Hβ zooms).

Usage:
    python scripts/plot_spectra_decomposition.py --config configs/manga-8615-3701.yaml
    python scripts/plot_spectra_decomposition.py --config configs/manga-8615-3701.yaml --x 20 --y 18
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from mangatools.cli import add_common_args
from mangatools.io import (get_spectrum, load_config, load_manga_cube,
                           read_cube, require)

HA_RANGE = (6500, 6650)
HB_RANGE = (4800, 5050)


def zoom_panel(ax, wave, spectra, rng, title):
    for spec, color, label in spectra:
        ax.plot(wave, spec, color=color, lw=0.8, label=label)
    ax.grid()
    ax.set_title(title, fontsize=11)
    ax.set_xlabel(r"$\AA$", fontsize=9)
    ax.set_ylabel("Flux", fontsize=9)
    ax.set_xlim(*rng)
    sel = (wave >= rng[0]) & (wave <= rng[1])
    ymax = max(np.nanmax(s[sel]) for s, _, _ in spectra)
    ax.set_ylim(0, ymax * 1.15 if ymax > 0 else 1)


def main():
    p = add_common_args(argparse.ArgumentParser(description=__doc__,
                        formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--x", type=int, default=None, help="Spaxel x (default: image centre)")
    p.add_argument("--y", type=int, default=None, help="Spaxel y (default: image centre)")
    args = p.parse_args()

    cfg = load_config(args.config, args.data_dir)
    wave, cube_manga = load_manga_cube(cfg["manga_file"], cfg["z"])
    cube_host = read_cube(require(cfg, "host_file"))
    cube_agn = read_cube(require(cfg, "agn_file"))

    ny, nx = cube_manga.shape[1:]
    x = nx // 2 if args.x is None else args.x
    y = ny // 2 if args.y is None else args.y
    print(f"Spaxel (x={x}, y={y})")

    spectra = [
        (get_spectrum(cube_manga, x, y), "k", "Original"),
        (get_spectrum(cube_host, x, y), "blue", "Host"),
        (get_spectrum(cube_agn, x, y), "crimson", "AGN"),
    ]

    fig = plt.figure(figsize=(18, 8))
    gs = fig.add_gridspec(2, 2, width_ratios=[3, 1], height_ratios=[1, 1])

    ax1 = fig.add_subplot(gs[:, 0])
    for spec, color, label in spectra:
        ax1.plot(wave, spec, color=color, lw=0.8, label=label)
    ax1.grid()
    ax1.set_title(f"Spectrum of spaxel ({x}, {y}) - {cfg['name']}", fontsize=12)
    ax1.set_xlabel(r"Rest wavelength ($\AA$)", fontsize=12)
    ax1.set_ylabel(r"Flux ($10^{-17}$ erg s$^{-1}$ cm$^{-2}$ $\AA^{-1}$)", fontsize=12)
    ax1.legend(fontsize=15)
    ax1.set_xlim(wave.min(), 7500)
    ax1.set_ylim(0, max(np.nanmax(s) for s, _, _ in spectra))

    zoom_panel(fig.add_subplot(gs[0, 1]), wave, spectra, HA_RANGE, r"Hα (6562.8 $\AA$)")
    zoom_panel(fig.add_subplot(gs[1, 1]), wave, spectra, HB_RANGE, r"Hβ (4861.3 $\AA$)")

    fig.tight_layout()
    Path(args.outdir).mkdir(parents=True, exist_ok=True)
    path = Path(args.outdir) / f"{cfg['name']}_spectra_x{x}_y{y}.png"
    fig.savefig(path, dpi=150)
    print(f"saved {path}")
    if args.show:
        plt.show()


if __name__ == "__main__":
    main()
