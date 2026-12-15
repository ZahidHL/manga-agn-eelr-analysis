"""Plotting helpers. Figures are saved to ``outdir`` and optionally shown."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

from . import bpt as bptmod
from .lines import MAP_LINES


def _finish(fig, outdir, filename, show):
    fig.tight_layout()
    if outdir is not None:
        Path(outdir).mkdir(parents=True, exist_ok=True)
        path = Path(outdir) / filename
        fig.savefig(path, dpi=150)
        print(f"  saved {path}")
    if show:
        plt.show()
    plt.close(fig)


def plot_line_maps(results, title, outdir=None, prefix="", show=False):
    """Flux+velocity and sigma+S/N figures for every fitted line."""
    for name, maps in results.items():
        line = MAP_LINES[name]
        slug = line["slug"]

        fig, axs = plt.subplots(1, 2, figsize=(12, 6))
        fig.suptitle(f"{name}: {title}", fontsize=16)
        im = axs[0].imshow(maps["flux"], origin="lower", cmap="inferno")
        axs[0].set_title(f"{name} Flux", fontsize=15)
        plt.colorbar(im, ax=axs[0])
        im = axs[1].imshow(maps["vel"], origin="lower", cmap="RdBu_r",
                           vmin=line["vmin"], vmax=line["vmax"])
        axs[1].set_title(f"{name} Velocity [km/s]", fontsize=15)
        plt.colorbar(im, ax=axs[1])
        _finish(fig, outdir, f"{prefix}_{slug}_flux_velocity.png", show)

        fig, axs = plt.subplots(1, 2, figsize=(12, 6))
        im = axs[0].imshow(maps["sigma"], origin="lower", cmap="viridis")
        axs[0].set_title(f"{name} Sigma [Å]")
        plt.colorbar(im, ax=axs[0])
        im = axs[1].imshow(maps["sn"], origin="lower", cmap="plasma")
        axs[1].set_title(f"{name} S/N")
        plt.colorbar(im, ax=axs[1])
        _finish(fig, outdir, f"{prefix}_{slug}_sigma_sn.png", show)


def plot_bpt_map(cls, outdir=None, prefix="", show=False):
    """Spatial map of BPT classes."""
    codes = [bptmod.STAR_FORMING, bptmod.COMPOSITE, bptmod.AGN]
    cmap = ListedColormap([bptmod.COLORS[c] for c in codes])
    norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5], cmap.N)
    shown = np.where(cls >= 0, cls, np.nan)

    fig, ax = plt.subplots(figsize=(8, 7))
    ax.set_facecolor("lightgray")
    ax.imshow(shown, origin="lower", cmap=cmap, norm=norm)
    ax.set_title("Spatially resolved BPT classification", fontsize=15)
    ax.set_xlabel("X (spaxel)")
    ax.set_ylabel("Y (spaxel)")
    handles = [Patch(facecolor=bptmod.COLORS[c], label=bptmod.LABELS[c]) for c in codes]
    handles.append(Patch(facecolor="lightgray", label="Unclassified"))
    ax.legend(handles=handles, loc="upper right")
    _finish(fig, outdir, f"{prefix}_bpt_map.png", show)


def plot_bpt_diagram(log_nii_ha, log_oiii_hb, cls, outdir=None, prefix="", show=False):
    """Classic BPT diagram with spaxels coloured by class."""
    fig, ax = plt.subplots(figsize=(8, 7))
    x, y, c = log_nii_ha.ravel(), log_oiii_hb.ravel(), cls.ravel()
    for code in (bptmod.STAR_FORMING, bptmod.COMPOSITE, bptmod.AGN):
        m = c == code
        ax.scatter(x[m], y[m], c=bptmod.COLORS[code], label=bptmod.LABELS[code],
                   s=12, alpha=0.7, edgecolors="none")

    xk = np.linspace(-3.0, bptmod.KEWLEY_ASYMPTOTE - 0.01, 500)
    xf = np.linspace(-3.0, bptmod.KAUFFMANN_ASYMPTOTE - 0.01, 500)
    ax.plot(xk, bptmod.kewley01(xk), "k--", lw=2, label="Kewley et al. (2001)")
    ax.plot(xf, bptmod.kauffmann03(xf), "k:", lw=2, label="Kauffmann et al. (2003)")

    ax.set_xlabel(r"log([N II]$\lambda$6583 / H$\alpha$)", fontsize=14)
    ax.set_ylabel(r"log([O III]$\lambda$5007 / H$\beta$)", fontsize=14)
    ax.set_title("Spatially resolved BPT diagram", fontsize=15)
    ax.set_xlim(-2.0, 0.6)
    ax.set_ylim(-1.5, 1.8)
    ax.grid(alpha=0.3)
    ax.legend(loc="lower left", fontsize=10)
    _finish(fig, outdir, f"{prefix}_bpt_diagram.png", show)


def plot_ratio_maps(log_nii_ha, log_oiii_hb, outdir=None, prefix="", show=False):
    """Maps of the two BPT line ratios."""
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))
    im = axs[0].imshow(log_oiii_hb, origin="lower", cmap="RdBu_r", vmin=-1.5, vmax=2.0)
    axs[0].set_title(r"log([O III]$\lambda$5007/H$\beta$)", fontsize=14)
    plt.colorbar(im, ax=axs[0])
    im = axs[1].imshow(log_nii_ha, origin="lower", cmap="RdBu_r", vmin=-3.0, vmax=0.5)
    axs[1].set_title(r"log([N II]$\lambda$6583/H$\alpha$)", fontsize=14)
    plt.colorbar(im, ax=axs[1])
    for ax in axs:
        ax.set_xlabel("X (spaxel)")
        ax.set_ylabel("Y (spaxel)")
    _finish(fig, outdir, f"{prefix}_bpt_ratio_maps.png", show)
